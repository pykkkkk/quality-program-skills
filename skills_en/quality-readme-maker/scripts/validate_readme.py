#!/usr/bin/env python3
"""Deterministic checker for README structure, badges, visuals and bilingual links.

Usage:
    python validate_readme.py <readme-path> [--zh <zh-readme-path>] [--json]

Exit code 0 when no hard-requirement failure, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)
BADGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
SHIELDS_RE = re.compile(r"shields\.io/([^)\s]+)", re.IGNORECASE)

REQUIRED_SECTIONS = ["install", "usage", "contributing", "license"]
SECTION_ORDER = ["title", "description", "badges", "toc", "install", "usage",
                 "contributing", "license"]


def add(findings: list[dict], level: str, code: str, message: str) -> None:
    findings.append({"level": level, "code": code, "message": message})


def check_badges(text: str, findings: list[dict]) -> dict:
    badges = [(alt, url) for alt, url in BADGE_RE.findall(text)
              if SHIELDS_RE.search(url)]
    categories = {"version": False, "license": False, "platform": False}
    for alt, image_url in badges:
        key = (alt + " " + image_url).lower()
        if re.search(r"version|release|/v/|badge/v\d|@v\d", key):
            categories["version"] = True
        if "license" in key:
            categories["license"] = True
        if re.search(r"platform|linux|windows|macos|\bos\b|runtime|python|node|deno|rust", key):
            categories["platform"] = True
    for name, ok in categories.items():
        if not ok:
            add(findings, "HARD", f"BADGE_MISSING_{name.upper()}",
                f"badge category missing: {name}")
    if len(badges) > 12:
        add(findings, "WARN", "TOO_MANY_BADGES",
            f"{len(badges)} badges found; official guidance warns against clutter")
    return {"count": len(badges), "categories": categories}


def check_images(text: str, readme: Path, findings: list[dict]) -> dict:
    images = [(alt, target) for alt, target in IMAGE_RE.findall(text)
              if not SHIELDS_RE.search(target)]
    valid = 0
    no_alt = 0
    broken = 0
    for alt, target in images:
        if not alt.strip():
            no_alt += 1
            add(findings, "WARN", "IMAGE_NO_ALT", f"image without alt text: {target}")
        if target.startswith(("http://", "https://")):
            valid += 1
            continue
        path = (readme.parent / target.split("#", 1)[0]).resolve()
        if path.is_file() and path.stat().st_size > 0:
            valid += 1
        else:
            broken += 1
            add(findings, "HARD", "IMAGE_BROKEN", f"image path missing or empty: {target}")
    if not images:
        add(findings, "HARD", "NO_IMAGE", "no image found; hard requirement H2 unmet")
    return {"count": len(images), "valid": valid, "no_alt": no_alt, "broken": broken}


def check_structure(text: str, findings: list[dict]) -> dict:
    lines = text.splitlines()
    headings = [(m.group(1), m.group(2).strip()) for m in HEADING_RE.finditer(text)]
    lower = [title.lower() for _, title in headings]
    if not headings:
        add(findings, "HARD", "NO_HEADING", "no markdown heading found")
    for section in REQUIRED_SECTIONS:
        if not any(section in title for title in lower):
            add(findings, "HARD", f"SECTION_MISSING_{section.upper()}",
                f"required section missing: {section}")
    if lower:
        license_index = next((i for i, title in enumerate(lower) if "license" in title), None)
        if license_index is not None and license_index != len(lower) - 1:
            add(findings, "HARD", "LICENSE_NOT_LAST", "License must be the last section")
        positions = []
        for key in SECTION_ORDER:
            idx = next((i for i, title in enumerate(lower) if key in title), None)
            if idx is not None:
                positions.append((key, idx))
        for (a, ia), (b, ib) in zip(positions, positions[1:]):
            expected_a = SECTION_ORDER.index(a)
            expected_b = SECTION_ORDER.index(b)
            if expected_b < expected_a:
                add(findings, "WARN", "SECTION_ORDER", f"section order: {a} appears before {b}")
    first_nonempty = next((line.strip() for line in lines if line.strip()), "")
    short_desc = " ".join(lines[1:6]).strip()
    add(findings, "INFO", "SHORT_DESC_HINT",
        f"first line: {first_nonempty[:120]}; verify description < 120 chars and matches metadata")
    if len(text) > 500 * 1024:
        add(findings, "WARN", "TOO_LARGE", "README exceeds 500 KiB and may be truncated by GitHub")
    return {"headings": len(headings), "lines": len(lines)}


def check_links(text: str, findings: list[dict]) -> dict:
    links = LINK_RE.findall(text)
    broken_format = 0
    for label, target in links:
        if "\n" in label:
            broken_format += 1
            add(findings, "WARN", "MULTILINE_LINK", "link text spans multiple lines")
        if target.startswith("/"):
            add(findings, "WARN", "ABSOLUTE_LINK", f"absolute path link: {target}")
    return {"count": len(links), "multiline": broken_format}


def check_bilingual(readme: Path, zh: Path | None, findings: list[dict]) -> dict:
    if zh is None or not zh.is_file():
        add(findings, "HARD", "NO_BILINGUAL", "README.zh-CN.md missing; hard requirement H4 unmet")
        return {"present": False}
    en_text = readme.read_text(encoding="utf-8", errors="replace")
    zh_text = zh.read_text(encoding="utf-8", errors="replace")
    en_links = " ".join(t for _, t in LINK_RE.findall(en_text))
    zh_links = " ".join(t for _, t in LINK_RE.findall(zh_text))
    en_to_zh = "README.zh-CN.md" in en_links or "README.zh" in en_links
    zh_to_en = "README.md" in zh_links
    if not en_to_zh:
        add(findings, "HARD", "EN_SWITCH_MISSING", "English README lacks link to Chinese version")
    if not zh_to_en:
        add(findings, "HARD", "ZH_SWITCH_MISSING", "Chinese README lacks link to English version")
    en_headings = [m.group(2).strip().lower() for m in HEADING_RE.finditer(en_text)]
    zh_headings = [m.group(2).strip() for m in HEADING_RE.finditer(zh_text)]
    return {"present": True, "en_to_zh": en_to_zh, "zh_to_en": zh_to_en,
            "en_headings": len(en_headings), "zh_headings": len(zh_headings)}


def validate(readme: Path, zh: Path | None) -> dict:
    findings: list[dict] = []
    if not readme.is_file():
        add(findings, "HARD", "NO_README", f"README not found: {readme}")
        return {"readme": str(readme), "findings": findings, "hard_fail": True}
    text = readme.read_text(encoding="utf-8", errors="replace")
    badges = check_badges(text, findings)
    images = check_images(text, readme, findings)
    structure = check_structure(text, findings)
    links = check_links(text, findings)
    bilingual = check_bilingual(readme, zh, findings)
    hard = sum(1 for f in findings if f["level"] == "HARD")
    warns = sum(1 for f in findings if f["level"] == "WARN")
    return {"readme": str(readme), "zh_readme": str(zh) if zh else None,
            "findings": findings, "summary": {"badges": badges, "images": images,
            "structure": structure, "links": links, "bilingual": bilingual},
            "hard_fail": hard > 0, "hard_count": hard, "warn_count": warns}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme")
    parser.add_argument("--zh")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    readme = Path(args.readme).expanduser().resolve()
    zh = Path(args.zh).expanduser().resolve() if args.zh else (
        readme.parent / "README.zh-CN.md" if readme.name == "README.md" else None)
    result = validate(readme, zh)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"README: {result['readme']}")
        for finding in result["findings"]:
            print(f"[{finding['level']}] {finding['code']}: {finding['message']}")
        print(f"Result: {'FAIL' if result['hard_fail'] else 'PASS'} "
              f"({result.get('hard_count', 0)} hard, {result.get('warn_count', 0)} warnings)")
    return 0 if not result["hard_fail"] else 1


if __name__ == "__main__":
    sys.exit(main())
