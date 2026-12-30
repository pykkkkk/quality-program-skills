#!/usr/bin/env python3
"""Compute HQ-Skill weighted score and release gates from a scorecard JSON.

Usage:
    python score.py --input scorecard.json --format markdown
    python score.py --input scorecard.json --format json --fail-on-gate

Exit code 0 for a valid scorecard. With --fail-on-gate, exit 1 when the
release gate does not pass. Invalid scorecards always exit 2.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DIMENSIONS = ("T", "R", "A", "C", "E")
LABELS = {
    "T": "Trust",
    "R": "Reliability",
    "A": "Adaptability",
    "C": "Convention",
    "E": "Effectiveness",
}
WEIGHTS = {"T": 0.20, "R": 0.20, "A": 0.15, "C": 0.15, "E": 0.30}


def compute(card: dict) -> dict:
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
    missing_evidence = [d for d in DIMENSIONS if not str(evidence.get(d, "")).strip()]
    # rubric: a dimension without evidence must not exceed 3
    for dim in missing_evidence:
        normalized[dim] = min(normalized[dim], 3.0)

    issues = card.get("issues") or []
    if not isinstance(issues, list):
        raise ValueError("'issues' must be a list")
    counts = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    for issue in issues:
        level = str(issue.get("level", "")).upper() if isinstance(issue, dict) else ""
        if level in counts:
            counts[level] += 1
    blockers = card.get("blockers") or []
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

    release_checks = [
        ("No P0 issues", counts["P0"] == 0),
        ("T >= 4", normalized["T"] >= 4),
        ("R/A/C/E >= 3", all(normalized[d] >= 3 for d in ("R", "A", "C", "E"))),
        ("100-point total >= 75", percent >= 75),
        ("Traceable evidence for every dimension", not missing_evidence),
    ]
    quality_checks = [
        ("No P0/P1 issues", counts["P0"] == 0 and counts["P1"] == 0),
        ("All five dimensions >= 4", all(normalized[d] >= 4 for d in DIMENSIONS)),
        ("100-point total >= 85", percent >= 85),
        ("Traceable evidence for every dimension", not missing_evidence),
    ]
    release_pass = all(ok for _, ok in release_checks)
    quality_pass = all(ok for _, ok in quality_checks)
    if quality_pass:
        conclusion = "high-quality designation passed"
    elif release_pass:
        conclusion = "release admission passed"
    else:
        conclusion = "failed"

    return {
        "skill": card.get("skill", ""),
        "version": card.get("version", ""),
        "scores": normalized,
        "weights": WEIGHTS,
        "weighted_total_5": round(total_5, 2),
        "percent": percent,
        "grade": grade,
        "severity_counts": counts,
        "missing_evidence": missing_evidence,
        "release_checks": [{"condition": c, "passed": ok} for c, ok in release_checks],
        "quality_checks": [{"condition": c, "passed": ok} for c, ok in quality_checks],
        "release_pass": release_pass,
        "high_quality_pass": quality_pass,
        "conclusion": conclusion,
        "blockers": blockers,
    }


def render_markdown(result: dict) -> str:
    lines = [f"# Skill Quality Score: {result['skill'] or '(unnamed)'}"]
    if result["version"]:
        lines.append(f"Version: {result['version']}")
    lines.extend(["", "| Dimension | Score | Weight | Weighted Score |", "| --- | ---: | ---: | ---: |"])
    for dim in DIMENSIONS:
        score = result["scores"][dim]
        weight = result["weights"][dim]
        lines.append(f"| {LABELS[dim]} | {score:g}/5 | {weight:.0%} | {score * weight:.2f} |")
    lines.extend([
        "",
        f"Weighted total: {result['weighted_total_5']:.2f}/5 ({result['percent']} on a 100-point scale)",
        f"Grade: {result['grade']}",
        "Issue counts: " + ", ".join(f"{k}={v}" for k, v in result["severity_counts"].items()),
        f"Conclusion: {result['conclusion']}",
        "",
        "## Gate Details",
        "| Gate | Condition | Result |",
        "| --- | --- | --- |",
    ])
    for gate, checks in (("Release admission", result["release_checks"]), ("High-quality designation", result["quality_checks"])):
        for item in checks:
            lines.append(f"| {gate} | {item['condition']} | {'PASS' if item['passed'] else 'FAIL'} |")
    if result["missing_evidence"]:
        lines.extend(["", "Dimensions missing evidence: " + ", ".join(result["missing_evidence"])])
    if result["blockers"]:
        lines.extend(["", "Blockers: " + "; ".join(str(b) for b in result["blockers"])])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to scorecard JSON")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--fail-on-gate", action="store_true",
                        help="Exit 1 when the release gate does not pass")
    args = parser.parse_args()

    try:
        card = json.loads(Path(args.input).expanduser().read_text(encoding="utf-8"))
        result = compute(card)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Invalid scorecard: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(result), end="")
    if args.fail_on_gate and not result["release_pass"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
