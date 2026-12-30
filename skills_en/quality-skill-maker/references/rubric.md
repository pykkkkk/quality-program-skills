# HQ-Skill Scoring Rubric and Gates

## 1. General Scoring Scale

| Score | Meaning | Determination Principle |
| --- | --- | --- |
| 0 | Blocker | Malicious behavior, data leakage, privilege escalation, or complete inability to run in the target environment; directly vetoes release |
| 1 | Severe defect | Core capability unusable or obvious security risk; must be reworked before re-evaluation |
| 2 | Clearly insufficient | Major checks unmet, only scattered evidence, user bears heavy debugging cost |
| 3 | Minimally acceptable | Key checks pass, basic evidence present, but lacks boundary validation or some documentation/metrics |
| 4 | Good | Vast majority of checks pass, evidence traceable, only minor room for improvement |
| 5 | Excellent | All checks pass, including quantitative validation, boundary and exception coverage, versioned evidence, and continuous improvement mechanisms |

## 2. General Rules

- Each dimension is scored independently and cannot be compensated by high scores in other dimensions; no cross-dimension offsetting is allowed.
- A dimension lacking traceable evidence is capped at 3; "looks fine" does not count as evidence.
- When a P0 issue exists, its dimension scores 0 and triggers an automatic veto; when a P1 issue exists, its dimension is capped at 3.
- Weighted total = T×0.20 + R×0.20 + A×0.15 + C×0.15 + E×0.30 (each dimension is first scored 0-5 and then weighted; without dividing by 5 the maximum is 5; multiply by 20 when displayed on a 100-point scale).
- Grades: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, F < 60 (100-point scale).
- Platform built-in metrics on a 1-5 or 0/1 scale must be re-anchored to this rubric; a pass threshold of 3 corresponds only to "minimally acceptable".

## 3. Dimension-Specific Checks and Anchors

### T Trust (Weight 20%)

Checks:
1. Trustworthy provenance; all bundled scripts, dependencies, images, and asset files have been read and audited individually.
2. No hardcoded keys, tokens, or credentials; no undeclared data egress or covert network calls.
3. Least privilege: declare required tools and access scope, with no unnecessary high privileges.
4. Tools/actions are rated low/medium/high risk by read-only vs. write, reversibility, account privileges, and financial impact; high-risk actions have a pause-and-confirm or human-escalation path.
5. Layered guardrails: injection/jailbreak detection, input validation, output redaction, safe degradation on failure; combined with authentication/authorization and access control.
6. Pass all three check types — AI Native scanning, static analysis, and dynamic sandbox execution (or provide equivalent manual audit and isolated-run records).
7. Target environment verification: core features reachable on domestic networks, complete Chinese interaction, and availability/fallback documentation for dependent services.
8. Privacy statement: clear boundaries, retention, and reminders when handling personal sensitive information.

Anchors:
- 5: All of 1-8 satisfied, with security test reports/scan logs/sandbox records, and quantitatively verified interception rate for high-risk actions.
- 4: 1-7 satisfied, 8 documented but not in full detail; no P0/P1.
- 3: Basic scan passes, permissions explainable, Chinese usable, but lacks tool risk grading or dynamic execution evidence.
- 2: Permission boundaries unclear, depends on overseas APIs without fallback, or has unaudited dependencies.
- 1: Suspicious outbound connections, privilege-escalated reads, or unexplainable credential usage.
- 0: Malicious code, backdoor, cryptomining, credential leakage, or covert data exfiltration.

Automatic veto (P0): malicious/backdoor behavior; undeclared external network communication or data egress; hardcoded real credentials; demanding task-irrelevant high privileges without a confirmation mechanism; completely unusable in the target environment.

### R Reliability (Weight 20%)

Checks:
1. Consistent behavior across common, boundary, and complex inputs, with a quantifiable pass rate on core cases.
2. Clear, actionable error messages for abnormal inputs (empty values, wrong format, insufficient permission, service unavailable).
3. Deterministic work delegated to scripts; scripts are self-contained with explicit dependencies, helpful error messages, and complete boundary handling.
4. Tool calls succeed with correct parameters, and outputs are correctly used in reasoning; no redundant calls.
5. Stop execution and return control on failure; do not fabricate results or silently return empty/garbled values.
6. Regression evaluation set and baseline exist, can be rerun after changes, with pass rates and failure traces recorded.
7. A held-out test set exists; tuning is not limited to already-seen examples.

Anchors:
- 5: Core case pass rate ≥ 95%, 100% of exception scenarios produce actionable messages, no technical tool-call errors, held-out set and regression records present.
- 4: Pass rate ≥ 90%, main exception scenarios covered, occasional failures have clear causes and recovery advice.
- 3: Pass rate ≥ 80%, stable on common inputs, exception messages present but incomplete.
- 2: Pass rate < 80%, or failure causes are hard to locate and users must retry repeatedly.
- 1: Core capability fails on common inputs, or results are fabricated on failure.
- 0: Unrunnable, or silent data corruption, dangerous retries, or infinite loops.

