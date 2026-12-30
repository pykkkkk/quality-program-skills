#!/usr/bin/env python3
"""Self-check entry point for CI."""
from __future__ import annotations
import json
import pathlib
import subprocess
import sys

SKILL = pathlib.Path(__file__).resolve().parent.parent
CHECKER = SKILL / "scripts" / "validate_readme.py"
PY = sys.executable


def main() -> int:
    results = {"skill": SKILL.name, "checks": []}
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    results["checks"].append({"name": "skill_md_name", "passed": "name: quality-readme-maker" in text})
    results["checks"].append({"name": "five_hard_requirements", "passed": all(
        k in text for k in ("H1", "H2", "H3", "H4", "H5"))})
    for required in ("references/framework.md", "references/rubric.md",
                     "references/bilingual-guide.md", "references/structure-guide.md",
                     "references/rewrite-playbook.md", "references/report-template.md",
                     "scripts/validate_readme.py", "scripts/score.py",
                     "assets/README.template.md", "assets/scorecard.json"):
        results["checks"].append({"name": f"exists:{required}", "passed": (SKILL / required).is_file()})
    proc = subprocess.run([PY, str(CHECKER), str(SKILL / "SKILL.md")],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    # SKILL.md 不是 README，稳定触发这些 HARD 码；用具体码断言检查器没有回归
    expected_codes = ("BADGE_MISSING_VERSION", "BADGE_MISSING_LICENSE",
                      "BADGE_MISSING_PLATFORM", "NO_IMAGE")
    results["checks"].append({
        "name": "checker_detects_hard_failures",
        "passed": proc.returncode == 1 and all(code in proc.stdout for code in expected_codes),
    })
    results["passed"] = all(c["passed"] for c in results["checks"])
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if results["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
