# Scoring Rubric and Gates

## 1. General Scale

| Score | Meaning | Decision Principle |
| --- | --- | --- |
| 0 | Blocking | Hits a security redline or is completely uninstallable; automatic veto |
| 1 | Severe defect | Core contract or functionality fails; rework required |
| 2 | Clear deficiency | Major check items unmet; only scattered evidence |
| 3 | Minimum acceptable | Key items pass with basic evidence; missing boundary verification or partial documentation |
| 4 | Good | Overwhelming majority of checks pass; traceable evidence; minor room for improvement |
| 5 | Excellent | All checks pass, including quantitative verification, isolated live testing, and versioned evidence |

General rules:

- A dimension without evidence scores at most 3; a P0 hit gives its dimension 0 and terminates the review; a P1 hit caps its dimension at 3.
- Weighted total = S×0.25 + A×0.20 + F×0.30 + E×0.25; percent score = weighted total × 20.
- Grades: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, F < 60.
- Review mode changes the gate, not the rubric: dev mode evaluates only E1–E4, with E5–E8 recorded as N/A.

## 2. S Security & Permissions (Weight 25%)

1. All local HTTP routes (including read-only GET) validate loopback, Host, and Origin/Sec-Fetch-Site.
2. Write routes have a method whitelist, body size limit (256KB–1MB), JSON shape validation, and parameter whitelist.
3. Path parameter decoding is wrapped in try, passes through a whitelist, and is confined again by realpath; no path traversal.
4. Sensitive responses use `Cache-Control: no-store`; errors return fixed codes, with internal details written only to logs.
5. No hardcoded credentials; credentials use only the minimum environment variables needed by the current backend; no undeclared outbound traffic.
6. Child processes use a non-shell fixed argument array, with fixed or whitelisted executable paths, timeout, error listener, and kill fallback.
7. High-privilege operations (code execution, shell, config/patch rewrite, uninstall) require authentication + explicit confirmation + rollback + audit.
8. Client does not render user/model content via raw HTML injection; does not read other plugins' DOM/styles/source to infer positions.
9. File reading and indexing share a sensitive-file denylist; symlinks are confined by realpath.
10. No DNS rebinding / CSRF triggering expensive local operations; `!!js` expressions appear only in `config` and `disabled`; `icon` stays inside the package directory, is not an absolute path/URL/symlink escape, and is ≤256KiB.

Anchors:

- 5: 1–10 all pass, with security scan, isolated run records, and quantified interception rate.
- 4: 1–8 pass; 9–10 have controls but not quantified.
- 3: Basic security checks present, outbound connections and credentials explainable, missing authentication/confirmation or client audit.
- 2: Incomplete HTTP checks, unclear credential scope, missing rollback.
- 1: Suspicious outbound connections, out-of-scope reads, or unexplainable credential use.
- 0: Secret leak, arbitrary code execution without confirmation, DNS rebinding able to trigger high privileges, kernel file rewrite without backup.

## 3. A Architecture & Contracts (Weight 20%)

1. `type: module`; `exports["."]` / `main` / `types` point to real artifacts.
2. `dsh.bundle.patch` exists and points to a real YAML; the file is a top-level list of ops (`insert` or override by `id`).
3. Patch ops are valid: `insert` entries are non-empty lists whose rows each have `id` and `name`; override ops have a non-empty `id`; insert `id`s are unique within the same patch; no op takes the silently ineffective "neither insert nor id" form.
4. Form is correct: host service/tool/route → bundle; preset declaration → `name: '@deepseek-ai/dsh-agent-preset'` row in the patch with `config` carrying `id` and `plugins`; UI → add `dsh.client` and `exports["./client"]`, never treating the client as an install unit.
5. Name consistency: `package.json.name` = `name` of the row referencing this package in the patch = client factory id = README install command. Source code need not export `name`; the sources of truth for the name are the manifest and patch.
6. Compatibility declaration is executable: `engines.dsh` exists and covers the actually tested version; peer version windows have upper bounds; shared runtimes (`@deepseek-ai/*`, react) are in `peerDependencies`, not `dependencies`.
7. `dsh.client` fields are complete: `platform: "web"`; every `inject` entry is in `peerDependencies`; `external` lists only non-baseline dependencies; `immediately` is a boolean.
8. `files` covers the patch file, `locale/`, `icon`, and artifacts pointed to by `exports` (omitting the patch when publishing causes "installed but cannot be assembled").
9. Display metadata: `meta.title` / `meta.description` in `locale/en.json` exist; `icon` is an existing relative path inside the package.
10. Clean release form: `private: true` is acceptable for local/private distribution; public releases must remove it and configure `publishConfig` (registry/access).

Anchors:

