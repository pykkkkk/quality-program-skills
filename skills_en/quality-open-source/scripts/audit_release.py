#!/usr/bin/env python3
"""Scan a release directory for sensitive or development-only traces."""
import argparse
import re
import sys
from pathlib import Path

EXTENSIONS = {".md", ".py", ".js", ".ts", ".json", ".yaml", ".yml", ".toml", ".txt", ".cfg", ".ini"}
SKIP_DIRS = {".git", ".dsh", ".workbuddy", "__pycache__", "node_modules", ".pytest_cache", ".venv", "venv"}

PATTERNS = {
    "Privacy & Identity": [
        r"[A-Za-z]:[\\/]Users[\\/][^\\/\s]+",
        r"/home/[^/\s]+/",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        # Detects Chinese terms for screenshot/clipboard files plus clipboard-N filenames
        r"clipboard[-_]?\d|截图文件|剪贴板",
    ],
    "Development Process & Conversations": [
        # Detects Chinese development-jargon and conversation terms (pilot, skeleton,
        # smoke test, current environment, installed, to be verified, this round,
        # user-provided, I suggest, conversation info, etc.)
        r"试点|骨架|冒烟|当前环境|已安装|待核实|开发过程|本轮|上次|用户给的|我建议|对话信息",
        r"(?:v?\d+\.\d+\.\d+)\s*[（(]\s*20\d{2}-\d{2}-\d{2}",
        r"DESIGN\.md|RESEARCH\.md|EVALUATION_[A-Za-z0-9_]*\.md",
    ],
    "Future Plans": [
        # Detects Chinese future-plan terms (future plans, follow-up plans, reserved
        # interfaces/features, pending items) plus common planning markers
        r"未来计划|后续计划|Roadmap|TODO|FIXME|预留(?:接口|功能)|待做",
    ],
    "Release Status": [
        # Detects markers for unpublished/local-only release status, including Chinese equivalents
        r"\bunreleased\b|未发布|尚未发布|local,\s*not\s*published",
    ],
    "README Conventions": [r"badge/platform-|img\.shields\.io/badge/platform"],
    "Secrets & Artifacts": [r"(?:api[_-]?key|secret|token|password)\s*=\s*[\"'][^\"']{6,}[\"']", r"\.bak\.\d+"],
}


def project_version(root: Path):
    pkg = root / "package.json"
    if pkg.is_file():
        try:
            import json
            data = json.loads(pkg.read_text(encoding="utf-8"))
            return str(data.get("version") or "")
        except Exception:
            return ""
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        m = re.search(r'version\s*=\s*"([^"]+)"', pyproject.read_text(encoding="utf-8", errors="ignore"))
        if m:
            return m.group(1)
    return ""


def scan(root: Path):
    hits = []
    files = 0
    declared = project_version(root)
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in relative_parts):
            continue
        if path.suffix.lower() not in EXTENSIONS and path.name not in {".gitignore", "LICENSE"}:
            continue
        files += 1
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            continue
        for no, line in enumerate(lines, 1):
            if declared and path.name.lower().startswith("readme"):
                for match in re.finditer(r"(?:badge/version-|@)(\d+\.\d+\.\d+)", line, re.I):
                    if match.group(1) != declared:
                        hits.append((
                            "Version Consistency", str(path.relative_to(root)), no, line.strip()[:200],
                            f"README {match.group(1)} != package {declared}",
                        ))
            for category, pats in PATTERNS.items():
                for pat in pats:
                    if re.search(pat, line, re.I):
                        hits.append((category, str(path.relative_to(root)), no, line.strip()[:200], pat))
    changelog = root / "CHANGELOG.md"
    if changelog.is_file():
        text = changelog.read_text(encoding="utf-8", errors="ignore")
        # Split by version headings to support the H1 heading + ## Added/Fixed/Verified
        # release-notes structure specified in changelog-format.md
        headings = list(re.finditer(r"^#{1,2}\s+.*?\b\d+\.\d+\.\d+\b", text, re.M))
        if headings:
            end = headings[1].start() if len(headings) > 1 else len(text)
            body = text[headings[0].start():end]
            missing = [kw for kw in ("Added", "Fixed", "Verified") if kw not in body]
            if missing:
                hits.append((
                    "Release Notes Structure", "CHANGELOG.md", 1,
                    f"top section missing: {', '.join(missing)}",
                    "title + overview + Added/Fixed/Verified",
                ))
    return files, hits


def main():
    ap = argparse.ArgumentParser(description="Audit a release directory before open-sourcing")
    ap.add_argument("directory", help="Release directory to scan")
    ap.add_argument("--json", help="Optional JSON output path")
    args = ap.parse_args()

    root = Path(args.directory)
    if not root.is_dir():
        raise SystemExit(f"Not a directory: {root}")
    files, hits = scan(root)
    print(f"[audit] scanned {files} files in {root}")
    if not hits:
        print("NO_SENSITIVE_MATCHES")
        return
    categories = list(PATTERNS) + [c for c in ("Version Consistency", "Release Notes Structure") if any(h[0] == c for h in hits)]
    for category in categories:
        group = [h for h in hits if h[0] == category]
        if not group:
            continue
        print(f"\n## {category} ({len(group)})")
        for cat, rel, no, line, pat in group:
            print(f"  {rel}:{no}  {line}")
            print(f"    pattern: {pat}")
    print(f"\n[audit] {len(hits)} matches; review each before publishing.")
    if args.json:
        import json
        Path(args.json).write_text(
            json.dumps([{"category": c, "file": f, "line": n, "text": t, "pattern": p}
                        for c, f, n, t, p in hits], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
