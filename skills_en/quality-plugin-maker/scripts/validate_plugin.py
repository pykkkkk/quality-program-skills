#!/usr/bin/env python3
"""Static contract checker for a DSH plugin bundle.

Usage:
    python validate_plugin.py <plugin-dir> [--json] [--release] [--max-bytes N]

Modes:
    dev (default)   block only on hard contract breaks (the plugin cannot install)
    --release       add publish-time MUSTs: engines.dsh, files covering the patch,
                    no private:true, icon present in files

Exit codes:
    0  no MUST finding
    1  at least one MUST finding
    2  bad usage / unreadable input

Notes:
    - PyYAML is optional. With it, the patch file is parsed structurally;
      without it, a documented regex fallback runs and results say so.
    - The checker never executes plugin code and never writes to the plugin dir.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

TEXT_SUFFIXES = {".md", ".json", ".yml", ".yaml", ".ts", ".tsx", ".js", ".jsx",
                 ".mjs", ".cjs", ".sh", ".css"}
SOURCE_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
MAX_SCAN_BYTES = 1_000_000
ICON_MAX_BYTES = 256 * 1024
ICON_SUFFIXES = {".svg", ".png", ".jpg", ".jpeg", ".webp"}

SECRET_RE = re.compile(
    "(" + "sk-" + r"[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
RAW_HTML_RE = re.compile("dangerously" + "SetInnerHTML|innerHTML\\s*=")
SHELL_RE = re.compile(r"shell\s*[:=]\s*[Tt]rue")
EXEC_RE = re.compile(r"\beval\s*\(|child_process|\bexecSync\s*\(")
HTTP_URL_RE = re.compile(r"https?://[^\s`\"')]+")
SERVER_RE = re.compile(r"createServer\s*\(|\.listen\s*\(")
ORIGIN_RE = re.compile(r"origin|sec-fetch-site|host", re.IGNORECASE)
TEST_PATH_RE = re.compile(r"(^|/)(tests?|__tests__|fixtures?|e2e)/|\.(test|spec)\.[a-z]+$")
PRESET_NAME = "@deepseek-ai/dsh-agent-preset"

KNOWN_OP_KEYS = {"insert", "id", "name", "config", "disabled", "inject",
                 "intercept", "isolate", "group"}


def add(findings: list[dict], level: str, code: str, message: str, path: str = "") -> None:
    findings.append({"level": level, "code": code, "message": message, "path": path})


# ---------------------------------------------------------------- yaml support

def _load_yaml(text: str):
    """Parse YAML keeping unknown tags (e.g. !!js) as plain values."""
    try:
        import yaml
    except ImportError:
        return None

    class Loader(yaml.SafeLoader):
        pass

    def unknown(loader, tag_suffix, node):
        if isinstance(node, yaml.ScalarNode):
            return loader.construct_scalar(node)
        if isinstance(node, yaml.SequenceNode):
            return loader.construct_sequence(node)
        return loader.construct_mapping(node)

    Loader.add_multi_constructor("!", unknown)
    try:
        return yaml.load(text, Loader=Loader)
    except yaml.YAMLError:
        return False


# ---------------------------------------------------------------- manifest

def load_package(plugin_dir: Path, findings: list[dict]) -> dict:
    path = plugin_dir / "package.json"
    if not path.is_file():
        add(findings, "MUST", "NO_PACKAGE_JSON", "package.json not found")
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        add(findings, "MUST", "BAD_PACKAGE_JSON", f"invalid package.json: {exc}")
        return {}


def inside(plugin_dir: Path, rel: str) -> Path | None:
    """Resolve a package-relative path, refusing escapes and absolute paths."""
    if not rel or rel.startswith("/") or rel.startswith("\\") or re.match(r"^[A-Za-z]:", rel):
        return None
    if "://" in rel:
        return None
    candidate = (plugin_dir / rel).resolve()
    try:
        candidate.relative_to(plugin_dir.resolve())
    except ValueError:
        return None
    return candidate


def check_patch_row(row, patch_dir: Path, pkg: dict, findings: list[dict],
                    ids: list[str], stats: dict) -> None:
    if not isinstance(row, dict):
        add(findings, "MUST", "PATCH_ROW_INVALID", "insert row is not a mapping")
        return
    unknown = set(row) - KNOWN_OP_KEYS
    if unknown:
        add(findings, "SHOULD", "PATCH_ROW_UNKNOWN_KEY",
            f"row has unknown keys: {sorted(unknown)}")
    row_id = row.get("id")
    name = row.get("name")
    if not row_id:
        add(findings, "MUST", "PATCH_ROW_NO_ID", "insert row has no id")
    else:
        ids.append(str(row_id))
    if not name:
        add(findings, "MUST", "PATCH_ROW_NO_NAME", "insert row has no name")
        return
    name = str(name)
    stats["insert_rows"] += 1

    if name == "cordis:group" or name == "cordis:include":
        config = row.get("config")
        if name == "cordis:group" and not isinstance(config, list):
            add(findings, "MUST", "GROUP_CONFIG_NOT_LIST",
                f"group row {row_id} config must be an entry list")
        if name == "cordis:include":
            rel = (config or {}).get("path") if isinstance(config, dict) else None
            if not rel or inside(patch_dir, str(rel)) is None:
                add(findings, "MUST", "INCLUDE_PATH_UNSAFE",
                    f"include row {row_id} config.path must stay inside the package")
        return

    if name == PRESET_NAME:
        stats["preset_rows"] += 1
        config = row.get("config") or {}
        if not isinstance(config, dict):
            add(findings, "MUST", "PRESET_CONFIG_INVALID", "preset config must be a mapping")
            return
        preset_id = config.get("id")
        if not preset_id or not re.fullmatch(r"[a-z0-9-]+", str(preset_id)):
            add(findings, "MUST", "PRESET_ID_INVALID",
                "preset config.id must be lowercase letters, digits and hyphens")
        plugins = config.get("plugins")
        if not isinstance(plugins, list) or not plugins:
            add(findings, "MUST", "PRESET_PLUGINS_EMPTY",
                "preset config.plugins must be a non-empty list")
        for index, entry in enumerate(plugins or []):
            if not isinstance(entry, dict) or not entry.get("id") or not entry.get("name"):
                add(findings, "MUST", "PRESET_ENTRY_INCOMPLETE",
                    f"preset plugins[{index}] needs id and name")
        return

    if name.startswith("."):
        target = inside(patch_dir, name)
        if target is None or not target.exists():
            add(findings, "MUST", "PATCH_ROW_PATH_MISSING",
                f"row {row_id} points at a missing or unsafe relative path: {name}")
        return

    peer = (pkg.get("peerDependencies") or {})
    deps = (pkg.get("dependencies") or {})
    if name == pkg.get("name"):
        return
    if name.startswith("@deepseek-ai/") or name.startswith("@local/"):
        # host-provided packages are resolved by the loaded profile, not by this package
        return
    if name in peer or name in deps:
        return
    add(findings, "INFO", "PATCH_ROW_NAME_UNRESOLVED",
        f"row {row_id} name {name} is not this package, a relative path, or a declared dependency")


def check_patch(plugin_dir: Path, pkg: dict, findings: list[dict], stats: dict) -> None:
    bundle = (pkg.get("dsh") or {}).get("bundle") or {}
    patch = bundle.get("patch")
    if not patch:
        add(findings, "MUST", "NO_BUNDLE_PATCH",
            "dsh.bundle.patch missing; a bundle patch is the only install unit "
            "(client or preset declarations cannot replace it)")
        return
    patch_path = inside(plugin_dir, str(patch))
    if patch_path is None or not patch_path.is_file():
        add(findings, "MUST", "PATCH_NOT_FOUND", f"patch file not found or unsafe: {patch}")
        return
    text = patch_path.read_text(encoding="utf-8", errors="replace")
    stats["patch_ops"] = 0

    ops = _load_yaml(text)
    if ops is False:
        add(findings, "MUST", "PATCH_INVALID_YAML", "patch is not valid YAML", str(patch))
        return
    if ops is None:
        stats["patch_parsed"] = "regex"
        has_insert = re.search(r"^\s*-\s*insert\s*:", text, re.MULTILINE) is not None
        has_id = re.search(r"^\s*-\s*id\s*:", text, re.MULTILINE) is not None
        if not (has_insert or has_id):
            add(findings, "MUST", "PATCH_NO_OP",
                "patch has no operation: neither 'insert:' nor a top-level 'id:' override",
                str(patch))
        ids = re.findall(r"^\s{4,}-\s*id\s*:\s*([^\s#]+)", text, re.MULTILINE)
        if len(ids) != len(set(ids)):
            add(findings, "MUST", "DUPLICATE_INSERT_ID", "insert ids are not unique", str(patch))
        stats["patch_ops"] = text.count("- insert:") + len(ids)
        return

    stats["patch_parsed"] = "yaml"
    if not isinstance(ops, list) or not ops:
        add(findings, "MUST", "PATCH_NO_OP",
            "patch must be a non-empty list of operations", str(patch))
        return
    ids: list[str] = []
    for op in ops:
        stats["patch_ops"] += 1
        if not isinstance(op, dict):
            add(findings, "MUST", "PATCH_OP_INVALID",
                "each patch operation must be a mapping", str(patch))
            continue
        if "insert" in op:
            rows = op.get("insert")
            if not isinstance(rows, list) or not rows:
                add(findings, "MUST", "PATCH_INSERT_EMPTY",
                    "'insert' must be a non-empty list of rows", str(patch))
                continue
            for row in rows:
                check_patch_row(row, patch_path.parent, pkg, findings, ids, stats)
        elif op.get("id"):
            # override by id: replaces the existing row's config wholesale
            if "name" in op and not op.get("name"):
                add(findings, "MUST", "PATCH_OVERRIDE_BAD_NAME",
                    "override op asserts an empty name", str(patch))
        else:
            add(findings, "MUST", "PATCH_OP_NO_TARGET",
                "operation has neither 'insert' nor a non-empty 'id'; the loader "
                "warns and skips it, so the row silently never appears", str(patch))

    if len(ids) != len(set(ids)):
        duplicates = sorted({i for i in ids if ids.count(i) > 1})
        add(findings, "MUST", "DUPLICATE_INSERT_ID",
            f"insert ids are not unique: {duplicates}", str(patch))


def check_exports(plugin_dir: Path, pkg: dict, findings: list[dict]) -> None:
    exports = pkg.get("exports") or {}
    targets: list[str] = []
    for value in exports.values() if isinstance(exports, dict) else []:
        if isinstance(value, str):
            targets.append(value)
        elif isinstance(value, dict):
            targets.extend(v for v in value.values() if isinstance(v, str))
    for key in ("main", "types"):
        if isinstance(pkg.get(key), str):
            targets.append(pkg[key])
    for rel in targets:
        if "*" in rel or not rel.startswith("."):
            continue
        if inside(plugin_dir, rel) is None:
            add(findings, "MUST", "EXPORT_PATH_UNSAFE", f"export target escapes package: {rel}")
            continue
        if not (plugin_dir / rel).exists():
            add(findings, "MUST", "BAD_ENTRY", f"export target does not exist: {rel}")


def check_client(plugin_dir: Path, pkg: dict, findings: list[dict]) -> str:
    dsh = pkg.get("dsh") or {}
    client = dsh.get("client")
    exports = pkg.get("exports") or {}
    peer = pkg.get("peerDependencies") or {}
    if not client:
        if isinstance(exports, dict) and "./client" in exports:
            add(findings, "SHOULD", "CLIENT_WITHOUT_DECL",
                "exports['./client'] exists but dsh.client is not declared")
        return ""
    if client.get("platform") != "web":
        add(findings, "MUST", "BAD_CLIENT_PLATFORM",
            "dsh.client.platform must be 'web' (the browser module table)")
    if "./client" not in (exports if isinstance(exports, dict) else {}):
        add(findings, "MUST", "CLIENT_EXPORT_MISSING",
            "dsh.client requires exports['./client']")
    else:
        target = exports["./client"]
        rel = target if isinstance(target, str) else None
        if rel and "*" not in rel and not (plugin_dir / rel).exists():
            add(findings, "MUST", "CLIENT_ENTRY_MISSING",
                f"exports['./client'] points at missing file: {rel}")
    for dep in client.get("inject") or []:
        if dep not in peer:
            add(findings, "MUST", "CLIENT_INJECT_NOT_PEER",
                f"dsh.client.inject entry {dep} is not in peerDependencies; "
                "the client bundle will fail to resolve at runtime")
    for dep in client.get("external") or []:
        if dep not in peer and dep not in (pkg.get("dependencies") or {}):
            add(findings, "SHOULD", "CLIENT_EXTERNAL_UNKNOWN",
                f"dsh.client.external entry {dep} is not declared as a dependency")
    if "immediately" in client and not isinstance(client["immediately"], bool):
        add(findings, "SHOULD", "CLIENT_IMMEDIATELY_TYPE",
            "dsh.client.immediately must be a boolean")
    add(findings, "INFO", "CLIENT_FACTORY_ID_MANUAL",
        "client factory id must equal the package name; verify in the built artifact")
    return "client"


def check_engines(pkg: dict, findings: list[dict], release: bool) -> None:
    engines = pkg.get("engines") or {}
    dsh_range = engines.get("dsh")
    if not dsh_range:
        add(findings, "MUST" if release else "SHOULD", "ENGINE_DSH_MISSING",
            "engines.dsh is the installer gate for host compatibility; "
            "declare the tested range (a site field such as dshTarget is not read by the kernel)")
    elif not isinstance(dsh_range, str) or "<" not in dsh_range:
        add(findings, "SHOULD", "ENGINE_DSH_UNBOUNDED",
            "engines.dsh has no upper bound; during the preview line an unbounded range "
            "will claim compatibility with breaking releases")
    if not engines.get("node"):
        add(findings, "SHOULD", "NO_ENGINES_NODE", "engines.node not declared")


def check_deps(pkg: dict, findings: list[dict]) -> None:
    deps = pkg.get("dependencies") or {}
    peer = pkg.get("peerDependencies") or {}
    for dep in deps:
        if dep.startswith("@deepseek-ai/") or dep in ("react", "react-dom"):
            add(findings, "MUST", "SHARED_RUNTIME_IN_DEPS",
                f"shared runtime {dep} belongs in peerDependencies, not dependencies")
    for dep, value in peer.items():
        if isinstance(value, str) and _unbounded(value):
            add(findings, "SHOULD", "PEER_UNBOUNDED",
                f"peer range for {dep} has no upper bound ({value!r}); "
                "a breaking host release will be accepted silently")


def _unbounded(value: str) -> bool:
    text = value.strip()
    if text in ("", "*", "latest", "x", "X"):
        return True
    if text[0] in "^~":
        return False          # caret and tilde imply an upper bound
    return "<" not in text


def check_files(plugin_dir: Path, pkg: dict, findings: list[dict], release: bool) -> None:
    files = pkg.get("files")
    bundle = (pkg.get("dsh") or {}).get("bundle") or {}
    patch = bundle.get("patch")
    targets = []
    # package.json is always packed by npm, so it never needs to be listed
    ignored = {"package.json"}

    def covered(rel: str) -> bool:
        rel = rel.lstrip("./")
        for pattern in files or []:
            pattern = str(pattern).lstrip("./")
            if pattern.endswith("/"):
                if rel.startswith(pattern):
                    return True
            elif fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(rel, pattern + "/**"):
                return True
            elif rel == pattern:
                return True
        return False

    if patch:
        targets.append(str(patch))
    if pkg.get("icon"):
        targets.append(str(pkg["icon"]))
    exports = pkg.get("exports") or {}
    for value in exports.values() if isinstance(exports, dict) else []:
        if isinstance(value, str) and "*" not in value:
            targets.append(value)
        elif isinstance(value, dict):
            targets.extend(v for v in value.values() if isinstance(v, str) and "*" not in v)

    if files is None:
        if release:
            add(findings, "SHOULD", "FILES_ABSENT",
                "no files list; everything is published, so the packaged surface "
                "cannot be reasoned about")
        return
    for rel in targets:
        if rel.lstrip("./") in ignored:
            continue
        if not covered(rel):
            add(findings, "MUST" if release else "SHOULD", "FILES_MISSING_TARGET",
                f"files does not cover {rel}; a published package would ship without it")


def check_icon(plugin_dir: Path, pkg: dict, findings: list[dict]) -> None:
    icon = pkg.get("icon")
    if not icon:
        add(findings, "INFO", "NO_ICON", "no display icon; the panel falls back to default artwork")
        return
    if not isinstance(icon, str):
        add(findings, "MUST", "ICON_TYPE_INVALID", "icon must be a string path")
        return
    target = inside(plugin_dir, icon)
    if target is None:
        add(findings, "MUST", "ICON_UNSAFE",
            f"icon must stay inside the package directory: {icon}")
        return
    if not target.is_file():
        add(findings, "MUST", "ICON_NOT_FOUND", f"icon file not found: {icon}")
        return
    if target.suffix.lower() not in ICON_SUFFIXES:
        add(findings, "MUST", "ICON_UNSUPPORTED_TYPE",
            f"icon must be one of {sorted(ICON_SUFFIXES)}")
    if target.stat().st_size > ICON_MAX_BYTES:
        add(findings, "SHOULD", "ICON_TOO_LARGE",
            f"icon is {target.stat().st_size} bytes; the manager accepts up to 256 KiB")


def check_locale(plugin_dir: Path, pkg: dict, findings: list[dict]) -> None:
    locale_dir = plugin_dir / "locale"
    if not locale_dir.is_dir():
        add(findings, "INFO", "NO_LOCALE",
            "no locale/ directory; cards fall back to package.json name and description")
        return
    en = locale_dir / "en.json"
    if not en.is_file():
        add(findings, "SHOULD", "NO_LOCALE_EN", "locale/en.json missing")
        return
    try:
        data = json.loads(en.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        add(findings, "SHOULD", "LOCALE_EN_INVALID", "locale/en.json is not valid JSON")
        return
    meta = data.get("meta") if isinstance(data, dict) else None
    if not isinstance(meta, dict) or not meta.get("title"):
        add(findings, "SHOULD", "LOCALE_META_MISSING",
            "locale/en.json should carry meta.title and meta.description")


def check_manifest_fields(plugin_dir: Path, pkg: dict, findings: list[dict], release: bool) -> None:
    if not pkg:
        return
    if pkg.get("type") != "module":
        add(findings, "MUST", "NOT_ESM", "package.json type must be module")
    version = pkg.get("dsh", {}).get("manifestVersion") if isinstance(pkg.get("dsh"), dict) else None
    if version is not None and version != 1:
        add(findings, "MUST", "MANIFEST_VERSION_UNSUPPORTED",
            f"dsh.manifestVersion {version!r} is not supported; current is 1")
    if pkg.get("private") and release:
        add(findings, "MUST", "PUBLISH_PRIVATE",
            "private:true blocks publishing; keep it only for local/private distribution")
    scripts = pkg.get("scripts") or {}
    for gate in ("typecheck", "build", "test", "verify", "pack"):
        if gate not in scripts:
            add(findings, "SHOULD", "MISSING_SCRIPT_GATE", f"script gate missing: {gate}")
    if not pkg.get("license"):
        add(findings, "SHOULD", "NO_LICENSE_FIELD", "license field not declared")


# ---------------------------------------------------------------- source scan

def scan_files(plugin_dir: Path, findings: list[dict], stats: dict) -> None:
    root = plugin_dir.resolve()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        parts = path.relative_to(root).parts
        # skip nested dependency trees only; the plugin itself may live inside one
        if "node_modules" in parts or ".git" in parts:
            continue
        if path.stat().st_size > MAX_SCAN_BYTES:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        stats["files_scanned"] += 1

        if SECRET_RE.search(text):
            stats["secret_hits"] += 1
            add(findings, "MUST", "SECRET_PATTERN", "possible hardcoded credential", rel)
        if RAW_HTML_RE.search(text):
            add(findings, "SHOULD", "RAW_HTML_INJECTION",
                "raw HTML injection pattern; verify user/model content is never rendered as HTML", rel)
        if SHELL_RE.search(text):
            add(findings, "SHOULD", "SHELL_EXECUTION",
                "shell execution option; prefer a fixed argument array without a shell", rel)
        if EXEC_RE.search(text):
            add(findings, "SHOULD", "DYNAMIC_CODE_EXECUTION",
                "dynamic execution pattern; require auth + confirmation + rollback", rel)
        if "!!js" in text:
            stats["js_expressions"] += text.count("!!js")
            if path.suffix.lower() in {".yml", ".yaml"} and "disabled" not in text \
                    and "config" not in text:
                add(findings, "SHOULD", "JS_EXPR_UNSCOPED",
                    "!!js outside config/disabled is evaluated by the loader", rel)
        if SERVER_RE.search(text) and not ORIGIN_RE.search(text):
            add(findings, "SHOULD", "HTTP_GUARD_MISSING",
                "server created without an obvious loopback/Host/Origin guard in the same file; "
                "verify manually (read-only routes included)", rel)

        urls = HTTP_URL_RE.findall(text)
        if urls:
            stats["external_urls"] += len(urls)
            if TEST_PATH_RE.search(rel):
                add(findings, "INFO", "TEST_EXTERNAL_URL",
                    f"{len(urls)} external URL(s) in test/fixture code", rel)
            elif path.suffix.lower() in SOURCE_SUFFIXES:
                add(findings, "SHOULD", "EXTERNAL_ENDPOINT",
                    f"{len(urls)} external URL(s) in source; each must be declared and justified", rel)
            else:
                add(findings, "INFO", "EXTERNAL_URL_IN_DOCS",
                    f"{len(urls)} external URL(s) outside source", rel)


def check_docs(plugin_dir: Path, findings: list[dict]) -> None:
    for name, code in (("README.md", "NO_README"), ("LICENSE", "NO_LICENSE"),
                       ("CHANGELOG.md", "NO_CHANGELOG")):
        if not (plugin_dir / name).is_file():
            add(findings, "SHOULD", code, f"{name} not found")


def detect_form(pkg: dict, stats: dict) -> str:
    if not stats.get("patch_ops"):
        return "no-bundle"
    dsh = pkg.get("dsh") or {}
    forms = ["bundle"]
    if dsh.get("client"):
        forms.append("client")
    if stats.get("preset_rows"):
        forms.append("preset")
    return "+".join(forms)


# ---------------------------------------------------------------- entry point

def validate(plugin_dir: Path, release: bool = False) -> dict:
    findings: list[dict] = []
    stats: dict = {"files_scanned": 0, "secret_hits": 0, "external_urls": 0,
                   "js_expressions": 0, "patch_ops": 0, "insert_rows": 0,
                   "preset_rows": 0, "patch_parsed": "n/a"}
    if not plugin_dir.is_dir():
        add(findings, "MUST", "NO_DIR", f"plugin directory not found: {plugin_dir}")
        return {"plugin_dir": str(plugin_dir), "mode": "release" if release else "dev",
                "findings": findings, "stats": stats, "must_count": 1,
                "should_count": 0, "info_count": 0, "passed": False, "form": ""}

    pkg = load_package(plugin_dir, findings)
    check_manifest_fields(plugin_dir, pkg, findings, release)
    check_patch(plugin_dir, pkg, findings, stats)
    check_exports(plugin_dir, pkg, findings)
    check_client(plugin_dir, pkg, findings)
    check_engines(pkg, findings, release)
    check_deps(pkg, findings)
    check_files(plugin_dir, pkg, findings, release)
    check_icon(plugin_dir, pkg, findings)
    check_locale(plugin_dir, pkg, findings)
    if isinstance(pkg.get("dsh"), dict) and pkg["dsh"].get("client") \
            and not pkg["dsh"].get("bundle"):
        add(findings, "SHOULD", "CLIENT_ONLY_BUNDLE",
            "dsh.client without dsh.bundle: the client is a face of a bundle, "
            "not an install unit of its own")
    scan_files(plugin_dir, findings, stats)
    check_docs(plugin_dir, findings)

    must = sum(1 for f in findings if f["level"] == "MUST")
    should = sum(1 for f in findings if f["level"] == "SHOULD")
    info = sum(1 for f in findings if f["level"] == "INFO")
    return {"plugin_dir": str(plugin_dir), "mode": "release" if release else "dev",
            "form": detect_form(pkg, stats), "findings": findings, "stats": stats,
            "must_count": must, "should_count": should, "info_count": info,
            "passed": must == 0}


def main() -> int:
    global MAX_SCAN_BYTES
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plugin_dir")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--release", action="store_true",
                        help="apply publish-time MUSTs (engines.dsh, files coverage, no private)")
    parser.add_argument("--max-bytes", type=int, default=MAX_SCAN_BYTES)
    args = parser.parse_args()

    MAX_SCAN_BYTES = args.max_bytes
    target = Path(args.plugin_dir).expanduser().resolve()
    if not target.exists():
        print(f"not found: {target}", file=sys.stderr)
        return 2
    result = validate(target, release=args.release)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 1

    print(f"Plugin: {result['plugin_dir']}")
    print(f"Mode: {result['mode']}    Form: {result['form'] or '(unknown)'}")
    if result.get("stats"):
        print("Stats: " + ", ".join(f"{k}={v}" for k, v in result["stats"].items()))
    for finding in result["findings"]:
        print(f"[{finding['level']}] {finding['code']}: {finding['message']}"
              + (f" ({finding['path']})" if finding["path"] else ""))
    print(f"Result: {'PASS' if result['passed'] else 'FAIL'} "
          f"({result['must_count']} MUST, {result['should_count']} SHOULD, "
          f"{result['info_count']} INFO)")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
