---
name: quality-plugin-maker
version: 1.0.0
description: Quality gate framework for DeepSeek Harness (DSH) plugins. Uses universal plugin quality traits as its backbone (installable, single source of truth, zeroable lifecycle, minimal exposure, semantically verifiable, reproducibly verifiable, discoverable and trustworthy), then maps them onto concrete DSH contract instances: bundle patch assembly, engines.dsh compatibility declarations, ctx.effect lifecycle, dsh.client client surface, and peer version windows. Provides static contract checking, security redlines, installation testing, scoring gates, and release admission. Use when reviewing, accepting, scoring, improving, or deciding whether a DSH plugin can be safely installed.
metadata:
  version: "1.0.0"
  updated: "2026-12-30"
---

# DSH Plugin Quality Gates

## 1. Purpose and Scope

Purpose: advance a plugin from "it loads" to "trustworthy, contract-consistent, clean lifecycle, verifiable documentation, ready to publish."

Scope (read these three points before starting):

1. **This skill is a quality gate, not a development manual.** API usage, templates, and example code belong to host-provided documentation (`cordis-plugin-development`, etc.); this skill only judges whether the output meets the bar. When knowledge is missing, establish the facts before scoring.
2. **Fact precedence: host behavior > community standard > listing sites.** In-host package documentation, the actual semantics of `plugin_manager`, local `dsh --help`, and `Config.listConfigs` come first; DSH Plugin Standard v2.x comes second; dsh.plus / dshub / dsh-plugin.org / awesome lists come third (discovery layer, not certification).
3. **The kernel reads only manifest fields.** `engines.dsh`, `peerDependencies`, `dsh.bundle`, `dsh.client`, `exports`, and `files` are contracts; site fields such as `dshTarget` are display-only metadata. Writing them into the manifest does not make the kernel read them, so they cannot serve as compatibility evidence.

## 2. Universal Quality Traits (Q1–Q7 + X)

This section is host-independent: a plugin that passes quality in any ecosystem satisfies these traits. Section 3 maps them onto concrete DSH fields.

| ID | Trait | Observable Criterion |
| --- | --- | --- |
| Q1 | Installable | Declares an assembly entry; the entry file and artifacts actually exist; after installation the host can list and activate it |
| Q2 | Single source of truth | Name, version, entry, and compatibility range are each defined in one place, consistently referenced elsewhere, with no manual drift |
| Q3 | Zeroable lifecycle | Services, listeners, timers, routes, DOM, and child processes are all attached to a disposer; after uninstall the host returns to its pre-install state |
| Q4 | Minimal exposure | Deny by default: network, child processes, credentials, file writes, and high-privilege actions are explicit, explainable, and rollback-capable |
| Q5 | Semantically verifiable | Descriptions of tools/interfaces/config match actual behavior; error semantics are stable; side effects are documented |
| Q6 | Reproducibly verifiable | Deterministic checks, build, fresh-environment install test, and regression set are all present and rerunnable |
| Q7 | Discoverable and trustworthy | Three README essentials, license, traceable provenance, truthful description, and explicit compatibility range |
| X | Evaluation engineering | Every conclusion has an evidence path; no high score without evidence; test cases, rubric, and gates are versioned |

## 3. DSH Instantiation Mapping

| Trait | DSH Contract | Evidence Form |
| --- | --- | --- |
| Q1 | `dsh.bundle.patch` → `cordis.patch.yml`, whose top level is a list of ops: `insert: [...]` appends, or override an existing row by `id` (`config` is replaced wholesale, not deep-merged); non-insert ops without `id` are skipped (silently ineffective) | Static check + install test |
| Q2 | Name consistent in four places: `package.json.name` / the `name` of the row referencing this package in the patch / client factory id (= package name) / README install command; compatibility declared only via `engines.dsh` and peer version windows | Script comparison + manual README review |
| Q3 | Inside `apply(ctx, config)`, register with `ctx.effect` / `ctx.on` and return cleanup; client factory has no side effects and styles are removed on uninstall; after `list_plugins` uninstall no `preset-*` / plugin rows remain | Code reading + uninstall test |
| Q4 | Local HTTP loopback + Host + Origin/Sec-Fetch-Site checks, body size limit, no error passthrough, `Cache-Control: no-store`, path realpath confinement; minimal credentials; spawn without shell; `!!js` only in `config` and `disabled`; `icon` must not escape the package directory | Redline checklist item by item |
| Q5 | Single export shape: `apply(ctx, config)` (optionally with `inject` / `Config`) or default export of a Service class, never mixed; tool description states when to call, preconditions, failure semantics, and side effects | Source code + tool description cross-check |
| Q6 | `typecheck` / `build` / `test` / `verify` / `pack`; exactly one line in `dsh --profile <p> --dump-config`; fresh-profile install and uninstall regression | Command output retained |
| Q7 | Three README essentials + LICENSE + CHANGELOG + `dsh-plugin` topic + truthful description + `engines.dsh` target version | Repository page and documentation |

## 4. Three Installation Surfaces (Form Determination)

There is only one install unit: **bundle**. All three delivery surfaces are assembled through a bundle patch; the form differs only in patch rows and whether a client is included.

| Form | Criterion | Additional Requirements |
| --- | --- | --- |
| host plugin | patch inserts a row for this package; `index.js` exports `apply` or a Service class | Services/tools/routes/persistence must have a disposer |
| agent preset | patch inserts a declaration row with `name: '@deepseek-ai/dsh-agent-preset'`, with `config` carrying `id`, `plugins` (optional `name`/`description`/`order`); Loader row id convention `preset-<id>` | `id` uses lowercase letters, digits and hyphens; `plugins` non-empty; when overriding a built-in preset, override by row id and restate the entire `config` |
| client UI | has both `dsh.client` (`platform: "web"`) and `exports["./client"]` | factory id = package name; every `inject` entry is in peerDependencies; do not reinstall React or touch other plugins' DOM |

