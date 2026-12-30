# Plugin Quality Framework: Sources, Mapping, and Dimension Definitions

## 1. Source Hierarchy (Ordered by Trustworthiness)

### 1.1 First Priority: Host Behavior and Host Documentation

- Actual semantics of `plugin_manager`: `install_bundle` installs and selects a package; `list_plugins` returns a row's `enabled` and `fiberPhase`; `overridden` means a higher-priority layer won; `restart-required` means the change has not taken effect; unsatisfied `engines.dsh` causes installation to be rejected.
- In-host package documentation (distributed with `@deepseek-ai/dsh-agent-preset`): `cordis-plugin-development` (bundle manifest, Host export shapes, Client manifest, installation semantics), `editing-cordis-compositions` (preset declaration format), `cordis-composition-reference` (patch dialect and installable package manifest).
- Local sources of truth: `dsh --help`, `dsh --profile <p> --dump-config`, `Config.listConfigs` (returns `packageDir`, from which in-package README and `lib/types` can be read).

Conclusion: **the host is the final arbiter of fields and commands, not any website.**

### 1.2 Second Priority: Community Standard "DSH Plugin Standard"

Source: `github.com/lanbaolu/dsh-plugin-standard` (STANDARD.md), with companion checker `npx dsh-plugin-standard`.
Currently v2.x (v2.2.1) — cite as v2.x, do not pin to a minor version. RFC 2119 semantics: MUST violations must not be published/assembled; unmet SHOULD items require a written explanation; security redlines require immediate isolation and rollback.

Five principles (and their correspondence with this framework):

- P1 Minimal runtime surface: declare a client only when a browser UI is needed; build a bundle only when runtime capabilities are needed; use a preset for prompt/tool-surface/assembly-only changes → maps to Q1/Q4.
- P2 Single source of truth: package name, patch name, client id, and README install command agree → maps to Q2.
- P3 Cleanable lifecycle: route/listener/timer/watcher/DOM/root/child processes belong to `ctx.effect` → maps to Q3.
- P4 Deny by default / minimal exposure: loopback + Host + Origin, body size limit, no error passthrough, authentication + confirmation + rollback for high privileges → maps to Q4.
- P5 Verifiable and publishable: typecheck/build/test/verify/pack complete, artifacts agree with `files` → maps to Q6.

Usage: run `npx dsh-plugin-standard` first (upstream, covering automatically decidable items), then use this skill's scripts to fill its gaps (engine compatibility fields, patch op shape, icon constraints, client inject vs peer consistency, `files` coverage). When the two conflict, host behavior wins.

### 1.3 Third Priority: Listings and Grading (Discovery Layer, Not Certification)

- dsh.plus listing criteria: original and valuable, genuinely usable, complete documentation, relevant to the DSH ecosystem; implicitly requires a repository license. Real install command example: `dsh plugin --profile web add <pkg>`.
- dshub grading check: L1 metadata (GitHub/npm metadata, install manifest, license, activity, 0–100 points, 60 to pass); L2 build verification and L3 runtime testing are listed as planned. Bands: 90+ excellent / 80–89 good / 60–79 pass / <60 fail.
- dsh-plugin.org: manually annotated compatibility status (verified / unconfirmed), target version (site field `dshTarget`), and repository activity. **`dshTarget` is a site field, not a manifest contract**; compatibility in the manifest can only be expressed via `engines.dsh` (kernel install gate) and `peerDependencies` version windows.
- awesome-dsh-plugin submission review: CI formal checks (`dsh-plugin` topic, `dsh.bundle` declaration, ≤3 entries per PR, field format) + human reading (whether description matches code, whether genuinely usable, whether duplicate, whether source shows anomalies).

### 1.4 Cross-Platform Reference: VS Code Marketplace

Extensions share the host's privileges: they can read files, make requests, and spawn processes. Market-side protections: malware scanning, sandbox dynamic detection, publisher domain verification, anomalous usage monitoring, name-squatting protection, block lists, signature verification, and secret scanning at packaging time.
Transferable criteria: traceable publisher/provenance, installing means executing code, no secrets in the package, version signature and provenance, user-side signals (Issues/license/activity). Non-transferable parts: VS Code's `engines.vscode` and manifest fields cannot be applied to DSH.

## 2. Axioms (Must Be Accepted Before Review)

1. **The install unit is the bundle.** A preset is not an independent package form; it is a single `@deepseek-ai/dsh-agent-preset` declaration row inside the patch; a client UI is an optional client surface of a bundle. Therefore "no `dsh.bundle.patch`" always means not installable, regardless of content form.
2. **A patch is a list of ops, not an insertion list.** `insert: [rows]` appends; an op with `id` and no `insert` overrides the row with the same id (`config` is replaced wholesale); a non-insert op without `id` is warned and skipped — this is the most common cause of "installed but had no effect."
3. **Compatibility is determined solely by `engines.dsh` and peer version windows.** Site annotations, README descriptions, and `dshTarget` play no part in the install decision.
4. **Display metadata does not activate a plugin.** `meta.title`/`meta.description` in `locale/<lang>.json` and top-level `icon` affect only cards and detail pages; missing fields fall back to `package.json` name/description.
5. **Static checks are not a verdict.** Authentication, lifecycle cleanup, persistence atomicity, concurrency, XSS, and real rendering require manual or live testing.

## 3. Four-Dimension Mapping Table

| This Framework Dimension | Host Behavior | Standard v2.x | dsh.plus | dshub | dsh-plugin.org | awesome-dsh | VS Code |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S Security & Permissions | Installing executes code; icon path constraints; `!!js` only in config/disabled | P4, 3.3, 3.6, 3.7, §9 | — | — | compatibility status | abnormal source behavior | malware scan / dynamic detection / secret scan / signature |
| A Architecture & Contracts | `dsh.bundle.patch`, patch op shape, `engines.dsh`, `dsh.client`, `dsh.manifestVersion` | P1/P2, 2.x, 7.x | relevant to DSH ecosystem | `dsh.bundle` manifest | `dshTarget` (display) | `dsh.bundle` declaration; dependencies point to original authors | engines, manifest categories |
| F Functionality & Lifecycle | export shape, `ctx.effect`, row disappears after uninstall, HMR and restart semantics | P3, 3.2, 3.4, 3.5, 4.2, 5.x, 6.x | genuinely usable | L2/L3 build and runtime tests | — | genuinely usable code; install testing | sandbox execution, block lists |
| E Ecosystem & Evidence | in-package README/LICENSE, `files` matches artifacts | 6.x, 8.x, Appendix B | original, docs, license | L1 metadata 0–100 | activity, traceable provenance | truthful description, topic, repo age | README/LICENSE/CHANGELOG/SUPPORT |

## 4. Integration Principles

1. Security redlines take priority: any P0 hit in S terminates the review; no compensation from other dimensions.
2. Contract consistency is a prerequisite for installation: missing bundle patch, patch op without target, and name drift are all treated as not installable.
3. Compatibility declarations must be executable: missing `engines.dsh` is SHOULD in dev mode and escalates to MUST in release mode.
4. Static checks plus live testing: missing either lowers the score; a dimension without evidence is capped at 3.
5. Community curation is not official certification.
6. Scores are not absolute verdicts: results depend on form, target version, evaluation set, runtime environment, and review mode.
