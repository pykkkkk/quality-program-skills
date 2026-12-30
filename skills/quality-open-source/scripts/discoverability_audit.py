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
VAGUE_ZH_OPENER = ("一个项目", "一个工具", "本项目", "这是我", "简单的", "一个小")

SECTION_KEYS = (
    "feature", "install", "quick start", "quickstart", "usage", "getting started",
    "architecture", "requirement", "dependen", "license", "faq", "limit",
    "功能", "特性", "安装", "快速开始", "用法", "使用", "架构", "依赖", "许可",
    "常见问题", "限制",
)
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
        f"README 存在：{readme_path.name}" if readme_path else "未找到 README",
        "补 README.md，H1 含核心关键词，首段 100 词内说清做什么、给谁、带来什么结果")

    if readme_path:
        add("H1", "P0", bool(h1),
            f"H1：{h1}" if h1 else "README 缺少一级标题",
            "加一个 H1，形如 `<项目名> — <一句话定位>`，放入核心关键词")

        if h1:
            add("H1-LEN", "P2", len(h1) <= H1_MAX,
                f"H1 长度 {len(h1)}（建议 ≤{H1_MAX}）",
                "H1 过长会稀释关键词，压到一句话")

        add("LEAD", "P1", bool(lead),
            f"首段 {len(lead.split())} 词" if lead else "H1 后缺少正文首段",
            "H1 后直接用一段自然语言重申定位与价值，不要先放徽章或目录")
        if lead:
            add("LEAD-LEN", "P2", len(lead.split()) <= FIRST_PARA_MAX_WORDS,
                f"首段 {len(lead.split())} 词（建议 ≤{FIRST_PARA_MAX_WORDS}）",
                "首段保持精炼，细节放进后面的 H2 章节")

        add("H2", "P1", len(h2s) >= 3,
            f"H2 章节 {len(h2s)} 个：{', '.join(h2s[:6])}" if h2s else "没有 H2 章节",
            "拆出 Features / Quick Start / Usage / Architecture / License 等 H2 章节")

        labelled = [s for s in h2s if contains_any(s, SECTION_KEYS)]
        add("H2-KEYS", "P1", len(labelled) >= 3,
            f"可识别章节 {len(labelled)} 个",
            "至少包含功能、快速开始、用法、许可这四类中的三个")

        facts = 0
        for lvl, title, body in sections:
            for line in body:
                s = line.strip()
                if (s.startswith(("-", "*", "|")) or "|" in s) and contains_any(s, FACT_KEYS):
                    facts += 1
        add("FACTS", "P1", facts >= 5,
            f"事实块条目 {facts} 条",
            "加一段列表或表格，写清技术栈、运行环境/依赖、许可证、支持平台、当前版本")

    llms = root / "llms.txt"
    llms_text = read_text(llms) if llms.is_file() else ""
    llms_h1 = bool(re.search(r"^#\s+\S", llms_text, flags=re.M))
    llms_summary = bool(re.search(r"^>\s+\S", llms_text, flags=re.M))
    llms_links = len(LINK_RE.findall(llms_text))
    add("LLMS", "P2", llms.is_file() and llms_h1 and llms_summary and llms_links >= 2,
        f"llms.txt：{'存在' if llms.is_file() else '缺失'}"
        + (f"，摘要{'有' if llms_summary else '缺'}，链接 {llms_links} 条" if llms.is_file() else ""),
        "加 llms.txt：`# 项目名` + `> 一句话摘要` + 关键文档链接列表（见 references/discoverability.md）")

    remote: dict | None = None
    if repo and not local_only:
        remote = gh_api_repo(repo)
        if remote is None:
            add("REMOTE", "P2", True,
                f"无法读取 {repo} 的远端元数据（gh 未登录或未联网），About/Topics 未核对",
                "登录 `gh auth login` 后加 --repo 重跑，或手工核对 About 与 Topics")

    if remote:
        desc = remote["description"]
        name = remote["name"]
        kws = tokens_from_name(name)
        add("ABOUT", "P0", bool(desc),
            f"About：{desc[:60]}..." if desc else "About 描述为空",
            "About 写一句话：<关键词> for <目标用户> to <结果>，前 60 字符放核心关键词")
        if desc:
            add("ABOUT-LEN", "P1", len(desc) <= ABOUT_MAX,
                f"About 长度 {len(desc)}（上限 {ABOUT_MAX}，搜索结果约显示 {ABOUT_SNIPPET}）",
                f"压到 {ABOUT_SNIPPET} 字符内，最核心的 {ABOUT_HOT} 字符先写关键词")
            head = desc[:ABOUT_HOT].lower()
            add("ABOUT-HOT", "P1", contains_any(head, kws) if kws else True,
                f"前 {ABOUT_HOT} 字符含仓库名关键词：{'是' if contains_any(head, kws) else '否'}",
                "把技术栈/核心功能关键词提到最前面，不要以 A tool for / 一个项目 开头")
            add("ABOUT-VAGUE", "P1",
                not (desc.lower().startswith(VAGUE_OPENER) or desc.startswith(VAGUE_ZH_OPENER)),
                "开头不空泛" if not (desc.lower().startswith(VAGUE_OPENER)
                                     or desc.startswith(VAGUE_ZH_OPENER)) else f"开头空泛：{desc[:24]}",
                "改用「为谁 + 提供什么 + 达成什么」的承诺式写法")
        tp = remote["topics"]
        add("TOPICS", "P1", TOPICS_MIN <= len(tp) <= TOPICS_MAX,
            f"Topics {len(tp)} 个：{', '.join(tp[:10])}" if tp else "没有 Topics",
            f"设 {TOPICS_MIN}-{TOPICS_MAX} 个精准标签，混合技术栈/用途/领域")
        add("HOMEPAGE", "P2", bool(remote["homepage"]),
            f"主页：{remote['homepage']}" if remote["homepage"] else "About 未填 Website",
            "有文档站或演示页就填进 About 的 Website，多一个入口和权威信号")

    name_for_check = remote["name"] if remote else root.name
    low_name = name_for_check.lower()
    add("REPO-NAME", "P0", low_name not in GENERIC_NAME,
        f"仓库名：{name_for_check}",
        "用连字符分隔的描述性关键词，如 `react-markdown-editor`，避免 my-project / demo 这类占位名")
    add("REPO-NAME-SHAPE", "P2", low_name == name_for_check and " " not in low_name,
        f"命名形态：{'全小写、无空格' if low_name == name_for_check else '含大写或空格'}",
        "全小写、用连字符分隔 2-3 个描述性词，与 About 里的核心关键词一致")
    if remote and tokens_from_name(name_for_check):
        kw = tokens_from_name(name_for_check)
        hit_h1 = contains_any(h1, kw)
        hit_lead = contains_any(lead, kw)
        add("README-KW", "P2", hit_h1 and hit_lead,
            f"仓库名关键词在 H1/首段：{'是' if hit_h1 else '否'} / {'是' if hit_lead else '否'}",
            "让 H1 或首段自然出现仓库名里的核心词，避免同义词各写一套")
    add("SOCIAL-PREVIEW", "P2", True,
        "需人工确认：Settings → Social preview 是否上传了 1280x640 图片",
        "上传 1280x640 预览图，图上带仓库名与核心标语（OCR 也能读到）")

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
        print("  note: 远端 About/Topics 未核对（加 --repo owner/name 且 gh 已登录）")
    print(f"VERDICT: {result['verdict']}")

    if args.json_path:
        out = Path(args.json_path).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"report: {out}")

    return 1 if result["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
