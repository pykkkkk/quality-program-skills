# HQ-Skill Integrated Framework: Sources, Mapping, and Dimension Definitions

## 1. Source Lineage

This framework uses SkillHub / Tencent's TRACE as its top-level skeleton because its five dimensions directly correspond to "the order in which users encounter quality issues"; indicators from other platforms are then decomposed into observable evidence and placed into the corresponding dimensions. TRACE itself is defined as a quality observation coordinate rather than a final judge, and this framework retains that positioning.

### 1.1 SkillHub / Tencent: TRACE Evaluation System

Source: https://www.skillhub.cn/tutorials#trace-evaluation

| Dimension | Key Points of the Original Definition |
| --- | --- |
| T Trust | Least privilege, input validation, sensitive data protection, dependency security; platform side uses AI Native scanning + static analysis + dynamic sandbox cross-checks; core features must run on domestic networks and fully support Chinese interaction |
| R Reliability | Consistently performing specified functions under specified conditions; consistent behavior across common/boundary/complex inputs; reasonable handling of abnormal inputs; understandable feedback on failure without shifting debugging costs onto the user |
| A Adaptability | Clear scope of application, explicit trigger conditions, predictable capability boundaries; avoid both "failed to call when it should" and "triggered when it should not" |
| C Convention | Clear information architecture, stable organization, sufficient but not overwhelming documentation, common misuse/known limitations/typical cases; turning a one-off capability into a reusable asset |
| E Effectiveness | Correct, complete, expected-format, directly usable results; providing information integration, judgment advice, or quality improvement beyond the user's baseline capability |

The original text explicitly states that evaluation results are better used as a reference signal before adoption than as the sole basis, and that the system will continue to evolve.

### 1.2 Anthropic: Agent Skills Engineering Practices

Sources:
- https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- https://www.anthropic.com/engineering/writing-tools-for-agents
- https://www.anthropic.com/news/skills

Key specifications:
- Start with evaluations: first use representative tasks to identify the agent's capability gaps, then incrementally build a skill to close them.
- Observe how the model uses the skill: watch for unexpected trajectories and excessive reliance on a particular piece of context, especially the effect of `name` and `description` on trigger decisions.
- Structural scaling: split oversized SKILL.md into `references/`; place mutually exclusive or rarely co-used context in separate files; code can serve both as an executable tool and as documentation, so make clear whether it should be run or read.
- Determinism first: use scripts for sorting, extraction, and similar tasks; avoid generating tokens to simulate deterministic computation.
- Security: install skills only from trusted sources; for low-trust sources, audit file content, code dependencies, bundled assets such as images/scripts, and instructions that connect to untrusted external networks.
- Tool design: define clear tool boundaries (namespacing), return meaningful and token-efficient context, make error messages specific and actionable, build evaluation sets from real tasks, and hold out a test set.

### 1.3 OpenAI: Eval Framework, Agent Guides, and Trustworthy Evaluation Principles

Sources:
- https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents
- https://openai.com/index/evals-drive-next-chapter-of-ai
- https://openai.com/zh-Hans-CN/index/introducing-agentkit/
- https://openai.com/zh-Hans-CN/index/trustworthy-third-party-evaluations-foundations

Key specifications:
- Three Eval steps: Specify (define the purpose in plain language, define success and what must be avoided step by step, and form a golden example set) → Measure (datasets, automated graders, human annotation, end-to-end trace scoring) → Improve (optimize prompts and tools based on annotations and grader output).
- Establish a performance baseline with the strongest model first, then gradually substitute smaller models to verify usability.
- Guardrails are layered defenses that must be combined with authentication/authorization, access control, and standard software security measures; rate tools as low/medium/high risk by read vs. write, reversibility, required account privileges, and financial impact; pause high-risk actions for inspection or escalate to a human.
- Evaluation validity checks: reward hacking, contamination, refusal masking, invalid items, sandbagging; reports must state "which claim is being tested, what system is under test, the budget, the elicitation method, and the validity checks".

### 1.4 Google: Gen AI Evaluation Service

Sources:
- https://cloud.google.com/vertex-ai/generative-ai/docs/models/determine-eval
- https://cloud.google.com/vertex-ai/generative-ai/docs/models/rubric-metric-details

Key specifications:
- Test-driven evaluation: evaluation dataset + metric definitions + `client.evals.evaluate()`; turn subjective scoring into objective, actionable results.
- Metric families: general quality (GENERAL_QUALITY, recommended default starting point), instruction following, text quality, multi-turn conversation quality, agent evaluation (final_response_reference_free, final_response_quality, hallucination, tool_use_quality), static rubrics (SAFETY, GROUNDING, FLUENCY), deterministic metrics (exact_match, BLEU, ROUGE), and local/remote custom function metrics.
- Rubrics come in adaptive form (dynamically generated per prompt; a rubric group can be generated first for human review and cross-model reuse) and static form (fixed scoring criteria suited to benchmark comparison); metrics are versioned and versions can be pinned for comparability.
- Dataset fields: `prompt`, `response`, `reference`, `rubric_groups`, `other_data`, `agent_eval_data`.
- Each metric produces its own result and is not automatically combined into a single overall score — the composite judgment is the user's responsibility.

