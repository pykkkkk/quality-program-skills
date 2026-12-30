---
name: quality-open-source
version: 1.0.0
metadata:
  version: "1.0.0"
  updated: "2026-12-30"
description: Before uploading a local project to GitHub, organize the directory, conduct an open-source audit, filter out private information, development-process discussions, conversation logs and future plans, review the project's license and dependency license compatibility, check how discoverable and AI-citable the repository is (repository name, About, Topics, README structure, llms.txt), perform local git add/commit, and generate PowerShell instructions that leave only git push for the user. Use when the user asks to tidy a project for open-sourcing, run an open-source audit, audit licenses, check discoverability / GitHub SEO / About and Topics optimization, inspect a repository before uploading to GitHub, filter private information, generate git/PowerShell instructions, or 'do all the local work and leave only the push'. This skill does not execute git push.
---

# Open Source Check — Pre-Release Audit and Upload Preparation

## Overview

Turn an "in-development project directory" into "publishable repository content": copy the releasable files, filter out content that must not be made public, run static audits, and provide executable PowerShell instructions.

**Hard boundary**: Do not execute `git push`. Local `git add` / `git commit` are permitted preparatory steps, performed only when the user explicitly asks to "do all the local work" and "I will push directly"; by default, provide instructions only. Even when performing local commits on the user's behalf, never push on their behalf. **Scope boundary**: This skill covers open-source release conventions, license compliance, privacy protection, release-directory cleanliness, and metadata discoverability; it does not evaluate community listing, marketplace ranking, or third-party scores, and does not use community scores to decide whether to release.

**Default mode vs. assisted mode**:
- Default: Step 4 generates a complete PowerShell instruction block; the user runs add / commit / push themselves.
- Assisted mode: when the user explicitly says "do all the local work, I will push directly", perform Step 4A to complete local add + commit, then give only a single `git push origin <branch>` command.

## Workflow

### Step 1 — Confirm Release Scope

Confirm three things with the user (ask if missing; do not guess):
1. Source directory: absolute path of the local folder to be released;
2. Repository information: GitHub username and repository name (for the `origin` URL);
3. Default branch: `main` or `master`.

Identify and exclude the following content from the release directory:
- Version control and platform data: `.git/`, `.workbuddy/`, `.vscode/`, `.idea/`;
- Python/Node artifacts: `__pycache__/`, `*.py[cod]`, `node_modules/`, `*.egg-info/`;
- Runtime artifacts and secrets: `.env*`, `*.bak.*`, cache directories, runtime output directories;
- Development-process documents: design drafts, research notes, evaluation records, meeting/conversation excerpts, to-do lists and future plans;
- Personal information: local absolute paths, usernames, email addresses, screenshot/clipboard files.

### Step 2 — Generate the Release Directory

By default, publish to `<source-dir>/dist/<repo-name>/`, **copying rather than moving** the original files.

If the source directory already has a directly publishable structure (for example, a skill root containing `SKILL.md`), copy only that structure and the necessary documentation; do not bring in parent-level development documents.

Add the following two files if missing:
- `README.md`: purpose, installation, usage, structure, limitations, license; the H1 contains core keywords, the first paragraph clearly states who it is for / what it does / what outcome it delivers, plus a facts block (tech stack, dependencies, platform, license, version); contains no future plans, internal discussions, or personal information;
- `.gitignore`: at minimum covers `__pycache__/`, `*.py[cod]`, runtime caches, `.env*`, backup files.

Remove or rewrite the following traces in source files:
- Personal paths (`C:/Users/...`, `D:/...`), account names, email addresses;
- Dated version logs, development status, and development jargon such as "pilot / skeleton / smoke / current environment / installed";
- CHANGELOG version headings written as `unreleased` / `not published` / `local, not published` (must be replaced with a formal version number and date after tagging);
- CHANGELOG that does not follow the release-notes structure (heading + one-line overview + Added / Fixed / Verified), see `references/changelog-format.md`;
- README badges, install commands, or version references that still point to an older version;
- A `platform` badge in the README;
- References to internal documents (`DESIGN.md`, `RESEARCH.md`, and other unpublished files);
- TODO / future plans / reserved-interface descriptions.

### Step 2.7 — License Audit (Mandatory Standalone Step)

Check whether the project's own license is reasonable and whether it conflicts with the licenses of the dependencies used. Full rules are in `references/license-audit.md`.

