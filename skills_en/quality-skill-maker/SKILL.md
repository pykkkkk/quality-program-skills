---
name: quality-skill-maker
description: A quality-gate framework for skill development and release quality management. Built on the TRACE skeleton (Trust / Reliability / Adaptability / Convention / Effectiveness) and integrating authoritative evaluation specifications from Anthropic, OpenAI, Google, and Microsoft, it provides structural validation, security auditing, evaluation-set design, rubric scoring, release admission, and iterative improvement workflows. Use when reviewing, accepting, scoring, improving, or pre-release auditing a skill, or when generating a skill quality report.
version: 1.0.0
metadata:
  version: "1.0.0"
  updated: "2026-12-30"
---

# High-Quality Skill Quality Management

## Purpose

Advance a skill under development or about to be released from "it runs" to "trustworthy, reliable, adaptable, conventional, and effective". This skill provides an executable evaluation framework, scoring gates, evaluation workflow, and templates rather than generic quality advice.

For source lineage and cross-mapping, see `references/framework.md`; for item-by-item scoring criteria, see `references/rubric.md`; for evaluation procedures, see `references/evaluation-playbook.md`; for the security audit checklist, see `references/security-checklist.md`; for the report template, see `references/report-template.md`.

## When to Use and Workflow Selection

- Quick mid-development health check: run the "minimal workflow" (Steps 1, 2, and 6).
- Full pre-release acceptance: run the "full workflow" (Steps 1 through 7), producing an evaluation report and a scorecard.
- Reviewing a single issue: route by problem — for security/permission issues read `references/security-checklist.md`; for inaccurate triggering read the A dimension section of `references/evaluation-playbook.md`; for poor output quality read the E dimension section of that file; for structural noncompliance read the convention constraints in `references/framework.md`.
- The user only wants a verdict: still collect evidence before assigning scores; never conclude from impressions alone.

## Quality Model: TRACE + Evaluation Engineering

The five dimensions are ordered from "foundational safeguards" to "final value", complemented by a cross-cutting enabler, "Evaluation Engineering X", which ensures that scores on every dimension are reproducible and traceable.

| Dimension | Core Question | Weight |
| --- | --- | --- |
| T Trust | Can it be used with confidence: security, permissions, privacy, compliance, environment availability | 20% |
| R Reliability | Can it be used consistently: consistent behavior, exception handling, explainable failures | 20% |
| A Adaptability | Should it be used in this scenario: triggering precision, capability boundaries, intent match | 15% |
| C Convention | Can it be understood, maintained, and reused: structure, documentation, versioning, progressive disclosure | 15% |
| E Effectiveness | Is the problem actually solved: task completion, usable output, added value | 30% |
| X Evaluation Engineering | Are there reproducible pieces of evidence for all five dimensions: datasets, rubric, traces, gates | Not scored separately; acts as a prerequisite |

Scoring uses a 0-5 scale, with weighted total = Σ (dimension score ÷ 5 × weight). Grades: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, F < 60. For specific anchors, evidence requirements, and veto items, see `references/rubric.md`.

## Full Workflow

### Step 1: Define Quality Objectives (Specify What "Good" Means First)

1. Write a one-sentence statement of the skill's purpose, target users, and success criteria; list the "should do" and "must avoid" items at each key decision point.
2. Write out capability boundaries, anti-goals (scenarios in which it should not trigger), and known limitations.
3. Clarify the target runtime environment: network reachability, Chinese-language interaction, required tools, and permission scope.
4. Record the above in the objectives section of the evaluation report; do not begin scoring without a defined objective.

### Step 2: Static Structure and Security Review

1. Run the structure validation script to check frontmatter, naming, file references, size, and dangerous patterns:
   `python scripts/validate_skill.py <skill-dir>`
