# quality-skill-maker 1.0.0

公开版本统一为 1.0.0，提供 Skill 开发与发布质量管理的质量门禁框架。

## 新增

- TRACE 五维质量模型与评测工程层，配套结构校验、安全审计、评测集设计、rubric 评分与发布准入流程。
- `scripts/validate_skill.py`、`scripts/security_scan.py`、`scripts/score.py` 与评测集、评分卡模板。

## 修复

- `scripts/validate_skill.py` 扫描自身源码时不再把危险模式正则字面量误报为命中。
- `scripts/validate_skill.py` 移除对平台私有字段 `agent_created` 的警告，避免对通用开源 Skill 误报；frontmatter 同步移除该字段与重复的展示字段，只保留通用 `name` / `description` / `version` / `metadata`。
- frontmatter 补齐 `metadata.version` 与 `metadata.updated`，并在使用约束中加入隐私边界。

## 验证

- `scripts/validate_skill.py` 对四个 skill 目录实测 PASS（0 errors, 0 warnings）。
- 静态校验不替代真实触发率与读者路径评测，相关缺口见限制说明。
