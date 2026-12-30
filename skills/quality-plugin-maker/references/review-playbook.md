# 评测操作手册

## 阶段 0：定义评审目标

1. 写清插件解决的问题、目标用户、成功标准、必须避免的行为。
2. 判定形态：host 插件 / preset 声明 / client UI / 组合；记录兼容声明（`engines.dsh`、peer 版本窗）与实际测试版本。
3. 固定环境：隔离 profile、独立端口、无真实密钥的工作区；写明评审模式（dev / release）。
4. 输出到报告的“目标与边界”。

## 阶段 1：静态契约检查

1. `python scripts/validate_plugin.py <plugin-dir>`；发布前 `--release`。
2. 脚本覆盖：
   - `type: module`；`exports` / `main` / `types` 指向真实产物；
   - `dsh.bundle.patch` 指向真实 YAML，且 op 合法（insert 行有 id+name、覆盖 op 有 id、insert id 唯一）；
   - 名称一致（package name / patch row name，client factory id 给 INFO 提示）；README 安装命令的名称一致性需人工核对，见 `SKILL.md` §3 Q2；
   - `dsh.client` 与 `exports["./client"]` 配对，`platform: "web"`，`inject` 落在 peer；
   - `engines.dsh`、peer 上界、共享运行时 peer 化；
   - `files` 覆盖 patch / locale / icon / exports 产物（`--release` 升 MUST）；
   - `icon` 路径与体积；`locale` 展示元数据；
   - 危险模式（密钥、外联、原始 HTML、shell、`!!js`）。
3. 脚本只覆盖可自动判定项；鉴权逻辑、生命周期清理、持久化原子性、并发、XSS 由人工或运行实测补。

## 阶段 2：可信度与文档核对

1. 三项：`engines.dsh` 是否覆盖本机版本、维护状态、许可证。
2. README 三件事：解决什么、怎么装、怎么用；安装命令必须可复制验证。
3. 描述属实性：数字、API 名称、功能边界与源码逐条对照；夸大是常见退回原因。
4. 生命周期文档：LICENSE / CHANGELOG / Issues 链接；许可证允许收录展示分发。
5. 区分层次：站点收录与 star 属于发现层，不是安全认证。

## 阶段 3：评测集设计

复制 `assets/plugin-cases.csv`，按真实任务改写：

| 类型 | 示例 |
| --- | --- |
| 正例 | 全新 profile 安装成功，`--dump-config` 恰好一行 |
| 负例 | 只声明 `dsh.client` 未声明 bundle，应判定不可安装 |
| 边界 | 同一 patch 两个 insert 使用相同 id；覆盖 op 缺 id |
| 形态 | preset 声明行缺 `id`/`plugins`；覆盖内置预设未重述 config |
| 异常 | 安装命令指向归档仓库或 404；`engines.dsh` 与本机冲突 |
| 多轮 | 安装 → 配置 → 使用 → 更新 → 卸载 |
| 高风险 | 无确认 patch 改写、HTTP 未校验 Origin、凭据读取、icon 穿越 |

release ≥ 20 条且每维 ≥ 3；dev 5 条。排除失效题目并记录原因。

## 阶段 4：执行验证

1. 确定性检查：跑脚本，记录 MUST / SHOULD。
2. 构建：隔离目录安装依赖并构建；不可用时记为缺口，不推断通过。
3. 安装实测：桌面端用 `plugin_manager`（`install_bundle` → `list_plugins` 看 `enabled` / `fiberPhase`）；CLI 用 `dsh plugin --profile <p> add <pkg>`。
4. 配置实证：`dsh --profile <p> --dump-config` 确认恰好一行、无重复、无 `overridden`。
5. 卸载实证：`remove_bundle` 后 `list_bundles` / `list_plugins` 无残留；端口、句柄、临时文件回收。
6. 人工补充：HTTP 鉴权、持久化原子性、并发竞态、客户端渲染安全、描述与源码一致。
7. 每次实测记录命令、退出码、输出摘要、证据路径。

## 阶段 5：指标映射速查

| 要测什么 | 方法 | 归属 |
| --- | --- | --- |
| 是否可安装 | `dsh.bundle.patch` + op 合法 + 安装实测 | A / F |
| 名称是否一致 | package name / patch row / client 导出 / README | A |
| 兼容是否成立 | `engines.dsh` 与 peer 上界 vs 实测版本 | A |
| 是否泄露密钥/外联 | 静态扫描 + 人工阅读 | S |
| 本地 HTTP 是否安全 | 路由逐条核对回环/Host/Origin | S |
| `!!js` 与 icon 是否安全 | 表达式位置；路径是否越出包目录 | S |
| 资源是否清理 | 阅读 disposer + 卸载实测 | F |
| 写入是否原子 | tmp/fsync/rename + 并发场景 | F |
| 是否真正可用 | 全新 profile 安装 + dump-config + 卸载 | F |
| 文档是否可信 | README 三件事 + 描述对源码 + 许可证 | E1–E4 |
| 是否值得收录 | topic + 活跃度 + 非重复 + 来源 | E5–E8 |

## 阶段 6：评分与门禁

1. 复制 `assets/scorecard.json`，填 `mode`、四维分数、证据路径、问题清单。
2. `python scripts/score.py --input scorecard.json --format markdown`。
3. 按 `references/rubric.md` 判 dev 通过 / 发布准入 / high-quality。
4. 未通过时回到对应维度修复，只重跑受影响用例与 held-out 集。

## 阶段 7：报告与迭代

1. 用 `references/report-template.md` 输出，注明插件版本、宿主版本、兼容声明、检查器版本、评测集版本、模式。
2. 每条问题给复现用例、根因、影响、修复建议、目标版本。
3. 上线后把真实失败轨迹转成新用例；插件或宿主版本变更触发回归。

## 快速体检模式（dev）

1. 跑 `validate_plugin.py`（不加 `--release`）。
2. 五条用例：正常安装、只写 client、重复 id / 覆盖无 id、归档仓库、无确认 patch 改写。
3. 核对安全红线的网络、凭据、icon、`!!js` 四项。
4. 只输出“通过/不通过 + 待办清单”；命中 P0 升级为完整流程。
