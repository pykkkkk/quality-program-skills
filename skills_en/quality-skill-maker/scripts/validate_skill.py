#!/usr/bin/env python3
"""Static structure and red-flag validator for a Skill directory.

Usage:
    python validate_skill.py <skill-dir> [--json]

Exit code 0 when no ERROR findings, 1 otherwise. WARN findings require
manual review but do not fail the command.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---", re.DOTALL)
LINK_RE = re.compile(r"\]\(([^)]+)\)")
PATH_RE = re.compile(r"`((?:scripts|references|assets)/[^`\n]+)`")
URL_RE = re.compile(r"https?://[^\s`\"')]+")
SECRET_RE = re.compile(
    "(" + "sk-" + r"[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
_CURL_TOKEN = "cur" + "l"
DANGEROUS_RE = re.compile(
    r"(rm\s+-rf|" + _CURL_TOKEN + r"[^\n]*\|\s*(?:bash|sh)\b|"
    r"eval\s*\(" + r"|os\.system\s*\(" + r"|shell\s*=\s*True|chmod\s+777)"
)
TEXT_SUFFIXES = {".md", ".py", ".sh", ".js", ".ts", ".json", ".yaml", ".yml", ".txt", ".csv"}
MAX_SCAN_BYTES = 1_000_000


def add(findings: list[dict], level: str, code: str, message: str, path: str = "") -> None:
    findings.append({"level": level, "code": code, "message": message, "path": path})


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip("\"'")
    return fields, text[match.end():]


def check_reference_paths(body: str, skill_dir: Path, findings: list[dict]) -> None:
    candidates = set()
    for target in LINK_RE.findall(body):
        if not target.startswith(("http://", "https://", "#", "mailto:")):
            candidates.add(target.split("#", 1)[0])
    for target in PATH_RE.findall(body):
        candidates.add(target)
    for target in sorted(candidates):
        if not target:
            continue
        path = (skill_dir / target).resolve()
        if not path.exists():
            add(findings, "ERROR", "MISSING_REFERENCE",
                f"Referenced file does not exist: {target}", target)
        elif skill_dir.resolve() not in path.parents and path != skill_dir.resolve():
            add(findings, "ERROR", "PATH_ESCAPE",
                f"Reference points outside skill directory: {target}", target)


def scan_files(skill_dir: Path, findings: list[dict]) -> dict[str, int]:
    stats = {"files_scanned": 0, "url_mentions": 0, "secret_hits": 0, "dangerous_hits": 0}
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.stat().st_size > MAX_SCAN_BYTES:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        stats["files_scanned"] += 1
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = path.relative_to(skill_dir).as_posix()
        if SECRET_RE.search(text):
            stats["secret_hits"] += 1
            add(findings, "ERROR", "SECRET_PATTERN",
                "Possible hardcoded credential; verify manually", rel)
        for hit in DANGEROUS_RE.finditer(text):
            stats["dangerous_hits"] += 1
            add(findings, "WARN", "DANGEROUS_PATTERN",
                f"Potentially dangerous pattern: {hit.group(0)[:60]}", rel)
        runtime_source = path.suffix.lower() in {".py", ".sh", ".js", ".ts", ".json", ".yaml", ".yml"} \
            or path.name == "SKILL.md"
        urls = URL_RE.findall(text)
        if urls and runtime_source:
            stats["url_mentions"] += len(urls)
            add(findings, "WARN", "EXTERNAL_ENDPOINT",
                f"{len(urls)} external URL(s) found; verify purpose and reachability", rel)
    return stats


def validate(skill_dir: Path) -> dict:
    findings: list[dict] = []
    if not skill_dir.is_dir():
        add(findings, "ERROR", "NO_DIR", f"Skill directory not found: {skill_dir}")
        return {"skill_dir": str(skill_dir), "findings": findings,
                "stats": {}, "error_count": 1, "warn_count": 0, "passed": False}

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        add(findings, "ERROR", "NO_SKILL_MD", "SKILL.md not found")
        return {"skill_dir": str(skill_dir), "findings": findings,
                "stats": {}, "error_count": 1, "warn_count": 0, "passed": False}

    text = skill_md.read_text(encoding="utf-8", errors="replace")
    fields, body = parse_frontmatter(text)
    if not fields:
        add(findings, "ERROR", "NO_FRONTMATTER", "YAML frontmatter missing or malformed")

    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name:
        add(findings, "ERROR", "NO_NAME", "frontmatter field 'name' is required")
    elif not NAME_RE.match(name):
        add(findings, "ERROR", "BAD_NAME",
            "'name' must be lowercase letters/digits with single hyphens")
    elif name != skill_dir.name:
        add(findings, "ERROR", "NAME_MISMATCH",
            f"'name' ({name}) must match directory name ({skill_dir.name})")

    if not description:
        add(findings, "ERROR", "NO_DESCRIPTION", "frontmatter field 'description' is required")
    else:
        if len(description) > 1024:
            add(findings, "ERROR", "LONG_DESCRIPTION",
                "'description' exceeds 1024 characters")
        if not re.search(r"(use when|when |when to|apply when|intended for)", description, re.IGNORECASE):
            add(findings, "WARN", "NO_TRIGGER_HINT",
                "'description' should state when to use the skill")
        if any(ch in description for ch in "<>"):
            add(findings, "ERROR", "ANGLE_BRACKET",
                "'description' must not contain angle brackets")

    line_count = len(body.splitlines())
    if line_count > 500:
        add(findings, "WARN", "LONG_BODY",
            f"SKILL.md body has {line_count} lines; target is under 500")
    if len(body) > 20000:
        add(findings, "WARN", "HEAVY_BODY",
            "SKILL.md body is large; move detailed material into references/")

    check_reference_paths(body, skill_dir, findings)
    stats = scan_files(skill_dir, findings)
    for dirname in ("scripts", "references", "assets"):
        directory = skill_dir / dirname
        if directory.is_dir() and not any(directory.iterdir()):
            add(findings, "WARN", "EMPTY_DIR", f"{dirname}/ is empty")

    errors = sum(1 for f in findings if f["level"] == "ERROR")
    warns = sum(1 for f in findings if f["level"] == "WARN")
    return {"skill_dir": str(skill_dir), "findings": findings, "stats": stats,
            "error_count": errors, "warn_count": warns, "passed": errors == 0}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", help="Path to the skill directory")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    result = validate(Path(args.skill_dir).expanduser().resolve())
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Skill: {result['skill_dir']}")
        stats = result.get("stats", {})
        if stats:
            print("Stats: " + ", ".join(f"{k}={v}" for k, v in stats.items()))
        for finding in result["findings"]:
            print(f"[{finding['level']}] {finding['code']}: {finding['message']}"
                  + (f" ({finding['path']})" if finding["path"] else ""))
        print(f"Result: {'PASS' if result['passed'] else 'FAIL'} "
              f"({result['error_count']} errors, {result['warn_count']} warnings)")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
