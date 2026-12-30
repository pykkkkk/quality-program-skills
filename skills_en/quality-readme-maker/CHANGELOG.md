# quality-readme-maker 1.0.0

The public release is unified at 1.0.0, providing a README quality gate and rewriting framework for Agents, Skills, MCP Servers, and open-source projects.

## Added

- Five hard requirements (solid facts, visually rich, accessible to beginners and experts, English–Chinese bilingual, ≥3 badges) plus TRACE five-dimension scoring and gates.
- Structure checker `scripts/validate_readme.py`, scoring script `scripts/score.py`, self-check `scripts/self_check.py`, and an English–Chinese bilingual README template.

## Fixed

- Badge image syntax is no longer miscounted as a feature screenshot, avoiding missed `NO_IMAGE` reports for image-less READMEs.
- Removed the platform-private `agent_created` flag from frontmatter, retaining generic Skill metadata.

## Verification

- `scripts/self_check.py` passed 11/11 in testing; the five hard requirements and scoring gate were verified by `scripts/score.py`.
- Scores depend on repository state and the time of inspection, and are not absolute conclusions.
