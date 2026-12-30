# Release Notes / CHANGELOG Structure

Every version uses the following release-notes structure (a translation may be appended):

```markdown
# <project-name> <version>

<One-line overview: what this version primarily addresses.>

## Added

- New user-facing capabilities.

## Fixed

- Issues fixed or behavior changes.

## Verified

- Privacy check: 0 findings.
- Unit and regression checks: N passed.
- Target runtime environment: Python 3.10+ / Windows, macOS, Linux.
```

## Rules

1. The heading contains only the project name and version number, never `unreleased` / `not published` / `local, not published`.
2. The overview is one sentence describing the focus of the version; no development process, internal discussion, or future plans.
3. "Added" and "Fixed" cover only user-facing changes; "Verified" must contain checks and numbers actually run, never fabricated.
4. The version number must match `package.json` / the release tag / README badges / install commands.
5. When bilingual entries are provided, the English entry comes first and the translation immediately follows; do not mix two structures within the same version.
6. Keep historical versions as they are; new versions must use this structure.
7. Be concise: one line per item, short sentences; do not duplicate the same sentence just to fill a bilingual template, and when one language is primary keep only the necessary entries in the other.

## Self-Consistency

`scripts/audit_release.py` checks that the top version section of `CHANGELOG.md` contains all three English headings: `## Added`, `## Fixed`, and `## Verified`. Use these exact headings so the release audit passes.
