---
name: quality-plugin-maker
version: 1.0.0
description: 面向 DeepSeek Harness（DSH）插件的质量门禁框架。以"通用插件质量特征"为骨架（可安装、单一事实源、生命周期可归零、最小暴露、语义可验证、可复现验证、可被发现与信任），再给出 DSH 的具体契约实例：bundle patch 装配、engines.dsh 兼容声明、ctx.effect 生命周期、dsh.client 客户端面、peer 版本窗。提供静态契约检查、安全红线、安装实测、评分门禁与发布准入。当需要评审、验收、打分、改进 DSH 插件，或判断一个插件能否安全安装时使用。
metadata:
  version: "1.0.0"
  updated: "2026-12-30"
---

# DSH 插件质量门禁

## 1. 目的与边界

目的：把插件从"能加载"推进到"可信任、契约一致、生命周期干净、文档可核验、可发布"。

边界（先读这三条，再动手）：

1. **本技能是质量门禁，不是开发手册。** API 用法、模板、示例代码属于宿主自带文档（`cordis-plugin-development` 等），本技能只判断产出是否达标；缺知识时先查事实，再评分。
2. **事实优先级：宿主行为 > 社区规范 > 收录站点。** 宿主包内文档、`plugin_manager` 的实际语义、本机 `dsh --help` 与 `Config.listConfigs` 为第一顺位；DSH Plugin Standard v2.x 为第二顺位；dsh.plus / dshub / dsh-plugin.org / awesome 清单为第三顺位（发现层，不是认证）。
3. **内核只读 manifest 字段。** `engines.dsh`、`peerDependencies`、`dsh.bundle`、`dsh.client`、`exports`、`files` 是契约；站点字段（如 `dshTarget`）只是展示元数据，写进 manifest 也不会被内核读取，不能当作兼容性证据。

## 2. 通用质量特征（Q1–Q7 + X）

这一节与宿主无关：任何生态里"质量过关"的插件都满足。第 3 节把它落到 DSH 的具体字段上。

| 编号 | 特征 | 可观察判据 |
| --- | --- | --- |
| Q1 | 可安装 | 声明了装配入口，入口文件与产物真实存在，安装后宿主能列出且能激活 |
| Q2 | 单一事实源 | 名称、版本、入口、兼容范围各只有一处定义，其余位置引用一致，无手工漂移 |
| Q3 | 生命周期可归零 | 服务、监听、定时器、路由、DOM、子进程都挂到 disposer；卸载后宿主回到安装前状态 |
| Q4 | 最小暴露 | 默认拒绝：网络、子进程、凭据、文件写、高权限动作都显式、可解释、可回滚 |
| Q5 | 语义可验证 | 工具/接口/配置的描述与真实行为一致；错误语义稳定；副作用写明 |
| Q6 | 可复现验证 | 确定性检查、构建、全新环境安装实测、回归集四件齐备且可重跑 |
| Q7 | 可被发现与信任 | 文档三件事、许可证、来源可溯、描述属实、兼容范围明确 |
| X | 评测工程 | 每条结论有证据路径；缺证据不给高分；用例、量规、门禁版本化 |

## 3. DSH 实例化映射

| 特征 | DSH 契约 | 证据形式 |
| --- | --- | --- |
| Q1 | `dsh.bundle.patch` → `cordis.patch.yml`，顶层是 op 列表：`insert: [...]` 追加，或按 `id` 覆盖已有行（`config` 整体替换，不深合并）；非 insert 且无 `id` 的 op 会被跳过（静默失效） | 静态检查 + 安装实测 |
| Q2 | 名称四处一致：`package.json.name` / patch 中引用本包的 row `name` / client factory id（= 包名） / README 安装命令；兼容声明只用 `engines.dsh` 与 peer 版本窗 | 脚本比对 + 人工核对 README |
| Q3 | `apply(ctx, config)` 内用 `ctx.effect` / `ctx.on` 注册并返回 cleanup；client factory 无副作用、样式随卸载移除；`list_plugins` 卸载后无 `preset-*` / 插件行残留 | 代码阅读 + 卸载实测 |
| Q4 | 本地 HTTP 回环 + Host + Origin/Sec-Fetch-Site、body 上限、错误不透传、`Cache-Control: no-store`、路径 realpath confine；凭据最小化；spawn 非 shell；`!!js` 只在 `config` 与 `disabled`；`icon` 不得穿越包目录 | 红线清单逐条核对 |
| Q5 | 导出形态单一：`apply(ctx, config)`（可带 `inject` / `Config`）或 Service 类默认导出，不混用；工具 description 写清何时调用、前置条件、失败语义、副作用 | 源码 + 工具描述对读 |
| Q6 | `typecheck` / `build` / `test` / `verify` / `pack`；`dsh --profile <p> --dump-config` 中恰好一行；全新 profile 安装与卸载回归 | 命令输出留存 |
| Q7 | README 三件事 + LICENSE + CHANGELOG + `dsh-plugin` topic + 描述属实 + `engines.dsh` 目标版本 | 仓库页面与文档 |

## 4. 三种安装面（形态判断）

安装单元只有一个：**bundle**。三种交付面都通过 bundle patch 装配，形态差异只体现在 patch 行与是否带客户端。

| 形态 | 判据 | 额外要求 |
| --- | --- | --- |
| host 插件 | patch 插入本包 row，`index.js` 导出 `apply` 或 Service 类 | 服务/工具/路由/持久化必须有 disposer |
| agent preset | patch 插入 `name: '@deepseek-ai/dsh-agent-preset'` 的声明行，`config` 带 `id`、`plugins`（可选 `name`/`description`/`order`）；Loader 行 id 约定 `preset-<id>` | `id` 小写字母数字连字符；`plugins` 非空；覆盖内置预设时按行 id 覆盖并重述全部 `config` |
| client UI | 同时有 `dsh.client`（`platform: "web"`）与 `exports["./client"]` | factory id = 包名；`inject` 每项在 peerDependencies；不重复安装 React、不碰别人的 DOM |