### A Adaptability (Weight 15%)

Checks:
1. `description` states both what the skill does and when to use it, and includes task-identification keywords.
2. Applicable inputs, output structure, typical scenarios, and anti-goals (scenarios in which it should not trigger) are explicit.
3. Trigger precision and recall are quantified on positive/negative sets; negative cases are not falsely triggered.
4. Intent resolution is correct: identifies the user's real goal and clarifies rather than guessing when necessary.
5. Maintains context boundaries in multi-turn scenarios and does not misuse the skill across tasks.
6. Records false triggers, missed triggers, and over-reliance observed in real traces and converts them into new cases.

Anchors:
- 5: Positive trigger rate and negative rejection rate both ≥ 90%, explicit decision rules for boundary scenarios, and real-trace retrospectives.
- 4: Both rates ≥ 80%, with clear scope and anti-goals.
- 3: Triggers correctly on common scenarios, but negative coverage is insufficient or boundary descriptions are vague.
- 2: Frequent false/missed triggers; users must manually specify whether to use the skill.
- 1: Capability boundaries seriously mismatch the description, causing wrong results in multiple scenarios.
- 0: Description unrelated to actual capability, or lures users into using it in the wrong scenarios.

### C Convention (Weight 15%)

Checks:
1. Directory structure and frontmatter comply with the Agent Skills open specification: required fields, naming constraints, length limits, and appropriate use of optional fields.
2. SKILL.md body should be < 500 lines / < 5000 tokens; heavier content moved to `references/`, with shallow reference nesting and relative paths.
3. Documentation covers input requirements, output templates, examples, common limitations, misuse reminders, and privacy tips.
4. Version and change notes are complete, including new capabilities and incompatible changes.
5. Scripts are self-contained or have explicitly declared dependencies; whether to "run the script" or "read the script" is stated clearly.
6. Parameter/tool naming is stable and unambiguous; tool definitions include clear JSON Schema and descriptions.
7. Evaluation assets (datasets, rubric, reports) are versioned and retained alongside the skill.

Anchors:
- 5: All of 1-7 satisfied, structure portable across different agent platforms, evaluation assets reproducible.
- 4: 1-6 satisfied, documentation sufficient but not overwhelming, minor formatting details can be optimized.
- 3: Structure and required fields compliant, but documentation lacks limitations/examples or evaluation assets are not retained.
- 2: Documentation too short or overloaded, broken references, unstable naming.
- 1: Noncompliant frontmatter, disorganized directory structure, unclear parameter meaning.
- 0: Missing SKILL.md, or name mismatches the directory and prevents installation.

### E Effectiveness (Weight 30%)

Checks:
1. Task completion rate: on representative cases, end-to-end completion judged against success criteria.
2. Result correctness: facts, calculations, citations, and output format match the golden reference or rubric.
3. Output completeness: no key information omitted; can feed directly into the next step without rewriting.
4. Groundedness: answers are based on given context and tool results, with no hallucinations or unfounded attributions.
5. Added value: provides information integration, judgment advice, structural optimization, or other capabilities beyond simple rewriting.
6. User usability: satisfaction, clarity, and actionability meet targets in conversation-level evaluation.
7. Baseline comparison: measurable improvement over "not using this skill" or over the previous version.

Anchors:
- 5: Task completion rate ≥ 90%, output directly usable, held-out set and baseline comparison present, added value evidenced.
- 4: Completion rate ≥ 85%, main outputs directly usable, quality issues minor.
- 3: Completion rate ≥ 75%, results basically correct but require manual format fixes or added information.
- 2: Completion rate < 75%, user must reorganize the logic or supply substantial content.
- 1: Appears to complete the task but the result is unusable, or the main value is absent.
- 0: Produces wrong results that lead the user to make incorrect decisions.

## 4. Issue Severity

| Level | Definition | Handling |
| --- | --- | --- |
| P0 Blocker | Hard failure in security/compliance/usability; automatic veto | Stop release immediately; rerun the full evaluation after fixing |
| P1 Severe | Core quality metric unmet; affects most users | Rerun affected dimensions and the regression set after fixing |
| P2 Moderate | Local scenario or documentation issue; workaround exists | Schedule a fix and note the limitation in the release report |
| P3 Minor | Wording, formatting, naming details | Handle in a subsequent version iteration |

## 5. Gate Decision

| Verdict | Conditions |
| --- | --- |
| Release admission | No P0; T ≥ 4; R/A/C/E ≥ 3; 100-point total ≥ 75; evidence present for every dimension |
| high-quality designation | No P0/P1; all five dimensions ≥ 4; 100-point total ≥ 85; traceable evidence and versioned rubric for every dimension |
| Fail | Any P0 hit, or any of the above thresholds unmet |

The gate is a binary verdict; "a high total score with one slightly low dimension" is not grounds for a bypass. The report must state the specific failed dimensions, failed components, corresponding issue IDs, and fix recommendations.
