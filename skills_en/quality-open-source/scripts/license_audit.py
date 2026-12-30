#!/usr/bin/env python3
"""Audit project license and dependency license compatibility for open-source release.

Usage:
    python license_audit.py <release-dir> [--json <path>]

Exit codes: 0 = PASS or CONDITIONAL, 1 = FAIL, 2 = usage/IO error.

This is an engineering pre-screen, not legal advice. UNKNOWN licenses never pass.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:
    tomllib = None

SPDX_PATTERNS = [
    (r"MIT License", "MIT"), (r"Apache License\s*2\.0", "Apache-2.0"),
    (r"GNU AFFERO GENERAL PUBLIC LICENSE\s*Version\s*3", "AGPL-3.0"),
    (r"GNU LESSER GENERAL PUBLIC LICENSE\s*Version\s*3", "LGPL-3.0"),
    (r"GNU LESSER GENERAL PUBLIC LICENSE\s*Version\s*2\.1", "LGPL-2.1"),
    (r"GNU GENERAL PUBLIC LICENSE\s*Version\s*3", "GPL-3.0"),
    (r"GNU GENERAL PUBLIC LICENSE\s*Version\s*2", "GPL-2.0"),
    (r"Mozilla Public License Version 2\.0", "MPL-2.0"),
    (r"BSD 3-Clause", "BSD-3-Clause"), (r"BSD 2-Clause", "BSD-2-Clause"),
    (r"ISC License", "ISC"), (r"Eclipse Public License", "EPL-2.0"),
    (r"CC0", "CC0-1.0"), (r"The Unlicense", "Unlicense"),
]
LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE.rst", "COPYING")
STRONG_COPYLEFT = {"GPL-2.0", "GPL-2.0-only", "GPL-2.0-or-later",
                   "GPL-3.0", "GPL-3.0-only", "GPL-3.0-or-later",
                   "AGPL-3.0", "AGPL-3.0-only", "AGPL-3.0-or-later"}
WEAK_COPYLEFT = {"LGPL-2.1", "LGPL-2.1-only", "LGPL-3.0", "LGPL-3.0-only",
                 "LGPL-3.0-or-later", "MPL-2.0", "EPL-1.0", "EPL-2.0"}
SOURCE_AVAILABLE = {"SSPL-1.0", "BSL-1.1", "BUSL-1.1", "CC-BY-NC-4.0", "CC-BY-NC-SA-4.0"}
PERMISSIVE = {"MIT", "MIT-0", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC",
              "0BSD", "Unlicense", "CC0-1.0", "PostgreSQL", "Zlib", "NCSA", "UPL-1.0"}


def normalize(license_text: str | None) -> tuple[str, str]:
    if not license_text:
        return "UNKNOWN", "missing"
    value = str(license_text).strip()
    if value.upper() in {"UNLICENSED", "PROPRIETARY", "SEE LICENSE IN LICENSE"}:
        return value.upper(), "declared"
    patterns = [
        (r"AGPL[-\s]?3", "AGPL-3.0"), (r"LGPL[-\s]?3", "LGPL-3.0"),
        (r"LGPL[-\s]?2\.1", "LGPL-2.1"), (r"GPL[-\s]?3", "GPL-3.0"),
        (r"GPL[-\s]?2", "GPL-2.0"), (r"Apache[-\s]?2\.0", "Apache-2.0"),
        (r"MIT\s+License|(?<!\w)MIT(?!\w)", "MIT"), (r"MPL[-\s]?2\.0", "MPL-2.0"),
        (r"EPL[-\s]?2\.0", "EPL-2.0"), (r"EPL[-\s]?1\.0", "EPL-1.0"),
        (r"BSD[-\s]?3", "BSD-3-Clause"), (r"BSD[-\s]?2", "BSD-2-Clause"),
        (r"(?<!\w)ISC(?!\w)", "ISC"), (r"Unlicense", "Unlicense"),
        (r"CC0", "CC0-1.0"), (r"SSPL", "SSPL-1.0"), (r"BUSL|BSL-1\.1", "BSL-1.1"),
        (r"CC[-\s]?BY[-\s]?NC", "CC-BY-NC-4.0"),
    ]
    for pattern, spdx in patterns:
        if re.search(pattern, value, re.IGNORECASE):
            return spdx, "declared"
    return "UNKNOWN", "unrecognized"


def detect_project_license(root: Path) -> dict:
    license_file = next((root / name for name in LICENSE_FILES if (root / name).is_file()), None)
    file_spdx = "UNKNOWN"
    file_evidence = "no LICENSE file"
    if license_file:
        text = license_file.read_text(encoding="utf-8", errors="ignore")
        for pattern, spdx in SPDX_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                file_spdx, file_evidence = spdx, f"{license_file.name}: matched pattern"
                break
        else:
            file_spdx, file_evidence = "UNKNOWN", f"{license_file.name}: no known SPDX pattern"

    declared: dict[str, str] = {}
    pkg = root / "package.json"
    if pkg.is_file():
        try:
            data = json.loads(pkg.read_text(encoding="utf-8"))
            spdx, _ = normalize(data.get("license"))
            declared["package.json"] = spdx
        except (OSError, json.JSONDecodeError):
            declared["package.json"] = "UNKNOWN"
    pyproject = root / "pyproject.toml"
    if pyproject.is_file() and tomllib:
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            value = data.get("project", {}).get("license")
            if isinstance(value, dict):
                value = value.get("text")
            spdx, _ = normalize(value)
            declared["pyproject.toml"] = spdx
        except (OSError, Exception):
            declared["pyproject.toml"] = "UNKNOWN"
    readme = next((root / n for n in ("README.md", "README.txt") if (root / n).is_file()), None)
    if readme:
        text = readme.read_text(encoding="utf-8", errors="ignore")
        # Match only standalone License headings, avoiding (#license) anchor links
        # in tables of contents
        section = re.search(r"^#{1,3}\s+License\b[^\n]*\n(.{0,400})",
                            text, re.IGNORECASE | re.DOTALL | re.MULTILINE)
        spdx, _ = normalize(section.group(1) if section else None)
        declared["README.md"] = spdx

    values = [v for v in list(declared.values()) + [file_spdx] if v != "UNKNOWN"]
    consistent = bool(values) and len(set(values)) == 1
    final = values[0] if values else "UNKNOWN"
    return {"spdx": final, "file": file_evidence, "declared": declared,
            "consistent": consistent, "license_file_present": license_file is not None}


def collect_npm(root: Path) -> list[dict]:
    deps: list[dict] = []
    pkg = root / "package.json"
    if not pkg.is_file():
        return deps
    try:
        data = json.loads(pkg.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return deps
    licenses: dict[str, str] = {}
    lock = root / "package-lock.json"
    if lock.is_file():
        try:
            lock_data = json.loads(lock.read_text(encoding="utf-8"))
            for name, info in (lock_data.get("packages") or {}).items():
                if not name:
                    continue
                short = name.split("node_modules/")[-1]
                licenses[short] = str(info.get("license") or "")
        except (OSError, json.JSONDecodeError):
            pass
    for kind in ("dependencies", "devDependencies", "peerDependencies"):
        for name in (data.get(kind) or {}):
            spdx, source = normalize(licenses.get(name))
            deps.append({"name": name, "version": (data.get(kind) or {}).get(name, ""),
                         "license": spdx, "source": f"package-lock.json:{source}" if licenses else "package.json (license unknown)",
                         "type": "dev" if kind == "devDependencies" else "runtime"})
    return deps


def collect_python(root: Path) -> list[dict]:
    deps: list[dict] = []
    seen: set[str] = set()
    skip = {"python", "pip", "setuptools", "wheel"}

    def add(name: str, source: str, dep_type: str = "runtime") -> None:
        key = name.lower()
        if key in seen or key in skip:
            return
        seen.add(key)
        deps.append({"name": name, "version": "", "license": "UNKNOWN",
                     "source": source, "type": dep_type})

    req = root / "requirements.txt"
    if req.is_file():
        for line in req.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.split("#", 1)[0].strip()
            if not line or line.startswith(("-", "[", "git+")):
                continue
            match = re.match(r"^([A-Za-z0-9_.\-]+)\s*(?:[>=~!]=?[^\s;]*)?", line)
            if match:
                add(match.group(1), f"{req.name}: name only, license not declared")

    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        parsed = None
        if tomllib:
            try:
                parsed = tomllib.loads(pyproject.read_text(encoding="utf-8", errors="ignore"))
            except Exception:
                parsed = None
        if isinstance(parsed, dict):
            project = parsed.get("project") or {}
            for item in (project.get("dependencies") or []):
                match = re.match(r"^\s*([A-Za-z0-9_.\-]+)", str(item))
                if match:
                    add(match.group(1), "pyproject.toml [project].dependencies")
            for group in (project.get("optional-dependencies") or {}).values():
                for item in (group or []):
                    match = re.match(r"^\s*([A-Za-z0-9_.\-]+)", str(item))
                    if match:
                        add(match.group(1), "pyproject.toml optional-dependencies", "dev")
            poetry = ((parsed.get("tool") or {}).get("poetry") or {})
            for section, dep_type in (("dependencies", "runtime"), ("dev-dependencies", "dev")):
                for name in (poetry.get(section) or {}):
                    add(str(name), f"pyproject.toml [tool.poetry.{section}]", dep_type)
        else:
            # Without tomllib, parse only the dependencies array so table headers
            # and metadata keys are not mistaken for dependencies
            text = pyproject.read_text(encoding="utf-8", errors="ignore")
            in_dep = False
            for line in text.splitlines():
                s = line.strip()
                if s.startswith("[") and s.endswith("]"):
                    in_dep = s in {"[tool.poetry.dependencies]", "[tool.poetry.dev-dependencies]"}
                    continue
                if s.startswith("dependencies") and "[" in s:
                    in_dep = True
                    continue
                if in_dep and s.startswith(("\"", "'")):
                    match = re.match(r"^[\"']([A-Za-z0-9_.\-]+)", s)
                    if match:
                        add(match.group(1), "pyproject.toml dependencies (regex fallback)")
    return deps


def collect_go(root: Path) -> list[dict]:
    gomod = root / "go.mod"
    if not gomod.is_file():
        return []
    deps = []
    text = gomod.read_text(encoding="utf-8", errors="ignore")
    in_require = False
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("require ("):
            in_require = True
            continue
        if in_require and line == ")":
            in_require = False
            continue
        if in_require or line.startswith("require "):
            tokens = line.replace("require ", "").split()
            if len(tokens) >= 2:
                deps.append({"name": tokens[0], "version": tokens[1], "license": "UNKNOWN",
                             "source": "go.mod: license not declared (use go list -m -json all)",
                             "type": "runtime"})
    return deps


def collect_rust(root: Path) -> list[dict]:
    cargo = root / "Cargo.toml"
    if not cargo.is_file() or not tomllib:
        return []
    try:
        data = tomllib.loads(cargo.read_text(encoding="utf-8"))
    except Exception:
        return []
    deps = []
    for kind in ("dependencies", "dev-dependencies", "build-dependencies"):
        for name, info in (data.get(kind) or {}).items():
            value = info.get("version", "") if isinstance(info, dict) else str(info)
            license_value = info.get("license") if isinstance(info, dict) else None
            spdx, source = normalize(license_value)
            deps.append({"name": name, "version": value, "license": spdx,
                         "source": f"Cargo.toml:{source}", "type": "dev" if kind != "dependencies" else "runtime"})
    return deps


def judge(project_license: str, dep_license: str) -> tuple[str, str, str]:
    if dep_license == "UNKNOWN":
        return "UNKNOWN", "P2", "Dependency license cannot be identified and must not be assumed safe; inspect the upstream LICENSE"
    if dep_license in SOURCE_AVAILABLE:
        return "CONFLICT", "P1", "source-available license may not meet the OSI Open Source Definition"
    if dep_license in STRONG_COPYLEFT:
        if project_license in STRONG_COPYLEFT:
            return "COND", "P2", "Both are strong copyleft; verify version compatibility and linking method"
        return "CONFLICT", "P1", "Strong copyleft dependency usually requires the project to use an identical or compatible license"
    if dep_license in WEAK_COPYLEFT:
        return "COND", "P2", "Weak copyleft; must comply with file-level copyleft / dynamic linking / modification notice rules"
    if dep_license in PERMISSIVE:
        return "OK", "P3", "Permissive license; distribution must retain its LICENSE and copyright notice"
    if dep_license == "UNLICENSED":
        return "CONFLICT", "P1", "Dependency is proprietary; confirm redistribution permission before an open-source release"
    return "UNKNOWN", "P2", "License not in the verdict matrix; requires manual review"


def audit(root: Path) -> dict:
    project = detect_project_license(root)
    deps = collect_npm(root) + collect_python(root) + collect_go(root) + collect_rust(root)
    seen = set()
    unique = []
    for dep in deps:
        key = (dep["name"], dep["type"])
        if key not in seen:
            seen.add(key)
            unique.append(dep)
    conflicts = []
    unknown = []
    sbom = []
    for dep in unique:
        verdict, severity, reason = judge(project["spdx"], dep["license"])
        dep["verdict"] = verdict
        dep["severity"] = severity
        dep["reason"] = reason
        sbom.append({"name": dep["name"], "version": dep["version"],
                     "license": dep["license"], "type": dep["type"]})
        if verdict == "UNKNOWN":
            unknown.append(dep["name"])
        if verdict in {"CONFLICT", "COND", "UNKNOWN"}:
            conflicts.append({"dependency": dep["name"], "license": dep["license"],
                              "level": severity, "verdict": verdict, "reason": reason})

    if project["spdx"] == "UNKNOWN" or not project["license_file_present"]:
        final = "FAIL"
    elif any(c["level"] == "P1" for c in conflicts):
        final = "FAIL"
    elif unknown or any(c["level"] == "P2" for c in conflicts):
        final = "INCONCLUSIVE" if unknown else "CONDITIONAL"
    elif not project["consistent"]:
        final = "CONDITIONAL"
    else:
        final = "PASS"

    return {"project": str(root), "project_license": project,
            "dependencies": unique, "conflicts": conflicts, "unknown": unknown,
            "sbom": sbom, "verdict": final,
            "disclaimer": "Engineering-level compliance screen, not legal advice; P0/P1 must be confirmed by the project owner or legal counsel"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()
    root = Path(args.directory).expanduser().resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 2
    result = audit(root)
    if args.json_path:
        Path(args.json_path).expanduser().resolve().write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[license-audit] {root}")
    print(f"project license: {result['project_license']['spdx']} "
          f"(consistent={result['project_license']['consistent']})")
    print(f"dependencies: {len(result['dependencies'])} "
          f"(runtime={sum(1 for d in result['dependencies'] if d['type'] == 'runtime')}, "
          f"dev={sum(1 for d in result['dependencies'] if d['type'] == 'dev')})")
    for conflict in result["conflicts"]:
        print(f"  [{conflict['level']}] {conflict['verdict']} {conflict['dependency']} "
              f"({conflict['license']}): {conflict['reason']}")
    print(f"VERDICT: {result['verdict']}")
    return 1 if result["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
