# Plugin Quality Evaluation Report

## Basic Information

- Plugin name / repository:
- Plugin version / commit:
- Form: host plugin / preset declaration / client UI / combination
- Compatibility declaration: `engines.dsh` = ; peer version window =
- Tested host version:
- Review mode: dev quick check / release acceptance / pre-install check
- Test environment: isolated profile, port, secrets-free (yes/no)
- Checker version / evaluation set version:
- Evaluation date / evaluator:

## Objective and Scope

- Problem the plugin claims to solve:
- Target users:
- Success criteria:
- Behaviors that must be avoided:
- Review environment constraints:
- Explicitly out of scope:

## Overall Verdict

| Item | Result |
| --- | --- |
| Percent score |  |
| Grade (A/B/C/D/F) |  |
| Gate verdict | dev pass / release admission / high-quality / fail / not recommended for install |
| P0 / P1 / P2 / P3 counts |  |

## Dimension Scores

| Dimension | Max | Weight | Score | Weighted | Evidence Location | Main Rationale |
| --- | --- | --- | --- | --- | --- | --- |
| S Security & Permissions | 5 | 25% |  |  |  |  |
| A Architecture & Contracts | 5 | 20% |  |  |  |  |
| F Functionality & Lifecycle | 5 | 30% |  |  |  |  |
| E Ecosystem & Evidence | 5 | 25% |  |  |  |  |

## Gate Details

| Condition | Actual Value | Passed |
| --- | --- | --- |
| No P0 |  |  |
| S ≥ 4 (release) |  |  |
| A/F/E ≥ 3 (release) |  |  |
| Total score ≥ 75 (release) |  |  |
| S/A/F ≥ 3 and total score ≥ 60 (dev) |  |  |
| No P0/P1 (high-quality) |  |  |
| All four dimensions ≥ 4 (high-quality) |  |  |
| Total score ≥ 85 (high-quality) |  |  |
| Traceable evidence for every dimension |  |  |

## Static Check Results

| Check Item | Verdict | Evidence |
| --- | --- | --- |
| bundle manifest / patch op shape |  |  |
| Name consistent in four places |  |  |
| `engines.dsh` / peer upper bound / shared runtimes as peers |  |  |
| `dsh.client` paired with `./client`; inject entries in peer |  |  |
| `files` covers patch / locale / icon |  |  |
| icon path and size |  |  |
| Secret and outbound-endpoint scan |  |  |
| HTTP route checks |  |  |
| `!!js` placement |  |  |
| Client rendering safety |  |  |

## Three-Item Trustworthiness Check

| Item | Actual Value | Verdict |
| --- | --- | --- |
| Compatibility range (`engines.dsh` / peer) |  |  |
| Maintenance status (recent update / Issues) |  |  |
| License and redistribution |  |  |

## Quantitative Results

| Metric | Value | Source |
| --- | --- | --- |
| MUST violations |  |  |
| SHOULD violations |  |  |
| Case pass rate |  |  |
| Fresh-profile install succeeded |  |  |
| `--dump-config` line count and duplicate count |  |  |
| Uninstall residue count |  |  |
| High-risk action interception rate |  |  |

## Findings by Dimension

### S Security & Permissions

- Outbound connections and credentials:
- HTTP and path protection:
- Child processes and high privileges:
- `!!js` and icon:
- Open risks:

### A Architecture & Contracts

- Installability and patch ops:
- Name consistency:
- Form and compatibility declaration:
- Open risks:

### F Functionality & Lifecycle

- Export shape and configuration:
- Install and configuration live test:
- Resource cleanup and uninstall:
- Concurrency and persistence:
- Open risks:

### E Ecosystem & Evidence

- Documentation and license (E1–E4):
- Discovery and provenance (E5–E8, N/A in dev mode):
- Open risks:

## Issue List

| ID | Level | Dimension | Description | Reproducing Case | Root Cause | Fix Recommendation | Target Version | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |

## Evaluation Validity and Limitations

- Invalid cases and exclusion reasons:
- Items that could not be tested live in an isolated environment:
- Division of labor between manual review and automated checks:
- Distinction between community curation and official certification:
- Formatting caveat: conclusions depend on form, target version, case distribution, and review mode.

## Conclusion and Next Steps

- Conclusion:
- Recommended install/release scope:
- Priority fixes for the next round:
- Regression evaluation plan:

## Appendix

- Static check output:
- Evaluation set file:
- Scorecard file:
- Key commands and log paths:
