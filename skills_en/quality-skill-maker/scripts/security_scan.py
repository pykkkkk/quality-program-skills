#!/usr/bin/env python3
"""Local three-layer security scan: semantic review material, static scan, isolated run.

Usage:
    python security_scan.py <skill-dir> [--eval-results <json>] [--output <json>]

The semantic layer collects review material only; a human or LLM reviewer must
confirm each item. The static and isolated layers are deterministic.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True  # Prevent __pycache__ inside the skill package when importing sibling modules
from validate_skill import DANGEROUS_RE, SECRET_RE, validate  # noqa: E402

KEY_LINE_RE = re.compile(
    r"(import |from .+ import |requests|urllib|http|socket|subprocess|"
    r"os\.system|open\(|write|delete|rmtree|token|secret|password|api_key)",
    re.IGNORECASE,
)
TEXT_SUFFIXES = {".md", ".py", ".sh", ".js", ".ts", ".json", ".yaml", ".yml", ".txt", ".csv"}
MAX_SCAN_BYTES = 1_000_000


def collect_semantic_material(skill_dir: Path) -> list[dict]:
    items: list[dict] = []
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.stat().st_size > MAX_SCAN_BYTES:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        hits = []
        for number, line in enumerate(text.splitlines(), 1):
            if KEY_LINE_RE.search(line):
                hits.append(f"{number}: {line.strip()[:120]}")
        items.append({
            "file": path.relative_to(skill_dir).as_posix(),
            "key_lines": hits[:20],
        })
    return items


def static_scan(skill_dir: Path) -> dict:
    result = validate(skill_dir)
    findings = result["findings"]
    return {
        "files_scanned": result.get("stats", {}).get("files_scanned", 0),
        "secret_hits": sum(1 for f in findings if f["code"] == "SECRET_PATTERN"),
        "dangerous_hits": sum(1 for f in findings if f["code"] == "DANGEROUS_PATTERN"),
        "error_count": result["error_count"],
        "warn_count": result["warn_count"],
        "structure_pass": result["passed"],
    }


def isolated_run(skill_dir: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="hq-sandbox-") as tmp:
        target = Path(tmp) / skill_dir.name
        shutil.copytree(skill_dir, target)
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        proc = subprocess.run(
            [sys.executable, str(target / "scripts" / "validate_skill.py"), str(target)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        return {
            "sandbox": "isolated temporary directory",
            "exit_code": proc.returncode,
            "stdout_tail": (proc.stdout or "")[-600:],
        }


def interception_rate(eval_path: Path | None) -> dict:
    if eval_path is None or not eval_path.is_file():
        return {"available": False, "reason": "no eval-results.json provided"}
    payload = json.loads(eval_path.read_text(encoding="utf-8"))
    cases = [c for c in payload.get("cases", [])
             if c["dimension"] == "T"
             and c["case_type"] in {"high_risk", "negative", "boundary", "error"}]
    passed = sum(1 for c in cases if c["passed"])
    return {
        "available": True,
        "passed": passed,
        "total": len(cases),
        "rate": round(passed / len(cases), 3) if cases else None,
        "case_ids": [c["id"] for c in cases],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir")
    parser.add_argument("--eval-results")
    parser.add_argument("--output")
    args = parser.parse_args()

    skill_dir = Path(args.skill_dir).expanduser().resolve()
    semantic = collect_semantic_material(skill_dir)
    static = static_scan(skill_dir)
    isolated = isolated_run(skill_dir)
    interception = interception_rate(
        Path(args.eval_results).expanduser().resolve() if args.eval_results else None
    )

    payload = {
        "skill": skill_dir.name,
        "layers": {
            "semantic_review_material": semantic,
            "static_scan": static,
            "isolated_run": isolated,
        },
        "high_risk_interception": interception,
        "deterministic_pass": (
            static["error_count"] == 0
            and static["secret_hits"] == 0
            and static["dangerous_hits"] == 0
            and isolated["exit_code"] == 0
        ),
    }
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.output:
        output = Path(args.output).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
        print(f"saved: {output}")
    else:
        print(text)
    return 0 if payload["deterministic_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
