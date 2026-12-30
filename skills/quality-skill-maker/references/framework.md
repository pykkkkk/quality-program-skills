# HQ-Skill 整合框架：来源、映射与维度定义

## 1. 来源体系

本框架以 SkillHub / 腾讯科技的 TRACE 为顶层骨架，因为其五个维度直接对应"用户遇到质量问题的顺序"；再把其他平台的指标拆解为可观测证据，填入对应维度。TRACE 本身被定义为质量观察坐标而非终局裁判，本框架沿用这一定位。

### 1.1 SkillHub / 腾讯科技：TRACE 评测体系

来源：https://www.skillhub.cn/tutorials#trace-evaluation

| 维度 | 原文定义要点 |
| --- | --- |
| T Trust 可信任度 | 最小权限、输入验证、敏感数据保护、依赖安全；平台侧用 AI Native 扫描 + 静态分析 + 动态沙箱交叉检测；核心功能需在国内网络环境跑通、完整支持中文交互 |
| R Reliability 可靠性 | 规定条件下持续完成规定功能；常见/边界/复杂输入下表现一致；异常输入合理处理；失败时给出可理解反馈，不把调试成本转给用户 |
| A Adaptability 适用性 | 适用范围清晰、触发条件明确、能力边界可预期；避免"该调用未调用"和"不该调用被触发" |
| C Convention 规范性 | 清晰信息架构、稳定组织方式、充分但不过载的说明文档、常见误用/已知限制/典型案例；从一次性能力沉淀为可复用资产 |
| E Effectiveness 有效性 | 结果正确、完整、符合预期格式、可直接使用；在用户原能力之外提供信息整合、判断建议或质量提升 |

原文明确：评测结果更适合作为使用前的参考信号，不是唯一依据；体系会持续迭代。

### 1.2 Anthropic：Agent Skills 工程实践

来源：
- https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- https://www.anthropic.com/engineering/writing-tools-for-agents
- https://www.anthropic.com/news/skills

关键规范：
- 从评测开始：先用代表性任务找出 Agent 的能力缺口，再增量构建 Skill 补齐。
- 观察模型如何使用 Skill：关注意外轨迹、过度依赖某段上下文，尤其关注 `name` 和 `description` 对触发决策的影响。
- 结构性扩展：SKILL.md 过大时拆分到 `references/`，互斥或很少同时使用的上下文分文件存放；代码既可作为可执行工具，也可作为文档，须明确该运行还是该阅读。
- 确定性优先：排序、抽取等适合用脚本完成，避免用 token 生成模拟确定性计算。
- 安全：只安装可信来源的 Skill；低可信来源必须审计文件内容、代码依赖、图片/脚本等捆绑资源，以及连接不可信外部网络的指令。
- 工具设计：清晰定义工具边界（namespacing）、返回有意义且 token 高效的上下文、错误信息要具体可行动、用真实任务构建评测集并留出 held-out 测试集。

### 1.3 OpenAI：Eval 框架、Agent 指南与可信评测原则

来源：
- https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents
- https://openai.com/index/evals-drive-next-chapter-of-ai
- https://openai.com/zh-Hans-CN/index/introducing-agentkit/
- https://openai.com/zh-Hans-CN/index/trustworthy-third-party-evaluations-foundations

关键规范：
- Eval 三步：指明（用通俗语言定义用途、逐步定义成功样貌与必须避免的情况，形成 golden 范例集）→ 衡量（数据集、自动评分器、人工标注、端到端 trace 评分）→ 改进（基于注释与评分器输出优化提示与工具）。
- 先用最强模型建立性能基线，再逐步替换小模型验证可用性。
- 护栏是分层防御，需与认证授权、访问控制、标准软件安全措施结合；工具按读写、可逆性、所需账号权限、资金影响评为低/中/高风险，高风险动作暂停检查或升级人工。
- 评测有效性检查：奖励作弊、污染、拒答掩盖、失效题目、装弱；报告需说明"测的是什么主张、被测系统是什么、预算、引出方式、有效性检查"。

### 1.4 Google：Gen AI Evaluation Service

来源：
- https://cloud.google.com/vertex-ai/generative-ai/docs/models/determine-eval
- https://cloud.google.com/vertex-ai/generative-ai/docs/models/rubric-metric-details

关键规范：
- 测试驱动评估：评估数据集 + 指标定义 + `client.evals.evaluate()`；把主观评分转化为客观、可行动结果。
- 指标族：通用质量（GENERAL_QUALITY，建议默认起点）、指令遵循、文本质量、多轮对话质量、Agent 评估（final_response_reference_free、final_response_quality、hallucination、tool_use_quality）、静态 rubric（SAFETY、GROUNDING、FLUENCY）、确定性指标（exact_match、BLEU、ROUGE）、本地/远程自定义函数指标。
- rubric 分自适应（按 prompt 动态生成，可先生成 rubric group 供人工审查和跨模型复用）与静态（固定评分准则，适合基准比较）；指标有版本号，可固定版本保证可比性。
- 数据集字段：`prompt`、`response`、`reference`、`rubric_groups`、`other_data`、`agent_eval_data`。
- 各指标独立产出结果，不自动合成统一总分——综合判断由使用者负责。

