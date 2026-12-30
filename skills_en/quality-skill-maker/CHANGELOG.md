# quality-skill-maker 1.0.0

The public release is unified at version 1.0.0, providing a quality-gate framework for skill development and release quality management.

## Added

- TRACE five-dimension quality model and evaluation engineering layer, with structural validation, security auditing, evaluation-set design, rubric scoring, and release admission workflows.
- `scripts/validate_skill.py`, `scripts/security_scan.py`, `scripts/score.py`, plus evaluation-set and scorecard templates.

## Fixed

- `scripts/validate_skill.py` no longer reports false positives on dangerous-pattern regex literals when scanning its own source code.
- `scripts/validate_skill.py` removed the warning on the platform-private field `agent_created` to avoid false positives on general open-source skills; frontmatter likewise removed that field and redundant display fields, retaining only the generic `name` / `description` / `version` / `metadata`.
- Frontmatter completed with `metadata.version` and `metadata.updated`, and a privacy boundary added to the usage constraints.

## Verification

- `scripts/validate_skill.py` returned PASS (0 errors, 0 warnings) on four skill directories in actual runs.
- Static validation does not substitute for real trigger-rate and reader-path evaluation; see the limitations section for related gaps.
