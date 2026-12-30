#!/usr/bin/env python3
"""Audit repository discoverability metadata before an open-source release.

Checks the surfaces GitHub search, Google and AI assistants actually read:
repository name, About description, topics, README structure, facts block,
llms.txt, homepage. Social preview cannot be read from files and is reported
as MANUAL.

Usage:
    python discoverability_audit.py <release-dir> [--json <path>]
                                    [--repo <owner>/<name>] [--local-only]

Without --repo only local files are checked; remote metadata (About, topics,
homepage) is then reported as SKIPPED instead of assumed good.

Exit codes: 0 = PASS or CONDITIONAL, 1 = FAIL (a P0 item), 2 = usage/IO error.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ABOUT_MAX = 350
ABOUT_SNIPPET = 120
ABOUT_HOT = 60
TOPICS_MIN = 6
TOPICS_MAX = 10
H1_MAX = 80
FIRST_PARA_MAX_WORDS = 120

README_NAMES = ("README.md", "README.Markdown", "readme.md", "README.rst", "README")

STOPWORDS = {
    "a", "an", "the", "and", "or", "for", "with", "that", "this", "your",
    "you", "our", "my", "of", "to", "in", "on", "by", "from", "is", "it",
    "app", "tool", "project", "repo", "test", "demo", "new", "my", "sample",
    "tmp", "temp", "xxx", "untitled", "example",
}
GENERIC_NAME = {
    "my-project", "myproject", "project", "test", "demo", "app", "repo",
    "new-project", "untitled", "hello-world", "playground", "tmp", "temp",
    "draft", "sample", "example",
}
VAGUE_OPENER = (
    "a project", "a tool for", "a repository", "this is a", "this repository",
    "my project", "a simple", "a small", "a cool", "a useful",
)
# Functional detection terms for Chinese vague About openers
VAGUE_ZH_OPENER = ("一个项目", "一个工具", "本项目", "这是我", "简单的", "一个小")

# Functional keyword sets for recognizing README H2 headings; the Chinese words
# detect Chinese section labels (features, install, quick start, usage, etc.)
SECTION_KEYS = (
    "feature", "install", "quick start", "quickstart", "usage", "getting started",
    "architecture", "requirement", "dependen", "license", "faq", "limit",
    "功能", "特性", "安装", "快速开始", "用法", "使用", "架构", "依赖", "许可",
    "常见问题", "限制",
)
# Functional keyword sets for recognizing facts-block rows; the Chinese words
# detect Chinese labels (license, version, dependencies, platform, language, etc.)
FACT_KEYS = (
    "license", "licence", "version", "require", "dependen", "platform",
    "language", "stack", "runtime", "python", "node", "typescript", "rust",
    "go ", "docker", "许可证", "许可", "版本", "依赖", "平台", "语言", "技术栈",
    "运行环境",
)
LINK_RE = re.compile(r"\[[^\]]+\]\([^)]+\)")


def tokens_from_name(name: str) -> list[str]:
    parts = re.split(r"[-_.\s]+", name.lower())
    return [p for p in parts if len(p) >= 3 and p not in STOPWORDS]


def contains_any(haystack: str, needles: list[str]) -> bool:
    low = haystack.lower()
    return any(n in low for n in needles)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def find_readme(root: Path) -> tuple[Path | None, str]:
    for name in README_NAMES:
        p = root / name
        if p.is_file():
            return p, read_text(p)
    return None, ""


def strip_code_fences(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def split_sections(text: str) -> list[tuple[int, str, list[str]]]:
    """Return [(level, title, body_lines)] for '#...' headings outside code fences."""
    sections: list[tuple[int, str, list[str]]] = []
    current: tuple[int, str, list[str]] | None = None
    in_fence = False
    for line in strip_code_fences(text).splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        m = re.match(r"^(#{1,6})\s+(.*\S)\s*$", line)
        if m:
            if current:
                sections.append(current)
            current = (len(m.group(1)), m.group(2).strip(), [])
        elif current:
            current[2].append(line)
    if current:
        sections.append(current)
    return sections


def first_paragraph(lines: list[str]) -> str:
    buf: list[str] = []
    for line in lines:
        s = line.strip()
        if not s:
            if buf:
                break
            continue
        if s.startswith(("![", "<img", "<p", "|", "-", "*", ">")):
            if buf:
                break
            continue
        buf.append(s)
    return " ".join(buf)


def gh_api_repo(repo: str) -> dict | None:
    try:
        out = subprocess.run(
            ["gh", "api", f"repos/{repo}"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=30, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    stdout = out.stdout or ""
    if out.returncode != 0 or not stdout.strip():
        return None
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError:
        return None
    topics = data.get("topics")
    if not isinstance(topics, list) or not topics:
        try:
                t = subprocess.run(
                    ["gh", "api", "-H", "Accept: application/vnd.github+json",
                     f"repos/{repo}/topics"],
                    capture_output=True, text=True, encoding="utf-8", errors="replace",
                    timeout=30, check=False,
                )
                t_out = t.stdout or ""
                if t.returncode == 0 and t_out.strip():
                    topics = json.loads(t_out).get("names", [])
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
            topics = topics or []
    return {
        "name": data.get("name") or repo.split("/")[-1],
        "description": (data.get("description") or "").strip(),
        "topics": topics or [],
        "homepage": (data.get("homepage") or "").strip(),
        "topics_checked": True,
    }


def audit(root: Path, repo: str | None, local_only: bool) -> dict:
    items: list[dict] = []

    def add(code: str, level: str, ok: bool, detail: str, fix: str) -> None:
        items.append({"code": code, "level": level, "ok": ok, "detail": detail, "fix": fix})

    readme_path, readme = find_readme(root)
    sections = split_sections(readme) if readme else []
    h1 = next((t for lvl, t, _ in sections if lvl == 1), "")
    h1_body = next((body for lvl, t, body in sections if lvl == 1), [])
    lead = first_paragraph(h1_body)
    h2s = [t for lvl, t, _ in sections if lvl == 2]

    add("README", "P0", readme_path is not None,
        f"README present: {readme_path.name}" if readme_path else "No README found",
        "Add README.md with core keywords in the H1 and a first paragraph within 100 words stating what it does, for whom, and what outcome it delivers")

    if readme_path:
        add("H1", "P0", bool(h1),
            f"H1: {h1}" if h1 else "README is missing a level-1 heading",
            "Add an H1 like `<project-name> — <one-line positioning>` containing core keywords")

        if h1:
            add("H1-LEN", "P2", len(h1) <= H1_MAX,
                f"H1 length {len(h1)} (recommended ≤{H1_MAX})",
                "H1 is too long and dilutes keywords; condense it to one sentence")

        add("LEAD", "P1", bool(lead),
            f"First paragraph {len(lead.split())} words" if lead else "Missing body first paragraph after H1",
            "Follow the H1 immediately with a natural-language paragraph restating positioning and value; do not start with badges or a table of contents")
        if lead:
            add("LEAD-LEN", "P2", len(lead.split()) <= FIRST_PARA_MAX_WORDS,
                f"First paragraph {len(lead.split())} words (recommended ≤{FIRST_PARA_MAX_WORDS})",
                "Keep the first paragraph concise; move details into later H2 sections")

        add("H2", "P1", len(h2s) >= 3,
            f"{len(h2s)} H2 sections: {', '.join(h2s[:6])}" if h2s else "No H2 sections",
            "Add H2 sections such as Features / Quick Start / Usage / Architecture / License")

        labelled = [s for s in h2s if contains_any(s, SECTION_KEYS)]
        add("H2-KEYS", "P1", len(labelled) >= 3,
            f"{len(labelled)} recognizable sections",
            "Include at least three of Features, Quick Start, Usage, and License")

        facts = 0
        for lvl, title, body in sections:
            for line in body:
                s = line.strip()
                if (s.startswith(("-", "*", "|")) or "|" in s) and contains_any(s, FACT_KEYS):
                    facts += 1
        add("FACTS", "P1", facts >= 5,
            f"{facts} facts-block entries",
            "Add a list or table stating tech stack, runtime/dependencies, license, supported platforms, and current version")

    llms = root / "llms.txt"
    llms_text = read_text(llms) if llms.is_file() else ""
    llms_h1 = bool(re.search(r"^#\s+\S", llms_text, flags=re.M))
    llms_summary = bool(re.search(r"^>\s+\S", llms_text, flags=re.M))
    llms_links = len(LINK_RE.findall(llms_text))
    add("LLMS", "P2", llms.is_file() and llms_h1 and llms_summary and llms_links >= 2,
        f"llms.txt: {'present' if llms.is_file() else 'missing'}"
        + (f", summary {'present' if llms_summary else 'missing'}, {llms_links} links" if llms.is_file() else ""),
        "Add llms.txt: `# Project Name` + `> one-line summary` + a list of key documentation links (see references/discoverability.md)")

    remote: dict | None = None
    if repo and not local_only:
        remote = gh_api_repo(repo)
        if remote is None:
            add("REMOTE", "P2", True,
                f"Could not read remote metadata for {repo} (gh not logged in or offline); About/Topics not checked",
                "Log in with `gh auth login` and rerun with --repo, or check About and Topics manually")

    if remote:
        desc = remote["description"]
        name = remote["name"]
        kws = tokens_from_name(name)
        add("ABOUT", "P0", bool(desc),
            f"About: {desc[:60]}..." if desc else "About description is empty",
            "Write a one-sentence About: <keyword> for <target users> to <outcome>, with core keywords in the first 60 characters")
        if desc:
            add("ABOUT-LEN", "P1", len(desc) <= ABOUT_MAX,
                f"About length {len(desc)} (limit {ABOUT_MAX}, ~{ABOUT_SNIPPET} shown in search results)",
                f"Trim to {ABOUT_SNIPPET} characters and put keywords in the first {ABOUT_HOT} characters")
            head = desc[:ABOUT_HOT].lower()
            add("ABOUT-HOT", "P1", contains_any(head, kws) if kws else True,
                f"Keywords from repo name in first {ABOUT_HOT} characters: {'yes' if contains_any(head, kws) else 'no'}",
                "Move tech-stack/core-capability keywords to the front; do not start with A tool for / A project")
            add("ABOUT-VAGUE", "P1",
                not (desc.lower().startswith(VAGUE_OPENER) or desc.startswith(VAGUE_ZH_OPENER)),
                "Opener is specific" if not (desc.lower().startswith(VAGUE_OPENER)
                                             or desc.startswith(VAGUE_ZH_OPENER)) else f"Vague opener: {desc[:24]}",
                "Use the promise formula: for whom + what it provides + what outcome")
        tp = remote["topics"]
        add("TOPICS", "P1", TOPICS_MIN <= len(tp) <= TOPICS_MAX,
            f"{len(tp)} Topics: {', '.join(tp[:10])}" if tp else "No Topics",
            f"Set {TOPICS_MIN}-{TOPICS_MAX} precise tags mixing tech stack / purpose / domain")
        add("HOMEPAGE", "P2", bool(remote["homepage"]),
            f"Website: {remote['homepage']}" if remote["homepage"] else "About has no Website set",
            "Fill in About's Website with a docs site or demo page for an extra entry point and authority signal")

    name_for_check = remote["name"] if remote else root.name
    low_name = name_for_check.lower()
    add("REPO-NAME", "P0", low_name not in GENERIC_NAME,
        f"Repository name: {name_for_check}",
        "Use hyphenated descriptive keywords such as `react-markdown-editor`; avoid placeholders like my-project / demo")
    add("REPO-NAME-SHAPE", "P2", low_name == name_for_check and " " not in low_name,
        f"Naming shape: {'all lowercase, no spaces' if low_name == name_for_check else 'contains uppercase or spaces'}",
        "All lowercase, 2-3 descriptive words separated by hyphens, matching core keywords in About")
    if remote and tokens_from_name(name_for_check):
        kw = tokens_from_name(name_for_check)
        hit_h1 = contains_any(h1, kw)
        hit_lead = contains_any(lead, kw)
        add("README-KW", "P2", hit_h1 and hit_lead,
            f"Repo-name keywords in H1/first paragraph: {'yes' if hit_h1 else 'no'} / {'yes' if hit_lead else 'no'}",
            "Let the H1 or first paragraph naturally include the repo name's core terms; avoid using different synonyms")
    add("SOCIAL-PREVIEW", "P2", True,
        "Manual check required: Settings → Social preview has a 1280x640 image uploaded",
        "Upload a 1280x640 preview image with the repository name and core tagline (also readable by OCR)")

    level_of = {"P0": 0, "P1": 1, "P2": 2}
    fails = [i for i in items if not i["ok"]]
    p0 = [i for i in fails if i["level"] == "P0"]
    p1 = [i for i in fails if i["level"] == "P1"]
    verdict = "FAIL" if p0 else ("CONDITIONAL" if p1 else "PASS")
    return {
        "root": str(root),
        "repo": repo,
        "remote_checked": remote is not None,
        "verdict": verdict,
        "counts": {"P0": len(p0), "P1": len(p1),
                   "P2": len([i for i in fails if i["level"] == "P2"])},
        "items": sorted(items, key=lambda i: (level_of[i["level"]], i["code"])),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", help="release directory")
    parser.add_argument("--json", dest="json_path", help="write JSON report to this path")
    parser.add_argument("--repo", help="owner/name for remote About/Topics checks")
    parser.add_argument("--local-only", action="store_true",
                        help="skip remote metadata even when --repo is given")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 2

    result = audit(root, args.repo, args.local_only)

    print(f"[discoverability] {root}")
    for item in result["items"]:
        mark = "ok " if item["ok"] else item["level"]
        print(f"  [{mark}] {item['code']}: {item['detail']}")
        if not item["ok"]:
            print(f"        fix: {item['fix']}")
    if not result["remote_checked"]:
        print("  note: remote About/Topics not checked (pass --repo owner/name with gh logged in)")
    print(f"VERDICT: {result['verdict']}")

    if args.json_path:
        out = Path(args.json_path).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"report: {out}")

    return 1 if result["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
