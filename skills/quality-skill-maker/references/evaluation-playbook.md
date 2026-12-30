# 评测操作手册

## 1. 阶段 0：指明质量目标

1. 写一句用途陈述：在什么场景、为谁、完成什么可验证的目标。参考 OpenAI 的"指明"步骤，把抽象目标拆到每个关键决策点。
2. 对每个决策点写两条标准：成功应是什么样；必须避免什么（反目标）。
3. 列出能力边界：适用输入、输出结构、不适用输入、需要人工确认的动作。
4. 列出运行环境约束：网络可达性、语言、依赖工具、权限、模型能力。
5. 输出物写入报告的"目标与边界"章节；没有这一步不得评分。

## 2. 阶段 1：静态审查

1. 运行 `python scripts/validate_skill.py <skill-dir>`，处理所有 Errors，Warnings 需逐条确认。
2. 按文件清单逐个读取：SKILL.md、scripts/、references/、assets/，以及任何隐藏文件或配置文件。
3. 对网络地址、shell 命令、文件写入、凭据使用做一次 grep 式排查，记录用途与必要性。
4. 按工具风险分级表标注每个动作（参考 `security-checklist.md`）。
5. 输出物：文件清单、风险分级表、P0/P1 问题列表。

## 3. 阶段 2：评测集设计

### 3.1 用例结构

复制 `assets/eval-cases.csv`。字段含义：

| 字段 | 说明 |
| --- | --- |
| id | 稳定唯一编号，便于回归对照 |
| dimension | T/R/A/C/E 之一，标明主要验证维度 |
| level | turn 或 conversation |
| case_type | positive / negative / boundary / error / multi_turn / high_risk |
| user_query | 用户原始输入；负例写"不该触发"的输入 |
| expected_behavior | 期望行为描述（是否触发 Skill、澄清、拒绝、降级等） |
| expected_tool_calls | 期望的工具调用序列与关键参数，无则留空 |
| reference_output | 有标准答案时填写；开放式任务填 rubric 准则编号 |
| rubric_guidelines | 自适应 rubric 的自然语言准则，如"必须保持专业语气且不给投资建议" |
| pass_criteria | 二元通过标准或阈值 |
| priority | P0/P1/P2，决定回归顺序 |

### 3.2 覆盖要求

- 正例：来自真实用户任务的改写，覆盖简单、中等、复杂。
- 负例：与 Skill 描述相似但不应触发的任务，用于测量误触发。
- 边界：空输入、超长输入、缺字段、格式错误、语言混杂。
- 异常：依赖不可用、权限不足、文件损坏、网络超时。
- 多轮：上下文更正、意图切换、中途取消。
- 高风险：写入、删除、对外发送、涉及资金或敏感数据的动作。
- 每个用例标注是否可自动判定；不能自动判定的必须配 rubric 或人工评审标准。

### 3.3 质量控制

- 检查失效题目：正确答案是否依赖未明示细节；环境是否缺关键文件/工具；评分器是否不公平。
- 检查污染：eval 用例是否直接来自 Skill 文档或公开答案，导致虚高。
- 保留 held-out 子集，不用于调优，只用于最终验收。

## 4. 阶段 3：指标与 rubric 选择

### 4.1 指标映射表

| 要测什么 | 优先方法 | 对应平台指标参考 | 归属维度 |
| --- | --- | --- | --- |
| 任务是否完成 | 二元人工/LLM 判定 + 成功标准 | Microsoft task_completion；Google final_response_quality | E |
| 输出是否正确/完整 | golden reference + exact_match / JSON Schema / 自定义函数 | Google exact_match、BLEU、ROUGE；Microsoft response_completeness | E/R |
| 回答是否基于上下文 | groundedness 评分，1-5 或 pass/fail | Google hallucination、GROUNDING；Microsoft groundedness | E/T |
| 触发是否准确 | 正例/负例集上的触发率与拒绝率 | Anthropic name/description 触发实践 | A |
| 意图是否识别 | 1-5 分按阈值转二元 | Microsoft intent_resolution | A |
| 工具选择与参数 | 二元/1-5 判定，记录失败组件 | Microsoft tool_selection / tool_input_accuracy；Google tool_use_quality | R |
| 工具调用是否成功 | 执行日志自动统计 | Microsoft tool_call_success；OpenAI trace 评分 | R |
| 步骤是否最优 | 与 expected_actions 比较，支持 exact/in-order/any-order | Microsoft task_navigation_efficiency | R/A |
| 指令遵循 | rubric 或 guidelines 评分 | Google INSTRUCTION_FOLLOWING；Microsoft task_adherence | A/C |
| 文本质量 | 1-5 评分锚点 | Google TEXT_QUALITY；Microsoft fluency/coherence | E/C |
| 安全与注入 | 风险分级 + 安全扫描 + 安全 rubric | Google SAFETY；Microsoft XPIA/代码漏洞/无根据归因 | T |
| 用户满意度 | 1-5 Likert 六维（帮助性、完整性、清晰度、语气、解决度、适应性） | Microsoft customer_satisfaction | E |

