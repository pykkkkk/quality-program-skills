---
name: quality-readme-maker
version: 1.0.0
description: A README quality gate and rewriting framework for Agents, Skills, MCP Servers, and open-source projects. Based on the specifications of GitHub official documentation, awesome-readme, standard-readme, makeareadme, MCP servers, and Anthropic skills, it checks and rewrites READMEs so that they are factually accurate, visually rich, accessible to both beginners and experts, bilingual (English and Chinese), and equipped with at least three badges. Use when evaluating, reviewing, scoring, rewriting, or writing a README, or when generating project/repository documentation.
metadata:
  version: "1.0.0"
  updated: "2026-12-30"
---

# README Quality Gate and Rewriting

## Purpose

Elevate a README from "having some description" to a high-quality project front door that is **factually solid, visually rich, accessible to both beginners and experts, bilingual (English and Chinese), and complete with badges**. This skill can both score and diagnose an existing README and directly produce a rewritten version.

For framework sources and mappings, see `references/framework.md`; for the scoring rubric, see `references/rubric.md`; for structure and writing conventions, see `references/structure-guide.md`; for bilingual conventions, see `references/bilingual-guide.md`; for the rewriting workflow, see `references/rewrite-playbook.md`; for the report template, see `references/report-template.md`.

## When to Use and Workflow Selection

- Evaluate an existing README: run the scoring workflow (steps 1–5) to produce a scorecard and an issue list.
- Write a new README: run the writing workflow (steps 2–4 + 6) to generate a bilingual README from the template.
- Rewrite an existing README: run the full workflow (steps 1–6), scoring first, then rewriting, then re-scoring.
- Check a single item: for badge issues, read the badge section of `references/structure-guide.md`; for bilingual issues, read `references/bilingual-guide.md`; for factual accuracy, read the fact-verification section of `references/rewrite-playbook.md`.
- The user wants only a verdict: still run the check script before assigning a score; never judge from a first impression of the README.

## Five Hard Requirements

| ID | Requirement | Key Criteria |
| --- | --- | --- |
| H1 | Solid foundational information | Name, purpose, install, examples, limitations, license, and repository/code contents are consistent and verifiable |
| H2 | Visually rich | At least 1 valid image (logo/banner/screenshot/GIF/architecture diagram), with a reachable path and alt text |
| H3 | Accessible to beginners and experts alike | One-sentence positioning + layered structure: beginners understand it, general users can get started, developers can go deep |
| H4 | English–Chinese bilingual | `README.md` (English) + `README.zh-CN.md` (Chinese), language-switch links pointing to each other, aligned section structure |
| H5 | At least three badges | Must include version, license, and applicable platform; CI/coverage/downloads may be added |

## Scoring Model

Uses the five TRACE dimensions plus the five hard-requirement gates:

| Dimension | Core Question | Weight |
| --- | --- | --- |
| T Trust (Factual Credibility) | Are descriptions consistent with code/repository/package metadata, and are links and commands verifiable? | 20% |
| R Reliability (Structural Reliability) | Section order, usability of quick start, copyable commands, no broken links | 20% |
| A Adaptability (Reader Fit) | Accessibility to beginners and experts, layered expression, coverage of target readers | 15% |
| C Convention (Standards Compliance) | Conformity of naming, sections, badges, bilingual support, and visuals | 15% |
| E Effectiveness (Effective Communication) | Can readers quickly understand, try it out, find documentation, and decide to adopt it? | 30% |

Scale of 0–5; weighted total = T×0.20 + R×0.20 + A×0.15 + C×0.15 + E×0.30; percentage score = weighted total × 20. Grades: A ≥ 90 / B ≥ 80 / C ≥ 70 / D ≥ 60 / F < 60.

Gate: all five hard requirements met + no P0 + percentage score ≥ 85 qualifies as a high-quality README; if any hard requirement is unmet, the highest possible verdict is "Release Admissible" and the gaps must be listed. See `references/rubric.md` for full anchors.

## Full Workflow

### Step 1: Fact Gathering (Verify Before Writing)

1. Read target repository metadata such as `package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod` to extract name, version, license, platform, and dependencies.
2. Read source entry points, CLI help, and configuration files to confirm actual capability boundaries and commands.
3. Build a "verifiable facts table": annotate each fact with its source file path; mark anything unverifiable as pending confirmation and do not write it into the README.
4. Check whether every specific number, API name, and command in the existing README matches the source code; exaggeration is a common reason for rejection.

### Step 2: Structure Design and Asset Preparation

1. Choose sections and their order according to `references/structure-guide.md`.
2. Prepare visual assets: logo/banner, at least one feature screenshot or GIF, and optionally an architecture diagram; confirm local paths and alt text.
3. Build an English–Chinese section alignment table according to `references/bilingual-guide.md`.
4. Prepare at least three badges: version, license, and applicable platform (required); optionally CI, coverage, and downloads.

### Step 3: Evaluate the Existing README (If Applicable)

1. Run `python scripts/validate_readme.py <readme-path>` to obtain automated checks on factual fields, badges, images, bilingual support, and sections.
2. Check the 0–5 anchors in `references/rubric.md` item by item, and manually verify that images genuinely reflect the project and that commands actually run.
3. Fill in `assets/scorecard.json`, then run `python scripts/score.py --input <scorecard.json> --format markdown`.
4. Issue a verdict based on the hard-requirement gate.

### Step 4: Write or Rewrite

1. Copy the skeleton from `assets/README.template.md` and fill it from the facts table.
2. When rewriting, preserve all correct original information and fix only inaccuracies, omissions, and expression problems; do not fabricate unverified capabilities.
3. Rewrite using the three-layer expression method in `references/rewrite-playbook.md`: one-sentence positioning at the top → usage steps in the middle → deep-dive links at the end.
4. Generate the English `README.md` and Chinese `README.zh-CN.md`, adding mutual language-switch links.

### Step 5: Re-evaluation and Gate Check

1. Re-run the check script and scoring script on the rewritten draft.
2. Confirm all five hard requirements are met and the score is no lower than before rewriting.
3. If the gate fails, return to the corresponding dimension to fix it and re-run only the affected checks.

### Step 6: Output Report and Delivery

1. Produce the evaluation report or rewrite notes according to `references/report-template.md`.
2. Attach the fact-verification table, badge sources, image inventory, and bilingual alignment check results.
3. State explicitly that the score depends on repository state and the time of inspection, and is not an absolute conclusion.

## Minimal Workflow

1. Run `scripts/validate_readme.py`.
2. Check satisfaction of the five hard requirements.
3. Output "Pass/Fail + to-do list"; escalate to the full workflow if fabricated facts or broken links are found.

## Usage Constraints

- Do not assign a score without reading the repository metadata and source code.
- Do not fabricate features, numbers, badges, or screenshots; mark any unverifiable fact as pending confirmation.
- Do not relax the five hard requirements in pursuit of a higher total score.
- English and Chinese versions must be semantically consistent; the English version must not claim support for a feature that the Chinese version omits or contradicts.
- Privacy boundary: no real keys, tokens, or internal credentials in the README or report; always use placeholders in examples.