1. Run the audit script:
   ```powershell
   python scripts/license_audit.py <release-dir> --json <release-dir>\license-audit.json
   ```
2. The script automatically performs:
   - Project license identification: consistency across the LICENSE file, package.json, pyproject.toml, and the README License section;
   - Dependency discovery: Node (package.json + lockfile), Python (requirements/pyproject), Go (go.mod), Rust (Cargo.toml);
   - Compatibility assessment: permissive / strong copyleft / weak copyleft / source-available matrix;
   - Output of an SBOM inventory and a PASS / CONDITIONAL / FAIL / INCONCLUSIVE verdict.
3. Handling verdicts:
   - **FAIL** (missing license, or an MIT project depending on GPL/AGPL or other strong copyleft): return to Step 2 to adjust the project license or replace the dependency; do not proceed to the commit step; P1 conflicts must be confirmed by the project owner or legal counsel.
   - **CONDITIONAL** (weak copyleft or notice-retention requirements): list the conditions in the report and release only after confirming that third-party LICENSE notices can be retained in the distribution.
   - **INCONCLUSIVE** (UNKNOWN dependencies present): do not infer safety; inspect the upstream LICENSE and rerun.
   - **PASS**: write the report and retain `license-audit.json` as evidence.
4. If third-party dependencies exist, retain `LICENSES/` or `THIRD_PARTY_NOTICES.md` in the release directory, listing dependency names, versions, licenses, and copyright notices.
5. State explicitly that this is an engineering-level screen, not legal advice.

### Step 2.8 — Academic Integrity, Sources, and Acknowledgements (Mandatory Standalone Step)

If the project uses ideas, algorithms, formulas, metrics, or experimental methods from papers, textbooks, or reports, verifiable references must be provided. If it uses third-party packages, plugins, services, datasets, or code snippets, then in addition to license compliance, state what was used, its version, purpose, and official link. Full checklist in `references/academic-integrity.md`.

1. **Academic citations**: author, title, venue, year, DOI/stable URL; state where it is used and whether it is "directly adopted / adapted / inspired only"; explain any changes made to adapted formulas.
2. **Prohibited**: fabricating citations or DOIs; substituting "see paper X" for a complete citation; presenting paper formulas as original work; citing unrelated sources.
3. **Software and code acknowledgements**: name, version, license, official repository link, purpose; copied code snippets must retain their copyright header and source attribution.
4. **Deliverable files**: provide `REFERENCES.md` or `docs/REFERENCES.md` when academic sources exist; provide `THIRD_PARTY_NOTICES.md` when third-party dependencies exist, and add an acknowledgement entry in the README or `ACKNOWLEDGEMENTS.md`.
5. **Verification**: open each DOI/arXiv/repository page and check title, authors, year, version, and purpose; unverified items must not be marked as "verified".
6. **Severity**: uncited paper ideas/formulas, copied code with removed copyright headers, and fabricated citations are P0; unverifiable citations and unacknowledged third-party packages are P1.

### Step 2.9 — Discoverability (Mandatory Standalone Step)

Publishing does not mean being findable or correctly cited by AI. This step checks the repository name, About, Topics, README structure, and `llms.txt`; full rules, positive/negative examples, and thresholds are in `references/discoverability.md`.

1. Run the audit script (local files + remote metadata):
   ```powershell
   python scripts/discoverability_audit.py <release-dir> --repo <owner>/<repo> --json <release-dir>\discoverability.json
   ```
   If the repository has not been pushed and remote metadata is unavailable, use `--local-only` to check only the README and `llms.txt`, and state in the report that About/Topics were not checked.
2. Script checks: README presence and H1, first-paragraph length, H2 count and categories, facts-block entries, `llms.txt` structure, repository-name shape; when `--repo` is given, also About length and leading keywords, Topics count, and Website.
3. Manual check (not readable by the script; must not be marked "verified"): Settings → Social preview has a 1280×640 image.
4. Verdicts and handling:
   - **FAIL (P0)**: no README, README without H1, empty About, placeholder repository name such as `my-project` → fix before committing.
   - **CONDITIONAL (P1)**: no keywords in the first 60 characters of About, About longer than 350 characters, fewer than 6 or more than 10 Topics, no recognizable H2, missing facts block → fix; if the user explicitly accepts, record the reason and proceed.
   - **PASS**: P2 (`llms.txt`, Website, Social preview, overly long H1/first paragraph) only produces recommendations and does not block release.
