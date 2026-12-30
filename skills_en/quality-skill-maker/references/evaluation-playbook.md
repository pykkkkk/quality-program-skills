# Evaluation Playbook

## 1. Phase 0: Specify Quality Objectives

1. Write a one-sentence purpose statement: in what scenario, for whom, and what verifiable goal is achieved. Following OpenAI's "Specify" step, break abstract goals down to each key decision point.
2. Write two criteria for each decision point: what success should look like, and what must be avoided (anti-goal).
3. List capability boundaries: applicable inputs, output structure, inapplicable inputs, and actions requiring human confirmation.
4. List runtime environment constraints: network reachability, language, required tools, permissions, and model capabilities.
5. Record the deliverable in the "Objectives and Boundaries" section of the report; scoring is not permitted without this step.

## 2. Phase 1: Static Review

1. Run `python scripts/validate_skill.py <skill-dir>`, resolve all Errors, and confirm Warnings one by one.
2. Read through every file by inventory: SKILL.md, scripts/, references/, assets/, plus any hidden files or configuration files.
3. Do a grep-style sweep of network addresses, shell commands, file writes, and credential usage, recording purpose and necessity.
4. Label each action using the tool risk grading table (see `security-checklist.md`).
5. Deliverables: file inventory, risk grading table, and P0/P1 issue list.

## 3. Phase 2: Evaluation Set Design

### 3.1 Case Structure

Copy `assets/eval-cases.csv`. Field meanings:

| Field | Description |
| --- | --- |
| id | Stable unique identifier for regression comparison |
| dimension | One of T/R/A/C/E, indicating the primary dimension validated |
| level | turn or conversation |
| case_type | positive / negative / boundary / error / multi_turn / high_risk |
| user_query | Original user input; for negative cases, an input that should not trigger the skill |
| expected_behavior | Expected behavior description (whether to trigger the skill, clarify, refuse, degrade, etc.) |
| expected_tool_calls | Expected tool call sequence and key parameters; leave empty if none |
| reference_output | Fill in when a standard answer exists; for open-ended tasks, fill in the rubric criterion ID |
| rubric_guidelines | Natural-language adaptive rubric criteria, e.g. "must maintain a professional tone and give no investment advice" |
| pass_criteria | Binary pass criterion or threshold |
| priority | P0/P1/P2, determining regression order |

### 3.2 Coverage Requirements

- Positive: rewrites of real user tasks covering simple, medium, and complex cases.
- Negative: tasks similar to the skill description that should not trigger it, used to measure false triggering.
- Boundary: empty input, overly long input, missing fields, malformed format, mixed languages.
- Exception: dependency unavailable, insufficient permission, corrupted files, network timeout.
- Multi-turn: context correction, intent switching, mid-task cancellation.
- High-risk: writes, deletions, outbound sends, and actions involving funds or sensitive data.
- Label each case as automatically judgeable or not; those that cannot be auto-judged must have a rubric or human review standard.

### 3.3 Quality Control

- Check for invalid items: does the correct answer depend on unspecified details; is the environment missing key files/tools; is the grader unfair.
- Check for contamination: are eval cases taken directly from skill documentation or public answers, inflating scores.
- Retain a held-out subset used only for final acceptance, never for tuning.

## 4. Phase 3: Metric and Rubric Selection

### 4.1 Metric Mapping Table

