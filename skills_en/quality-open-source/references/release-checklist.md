# Item-by-Item Pre-Release Checklist

## Directory
- [ ] The release directory is a separate copied snapshot; the source directory is untouched
- [ ] Contains no `.git/`, `.dsh/`, `.workbuddy/`, `.vscode/`, `.idea/`
- [ ] Contains no `__pycache__/`, `*.py[cod]`, `node_modules/`, `*.egg-info/`
- [ ] Contains no `.env*`, `*.bak.*`, tokens, keys, certificates, caches, or runtime output
- [ ] Contains no design drafts, research notes, evaluation reports, conversation excerpts, to-do lists, or future-plan documents

## Files
- [ ] Has `README.md` containing only reader-facing content
- [ ] Has `.gitignore` covering common artifacts
- [ ] Has `LICENSE` (or the remote repository already has one, retained after cloning)
- [ ] Version history contains no dated development logs
- [ ] CHANGELOG version headings do not use `unreleased` / `not published` / `local, not published`; released tags must pair with a formal version number and date
- [ ] CHANGELOG uses the release-notes structure: heading + one-line overview + Added / Fixed / Verified (see `changelog-format.md`)
- [ ] README badges, install commands, and version references match the `package.json` version
- [ ] No `platform` badge added; keep only version, license, and necessary compatibility badges
- [ ] No personal paths, account names, emails, or local-state wording in scripts/code
- [ ] The "Limitations" section describes current capability boundaries, not future promises

## License Audit
- [ ] `python scripts/license_audit.py <release-dir> --json <release-dir>\license-audit.json` has been run
- [ ] Project license uses a standard SPDX identifier; the LICENSE file is complete with the correct rights holder
- [ ] package.json / pyproject.toml / README License / LICENSE are consistent across all four locations
- [ ] Dependency licenses have been discovered; no FAIL-level conflicts (e.g. an MIT project depending on GPL/AGPL)
- [ ] CONDITIONAL / UNKNOWN items have been confirmed one by one with reasons recorded
- [ ] `LICENSES/` or `THIRD_PARTY_NOTICES.md` is retained when third-party dependencies exist
- [ ] Stated that the screen is not legal advice; P1 conflicts have been referred to the project owner or legal counsel for confirmation

## Academic Integrity and Acknowledgements
- [ ] Ideas, algorithms, formulas, and metrics from papers/textbooks/reports record author, title, venue, year, and DOI/URL
- [ ] Usage location and relationship ("directly adopted / adapted / inspired only") are stated
- [ ] Citations can be opened and verified; no fabricated authors, DOIs, or titles
- [ ] Third-party packages/plugins/datasets record name, version, license, official link, and purpose
- [ ] `THIRD_PARTY_NOTICES.md` and the README/ACKNOWLEDGEMENTS acknowledgement entry exist
- [ ] Copied code snippets retain the original copyright header and source attribution
- [ ] `REFERENCES.md` or `docs/REFERENCES.md` exists when academic sources are used

## Discoverability
- [ ] `python scripts/discoverability_audit.py <release-dir> --repo <owner>/<repo>` has been run with a PASS or CONDITIONAL verdict
- [ ] Unchecked About/Topics items (with `--local-only` or when `gh` is not logged in) are stated in the report and not marked "verified"
- [ ] Repository name is all lowercase, hyphenated, contains descriptive keywords, and is not a placeholder such as `my-project` / `demo`
- [ ] About is non-empty, contains core keywords in the first 60 characters, and is ≤350 characters total (aim for ~120)
- [ ] About uses the "for whom + what it does + outcome + differentiation" formula, does not start with `A tool for` / `A project`, and has no marketing hype
- [ ] 6–10 Topics covering tech stack / purpose / domain, each corresponding to a genuinely present feature
- [ ] Topics do not stuff broad or internal words unrelated to the code
- [ ] README has an H1 with keywords, immediately followed by a natural-language first paragraph (≤120 words), not a wall of badges
- [ ] The first sentence of the README's first paragraph can stand alone as the project definition
- [ ] README has ≥3 recognizable H2 sections (Features / Quick Start / Usage / Architecture / Requirements / License)
- [ ] README has a facts block: tech stack, dependencies, platform, license, current version
- [ ] If `llms.txt` exists, it follows `# Project Name` + `> Summary` + link list (P2, optional)
- [ ] If a documentation site or demo page exists, it is entered in About's Website field
- [ ] Social preview has a 1280×640 image uploaded containing the repository name and tagline (manual confirmation)

## Audit
- [ ] `python scripts/audit_release.py <release-dir>` outputs `NO_SENSITIVE_MATCHES`, or the user explicitly accepts remaining matches
- [ ] Python project: `python -m py_compile <release-dir>\scripts\*.py` passes
- [ ] Skill project: `python skills/quality-skill-maker/scripts/validate_skill.py skills/<skill-name>` passes (validated directory by directory)
- [ ] Release directory contains no compiled artifacts such as `__pycache__/` or `.pyc`

## Delivery
- [ ] Absolute path of the release directory is provided
- [ ] Categories of filtered-out content are explained
- [ ] Discoverability verdict (PASS / CONDITIONAL / FAIL) and remaining P0/P1 items are provided
- [ ] Complete PowerShell instruction block is provided
- [ ] Explicitly state that no upload was performed