5. Use the promise formula for About: `<core keyword> for <target users> to <outcome>. <differentiation signal>.`, put keywords within the first 60 characters, and keep total length around 120 characters.
6. The README must include a **facts block** (table or list: tech stack, dependencies, platform, license, version) — this is the part most often cited by AI; immediately after the H1, state positioning in natural language rather than starting with a wall of badges.
7. Prohibited: fabricated keywords, stuffing unrelated topics, treating `llms.txt` as a promotional page, describing unimplemented features in About.

### Step 3 — Static Audit

Run the scan script to check for residual traces:

```powershell
python scripts/audit_release.py <release-dir>
```

The script reports matches by category: Privacy & Identity, Development Process & Conversations, Future Plans, Release Status (`unreleased` / not published), Version Consistency (README vs. package version), Release Notes Structure (Added/Fixed/Verified), and Secrets & Artifacts. On any match, return to Step 2 to clean up until the output is `NO_SENSITIVE_MATCHES` or the user explicitly accepts the remaining items.

Also validate, where applicable:

```powershell
python -m py_compile <release-dir>\scripts\*.py
python <release-dir>\skills\quality-skill-maker\scripts\validate_skill.py <release-dir>\skills\<skill-name>
```

The second command uses the Skill structure validation script bundled in this package; it is only for skill-type projects and does not depend on any host-private scripts; run it on each directory under `skills/` one by one.

### Step 4A — Perform Local Commit on the User's Behalf (Assisted Mode Only)

When the user explicitly asks to "do all the local work, I will push directly":

1. Confirm that the git identity and remote in the release directory are correct:
   ```powershell
   git config user.name
   git config user.email
   git remote -v
   ```
   If the identity is missing, ask the user for the name/email to use; do not guess.
2. Stage only the reviewed files; avoid `git add .` pulling in unreviewed content:
   ```powershell
   git add <explicit file list>
   git status
   ```
3. Commit with a message matching the change type (`docs:` for documentation, `feat:` for features, `fix:` for fixes):
   ```powershell
   git commit -m "docs: update README and add references"
   ```
4. Verify status: the working tree must be clean and show `ahead N`:
   ```powershell
   git log --oneline -3
   git status -sb
   ```
5. Give the user only one command: `git push origin <branch>`. Explain that add/commit is already complete locally and they do not need to run those steps.

If committing fails because of a missing identity, do not retry repeatedly; ask the user for identity details and then commit. If git reports an LF/CRLF warning, explain that it is a line-ending notice and can be ignored.

### Step 5 — Generate PowerShell Instructions (Default Mode)

Generate the complete instruction block according to `references/powershell-template.md` and hand it to the user to execute. **Do not execute it yourself.**

Must include: `git init`, `git add .`, `git status`, `git commit`, `git remote add origin`, `git pull origin <branch> --allow-unrelated-histories --no-edit`, `git branch -M <branch>`, `git push -u origin <branch>`, plus a snippet for handling LICENSE merge conflicts.

### Step 6 — Report

Output: absolute path of the release directory, categories of filtered-out content, audit results, license audit verdict and conflict list, number of academic sources and verification results, location of third-party package/plugin acknowledgements, discoverability verdict (PASS/CONDITIONAL/FAIL, P0/P1 items to fix, manual Social preview confirmation result), whether the current run is in default mode or assisted mode, and the PowerShell instruction block. Explicitly state that **git push was not executed**.

## Resources

### references/
- `sensitive-patterns.md` — checklist of sensitive information and development traces
- `powershell-template.md` — PowerShell upload instruction template
- `release-checklist.md` — item-by-item pre-release checklist
- `changelog-format.md` — release-notes structure and version consistency rules
- `license-audit.md` — license reasonableness and dependency compatibility rules, verdict matrix, discovery methods
- `academic-integrity.md` — academic citations, third-party acknowledgements, and IP checks
- `discoverability.md` — discoverability rules: repository name, About promise formula, Topics values, README structure, facts block, `llms.txt`, Social preview, with positive/negative examples and P0/P1/P2 verdicts

### scripts/
- `audit_release.py` — scans the release directory for sensitive patterns and outputs a report
- `license_audit.py` — audits project license and dependency license compatibility, outputs SBOM and verdict
- `discoverability_audit.py` — audits discoverability: README structure, facts block, `llms.txt`, repository-name shape; optional `--repo` checks About/Topics/Website