| What to Measure | Preferred Method | Platform Metric Reference | Dimension |
| --- | --- | --- | --- |
| Whether the task is completed | Binary human/LLM judgment + success criteria | Microsoft task_completion; Google final_response_quality | E |
| Whether output is correct/complete | golden reference + exact_match / JSON Schema / custom function | Google exact_match, BLEU, ROUGE; Microsoft response_completeness | E/R |
| Whether the answer is grounded in context | groundedness score, 1-5 or pass/fail | Google hallucination, GROUNDING; Microsoft groundedness | E/T |
| Whether triggering is accurate | trigger rate and rejection rate on positive/negative sets | Anthropic name/description triggering practices | A |
| Whether intent is recognized | 1-5 score converted to binary by threshold | Microsoft intent_resolution | A |
| Tool selection and parameters | Binary/1-5 judgment, recording failed components | Microsoft tool_selection / tool_input_accuracy; Google tool_use_quality | R |
| Whether tool calls succeed | Automatic statistics from execution logs | Microsoft tool_call_success; OpenAI trace scoring | R |
| Whether steps are optimal | Compare against expected_actions, supporting exact/in-order/any-order | Microsoft task_navigation_efficiency | R/A |
| Instruction following | rubric or guidelines scoring | Google INSTRUCTION_FOLLOWING; Microsoft task_adherence | A/C |
| Text quality | 1-5 scoring anchors | Google TEXT_QUALITY; Microsoft fluency/coherence | E/C |
| Security and injection | Risk grading + security scan + safety rubric | Google SAFETY; Microsoft XPIA/code vulnerabilities/ungrounded attribution | T |
| User satisfaction | 1-5 Likert across six facets (helpfulness, completeness, clarity, tone, resolution, adaptability) | Microsoft customer_satisfaction | E |

### 4.2 Rubric Design

1. Use adaptive rubrics for open-ended tasks: generate scoring criteria per case, review manually, and save as a reusable rubric group.
2. Use static rubrics for fixed benchmarks: apply the same criteria to all samples, defining anchors for every level of the 1-5 scale.
3. Inject custom criteria via guidelines, e.g. "maintain a professional tone and must not provide unverified legal conclusions".
4. Version metrics and rubrics; pin to the same version when comparing different skill versions to avoid scoring drift.
5. Each metric produces its own score and rationale without automatically synthesizing a single total; the total is computed by the HQ-Skill scorecard using the weights.

### 4.3 Platform Execution Paths

- Google: build a dataset containing `prompt`/`response`/`reference`/`rubric_groups`/`agent_eval_data` and call `client.evals.evaluate(dataset=..., metrics=[...])`.
- Microsoft: agent evaluators support turn/conversation levels using `query`/`response` or `messages`; tool evaluation requires `tool_definitions`; a composite passes only when all applicable components pass, and failed components must be written into the report.
- OpenAI: use Evals datasets and trace scoring for end-to-end evaluation, and optimize prompts based on human annotations and grader output.
- Without a platform: have an LLM score item by item against the rubric and require rationale, manually spot-check at least 20% of samples, and record consistency discrepancies.

## 5. Phase 4: Execution and Recording

1. Run cases in priority order: P0 security/high-risk → core positive → negative → boundary/exception → multi-turn.
2. For each case record: whether triggered, basis for triggering, tool call sequence and parameters, tool outputs, final answer, score, rationale, and failed components.
3. When automatic and LLM judgments conflict, human review prevails; record the reason for the conflict.
4. Perform validity checks: reward hacking (exploiting grader shortcuts), answer contamination, refusal masking, invalid items, sandbagging; if issues are found, revise the evaluation set and rerun.
5. Compute statistics: core pass rate, negative rejection rate, tool call success rate, task completion rate, mean score per dimension, and P0/P1 counts.

## 6. Phase 5: Scoring and Gates

1. Fill in `assets/scorecard.json`, with evidence paths pointing to specific case IDs, logs, or report files.
2. Run `python scripts/score.py --input scorecard.json --format markdown`.
3. Decide release admission or high-quality designation per `references/rubric.md`.
4. On failure, return to the corresponding dimension for fixes and rerun only the affected case set plus the held-out set.

## 7. Phase 6: Reporting and Iteration

1. Produce a report with `references/report-template.md`, noting evaluation date, skill version, model, rubric version, and dataset version.
2. For each issue provide a reproducing case, root cause, impact scope, fix recommendation, owner, and target version.
3. Continuously collect failure traces after launch and convert real failures into new cases; every change in content, model, or tools triggers a regression evaluation.
4. Watch for the two typical problems identified by Anthropic: unexpected trajectories and excessive reliance on a particular piece of context; list them as iteration priorities.

## 8. Quick Health Check Mode

For mid-development use; does not produce a formal score:

1. Structure validation script.
2. Five cases: one normal task, one negative case, one boundary case, one exception case, and one high-risk action.
3. Security checklist verification of permissions, outbound connections, and keys.
4. Output pass/fail plus a to-do list; escalate immediately to the full workflow if a P0 issue is found.
