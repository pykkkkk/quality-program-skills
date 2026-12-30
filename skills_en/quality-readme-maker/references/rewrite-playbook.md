# README Writing and Rewriting Playbook

## Phase 0: Fact Gathering (Do Not Write Before Verification)

1. Read metadata files: `package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod` / `setup.py`.
2. Extract: project name, version, license, runtime/platform requirements, dependencies, CLI commands, entry files.
3. Read source entry points and CLI help to confirm actual capability boundaries.
4. Build a "verifiable facts table":

| Fact | Value | Source Path | Verifiable |
| --- | --- | --- | --- |
| Name |  | package.json name | Yes |
| Version |  | package.json version | Yes |
| License |  | LICENSE / package.json | Yes |
| Supported Platforms |  | CI matrix / engines | Yes |
| Core Features |  | src/index.ts | Yes |
| Install Command |  | package.json name | Needs testing |

5. Mark facts that cannot be verified as "pending confirmation"; do not write them into the README.
6. Check every number, API name, and command in the existing README item by item; exaggerations must be corrected.

## Phase 1: Automated Check

Run:
```sh
python scripts/validate_readme.py <readme-path> [--zh <zh-readme-path>]
```

Coverage:
- Title presence and consistency with directory/package name
- Short Description length and placement
- Badge count and three required categories (version/license/platform)
- Image count, path existence, alt text
- Section order and License placement
- Bilingual file existence and reciprocal links
- Internal link format (link text on one line)
- Code block language tags

The script performs only deterministic checks; screenshot authenticity, command executability, and semantic consistency must be supplemented by human/model review.

## Phase 2: Scoring

1. Fill in `assets/scorecard.json` with 0–5 scores for each of the five dimensions.
2. Run `python scripts/score.py --input scorecard.json --format markdown`.
3. Issue a verdict based on the five hard-requirement gates; if any hard requirement is unmet, the README cannot be called high quality.

## Phase 3: Rewrite Strategy

### 3.1 Preserve and Correct

- Preserve: correct feature descriptions, working commands, valid images and links.
- Correct: exaggerated numbers, nonexistent APIs, outdated versions, dead links.
- Add: missing hard requirements (bilingual support, badges, images, security boundaries, FAQ).

### 3.2 Three-Layer Expression Rewrite

1. **Above the fold (beginners)**: Title + one-sentence positioning + badges + one result image.
2. **Getting started (general users)**: Install + Quick Start + minimal example + expected output.
3. **Going deep (developers)**: Features / API / Architecture / Config / Contributing / License.

For each paragraph during rewriting, ask: can a beginner understand it? Can a general user copy and run it? Can a developer find the entry point?

### 3.3 Factual Honesty Principle

- Do not fabricate features, numbers, badges, or screenshots.
- State limitations and known issues truthfully.
- Agent/Skill/MCP projects must clearly state permissions, security boundaries, and "when not to use".
- Add a Disclaimer for demo/reference implementations.

## Phase 4: Bilingual Generation

1. Copy the skeleton from `assets/README.template.md`.
2. Write the English version first, then translate section by section according to `references/bilingual-guide.md`.
3. Code blocks, badges, and commands must be completely identical in both versions.
4. Add reciprocal language-switch links at the top.
5. Verify semantic consistency section by section, especially negations and future-tense expressions such as "supports / does not support / plans to support".

## Phase 5: Re-evaluation and Delivery

1. Re-run `validate_readme.py` on the rewritten draft.
2. Re-run the scoring script and confirm the score is no lower than before rewriting.
3. Confirm all five hard requirements are met.
4. Output the report: fact-verification table, badge sources, image inventory, bilingual alignment results, score comparison.
5. State that scores depend on repository state and the time of inspection.

## Phase 6: Reader-Path Test (Required for the E-Dimension 5-Point Anchor)

Automated checks and self-scoring alone are insufficient to prove that a README is "accessible to both beginners and experts". A real reader-path test must be performed:

1. Prepare a README sample written or rewritten according to this skill's standards.
2. Have three **independent** agents role-play three reader types, giving them only the full README text and neither the scoring rubric nor this skill's documentation:
   - Beginner: explain in plain language what the project does, whether it suits them, and list remaining questions;
   - General user: extract prerequisites, minimal commands, and expected output, and judge whether they can get started without reading the source code;
   - Developer: locate entry files and architecture/API documentation, configuration methods, and contribution paths, and judge whether the information is sufficient.
3. Pass criterion: all three reader types must complete their tasks without reading the source code; if any type fails, the E dimension is capped at 4.
4. Record remaining questions raised by readers faithfully, distinguishing "path reachable" from "content details missing": fix failures of the former, and log the latter as improvements.
5. Archive as `reader-path-results.json`, including roles, tasks, results, pass verdicts, and evidence.

Note: agent-simulated readers are not equivalent to real human users; the report must state this limitation.

## Quick Checkup Mode

1. Run the check script.
2. Check the five hard requirements.
3. Output pass/fail plus a to-do list; escalate to the full workflow if fabricated facts or broken links are found.