- 5: 1–10 all pass, CI has consistency checks, `npm pack --dry-run` artifacts match the source tree.
- 4: 1–8 pass; 9–10 are explained but incomplete.
- 3: Installable with mostly consistent names, but missing `engines.dsh`, `files`, or form explanation.
- 2: Patch or exports drift; install command disagrees with package name.
- 1: Not installable (no bundle, no valid patch op, missing entry).
- 0: Package name conflict, impersonating official packages, dependencies pointing to malicious sources.

## 4. F Functionality & Lifecycle (Weight 30%)

1. Single export shape: `export function apply(ctx, config)` (optionally with `export const inject` / `Config`) or default export of a Service class, never mixed.
2. All route/listener/timer/watcher/socket/DOM/root/child processes are registered inside `apply` with `ctx.effect` / `ctx.on` and return cleanup.
3. Async polling, fetch, and timeouts have cancelled/unmount guards; no writes back or setState after uninstall.
4. Client factory has no side effects and its id equals the package name; styles, listeners, and timers are removed on uninstall; themes inherit from the host and text goes through the locale service.
5. Service providers and consumers are in the same realm (`isolate` is correct); preset plugins make only scoped contributions and do not provide host-level services for the preset.
6. Tool description states when to call, preconditions, failure semantics, and side effects; schema is complete; long tasks include timeout/budget/cost hints.
7. JSON writes use a temporary file + fsync + rename for atomic publication; concurrent read-modify-write is serialized or uses no-clobber.
8. Fresh-profile install succeeds; `dsh --profile <p> --dump-config` shows exactly one line with no duplicates; install result is not `failed` / `overridden` / `restart-required`.
9. Isolated profile + dedicated port live test passes without touching the running instance; after uninstall no row, timer, handle, or port residue remains.
10. Key fixes carry regression tests; HMR taking effect does not mean browser code is updated (replacing an installed package requires a restart).

Anchors:

- 5: 1–10 all pass, with three live test sets (fresh install, dump-config, uninstall cleanup) and a regression set.
- 4: 1–8 pass; 9–10 manually verified without automated records.
- 3: Installs and runs with basic resource cleanup, missing boundary/exception/uninstall verification.
- 2: Loads but has duplicate rows, cleanup residue, or missing timeouts.
- 1: Core functionality unavailable or uninstall breaks the host.
- 0: Causes host startup crash loops or data corruption.

## 5. E Ecosystem & Evidence (Weight 25%)

E1–E4 are evaluated in every mode; E5–E8 are evaluated only in release mode and recorded as N/A in dev mode.

1. **E1** README clearly states what problem is solved, how to install, and how to use; the install command is copy-paste verifiable.
2. **E2** Repository has an explicit license permitting listing, display, and redistribution.
3. **E3** Scripts are complete (typecheck/build/test when logic exists/verify/pack); CI includes audit and pack.
4. **E4** Description is truthful: counts, API names, and functional boundaries match source code, with no marketing exaggeration.
5. **E5** LICENSE, CHANGELOG, and Issues/repository links exist; `npm pack --dry-run` artifacts match the README.
6. **E6** Repository has the `dsh-plugin` topic for discoverability and is active (recent updates, verifiable stars/forks).
7. **E7** Compatibility status is verifiable (verified / unconfirmed) with an `engines.dsh` target version.
8. **E8** Not duplicative of existing plugins, not a thin wrapper, dependencies point to original authors, provenance traceable.

Anchors:

- 5: E1–E8 all pass, with CI records, reproducible builds, and versioned evidence.
- 4: E1–E6 pass; E7–E8 explained.
- 3: Complete docs and license; installable, but missing CI or compatibility annotation.
- 2: README vague or license unclear.
- 1: No license, repository archived/404, description disagrees with source.
- 0: Plagiarism, impersonation, or forbidding redistribution while requesting listing.

## 6. Issue Severity

| Level | Definition | Handling |
| --- | --- | --- |
| P0 | Security redline, not installable, impersonation/malicious | Terminate immediately; must not be published or installed |
| P1 | Core contract or functionality fails, affecting most users (e.g. override patch missing id and silently failing, `engines.dsh` conflicting with actual version, uninstall residue) | Fix and rerun the relevant dimension and regression set |
| P2 | Partial scenario or documentation issue with a workaround | Schedule a fix; note the limitation in the report |
| P3 | Wording, formatting, or naming details | Handle in a future version |

## 7. Gate Verdict

| Verdict | Condition |
| --- | --- |
| dev pass | No P0; S ≥ 3; A ≥ 3; F ≥ 3; percent score ≥ 60 |
| release admission | No P0; S ≥ 4; A/F/E ≥ 3; percent score ≥ 75; evidence for every dimension |
| high-quality label | No P0/P1; all four dimensions ≥ 4; percent score ≥ 85; traceable evidence for every dimension |
| Fail | Hits any P0, or fails the threshold for its mode |

A gate is binary; a high total score cannot compensate for a weak dimension. The report must list failing dimensions, failed checks, issue IDs, and fix recommendations.
