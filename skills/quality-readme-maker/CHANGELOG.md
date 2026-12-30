# quality-readme-maker 1.0.0

公开版本统一为 1.0.0，提供面向 Agent、Skill、MCP Server 与开源项目的 README 质量门禁和改写框架。

## 新增

- 五项硬要求（事实扎实、图文并茂、雅俗共赏、中英双语、≥3 徽章）与 TRACE 五维评分及门禁。
- 结构检查 `scripts/validate_readme.py`、评分脚本 `scripts/score.py`、自检 `scripts/self_check.py` 与中英双语 README 模板。

## 修复

- 徽章图片语法不再被误计为功能截图，避免无图 README 漏报 `NO_IMAGE`。
- frontmatter 移除平台私有 `agent_created` 标记，保留通用 Skill 元数据。

## 验证

- `scripts/self_check.py` 实测 11/11 通过；五项硬要求与评分门禁由 `scripts/score.py` 复核。
- 分数依赖仓库状态与检查时点，不是绝对结论。
