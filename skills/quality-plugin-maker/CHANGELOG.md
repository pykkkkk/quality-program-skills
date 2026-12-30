# quality-plugin-maker 1.0.0

公开版本统一为 1.0.0，提供 DeepSeek Harness（DSH）插件的质量门禁与可复现验证工具。

## 新增

- Q1–Q7 + X 通用插件质量特征与 DSH 契约映射，覆盖 host 插件、agent preset 与 client UI 三种安装面。
- 静态契约检查 `scripts/validate_plugin.py`、安全红线清单、评分门禁 `scripts/score.py` 与四个夹具回归 `scripts/self_check.py`。

## 修复

- 兼容声明按 `engines.dsh` 与 peer 版本窗判定，不再把展示字段 `dshTarget` 当作内核契约。
- frontmatter 移除平台私有 `agent_created` 标记，保留通用 Skill 元数据。
- patch 校验按 op 列表模型处理覆盖式 op，新增 `PATCH_OP_NO_TARGET` 捕获静默失效。

## 验证

- `scripts/self_check.py` 用四个夹具检查正负例判定与评分门禁；当前沙箱下系统临时目录不可写时需在允许写临时目录的环境运行。
- 静态检查不替代安装实测，生命周期清理与 HTTP 鉴权仍需人工确认。
