# License Audit Specification

Purpose: answer two questions before an open-source release — whether the project's own license is reasonable, and whether it conflicts with the licenses of the dependencies used. This specification draws on GitHub's official documentation, the choosealicense.com appendix, and the legal section of the Open Source Guides.

## 0. Legal Boundary (Must Be Stated First)

Key point from GitHub's official disclaimer: "we're not lawyers and that we make mistakes like everyone else"; information is provided "as-is" and does not constitute legal advice. This skill provides **engineering-level compliance screening and risk flags**, not legal conclusions. Any P0/P1 conflict must be confirmed by the project owner or legal counsel before release.

## 1. Project License Reasonableness

### 1.1 Hard Checks

| ID | Check | Pass criterion |
| --- | --- | --- |
| L-01 | Explicit license present | Repository root has LICENSE / LICENSE.md / LICENSE.txt and it is not a placeholder |
| L-02 | Standard SPDX identifier | Uses an identifier from the SPDX list (MIT, Apache-2.0, GPL-3.0-only, etc.) with no custom terms |
| L-03 | Metadata consistency | package.json license, pyproject.toml license, README License section, and LICENSE file all agree |
| L-04 | Full text complete | LICENSE file contains complete terms and a copyright line, not a single line "MIT" or a link |
| L-05 | Correct rights holder | Copyright owner is the project party, not a dependency author or leftover template |
| L-06 | Public ≠ open source | Understands that "public repository is not the same as licensing"; making code public without a license means no grant of rights |
| L-07 | No anti-redistribution clause | License allows inclusion, display, and distribution; no misuse of `UNLICENSED` |
| L-08 | Non-code assets | Images/fonts/data/videos each have their own license notes; no NC commercial restriction while claiming commercial usability |
| L-09 | Change history | If the license was changed, original license and copyright notices are retained, and the copyright holder permitted the change |

### 1.2 Selection Guidance (Goal-Driven)

| Goal | Recommended license | Rationale |
| --- | --- | --- |
| Simple, permissive, broad adoption | MIT / BSD-3-Clause / ISC | "short, easily understood"; most common in the npm ecosystem |
| Attract large enterprises, need patent grant | Apache-2.0 | "express patent license from all contributors" |
| Prevent contributions from being used in closed-source software | GPL-3.0 | strong copyleft |
| Extend to closed-source network services as well | AGPL-3.0 | "network use is distribution" |
| Linkable as a library by any project | LGPL-3.0 / MPL-2.0 | weak copyleft, "can be included in projects with any license, provided you follow the additional rules" |
| Explicitly waive rights | CC0 / Unlicense | Note that patents are not granted in some scenarios |
| Do not want to open source | UNLICENSED | In that case it should not be called an open-source project |

Avoid custom or modified standard terms unless necessary: "avoid custom, modified, or non-standard terms, which will serve as a barrier to downstream use".

## 2. Dependency License Compatibility

### 2.1 Handling Principles for Dependency Categories (Open Source Guides)

| Category | Examples | Key source wording | Impact on project license |
| --- | --- | --- | --- |
| Permissive | MIT, Apache-2.0, ISC, BSD | "allow you to license your project however you want" | Free choice, but copyright and license notices must be retained |
| Strong copyleft | GPL-2.0, GPL-3.0, AGPL-3.0 | "requires you to choose an identical or compatible license for your project" | High risk: the project may have to use an identical or compatible license |
| Weak copyleft | MPL-2.0, LGPL | "can be included in projects with any license, provided you follow the additional rules" | Medium risk: comply with the additional rules |
| Source-available | BSL, SSPL, some CC-BY-NC | "may appear to be under open source licenses but come with usage and business model restrictions" | High risk: may not meet the OSI Open Source Definition |

Compatibility is directional: "if license A is compatible with license B, you'll comply with the terms of A while complying with B (but not necessarily vice versa)". Do not assume bidirectional compatibility.

### 2.2 Project License × Dependency License Verdict Matrix

Rows = proposed project license, columns = dependency license. Symbols: OK compatible (notices must be retained) / COND conditional (additional rules must be met) / CONFLICT high-risk conflict / UNKNOWN requires manual review.

