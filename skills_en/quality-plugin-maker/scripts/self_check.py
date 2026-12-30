#!/usr/bin/env python3
"""CI self-check: skill structure, validator fixtures, and score gates."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

SKILL = pathlib.Path(__file__).resolve().parent.parent
CHECKER = SKILL / "scripts" / "validate_plugin.py"
SCORER = SKILL / "scripts" / "score.py"
FIXTURES = SKILL / "assets" / "fixtures"
PY = sys.executable


def run(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def validate(fixture: str, release: bool = False) -> tuple[int, dict]:
    args = [PY, str(CHECKER), str(FIXTURES / fixture), "--json"]
    if release:
        args.append("--release")
    proc = run(args)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"error": proc.stdout + proc.stderr}
    return proc.returncode, data


def codes(data: dict) -> set[str]:
    return {f.get("code", "") for f in data.get("findings", [])}


def main() -> int:
    results = {"skill": SKILL.name, "checks": []}

    def check(name: str, passed: bool, detail: str = "") -> None:
        results["checks"].append({"name": name, "passed": bool(passed), "detail": detail})

    skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    check("skill_md_present", "name: quality-plugin-maker" in skill_md)
    for required in ("references/framework.md", "references/rubric.md",
                     "references/security-redlines.md", "references/review-playbook.md",
                     "references/report-template.md", "scripts/validate_plugin.py",
                     "scripts/score.py", "assets/plugin-cases.csv", "assets/scorecard.json"):
        check(f"exists:{required}", (SKILL / required).is_file())

    for fixture in ("good-host-bundle", "preset-bundle"):
        rc, data = validate(fixture)
        check(f"fixture_pass:{fixture}", rc == 0 and data.get("must_count") == 0,
              json.dumps(data.get("findings", [])[:3], ensure_ascii=False))

    rc, data = validate("bad-client-only")
    check("fixture_fail:bad-client-only",
          rc == 1 and bool(codes(data) & {"NO_BUNDLE_PATCH", "CLIENT_ONLY_BUNDLE"}),
          str(sorted(codes(data))))

    rc, data = validate("bad-patch")
    check("fixture_fail:bad-patch",
          rc == 1 and "PATCH_OP_NO_TARGET" in codes(data), str(sorted(codes(data))))

    _, data = validate("good-host-bundle")
    check("yaml_parsed", data.get("stats", {}).get("patch_parsed") in ("yaml", "regex"),
          str(data.get("stats", {}).get("patch_parsed")))
    check("form_detected", data.get("form") == "bundle", str(data.get("form")))

    _, preset = validate("preset-bundle")
    check("preset_form_detected", "preset" in str(preset.get("form")), str(preset.get("form")))

    with tempfile.TemporaryDirectory() as tmp:
        card = {
            "mode": "dev",
            "plugin": "fixture",
            "scores": {"S": 4, "A": 4, "F": 4, "E": 3},
            "evidence": {"S": "a", "A": "b", "F": "c", "E": "d"},
            "issues": [{"level": "P2"}],
            "blockers": [],
        }
        path = pathlib.Path(tmp) / "card.json"
        path.write_text(json.dumps(card), encoding="utf-8")
        proc = run([PY, str(SCORER), "--input", str(path), "--format", "json"])
        try:
            scored = json.loads(proc.stdout)
        except json.JSONDecodeError:
            scored = {"error": proc.stdout + proc.stderr}
        check("score_runs", "gate_checks" in scored, str(scored)[:200])
        check("score_dev_gate", scored.get("gate_pass") is True, scored.get("conclusion", ""))
        check("score_mode_echo", scored.get("mode") == "dev", str(scored.get("mode")))

        card["mode"] = "release"
        card["blockers"] = ["P0: no bundle patch"]
        path.write_text(json.dumps(card), encoding="utf-8")
        proc = run([PY, str(SCORER), "--input", str(path), "--format", "json",
                    "--fail-on-gate"])
        scored = json.loads(proc.stdout or "{}")
        check("score_release_gate_blocks", proc.returncode == 1, scored.get("conclusion", ""))

        card["scores"] = {"S": 6, "A": 4, "F": 4, "E": 4}
        path.write_text(json.dumps(card), encoding="utf-8")
        proc = run([PY, str(SCORER), "--input", str(path), "--format", "json"])
        check("score_rejects_out_of_range", proc.returncode == 2, proc.stderr.strip()[:120])

    results["passed"] = all(c["passed"] for c in results["checks"])
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if results["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
