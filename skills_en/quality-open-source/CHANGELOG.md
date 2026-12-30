# quality-open-source 1.0.0

The public release is unified at 1.0.0, providing pre-open-source audits for GitHub, privacy filtering, license compliance, academic sources, and discoverability checks.

## Added

- Step 2.7 License Audit: project license identification, dependency discovery, and a four-category compatibility verdict matrix, outputting an SBOM and a PASS / CONDITIONAL / FAIL / INCONCLUSIVE verdict.
- Step 2.8 Academic Integrity, Sources, and Acknowledgements: verify paper citations and third-party package acknowledgements, distinguishing P0 / P1 issues.
- Step 2.9 Discoverability: check repository name, About, Topics, README structure, facts block, and `llms.txt`, producing a PASS / CONDITIONAL / FAIL verdict.
- Three audit scripts: `scripts/audit_release.py`, `scripts/license_audit.py`, and `scripts/discoverability_audit.py`.

## Fixed

- `scripts/audit_release.py` now checks only excluded directory names in relative paths, avoiding scanning 0 files when the absolute path contains a platform directory.
- Step 3 no longer depends on the host-private `quick_validate.py`; it uses this package's `quality-skill-maker/scripts/validate_skill.py` for Skill structure validation; `SKIP_DIRS` and the exclusion list now include `.dsh/`; the platform-private `agent_created` marker was removed from frontmatter.
- The README License section detection in `scripts/license_audit.py` now matches only standalone headings, avoiding false matches on `(#license)` anchor links in tables of contents that caused declarations to be judged UNKNOWN.
- The release-notes structure check in `scripts/audit_release.py` now splits by version headings, supporting the `# <project-name> <version>` + `## Added/Fixed/Verified` release-notes structure.
- Removed personal configuration, evolution records, and local absolute paths.

## Verified

- `python -m py_compile` passed on all three scripts; `audit_release.py`, `license_audit.py`, and `discoverability_audit.py --local-only` were run against the release directory with reports retained.
- Static auditing does not substitute for legal advice; About, Topics, and Social preview remain for manual confirmation after repository creation.