| Project \ Dependency | MIT/BSD/ISC | Apache-2.0 | MPL-2.0 | LGPL | GPL-2.0 | GPL-3.0 | AGPL-3.0 | CC-BY-NC/SSPL/BSL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MIT | OK | OK | COND | COND | CONFLICT | CONFLICT | CONFLICT | CONFLICT |
| Apache-2.0 | OK | OK | COND | COND | CONFLICT | OK* | CONFLICT | CONFLICT |
| BSD-3-Clause | OK | OK | COND | COND | CONFLICT | CONFLICT | CONFLICT | CONFLICT |
| MPL-2.0 | OK | OK | OK | COND | CONFLICT | CONFLICT | CONFLICT | CONFLICT |
| LGPL-3.0 | OK | OK | COND | OK | CONFLICT | OK* | COND | CONFLICT |
| GPL-3.0 | OK | OK | COND | OK | COND | OK | COND | CONFLICT |
| AGPL-3.0 | OK | OK | COND | OK | COND | OK | OK | CONFLICT |
| GPL-2.0 | OK | OK | COND | OK | OK | COND | CONFLICT | CONFLICT |

\* Apache-2.0 and GPL-3.0 are compatible in one direction only (Apache-2.0 code may be incorporated into a GPL-3.0 project, not vice versa). This table is a simplified engineering screening matrix and does not replace legal advice.

### 2.3 Key Verdict Rules

1. Dependency is MIT/BSD/ISC/Apache-2.0: usually safe, but its LICENSE and copyright notice must be retained in the distribution.
2. Dependency is GPL-2.0/GPL-3.0/AGPL-3.0:
   - If used via source merging / static linking / derivative work → the project must adopt an identical or compatible license (CONFLICT if the project is MIT).
   - AGPL additionally triggers "network use is distribution".
   - Specific cases of calling as a separate process or dynamic linking require manual judgment; the script must not automatically mark them safe.
3. Dependency is LGPL/MPL-2.0: can coexist with other licenses, but additional rules such as file-level copyleft, dynamic linking, and modification notices must be satisfied.
4. Dependency is CC-BY-NC, SSPL, BSL, etc.: mark as source-available; conflicts with open-source project goals and requires manual confirmation.
5. Unrecognizable dependency license: mark UNKNOWN and do not infer safety; inspect the upstream repository or package LICENSE file.

## 3. Dependency Discovery Methods

Try in priority order, degrading gracefully when unavailable:

1. Node: `dependencies` / `devDependencies` / `peerDependencies` in `package.json`; prefer versions and license fields from the lockfile; without a lockfile use `npm ls --json --all` or `npm view <pkg> license` (requires network, execute only with user authorization).
2. Python: `pyproject.toml` `[project] dependencies`, requirements.txt, Pipfile; use importlib.metadata to read License / License-Expression from installed distribution metadata; when unavailable, map package names to common licenses as a hint only, not as a conclusion.
3. Rust: `Cargo.toml` dependencies; `cargo metadata --format-version 1` gives each crate's license (requires cargo).
4. Go: `go.mod`; `go list -m -json all` gives licenses (requires go).
5. Other: scan vendor/, third_party/, LICENSES/ directories and NOTICE files.

Note: devDependencies usually do not enter the distribution and carry lower risk; however, if they are bundled into artifacts they still need review. The script must distinguish `runtime` from `dev` dependencies.

## 4. Audit Output Format

The script outputs JSON and a human-readable summary containing at least:

| Field | Description |
| --- | --- |
| project_license | Identified project license and its source |
| metadata_consistency | Four-location metadata consistency check result |
| dependencies | Name, version, license, type (runtime/dev), source, and verdict for each dependency |
| conflicts | Conflict list with severity (P0/P1/P2), rule ID, and explanation |
| unknown | List of dependencies that could not be identified |
| sbom | Suggested SBOM inventory (name, version, license) |
| verdict | PASS / CONDITIONAL / FAIL / INCONCLUSIVE |

Verdict rules:
- FAIL: project license missing, or conflicts with a strong copyleft dependency and cannot be avoided.
- CONDITIONAL: weak copyleft or notice-retention conditional items exist.
- INCONCLUSIVE: UNKNOWN dependencies exist or metadata cannot be read; must not automatically be marked PASS.
- PASS: no conflicts, no UNKNOWN, consistent metadata, complete notice retention.

## 5. Relationship with Other Steps

- This step runs after Step 2 (generate release directory) and before Step 3 (static audit), numbered Step 2.7.
- If P0/P1 conflicts are found, return to Step 2 to adjust the license or replace the dependency; do not proceed directly to the commit step.
- Write the audit result into the release report and retain `LICENSES/` or `THIRD_PARTY_NOTICES.md` alongside the release directory (if third-party dependencies exist).
