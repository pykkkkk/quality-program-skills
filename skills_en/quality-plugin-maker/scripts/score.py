#!/usr/bin/env python3
"""Compute the weighted score and gate verdict from a scorecard JSON.

Usage:
    python score.py --input scorecard.json --format markdown
    python score.py --input scorecard.json --format json --fail-on-gate

Scorecard fields: mode (dev|release), plugin, version, form, compat,
scores {S,A,F,E}, evidence {S,A,F,E}, issues [], blockers [].

Exit codes: 0 valid scorecard, 1 gate failed with --fail-on-gate, 2 invalid input.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DIMENSIONS = ("S", "A", "F", "E")
LABELS = {
    "S": "S Security & Permissions",
    "A": "A Architecture & Contracts",
    "F": "F Functionality & Lifecycle",
    "E": "E Ecosystem & Evidence",
}
WEIGHTS = {"S": 0.25, "A": 0.20, "F": 0.30, "E": 0.25}
MODES = {"dev", "release"}


def compute(card: dict) -> dict:
    mode = str(card.get("mode") or "release").strip().lower()
    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}, got {mode!r}")

    scores = card.get("scores") or {}
    normalized: dict[str, float] = {}
    for dim in DIMENSIONS:
        value = scores.get(dim)
        if value is None:
            raise ValueError(f"Missing score for dimension {dim}")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Score for {dim} must be a number 0-5")
        if not 0 <= value <= 5:
            raise ValueError(f"Score for {dim} must be within 0-5")
        normalized[dim] = value

    evidence = card.get("evidence") or {}
    missing = [d for d in DIMENSIONS if not str(evidence.get(d, "")).strip()]

    issues = card.get("issues") or []
    if not isinstance(issues, list):
        raise ValueError("'issues' must be a list")
    counts = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    for issue in issues:
        level = str(issue.get("level", "")).upper() if isinstance(issue, dict) else ""
        if level in counts:
            counts[level] += 1
    blockers = card.get("blockers") or []
    if not isinstance(blockers, list):
        raise ValueError("'blockers' must be a list")
    if blockers:
        counts["P0"] += len(blockers)

    total_5 = sum(normalized[d] * WEIGHTS[d] for d in DIMENSIONS)
    percent = round(total_5 * 20, 1)
    if percent >= 90:
        grade = "A"
    elif percent >= 80:
        grade = "B"
    elif percent >= 70:
        grade = "C"
    elif percent >= 60:
        grade = "D"
    else:
        grade = "F"

    evidence_ok = not missing
    if mode == "dev":
        gate_checks = [
            ("No P0 issues", counts["P0"] == 0),
            ("S >= 3", normalized["S"] >= 3),
            ("A >= 3", normalized["A"] >= 3),
            ("F >= 3", normalized["F"] >= 3),
            ("Percent score >= 60", percent >= 60),
        ]
        gate_name = "dev pass"
        e_applicable = ["E1", "E2", "E3", "E4"]
    else:
        gate_checks = [
            ("No P0 issues", counts["P0"] == 0),
            ("S >= 4", normalized["S"] >= 4),
            ("A/F/E >= 3", all(normalized[d] >= 3 for d in ("A", "F", "E"))),
            ("Percent score >= 75", percent >= 75),
            ("Traceable evidence for every dimension", evidence_ok),
        ]
        gate_name = "release admission"
        e_applicable = ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8"]

    quality_checks = [
        ("No P0/P1 issues", counts["P0"] == 0 and counts["P1"] == 0),
        ("All four dimensions >= 4", all(normalized[d] >= 4 for d in DIMENSIONS)),
        ("Percent score >= 85", percent >= 85),
        ("Traceable evidence for every dimension", evidence_ok),
    ]
    gate_pass = all(ok for _, ok in gate_checks)
    quality_pass = all(ok for _, ok in quality_checks)
    if quality_pass:
        conclusion = "high-quality label passed"
    elif gate_pass:
        conclusion = gate_name
    else:
        conclusion = "fail"

    return {
        "plugin": card.get("plugin", ""),
        "version": card.get("version", ""),
        "mode": mode,
        "form": card.get("form", ""),
        "compat": card.get("compat", ""),
        "scores": normalized,
        "weights": WEIGHTS,
        "weighted_total_5": round(total_5, 2),
        "percent": percent,
        "grade": grade,
        "severity_counts": counts,
        "missing_evidence": missing,
        "gate_name": gate_name,
        "gate_checks": [{"condition": c, "passed": ok} for c, ok in gate_checks],
        "quality_checks": [{"condition": c, "passed": ok} for c, ok in quality_checks],
        "gate_pass": gate_pass,
        "high_quality_pass": quality_pass,
        "evaluated_in_mode": {"E": e_applicable},
        "conclusion": conclusion,
        "blockers": blockers,
    }


def render_markdown(result: dict) -> str:
    lines = [f"# Plugin Quality Score: {result['plugin'] or '(unnamed)'}"]
    if result["version"]:
        lines.append(f"Version: {result['version']}")
    lines.append(f"Mode: {result['mode']}")
    if result["form"]:
        lines.append(f"Form: {result['form']}")
    if result["compat"]:
        lines.append(f"Compatibility: {result['compat']}")
    lines.extend(["", "| Dimension | Score | Weight | Weighted |", "| --- | ---: | ---: | ---: |"])
    for dim in DIMENSIONS:
        score = result["scores"][dim]
        weight = result["weights"][dim]
        lines.append(f"| {LABELS[dim]} | {score:g}/5 | {weight:.0%} | {score * weight:.2f} |")
    lines.extend([
        "",
        f"Weighted total: {result['weighted_total_5']:.2f}/5 (percent {result['percent']})",
        f"Grade: {result['grade']}",
        "Issue counts: " + ", ".join(f"{k}={v}" for k, v in result["severity_counts"].items()),
        f"Conclusion: {result['conclusion']}",
        "",
        "## Gate Details",
        "| Verdict | Condition | Result |",
        "| --- | --- | --- |",
    ])
    for item in result["gate_checks"]:
        lines.append(f"| {result['gate_name']} | {item['condition']} | "
                     f"{'PASS' if item['passed'] else 'FAIL'} |")
    for item in result["quality_checks"]:
        lines.append(f"| high-quality label | {item['condition']} | "
                     f"{'PASS' if item['passed'] else 'FAIL'} |")
    if result["missing_evidence"]:
        lines.extend(["", "Dimensions missing evidence: " + ", ".join(result["missing_evidence"])])
    if result["blockers"]:
        lines.extend(["", "Blockers: " + "; ".join(str(b) for b in result["blockers"])])
    if result["mode"] == "dev":
        lines.extend(["", "dev mode evaluates only E1–E4; E5–E8 (discovery and listings) are N/A."])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", required=True)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--fail-on-gate", action="store_true")
    args = parser.parse_args()
    try:
        card = json.loads(Path(args.input).expanduser().read_text(encoding="utf-8-sig"))
        result = compute(card)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Invalid scorecard: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(result), end="")
    if args.fail_on_gate and not result["gate_pass"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