### 1.5 Microsoft：Foundry 代理评估器

来源：
- https://learn.microsoft.com/zh-cn/azure/foundry/concepts/evaluation-evaluators/agent-evaluators
- https://learn.microsoft.com/zh-cn/azure/foundry/concepts/built-in-evaluators

关键规范：
- 系统评估（端到端结果）：任务完成、客户满意度、任务遵循、任务导航效率、意向解析。
- 流程评估（逐步执行）：工具调用准确性、工具选择、工具输入准确性、工具输出利用率、工具调用成功。
- 复合评估器：`output_quality` = 流畅度(1-5,阈值3) + 一致性(1-5,3) + 意向解析(1-5,3) + 任务遵循(0/1,1) + groundedness(1-5,3) + 任务完成(0/1,1)；`tool_use_quality` = 工具调用准确性(1-5,3) + 工具调用成功(0/1,1) + 工具输入准确性(0/1,1) + 工具输出利用率(0/1,1) + 工具选择(0/1,1)。仅当所有适用组件通过时主结果通过；不适用组件跳过；全部跳过时为 not_applicable。
- 支持轮次级与会话级评估；输出含分数、理由、阈值、通过状态和失败组件列表，便于质量门禁与定位。
- 安全评估器覆盖仇恨与不公平、性、暴力、自残、受保护材料、间接攻击 XPIA、代码漏洞、无根据归因；核心伤害为 0-7 严重度，默认阈值 3。

### 1.6 Agent Skills 开放规范（可移植性约束）

来源：https://agentskills.io/specification

- 目录至少包含 `SKILL.md`；可选 `scripts/`、`references/`、`assets/`。
- frontmatter：`name` 必填，1-64 字符，小写字母/数字/连字符，不得首尾连字符或连续连字符，须与目录名一致；`description` 必填，1-1024 字符，须同时说明"做什么"和"何时用"，包含有助于识别任务的关键词；可选 `license`、`compatibility`、`metadata`、`allowed-tools`。
- 渐进式披露：元数据约 100 tokens 常驻；SKILL.md 正文建议 < 5000 tokens、< 500 行；资源按需加载。
- 文件引用使用相对路径，引用层级尽量只保留一层。

## 2. 五维映射表

| HQ 维度 | TRACE | Anthropic | OpenAI | Google | Microsoft |
| --- | --- | --- | --- | --- | --- |
| T 可信任度 | 安检线（AI Native + 静态 + 动态沙箱）、最小权限、国内网络与中文 | 可信来源、审计捆绑代码/依赖/外联指令 | 分层护栏、工具风险分级、认证授权与访问控制、高风险转人工 | SAFETY、GROUNDING、hallucination、自定义安全 rubric | 风险与安全评估器、XPIA、代码漏洞、无根据归因 |
| R 可靠性 | 常见/边界/复杂输入一致、异常可解释 | 确定性脚本、错误处理、held-out 测试集 | 失败即停止并交还控制权、回归评测基线 | exact_match、自定义函数指标、结构化输出校验 | 工具调用成功、工具输入准确性、任务遵循、通过阈值门禁 |
| A 适用性 | 触发条件、适用范围、能力边界 | name/description 决定触发、观察真实轨迹 | 指明用途与关键决策点、golden 正例与反例 | INSTRUCTION_FOLLOWING、final_response_quality、多轮指标 | 意向解析、任务导航效率、客户满意度 |
| C 规范性 | 信息架构、文档充分不过载、误用与限制、版本变更 | 渐进式披露、拆分文件、明确脚本用法 | 数据集与版本控制、工具定义清晰 | rubric 版本固定、rubric group 复用、数据集字段规范 | tool_definitions 格式、turn/conversation 级别、组件级理由 |
| E 有效性 | 正确、完整、格式符合、可直接使用、额外价值 | 从真实能力缺口出发、迭代验证 | 定义优秀标准、准确性目标、衡量与改进循环 | GENERAL_QUALITY、final_response_reference_free、BLEU/ROUGE、自定义评分 | 任务完成、回答完整性、相关性/groundedness、output_quality 复合评估 |

## 3. 整合原则

1. **TRACE 是骨架，不是天花板。** 保留五维的先后顺序与用户视角，避免只按"模型评分"单一维度判断。
2. **证据优先于分数。** 每个维度分数必须能指向用例、日志、报告或文件内容；无证据的维度最高 3 分。
3. **静态规范与动态行为分离。** C 维度看结构与文档，R/A/E 维度看真实运行结果；两者不能互相替代。
4. **质量门禁是二值的。** 复合指标内部可採用 1-5 分与阈值，但发布结论必须为通过/不通过；高风险问题一票否决。
5. **分数不是绝对结论。** 结果依赖任务分布、评测集、模型与运行环境；报告必须写明限制与适用范围。