2. Read through SKILL.md and all scripts, reference files, and assets, checking item by item against `references/security-checklist.md`.
3. Label each tool/script with a risk level (read-only/write, reversibility, account privileges, financial impact); high-risk actions must require confirmation or be escalated to a human.
4. Upon finding a P0 issue (malicious code, credential leakage, privilege escalation, or inability to run in the target environment), terminate the workflow immediately and report; do not proceed to scoring.

### Step 3: Build the Evaluation Set

1. Copy `assets/eval-cases.csv` to the working directory and author cases based on real tasks, covering: positive cases, negative cases (should not trigger), boundary inputs, abnormal inputs, multi-turn conversations, and high-risk operations.
2. Prepare golden references for tasks with standard answers; write rubric criteria and scoring anchors for open-ended tasks.
3. Label cases at both turn level and conversation level; record case provenance and priority.
4. Minimum case counts: 5 for a quick health check; 20 for release acceptance, with at least 3 per dimension.
5. Review case validity, excluding invalid items such as "answers depend on unspecified details" or "the environment lacks required files/tools", and record exclusion reasons.

### Step 4: Run the Evaluation

1. Run in order: deterministic checks (JSON Schema, format, exact match) → scripted cases → model review (score by rubric with rationale) → manual spot checks.
2. Record the complete trace: user intent, whether the skill triggered, reason for triggering, tool call sequence, parameters, tool outputs, and final answer.
3. Use conversation-level evaluation for multi-turn tasks; use turn-level evaluation for single-turn tasks.
4. Check evaluation validity: reward hacking, answer contamination, refusal masking, sandbagging, and invalid items; if found, fix the evaluation set and rerun.
5. On platform side, Google Gen AI Evaluation Service or Microsoft Foundry evaluators can execute equivalent metrics; without a platform, reproduce them with LLM review plus human annotation following the metric mapping table in `references/evaluation-playbook.md`.

### Step 5: Scoring and Gates

1. Copy `assets/scorecard.json`, filling in a 0-5 score, evidence path, and issue IDs for each dimension.
2. Run the scoring script:
   `python scripts/score.py --input <scorecard.json> --format markdown`
3. Decide by gates: release admission requires no P0, T ≥ 4, R/A/C/E ≥ 3, and total ≥ 75; the "high-quality" designation requires no P0/P1, all five dimensions ≥ 4, total ≥ 85, and traceable evidence for every dimension.
4. If a dimension lacks evidence, its score must not exceed 3; any P0 issue is an automatic failure regardless of the total score.

### Step 6: Produce the Report and Drive Fixes

1. Generate a report following `references/report-template.md`, including the score table, gate conclusion, issue list, evidence paths, and limitations.
2. Classify issues as P0/P1/P2/P3, giving each a reproducing case, root cause, fix recommendation, and owner.
3. Explicitly state that scores are quality observation signals rather than absolute conclusions: results depend on task distribution, the evaluation set, and the runtime environment.

### Step 7: Post-Launch Monitoring and Iteration

1. Retain versions of the evaluation set and rubric; run regression tests whenever skill content, the model, or tools change.
2. Collect real failure traces and convert them into new cases; watch for false triggering, excessive context dependence, and abnormal call paths.
3. Record version changes and incompatible changes; rerun the gates before every release.

## Minimal Workflow (Quick Mid-Development Health Check)

1. Run `scripts/validate_skill.py`.
2. Check with 5 cases: a normal task, a negative trigger, one boundary input, one abnormal input, and one high-risk action.
3. Verify permissions and network calls against `references/security-checklist.md`.
4. Output only "pass/fail + to-do list" without a formal score; escalate to the full workflow if a P0 issue is found.

## Usage Constraints

- Do not assign scores without reading the actual files and running the cases.
- Do not treat platform metric names as conclusions; ground every judgment in observable evidence.
- Do not relax the P0/P1 gates to raise the total score.
- Keep scoring criteria consistent with the source framework; when adding metrics, first update the mapping table in `references/framework.md`.
- Privacy boundary: this skill does not read or retain user business data; evidence paths in the scorecard serve only as indexes and must not contain real credentials or sensitive information.