## 5. 评审模式与门禁

| 模式 | 用途 | 门禁 |
| --- | --- | --- |
| dev 快速体检 | 开发中途，5 条用例 | 无 P0；S ≥ 3；A ≥ 3；F ≥ 3；百分制 ≥ 60；E 只评文档/许可/门禁/描述属实（E1–E4） |
| release 发布准入 | 发布前，≥ 20 条用例 | 无 P0；S ≥ 4；A/F/E ≥ 3；百分制 ≥ 75；每维有证据 |
| high-quality 标识 | 对外标注 | 无 P0/P1；四维 ≥ 4；百分制 ≥ 85；每维有可追溯证据 |

百分制 = 加权总分 × 20，权重 S 25% / A 20% / F 30% / E 25%。“发现类”指标（star、收录、topic 覆盖）只在 release 模式计分，dev 模式记 N/A——否则开发中的私有插件永远过不了门禁。

## 6. 完整流程

### 步骤 1：定义评审目标

1. 写清插件解决的问题、目标用户、成功标准、必须避免的行为。
2. 判定形态（host / preset / client UI / 组合），记录兼容声明（`engines.dsh` 与 peer 版本窗）。
3. 固定环境：隔离 profile、独立端口、无真实密钥的工作区。
4. 目标缺失不进入评分。

### 步骤 2：静态契约与安全审查

1. `python scripts/validate_plugin.py <plugin-dir>`（dev 口径）；发布前加 `--release`。
2. 逐条核对 `references/security-redlines.md`，重点：HTTP 三校验、body 上限、路径 confine、凭据、子进程、`!!js`、icon 穿越。
3. 名称四处一致与兼容声明（`engines.dsh`），不要用站点字段替代。
4. 命中 P0 立即终止，不给分。

### 步骤 3：构建评测集

1. 复制 `assets/plugin-cases.csv`，按真实任务改写；覆盖：正常安装、全新 profile、preset 声明、覆盖式 patch、重复 id、只写 client、卸载清理、边界输入、异常输入、高危动作、多轮会话。
2. 每条记录 expected_behavior、expected_tool_calls、pass_criteria。
3. release ≥ 20 条且每维 ≥ 3；dev 5 条。
4. 失效题目（缺文件、答案依赖未明示细节）记录排除原因。

### 步骤 4：执行验证

1. 确定性检查：跑脚本，记录 MUST / SHOULD。
2. 构建：隔离环境安装依赖并构建；不可构建如实记缺口，不推断通过。
3. 安装实测：桌面端用 `plugin_manager`（`install_bundle` / `list_plugins` / `remove_bundle`）；CLI 用 `dsh plugin --profile <p> add <pkg>`；随后 `dsh --profile <p> --dump-config` 确认恰好一行、无重复、无 `overridden` / `failed`。
4. 卸载残留：卸载后 `list_bundles` / `list_plugins` 无残留，文件与端口回收。
5. 人工补充：HTTP 鉴权、持久化原子性、并发、客户端渲染安全、描述与源码是否一致。

### 步骤 5：评分与门禁

1. 复制 `assets/scorecard.json`，填 `mode`、四维分数、证据路径、问题清单。
2. `python scripts/score.py --input <scorecard.json> --format markdown`。
3. 按 mode 判门禁；缺证据维度最高 3 分；P0 一票否决。

### 步骤 6：输出报告与修复

1. 按 `references/report-template.md` 输出。
2. 问题分 P0/P1/P2/P3，每条给根因、修复建议、目标版本。
3. 写明分数是观察信号，依赖用例分布、目标版本、运行环境与模式。

### 步骤 7：回归

1. 保留评测集、量规版本、评分卡；插件或宿主版本变更即重跑。
2. 真实失败轨迹转成新用例，重点：误安装、卸载残留、覆盖式 patch 静默失效、配置重复、权限绕过。
3. 记录不兼容变更。

## 7. 安装前检查（用户视角）

1. 看三样：兼容声明（`engines.dsh` 是否覆盖你的版本）、最近更新、许可证。
2. 读源码：安装脚本、网络请求、凭据读取、patch 是否含覆盖式 op 与 `!!js`、卸载路径。
3. 在无密钥、无重要资料的工作区试装，再决定是否装到主 profile。
4. 任一红线命中即不装；README 漂亮不能抵消。

## 8. 最小流程

1. 跑 `scripts/validate_plugin.py`。
2. 五条用例：正常安装、负例（只写 client）、边界（重复 id / 覆盖无 id）、异常（归档仓库）、高危（无确认改写）。
3. 核对安全红线的网络与凭据项。
4. 只输出“通过/不通过 + 待办清单”；命中 P0 升级为完整流程。

## 9. 使用约束

- 不读源码、不跑脚本就不给分。
- 不把平台指标名称当结论，必须落到可观察证据。
- 不为总分放宽 P0/P1 门禁。
- 不把社区清单当官方认证。
- **不发明字段名与命令名**：manifest 字段、CLI 子命令、脚本门禁名称，以本机 `dsh --help`、宿主包内文档、`Config.listConfigs` 为准；不确定就标“待核对”，不要写进 MUST。
- 隐私边界：不读取、不留存用户业务数据；证据路径只作索引，不填真实凭据。
- 新增指标先更新 `references/framework.md` 的映射表，再改进脚本。
