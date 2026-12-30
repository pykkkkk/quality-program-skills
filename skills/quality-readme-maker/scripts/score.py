#!/usr/bin/env python3
"""Compute weighted README score with hard-requirement gates.

Usage:
    python score.py --input scorecard.json --format markdown
    python score.py --input scorecard.json --format json --fail-on-gate

Exit code 0 for a valid scorecard; 1 when --fail-on-gate and the gate fails; 2 for invalid input.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DIMENSIONS = ("T", "R", "A", "C", "E")
LABELS = {"T": "Trust 事实可信", "R": "Reliability 结构可靠",
          "A": "Adaptability 读者适配", "C": "Convention 规范合规",
          "E": "Effectiveness 有效传达"}
WEIGHTS = {"T": 0.20, "R": 0.20, "A": 0.15, "C": 0.15, "E": 0.30}
HARD_NAMES = {
    "h1": "H1 基础信息扎实", "h2": "H2 图文并茂", "h3": "H3 雅俗共赏",
    "h4": "H4 中英双语", "h5": "H5 至少三个徽章",
}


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

    hard = card.get("hard_requirements") or {}
    hard_status = {key: bool(hard.get(key, False)) for key in HARD_NAMES}
    hard_passed = all(hard_status.values())
    missing_hard = [HARD_NAMES[k] for k, ok in hard_status.items() if not ok]

    issues = card.get("issues") or []
    counts = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}
    for issue in issues if isinstance(issues, list) else []:
        level = str(issue.get("level", "")).upper() if isinstance(issue, dict) else ""
        if level in counts:
            counts[level] += 1
    blockers = card.get("blockers") or []
    if blockers:
        counts["P0"] += len(blockers)

    total = sum(normalized[d] * WEIGHTS[d] for d in DIMENSIONS)
    percent = round(total * 20, 1)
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

    release = counts["P0"] == 0 and percent >= 75
    quality = counts["P0"] == 0 and counts["P1"] == 0 and hard_passed and percent >= 85
    conclusion = "高质量 README" if quality else ("发布准入" if release else "不通过")

    return {
        "project": card.get("project", ""),
        "scores": normalized, "weights": WEIGHTS,
        "weighted_total_5": round(total, 2), "percent": percent, "grade": grade,
        "hard_requirements": hard_status, "missing_hard": missing_hard,
        "severity_counts": counts, "release_pass": release, "high_quality_pass": quality,
        "conclusion": conclusion, "blockers": blockers,
    }


def render_markdown(result: dict) -> str:
    lines = [f"# README 质量评分：{result['project'] or '(未命名)'}", "",
             "| 维度 | 得分 | 权重 | 加权分 |", "| --- | ---: | ---: | ---: |"]
    for dim in DIMENSIONS:
        score = result["scores"][dim]
        weight = result["weights"][dim]
        lines.append(f"| {LABELS[dim]} | {score:g}/5 | {weight:.0%} | {score * weight:.2f} |")
    lines.extend(["", f"加权总分：{result['weighted_total_5']:.2f}/5（百分制 {result['percent']}）",
                  f"等级：{result['grade']}", f"结论：{result['conclusion']}", "",
                  "## 五项硬要求", "| 要求 | 结果 |", "| --- | --- |"])
    for key, name in HARD_NAMES.items():
        lines.append(f"| {name} | {'PASS' if result['hard_requirements'][key] else 'FAIL'} |")
    lines.extend(["", "问题统计：" + "，".join(f"{k}={v}" for k, v in result["severity_counts"].items())])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--fail-on-gate", action="store_true")
    args = parser.parse_args()
    try:
        card = json.loads(Path(args.input).expanduser().read_text(encoding="utf-8"))
        result = compute(card)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Invalid scorecard: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.format == "json"
          else render_markdown(result), end="" if args.format == "json" else "")
    if args.fail_on_gate and not result["release_pass"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