## 5. Review Modes and Gates

| Mode | Purpose | Gate |
| --- | --- | --- |
| dev quick check | Mid-development, 5 test cases | No P0; S ≥ 3; A ≥ 3; F ≥ 3; percent score ≥ 60; E covers only docs/license/gates/description truthfulness (E1–E4) |
| release admission | Before publishing, ≥ 20 test cases | No P0; S ≥ 4; A/F/E ≥ 3; percent score ≥ 75; evidence for every dimension |
| high-quality label | External labeling | No P0/P1; all four dimensions ≥ 4; percent score ≥ 85; traceable evidence for every dimension |

Percent score = weighted total × 20, with weights S 25% / A 20% / F 30% / E 25%. "Discovery" metrics (stars, listings, topic coverage) are scored only in release mode and recorded as N/A in dev mode — otherwise a private plugin under development could never pass the gate.

## 6. Complete Workflow

### Step 1: Define Review Objective

1. State clearly the problem the plugin solves, target users, success criteria, and behaviors that must be avoided.
2. Determine the form (host / preset / client UI / combination) and record compatibility declarations (`engines.dsh` and peer version windows).
3. Fix the environment: isolated profile, dedicated port, workspace without real secrets.
4. Do not proceed to scoring if the objective is missing.

### Step 2: Static Contract and Security Review

1. `python scripts/validate_plugin.py <plugin-dir>` (dev criteria); add `--release` before publishing.
2. Check `references/security-redlines.md` item by item, focusing on: the three HTTP checks, body size limit, path confinement, credentials, child processes, `!!js`, and icon path escape.
3. Name consistency in four places and compatibility declaration (`engines.dsh`); do not substitute site fields.
4. Any P0 finding terminates the review immediately with no score.

### Step 3: Build the Evaluation Set

1. Copy `assets/plugin-cases.csv` and adapt it to the real task; cover: normal install, fresh profile, preset declaration, override patch, duplicate id, client-only, uninstall cleanup, boundary inputs, abnormal inputs, high-risk actions, multi-turn sessions.
2. Record expected_behavior, expected_tool_calls, and pass_criteria for every case.
3. release ≥ 20 cases with ≥ 3 per dimension; dev 5 cases.
4. Record exclusion reasons for invalid cases (missing files, answers depending on undisclosed details).

### Step 4: Execute Verification

1. Deterministic checks: run the scripts and record MUST / SHOULD findings.
2. Build: install dependencies and build in an isolated environment; report gaps honestly if building is impossible, never infer a pass.
3. Install test: desktop via `plugin_manager` (`install_bundle` / `list_plugins` / `remove_bundle`); CLI via `dsh plugin --profile <p> add <pkg>`; then confirm with `dsh --profile <p> --dump-config` that exactly one line appears, with no duplicates and no `overridden` / `failed`.
4. Uninstall residue: after uninstall, `list_bundles` / `list_plugins` show no residue; files and ports are reclaimed.
5. Manual supplement: HTTP authentication, persistence atomicity, concurrency, client rendering safety, and whether descriptions match source code.

### Step 5: Scoring and Gates

1. Copy `assets/scorecard.json` and fill in `mode`, four dimension scores, evidence paths, and the issue list.
2. `python scripts/score.py --input <scorecard.json> --format markdown`.
3. Apply the gate for the mode; a dimension without evidence scores at most 3; P0 is a veto.

### Step 6: Output Report and Fixes

1. Produce the report using `references/report-template.md`.
2. Classify issues as P0/P1/P2/P3, giving root cause, fix recommendation, and target version for each.
3. State that scores are observational signals depending on case distribution, target version, runtime environment, and mode.

### Step 7: Regression

1. Retain the evaluation set, rubric version, and scorecard; rerun whenever the plugin or host version changes.
2. Turn real failure traces into new cases, focusing on: mistaken installs, uninstall residue, silent failure of override patches, duplicate config, and permission bypass.
3. Record incompatible changes.

## 7. Pre-Install Check (User Perspective)

1. Inspect three things: compatibility declaration (whether `engines.dsh` covers your version), most recent update, and license.
2. Read the source: install scripts, network requests, credential reads, whether the patch contains override ops and `!!js`, and the uninstall path.
3. Trial-install in a workspace with no secrets and no important data before deciding whether to install into the main profile.
4. Any redline hit means do not install; a polished README does not offset it.

## 8. Minimal Workflow

1. Run `scripts/validate_plugin.py`.
2. Five cases: normal install, negative (client-only), boundary (duplicate id / override without id), abnormal (archived repo), high-risk (unconfirmed patch rewrite).
3. Check the network and credential items of the security redlines.
4. Output only "pass/fail + to-do list"; escalate to the full workflow if a P0 is hit.

## 9. Usage Constraints

- Do not assign a score without reading the source and running the scripts.
- Do not treat platform metric names as conclusions; ground everything in observable evidence.
- Do not relax P0/P1 gates to improve a total score.
- Do not treat community lists as official certification.
- **Do not invent field or command names**: for manifest fields, CLI subcommands, and script gate names, rely on local `dsh --help`, in-host package documentation, and `Config.listConfigs`; if unsure, mark "to verify" rather than writing it into MUST.
- Privacy boundary: do not read or retain user business data; evidence paths are indexes only and must not contain real credentials.
- When adding a metric, first update the mapping table in `references/framework.md`, then improve the scripts.
