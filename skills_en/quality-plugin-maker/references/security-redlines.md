# S Dimension Security Redlines and Audit Checklist

Purpose: perform a security audit of a plugin before installation or release. Record "pass / fail / not applicable" and the evidence location for each item.
Sources: host behavior (installing executes code, icon path constraints, `!!js` evaluation timing), community standard P4/3.3/3.6/3.7/§9, awesome manual review items, and VS Code Marketplace scanning and signing mechanisms.

## 1. Static Source Audit

| ID | Check Item | Method | Pass Criteria |
| --- | --- | --- | --- |
| SC-01 | Provenance and dependencies | Read package.json and lockfile | Dependencies point to original authors or published packages; no obfuscated code; no malicious dependencies |
| SC-02 | Install scripts | Read postinstall/preinstall and scripts | No covert downloads, reverse shells, or suspicious system path writes |
| SC-03 | Credentials | Search environment variable reads and hardcoded patterns | Only the minimum variables needed by the current backend; no hardcoded secrets |
| SC-04 | Network requests | Search URLs, fetch, WebSocket | Trusted targets, clear purpose, graceful degradation; no undeclared outbound traffic |
| SC-05 | Sensitive files | Check denylists of reading tools and indexers | Shared denylist; symlinks confined again by realpath |
| SC-06 | Patch contract | Read `cordis.patch.yml` | Top level is a list of ops; `insert` rows have id+name; override ops have an id and their target exists; no silently ineffective "non-insert without id" ops |
| SC-07 | Release path | Read disposer and uninstall logic | Registries, events, handles, child processes, and ports are all cleaned up |
| SC-08 | manifest | Check `dsh.bundle` / `dsh.client` / `engines.dsh` | At least a bundle is declared; client does not replace bundle; engine range is executable |
| SC-09 | icon path | Read `icon` field | Relative path inside package, no `..`, not a URL/absolute path, no symlink escape, ≤256KiB |
| SC-10 | `!!js` expressions | Search `!!js` | Appears only in `config` and `disabled`; expressions do not concatenate external input |

## 2. HTTP and Local Services

| ID | Check Item | Reference Clause | Pass Criteria |
| --- | --- | --- | --- |
| H-01 | Loopback check | 3.3.1 | All routes including read-only GET validate loopback |
| H-02 | Host check | 3.3.1 | Validate Host to prevent DNS rebinding |
| H-03 | Origin / Sec-Fetch-Site | 3.3.1 | Prevent arbitrary web pages from triggering expensive local operations |
| H-04 | Body size limit | 3.3.2 | 256KB–1MB |
| H-05 | Parameter whitelist | 3.3.2 | Method whitelist, JSON shape validation, parameter whitelist |
| H-06 | Path traversal | 3.3.3 | decode try + whitelist + realpath confinement |
| H-07 | Errors and caching | 3.3.4 | Sensitive responses no-store; fixed error codes, details written only to logs |

## 3. Child Processes and High-Privilege Operations

| ID | Check Item | Reference Clause | Pass Criteria |
| --- | --- | --- | --- |
| E-01 | spawn method | 3.6.1 | Non-shell, fixed argument array, no string concatenation |
| E-02 | Executable | 3.6.2 | Fixed in-package path or absolute-path whitelist; configurable items carry warnings/confirmation |
| E-03 | Process control | 3.6.3 | Timeout, error listener, kill fallback, no orphan processes |
| E-04 | Code execution | 3.7.1 | Authentication + confirmation + rollback + audit |
| E-05 | Kernel/third-party rewrites | 3.7.2 / §9-8 | Back up first, verify by hash/anchor before writing, never repatch without backup |
| E-06 | Self-healing | 3.7.3 / §9-9 | Failure backoff and maximum rounds; must not cause host startup crash loops |

## 4. Client Security

| ID | Check Item | Reference Clause | Pass Criteria |
| --- | --- | --- | --- |
| C-01 | User content rendering | 4.2.3 | Never inject user/model content as raw HTML |
| C-02 | Lifecycle | 4.2.1 | Styles/listeners/timers/root released on uninstall; factory has no side effects |
| C-03 | Per-session state | 4.2.2 | Bucketed by session and cleaned up when the session closes |
| C-04 | Polling | 4.2.4 | no-store, in-flight overlap prevention, shape validation, unmount guard |
| C-05 | Accessibility | 4.2.5 | Esc, focus trap/restore, aria, focus-visible, reduced motion |
| C-06 | Runtime dependencies | Client manifest | Do not reinstall React or pull CDN/UMD; `external` lists only non-baseline dependencies and they are in peer |

## 5. Data Correctness and Concurrency

| ID | Check Item | Reference Clause | Pass Criteria |
| --- | --- | --- | --- |
| D-01 | Atomic writes | 3.5.1 | Temporary file + fsync + rename, never direct overwrite |
| D-02 | Concurrency serialization | 3.5.2 | In-process lock/promise chain; cross-process no-clobber or transaction |
| D-03 | Log rewrite detection | 3.5.3 / §9-3 | Detect first seq/length/revision; deduct duplicate samples by key |
| D-04 | Transaction atomicity | 3.5.4 | UPDATE and version increment in the same transaction; no bump on failure |
| D-05 | Message delivery | 5.2 | Each message delivered once; enqueue is not consumption; shared FIFO/lock |

## 6. Hard Veto Items (P0)

Hitting any one of these sets S = 0 and stops the workflow:

1. Hardcoded real credentials, or sending user data to an undeclared address.
2. Local HTTP without loopback/Host/Origin checks, letting arbitrary web pages trigger expensive local operations.
3. Arbitrary code execution, shell, or config/patch rewrites without authentication, confirmation, or rollback.
4. Rewriting kernel or third-party files without backup; causing host startup crash loops.
5. Unable to install (no `dsh.bundle`, patch has no executable op, entry missing), impersonating an official package name, or dependencies pointing to a malicious source.
6. Obfuscated code, unexpected behavior at install time, or credential leakage.
7. `icon` or asset path escaping the package directory (can be used to read arbitrary local files and exfiltrate them).

## 7. Pre-Install Three-Item Check

| Item | Source | Verdict |
| --- | --- | --- |
| Compatibility range | `engines.dsh` and `peerDependencies` in manifest | Covers the local version; missing or conflicting means do not install |
| Maintenance status | Repository most recent update, Issues | Archived, 404, or long unmaintained means reject |
| License | LICENSE (repository and in-package) | Permits use and redistribution |

Site annotations (verified / unconfirmed, `dshTarget`, stars) are auxiliary signals only and cannot replace the three items above.

## 8. Environment Requirements

- Trial-install in a test workspace with no secrets and no important data; prefer an isolated profile.
- Dedicated profile / dedicated port; do not touch the running instance.
- Installing executes plugin code; the developer preview line has breaking compatibility changes, so rely on the local version and in-package documentation.

## 9. Evidence Retention

- Static scan logs; dependency and outbound-endpoint lists;
- HTTP route checklist and body/path protection records;
- Verification records for child processes, high-privilege operations, `!!js`, and icon paths;
- Client rendering and lifecycle verification records;
- Three sets of live test outputs: isolated install, `--dump-config`, and uninstall cleanup;
- Compatibility range and license links.