### 1.5 Microsoft: Foundry Agent Evaluators

Sources:
- https://learn.microsoft.com/zh-cn/azure/foundry/concepts/evaluation-evaluators/agent-evaluators
- https://learn.microsoft.com/zh-cn/azure/foundry/concepts/built-in-evaluators

Key specifications:
- System evaluation (end-to-end outcomes): task completion, customer satisfaction, task adherence, task navigation efficiency, intent resolution.
- Process evaluation (step-by-step execution): tool call accuracy, tool selection, tool input accuracy, tool output utilization, tool call success.
- Composite evaluators: `output_quality` = fluency (1-5, threshold 3) + coherence (1-5, 3) + intent resolution (1-5, 3) + task adherence (0/1, 1) + groundedness (1-5, 3) + task completion (0/1, 1); `tool_use_quality` = tool call accuracy (1-5, 3) + tool call success (0/1, 1) + tool input accuracy (0/1, 1) + tool output utilization (0/1, 1) + tool selection (0/1, 1). The composite passes only when all applicable components pass; inapplicable components are skipped; if all are skipped, the result is not_applicable.
- Supports turn-level and conversation-level evaluation; output includes scores, rationale, thresholds, pass status, and the list of failed components, facilitating quality gates and diagnosis.
- Safety evaluators cover hate and unfairness, sexual content, violence, self-harm, protected material, indirect attack XPIA, code vulnerabilities, and ungrounded attribution; core harm uses a 0-7 severity scale with a default threshold of 3.

### 1.6 Agent Skills Open Specification (Portability Constraints)

Source: https://agentskills.io/specification

- A directory must contain at least `SKILL.md`; `scripts/`, `references/`, and `assets/` are optional.
- frontmatter: `name` is required, 1-64 characters, lowercase letters/digits/hyphens, no leading/trailing hyphen or consecutive hyphens, and must match the directory name; `description` is required, 1-1024 characters, must state both "what it does" and "when to use it", and include keywords that help identify the task; optional fields are `license`, `compatibility`, `metadata`, `allowed-tools`.
- Progressive disclosure: roughly 100 tokens of metadata stay resident; SKILL.md body should be < 5000 tokens and < 500 lines; assets load on demand.
- File references use relative paths, with reference nesting kept to a single level where possible.

## 2. Five-Dimension Mapping Table

| HQ Dimension | TRACE | Anthropic | OpenAI | Google | Microsoft |
| --- | --- | --- | --- | --- | --- |
| T Trust | Security checkpoints (AI Native + static + dynamic sandbox), least privilege, domestic network and Chinese interaction | Trusted sources, auditing bundled code/dependencies/outbound instructions | Layered guardrails, tool risk grading, authentication/authorization and access control, human escalation for high risk | SAFETY, GROUNDING, hallucination, custom safety rubric | Risk and safety evaluators, XPIA, code vulnerabilities, ungrounded attribution |
| R Reliability | Consistency across common/boundary/complex inputs, explainable exceptions | Deterministic scripts, error handling, held-out test set | Stop on failure and return control, regression evaluation baseline | exact_match, custom function metrics, structured output validation | Tool call success, tool input accuracy, task adherence, pass-threshold gates |
| A Adaptability | Trigger conditions, scope, capability boundaries | name/description determine triggering; observe real traces | Specify purpose and key decision points; golden positive and negative examples | INSTRUCTION_FOLLOWING, final_response_quality, multi-turn metrics | Intent resolution, task navigation efficiency, customer satisfaction |
| C Convention | Information architecture, sufficient but not overwhelming documentation, misuse and limitations, version changes | Progressive disclosure, file splitting, explicit script usage | Dataset and version control, clear tool definitions | Pinned rubric versions, rubric group reuse, dataset field conventions | tool_definitions format, turn/conversation levels, component-level rationale |
| E Effectiveness | Correct, complete, expected format, directly usable, added value | Start from real capability gaps, iterative validation | Define excellence criteria, accuracy targets, measure-and-improve loop | GENERAL_QUALITY, final_response_reference_free, BLEU/ROUGE, custom scoring | Task completion, response completeness, relevance/groundedness, output_quality composite |

## 3. Integration Principles

1. **TRACE is the skeleton, not the ceiling.** Preserve the ordering of the five dimensions and the user perspective; avoid judging solely by a single "model score" dimension.
2. **Evidence takes precedence over scores.** Every dimension score must point to a case, log, report, or file content; a dimension without evidence is capped at 3.
3. **Separate static conventions from dynamic behavior.** The C dimension examines structure and documentation, while R/A/E examine real execution results; neither can substitute for the other.
4. **Quality gates are binary.** Composite metrics may internally use 1-5 scores and thresholds, but the release verdict must be pass/fail; high-risk issues are an automatic veto.
5. **Scores are not absolute conclusions.** Results depend on task distribution, the evaluation set, the model, and the runtime environment; reports must state limitations and scope of applicability.
