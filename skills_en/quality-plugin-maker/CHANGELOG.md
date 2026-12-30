# quality-plugin-maker 1.0.0

The public release is unified at 1.0.0, providing quality gates and reproducible verification tools for DeepSeek Harness (DSH) plugins.

## Added

- Q1–Q7 + X universal plugin quality traits and their DSH contract mapping, covering three installation surfaces: host plugins, agent presets, and client UI.
- Static contract checker `scripts/validate_plugin.py`, security redline checklist, scoring gate `scripts/score.py`, and four-fixture regression `scripts/self_check.py`.

## Fixed

- Compatibility is judged by `engines.dsh` and peer version windows; the display-only field `dshTarget` is no longer treated as a kernel contract.
- Removed the platform-private `agent_created` marker from frontmatter, retaining generic Skill metadata.
- Patch validation now handles override ops with an op-list model and adds `PATCH_OP_NO_TARGET` to catch silent failures.

## Verification

- `scripts/self_check.py` uses four fixtures to check positive/negative verdicts and scoring gates; in sandboxes where the system temporary directory is not writable, run it in an environment that permits temporary-directory writes.
- Static checks do not replace installation testing; lifecycle cleanup and HTTP authentication still require manual confirmation.