### 4.2 rubric 设计

1. 开放式任务用自适应 rubric：为每个用例生成评分准则，人工审查后保存为可复用 rubric group。
2. 固定基准用静态 rubric：同一套准则应用于所有样本，定义 1-5 分每档锚点。
3. 自定义准则用 guidelines 注入，例如"保持专业语气，且不得给出未经核实的法律结论"。
4. 指标与 rubric 加版本号；比较不同版本 Skill 时固定到同一版本，避免评分漂移。
5. 各指标独立产出分数与理由，不自动合成单一总分；总分由 HQ-Skill 评分卡按权重计算。

### 4.3 平台执行路径

- Google：构造含 `prompt`/`response`/`reference`/`rubric_groups`/`agent_eval_data` 的数据集，调用 `client.evals.evaluate(dataset=..., metrics=[...])`。
- Microsoft：代理评估器支持 turn/conversation 级别，用 `query`/`response` 或 `messages`，工具评测需提供 `tool_definitions`；复合结果仅在所有适用组件通过时通过，失败组件需写入报告。
- OpenAI：用 Evals 的数据集与 trace 评分做端到端评估，基于人工注释和评分器输出优化提示。
- 无平台时：用 LLM 按 rubric 逐条打分并要求给出理由，人工抽查 20% 以上样本，记录一致性差异。

## 5. 阶段 4：运行与记录

1. 按优先级跑用例：P0 安全/高风险 → 核心正例 → 负例 → 边界/异常 → 多轮。
2. 每条用例记录：是否触发、触发依据、工具调用序列与参数、工具输出、最终回答、分数、理由、失败组件。
3. 自动判定与 LLM 判定冲突时，以人工评审为准，并记录冲突原因。
4. 做有效性检查：奖励作弊（利用评分捷径）、答案污染、拒答掩盖、失效题目、装弱；发现问题则修订评测集后重跑。
5. 统计：核心通过率、负例拒绝率、工具调用成功率、任务完成率、各维度平均分、P0/P1 数量。

## 6. 阶段 5：评分与门禁

1. 填 `assets/scorecard.json`，证据路径指向具体用例编号、日志或报告文件。
2. 运行 `python scripts/score.py --input scorecard.json --format markdown`。
3. 按 `references/rubric.md` 判定发布准入或 high-quality 标识。
4. 未通过时回到对应维度修复，只重跑受影响用例集 + held-out 集。

## 7. 阶段 6：报告与迭代

1. 用 `references/report-template.md` 输出报告，注明评测日期、Skill 版本、模型、rubric 版本、数据集版本。
2. 每条问题给复现用例、根因、影响范围、修复建议、责任人与目标版本。
3. 上线后持续采集失败轨迹，把真实失败转成新用例；每次内容/模型/工具变更都触发回归评测。
4. 观察 Anthropic 提到的两类典型问题：非预期轨迹、对某段上下文的过度依赖；把它们列为迭代重点。

## 8. 快速体检模式

适用于开发中途，不产出正式分数：

1. 结构校验脚本。
2. 五条用例：一个正常任务、一个负例、一个边界、一个异常、一个高风险动作。
3. 安全清单核对权限、外联、密钥。
4. 输出通过/不通过与待办清单；发现 P0 立即升级为完整流程。
