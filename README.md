# quality-program-skills — quality gates for skills, plugins and OSS releases

quality-program-skills is a collection of four local-first quality gates for Agent skills, READMEs, DeepSeek Harness (DSH) plugins, and open-source releases. Each skill ships deterministic checks, scoring rubrics, and reusable templates so teams can audit deliverables before publishing.

[简体中文](README.zh-CN.md)

[![Version](https://img.shields.io/badge/version-1.1.0-blue)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](README.md)

![quality-program-skills banner](assets/banners/quality-program-skills/geo-clean-1280x640.png)

## Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Install](#install)
- [Usage](#usage)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Limitations](#limitations)
- [Security](#security)
- [Contributing](#contributing)
- [License](#license)

## Features

Two complete, parallel editions ship with identical file sets, rule codes, thresholds, and contracts:

- `skills/` — Chinese edition (中文版)
- `skills_en/` — Full English edition (全英文版)

| Skill | What it checks |
| --- | --- |
| `quality-open-source` | Privacy traces, license compatibility, academic attribution, discoverability, and local git preparation. Never pushes to a remote. |
| `quality-plugin-maker` | DSH plugin contracts (Q1–Q7 + X), security redlines, installation surfaces, and release gates. |
| `quality-readme-maker` | Five hard requirements plus TRACE scoring, bilingual alignment, badges, visuals, and rewrite playbooks. |
| `quality-skill-maker` | TRACE quality model, structural validation, security review, evaluation sets, and release admission. |

## Quick Start

Copy the skill directories you need into your Agent skills folder, then run a check script from the package root:

```bash
python skills_en/quality-skill-maker/scripts/validate_skill.py skills_en/quality-skill-maker
python skills_en/quality-readme-maker/scripts/self_check.py
python skills_en/quality-open-source/scripts/audit_release.py skills_en/quality-open-source
```

Expected result: `validate_skill.py` reports `PASS (0 errors, 0 warnings)`, `self_check.py` reports `"passed": true`, and `audit_release.py` prints rule-pattern hits for human review rather than an automatic verdict.

## Install

Requirements: Python 3.10+ on Windows, macOS, or Linux. No package manager, build step, or service is required.

```bash
# Clone the repository, then copy the desired skill directories into your skills folder
cp -r skills_en/* <your-skills-dir>/   # English edition
# or: cp -r skills/* <your-skills-dir>/  # Chinese edition
```

Choose one edition per skills folder: both editions declare the same `name` values, so installing both into one folder would collide. On Windows PowerShell, use `Copy-Item -Recurse` instead of `cp`.

## Usage

Each skill has an entry point `SKILL.md` with its workflow, `references/` for rules and rubrics, `scripts/` for deterministic checks, and `assets/` for templates and scorecards.

Examples below use `skills/`; replace `skills/` with `skills_en/` to run the English edition.

```bash
# Validate a skill directory
python skills/quality-skill-maker/scripts/validate_skill.py <skill-dir>

# Check a README against the five hard requirements
python skills/quality-readme-maker/scripts/validate_readme.py README.md

# Audit a release directory before publishing
python skills/quality-open-source/scripts/audit_release.py <release-dir>
python skills/quality-open-source/scripts/license_audit.py <release-dir> --json <report.json>
python skills/quality-open-source/scripts/discoverability_audit.py <release-dir> --local-only

# Evaluate a DSH plugin bundle and score a card
python skills/quality-plugin-maker/scripts/validate_plugin.py <plugin-dir> --json
python skills/quality-plugin-maker/scripts/score.py --input <scorecard.json> --format markdown
```

Set `PYTHONIOENCODING=utf-8` when running scripts in a Windows console that does not default to UTF-8.

## Architecture

The four skills are independent in each edition: no shared runtime code, no cross-skill imports, and no build pipeline. `skills/` and `skills_en/` are parallel translations with identical file sets and contracts, not two different implementations. Scripts consume Markdown, JSON scorecards, and CSV evaluation sets directly from the repository. `quality-open-source` is the only skill that prepares git commands, and it stops before pushing.

## Requirements

| item | value |
| --- | --- |
| language | Python 3.10+ scripts, Markdown |
| runtime deps | Python standard library; PyYAML optional for `quality-plugin-maker` |
| platform | Windows, macOS, Linux |
| license | MIT |
| current version | 1.1.0 |
| editions | Chinese (`skills/`), English (`skills_en/`) |

## Limitations

- Static scripts cannot verify runtime behavior, lifecycle cleanup, HTTP authentication, or real user trigger rates; those require manual or installation testing.
- `quality-open-source` rule text self-matches its own pattern library during `audit_release.py`; hits must be reviewed in context, not treated as automatic leaks.
- `skills/quality-plugin-maker/scripts/self_check.py` writes temporary files to the system temp directory and needs a writable temp location.
- License screening is an engineering pre-check, not legal advice; GitHub About and Topics are configured, while Social preview (1280×640) still needs manual confirmation in repository settings.

## Security

All scripts run locally and read only files inside the paths you pass. They do not make network requests, read user business data, or push to git remotes. `quality-open-source` can generate PowerShell commands for you to run, but never executes `git push`. Scores are observation signals that depend on the evaluation set and environment, not absolute judgments.

## Contributing

Issues and pull requests are welcome. Keep each skill self-contained, update its `SKILL.md` and `CHANGELOG.md` together with any rule or script change, include evidence for new checks, and keep `skills/` and `skills_en/` in sync. By contributing, you agree that your contribution is distributed under the MIT license in [LICENSE](LICENSE).

## License

[MIT](LICENSE) © 2026 quality-program-skills contributors
