---
name: quality-readme-maker
version: 1.0.0
description: 面向 Agent、Skill、MCP Server 与开源项目的 README 质量门禁与改写框架。基于 GitHub 官方文档、awesome-readme、standard-readme、makeareadme、MCP servers 与 Anthropic skills 的规范，检查并改写 README，使其事实准确、图文并茂、雅俗共赏、中英双语、至少三个徽章。当需要评价、审查、打分、改写或撰写 README，或需要生成项目/仓库说明文档时使用。
metadata:
  version: "1.0.0"
  updated: "2026-12-30"
---

# README 质量门禁与改写

## 目的

把 README 从"有一段说明"推进到**事实扎实、图文并茂、雅俗共赏、中英双语、徽章齐备**的高质量项目门面。本技能既能评分诊断，也能直接产出改写稿。

框架来源与映射见 `references/framework.md`；评分量规见 `references/rubric.md`；结构与写法规范见 `references/structure-guide.md`；双语规范见 `references/bilingual-guide.md`；改写流程见 `references/rewrite-playbook.md`；报告模板见 `references/report-template.md`。

## 何时使用与流程选择

- 评价现有 README：执行评分流程（步骤 1-5），产出评分卡与问题清单。
- 撰写新 README：执行撰写流程（步骤 2-4 + 6），从模板生成双语 README。
- 改写现有 README：执行完整流程（步骤 1-6），先评分再改写再复评。
- 只检查某一项：徽章问题读 `references/structure-guide.md` 徽章章节；双语问题读 `references/bilingual-guide.md`；事实准确性读 `references/rewrite-playbook.md` 事实核验段。
- 用户只要结论：仍先运行检查脚本再给分，禁止凭 README 第一印象下结论。

## 五项硬要求

| 编号 | 要求 | 判定要点 |
| --- | --- | --- |
| H1 | 基础信息扎实 | 名称、用途、安装、示例、限制、许可证与仓库/代码实际内容一致，可验证 |
| H2 | 图文并茂 | 至少 1 张有效图片（logo/banner/截图/GIF/架构图），路径可达且有 alt 文本 |
| H3 | 雅俗共赏 | 一句话定位 + 分层结构：小白看得懂、一般用户能上手、开发者能深入 |
| H4 | 中英双语 | `README.md`（英文）+ `README.zh-CN.md`（中文），语言切换链接互指，章节结构对齐 |
| H5 | 至少三个徽章 | 必须含版本、许可证、适用平台三类，可加 CI/覆盖率/下载量 |

## 评分模型

采用 TRACE 五维 + 五项硬要求门禁：

| 维度 | 核心问题 | 权重 |
| --- | --- | --- |
| T Trust 事实可信 | 描述是否与代码/仓库/包元数据一致，链接与命令是否可验证 | 20% |
| R Reliability 结构可靠 | 章节顺序、快速开始可用性、命令可复制、无坏链 | 20% |
| A Adaptability 读者适配 | 雅俗共赏、分层表达、目标读者覆盖 | 15% |
| C Convention 规范合规 | 命名、章节、徽章、双语、图文的规范性 | 15% |
| E Effectiveness 有效传达 | 读者能否快速理解、试用、找到文档并决定采用 | 30% |

0-5 分制，加权总分 = T×0.20 + R×0.20 + A×0.15 + C×0.15 + E×0.30，百分制 = 加权总分 × 20。等级 A ≥ 90 / B ≥ 80 / C ≥ 70 / D ≥ 60 / F < 60。

门禁：五项硬要求全部满足 + 无 P0 + 百分制 ≥ 85 才算高质量 README；任一硬要求未满足，最高只能给"发布准入"且必须列出缺口。完整锚点见 `references/rubric.md`。

## 完整流程

### 步骤 1：事实采集（先核验，再动笔）

1. 读取目标仓库的 `package.json` / `pyproject.toml` / `Cargo.toml` / `go.mod` 等元数据，提取名称、版本、许可证、平台、依赖。
2. 读取源码入口、CLI help、配置文件，确认实际能力边界与命令。
3. 列出"可验证事实表"：每条事实标注来源文件路径；无法验证的标注为待确认，不得写进 README。
4. 检查现有 README 的每个具体数字、API 名、命令是否与源码一致；夸大是常见退回原因。

### 步骤 2：结构设计与素材准备

1. 按 `references/structure-guide.md` 选择章节与顺序。
2. 准备图片素材：logo/banner、至少一张功能截图或 GIF、可选架构图；确认本地路径与 alt 文本。
3. 按 `references/bilingual-guide.md` 建立中英章节对齐表。
4. 准备三个以上徽章：版本、license、适用平台（必需），可选 CI、覆盖率、下载量。

### 步骤 3：评价现有 README（如适用）

1. 运行 `python scripts/validate_readme.py <readme-path>`，获取事实字段、徽章、图片、双语、章节的自动检查结论。
2. 逐项核对 `references/rubric.md` 的 0-5 锚点，人工核验图片是否真实反映项目、命令是否可运行。
3. 填写 `assets/scorecard.json`，运行 `python scripts/score.py --input <scorecard.json> --format markdown`。
4. 按硬要求门禁给出结论。

### 步骤 4：撰写或改写

1. 从 `assets/README.template.md` 复制骨架，按事实表填充。
2. 改写时保留原有正确信息，只修正不实、缺失和表达问题；不编造未验证的能力。
3. 按 `references/rewrite-playbook.md` 的三层表达法改写：开头一句话定位 → 中段使用步骤 → 末尾深入链接。
4. 生成英文 `README.md` 与中文 `README.zh-CN.md`，互加语言切换链接。

### 步骤 5：复评与门禁

1. 对改写稿再次运行检查脚本与评分脚本。
2. 确认五项硬要求全部满足，且分数不低于改写前。
3. 未达标时回到对应维度修复，只重跑受影响检查项。

### 步骤 6：输出报告与交付

1. 按 `references/report-template.md` 输出评价报告或改写说明。
2. 附上事实核验表、徽章来源、图片清单、双语对齐检查结果。
3. 明确说明分数依赖仓库状态与检查时点，不是绝对结论。

## 最小流程

1. 运行 `scripts/validate_readme.py`。
2. 核对五项硬要求的满足情况。
3. 输出"通过/不通过 + 待办清单"；发现事实造假或坏链升级为完整流程。

## 使用约束

- 不在未读取仓库元数据和源码的情况下给分。
- 不编造功能、数字、徽章或截图；无法验证的事实一律标注待确认。
- 不为追求总分放宽五项硬要求。
- 中英双语必须语义一致，不允许英文说支持某功能而中文版本省略或相反。
- 隐私边界：README 与报告中不得出现真实密钥、令牌或内部凭据；示例中一律用占位符。
