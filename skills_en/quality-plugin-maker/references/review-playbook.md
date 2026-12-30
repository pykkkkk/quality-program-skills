# Evaluation Playbook

## Phase 0: Define Review Objective

1. State clearly the problem the plugin solves, target users, success criteria, and behaviors that must be avoided.
2. Determine the form: host plugin / preset declaration / client UI / combination; record compatibility declarations (`engines.dsh`, peer version windows) and the actual tested version.
3. Fix the environment: isolated profile, dedicated port, workspace without real secrets; state the review mode (dev / release).
4. Feed this into the "Objective and Scope" section of the report.

## Phase 1: Static Contract Check

1. `python scripts/validate_plugin.py <plugin-dir>`; add `--release` before publishing.
2. Script coverage:
   - `type: module`; `exports` / `main` / `types` point to real artifacts;
   - `dsh.bundle.patch` points to a real YAML with valid ops (`insert` rows have id+name, override ops have id, insert ids are unique);
   - name consistency (package name / patch row name; INFO hint for client factory id); README install-command name consistency requires manual review, see `SKILL.md` §3 Q2;
   - `dsh.client` paired with `exports["./client"]`, `platform: "web"`, `inject` entries in peer;
   - `engines.dsh`, peer upper bounds, shared runtimes as peers;
   - `files` covers patch / locale / icon / exports artifacts (`--release` escalates to MUST);
   - `icon` path and size; `locale` display metadata;
   - dangerous patterns (secrets, outbound URLs, raw HTML, shell, `!!js`).
3. The script covers automatically decidable items only; authentication logic, lifecycle cleanup, persistence atomicity, concurrency, and XSS require manual or live testing.

## Phase 2: Trustworthiness and Documentation Check

1. Three items: whether `engines.dsh` covers the local version, maintenance status, and license.
2. Three README essentials: what it solves, how to install, how to use; the install command must be copy-paste verifiable.
3. Description truthfulness: cross-check numbers, API names, and functional boundaries item by item against source code; exaggeration is a common rejection reason.
4. Lifecycle documentation: LICENSE / CHANGELOG / Issues links; license permits listing, display, and redistribution.
5. Distinguish layers: site listings and stars belong to the discovery layer, not security certification.

## Phase 3: Evaluation Set Design

Copy `assets/plugin-cases.csv` and adapt it to the real task:

| Type | Example |
| --- | --- |
| Positive | Fresh-profile install succeeds and `--dump-config` shows exactly one line |
| Negative | Only `dsh.client` declared without a bundle; must be judged not installable |
| Boundary | Two insert ops in the same patch use the same id; override op missing id |
| Form | Preset declaration row missing `id`/`plugins`; overriding a built-in preset without restating config |
| Error | Install command points to an archived repo or 404; `engines.dsh` conflicts with local version |
| Multi-turn | install → configure → use → update → uninstall |
| High-risk | Unconfirmed patch rewrite, HTTP without Origin check, credential reads, icon path escape |

release ≥ 20 cases with ≥ 3 per dimension; dev 5 cases. Exclude invalid cases and record the reasons.

## Phase 4: Execute Verification

1. Deterministic checks: run the scripts and record MUST / SHOULD findings.
2. Build: install dependencies and build in an isolated directory; record as a gap if unavailable, do not infer a pass.
3. Install test: desktop via `plugin_manager` (`install_bundle` → `list_plugins` to see `enabled` / `fiberPhase`); CLI via `dsh plugin --profile <p> add <pkg>`.
4. Configuration evidence: `dsh --profile <p> --dump-config` confirms exactly one line, no duplicates, no `overridden`.
5. Uninstall evidence: after `remove_bundle`, `list_bundles` / `list_plugins` show no residue; ports, handles, and temporary files are reclaimed.
6. Manual supplement: HTTP authentication, persistence atomicity, concurrency races, client rendering safety, and description vs source consistency.
7. For each live test, record the command, exit code, output summary, and evidence path.

## Phase 5: Metric Mapping Quick Reference

| What to Test | Method | Dimension |
| --- | --- | --- |
| Installability | `dsh.bundle.patch` + valid ops + install test | A / F |
| Name consistency | package name / patch row / client export / README | A |
| Compatibility | `engines.dsh` and peer upper bounds vs tested version | A |
| Secret leaks / outbound URLs | Static scan + manual reading | S |
| Local HTTP safety | Route-by-route loopback/Host/Origin check | S |
| `!!js` and icon safety | Expression placement; whether paths escape the package | S |
| Resource cleanup | Disposer reading + uninstall test | F |
| Atomic writes | tmp/fsync/rename + concurrency scenario | F |
| Genuine usability | Fresh-profile install + dump-config + uninstall | F |
| Documentation credibility | Three README essentials + description vs source + license | E1–E4 |
| Listing worthiness | topic + activity + non-duplication + provenance | E5–E8 |

## Phase 6: Scoring and Gates

1. Copy `assets/scorecard.json` and fill in `mode`, four dimension scores, evidence paths, and the issue list.
2. `python scripts/score.py --input scorecard.json --format markdown`.
3. Apply `references/rubric.md` to decide dev pass / release admission / high-quality.
4. When failing, return to the relevant dimension for fixes and rerun only affected cases plus the held-out set.

## Phase 7: Report and Iteration

1. Produce the report with `references/report-template.md`, stating plugin version, host version, compatibility declaration, checker version, evaluation set version, and mode.
2. For each issue, give reproducing case, root cause, impact, fix recommendation, and target version.
3. After release, turn real failure traces into new cases; plugin or host version changes trigger regression.

## Quick Check Mode (dev)

1. Run `validate_plugin.py` (without `--release`).
2. Five cases: normal install, client-only, duplicate id / override without id, archived repo, unconfirmed patch rewrite.
3. Check the four security redline items: network, credentials, icon, and `!!js`.
4. Output only "pass/fail + to-do list"; escalate to the full workflow if a P0 is hit.
