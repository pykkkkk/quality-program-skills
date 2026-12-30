#!/usr/bin/env python3
"""Scan a release directory for sensitive or development-only traces."""
import argparse
import re
import sys
from pathlib import Path

EXTENSIONS = {".md", ".py", ".js", ".ts", ".json", ".yaml", ".yml", ".toml", ".txt", ".cfg", ".ini"}
SKIP_DIRS = {".git", ".dsh", ".workbuddy", "__pycache__", "node_modules", ".pytest_cache", ".venv", "venv"}

PATTERNS = {
    "隐私与身份": [
        r"[A-Za-z]:[\\/]Users[\\/][^\\/\s]+",
        r"/home/[^/\s]+/",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        r"clipboard[-_]?\d|截图文件|剪贴板",
    ],
    "开发过程与对话": [
        r"试点|骨架|冒烟|当前环境|已安装|待核实|开发过程|本轮|上次|用户给的|我建议|对话信息",
        r"(?:v?\d+\.\d+\.\d+)\s*[（(]\s*20\d{2}-\d{2}-\d{2}",
        r"DESIGN\.md|RESEARCH\.md|EVALUATION_[A-Za-z0-9_]*\.md",
    ],
    "未来计划": [r"未来计划|后续计划|Roadmap|TODO|FIXME|预留(?:接口|功能)|待做"],
    "发布状态": [
        r"\bunreleased\b|未发布|尚未发布|local,\s*not\s*published",
    ],
    "README 规范": [r"badge/platform-|img\.shields\.io/badge/platform"],
    "密钥与产物": [r"(?:api[_-]?key|secret|token|password)\s*=\s*[\"'][^\"']{6,}[\"']", r"\.bak\.\d+"],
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
                            "版本一致性", str(path.relative_to(root)), no, line.strip()[:200],
                            f"README {match.group(1)} != package {declared}",
                        ))
            for category, pats in PATTERNS.items():
                for pat in pats:
                    if re.search(pat, line, re.I):
                        hits.append((category, str(path.relative_to(root)), no, line.strip()[:200], pat))
    changelog = root / "CHANGELOG.md"
    if changelog.is_file():
        text = changelog.read_text(encoding="utf-8", errors="ignore")
        # 按版本号标题切段，兼容 changelog-format.md 的 H1 标题 + ## 新增/修复/验证 结构
        headings = list(re.finditer(r"^#{1,2}\s+.*?\b\d+\.\d+\.\d+\b", text, re.M))
        if headings:
            end = headings[1].start() if len(headings) > 1 else len(text)
            body = text[headings[0].start():end]
            missing = [kw for kw in ("新增", "修复", "验证") if kw not in body]
            if missing:
                hits.append((
                    "发布说明结构", "CHANGELOG.md", 1,
                    f"top section missing: {', '.join(missing)}",
                    "title + overview + 新增/修复/验证",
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
    categories = list(PATTERNS) + [c for c in ("版本一致性", "发布说明结构") if any(h[0] == c for h in hits)]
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
