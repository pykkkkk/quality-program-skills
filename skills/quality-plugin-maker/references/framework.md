# 插件质量框架：来源、映射与维度定义

## 1. 来源体系（按可信度排序）

### 1.1 第一顺位：宿主行为与宿主文档

- `plugin_manager` 的实际语义：`install_bundle` 安装并选包、`list_plugins` 返回 row 的 `enabled` 与 `fiberPhase`、`overridden` 表示更高优先级层胜出、`restart-required` 表示未生效、未满足 `engines.dsh` 会被拒绝安装。
- 宿主包内文档（随 `@deepseek-ai/dsh-agent-preset` 分发）：`cordis-plugin-development`（bundle manifest、Host 导出形态、Client manifest、安装语义）、`editing-cordis-compositions`（preset 声明格式）、`cordis-composition-reference`（patch 方言与可安装包清单）。
- 本机事实源：`dsh --help`、`dsh --profile <p> --dump-config`、`Config.listConfigs`（返回 `packageDir`，可读包内 README 与 `lib/types`）。

结论：**字段与命令的最终裁判是宿主，不是任何网站。**

### 1.2 第二顺位：社区规范「DSH Plugin Standard」

来源：`github.com/lanbaolu/dsh-plugin-standard`（STANDARD.md），配套检查器 `npx dsh-plugin-standard`。
当前为 v2.x（v2.2.1）——引用时写 v2.x，不要钉死小版本。RFC 2119 语义：MUST 违规不得发布/装配；SHOULD 不满足需书面说明；安全红线立即隔离回滚。

五条原则（与本框架的对应关系）：

- P1 最小运行面：只有需要浏览器 UI 才声明 client；只有需要运行时能力才做 bundle；只改 prompt/工具面/装配用 preset → 对应 Q1/Q4。
- P2 单一事实源：包名、patch name、client id、README 安装命令一致 → 对应 Q2。
- P3 生命周期可清理：route/listener/timer/watcher/DOM/root/子进程归 `ctx.effect` → 对应 Q3。
- P4 默认拒绝/最小暴露：回环 + Host + Origin、body 上限、错误不透传、高权限需鉴权确认回滚 → 对应 Q4。
- P5 可验证可发布：typecheck/build/test/verify/pack 齐备，产物与 files 一致 → 对应 Q6。

使用方式：先跑 `npx dsh-plugin-standard`（上游、覆盖自动可判定项），再用本技能的脚本补它的空白（引擎兼容字段、patch op 形状、icon 约束、client inject 与 peer 一致性、files 覆盖），两者冲突时以宿主行为为准。

### 1.3 第三顺位：收录与分级（发现层，不是认证）

- dsh.plus 收录标准：原创有价值、真实可用、文档齐全、与 DSH 生态相关；隐含要求仓库有许可证。真实安装命令示例：`dsh plugin --profile web add <pkg>`。
- dshub 分级体检：L1 元数据（GitHub/npm 元数据、安装清单、许可证、活跃度，0–100 分，60 分过线）；L2 构建验证、L3 运行实测列为规划中。分段 90+ 优秀 / 80–89 良好 / 60–79 及格 / <60 不通过。
- dsh-plugin.org：人工标注兼容状态（verified / unconfirmed）、目标版本（站点字段 `dshTarget`）、仓库活跃度。**`dshTarget` 是站点字段，不是 manifest 契约**；manifest 里表达兼容性只能用 `engines.dsh`（内核安装门禁）与 `peerDependencies` 版本窗。
- awesome-dsh-plugin 投稿审核：CI 形式检查（`dsh-plugin` topic、`dsh.bundle` 声明、每 PR ≤3 条、字段格式）+ 人工阅读（描述与代码是否一致、是否真实可用、是否重复、源码有无异常）。

### 1.4 跨平台交叉参考：VS Code Marketplace

扩展与宿主同权限，能读文件、发请求、起进程。市场侧保护：恶意软件扫描、沙箱动态检测、发布者域名验证、异常使用监控、名称抢注防护、阻断列表、签名验证、打包时密钥扫描。
可迁移的判据：发布者/来源可溯、安装即执行代码、密钥不进包、版本签名与来源、用户侧信号（Issues/许可证/活跃度）。不可迁移的部分：VS Code 的 `engines.vscode` 与 manifest 字段不能套到 DSH 上。

## 2. 公理（评审前必须接受）

1. **安装单元是 bundle。** preset 不是独立包形态，而是 patch 里一行 `@deepseek-ai/dsh-agent-preset` 声明；client UI 是 bundle 的可选客户端面。所以“没有 `dsh.bundle.patch`”永远等于不可安装，与内容形态无关。
2. **patch 是 op 列表，不是插入清单。** `insert: [rows]` 追加；带 `id` 且无 `insert` 的 op 覆盖同 id 行（`config` 整体替换）；非 insert 且无 `id` 的 op 会被警告并跳过——这是最常见的“装了但没生效”。
3. **兼容性只由 `engines.dsh` 与 peer 版本窗决定。** 站点标注、README 描述、`dshTarget` 都不参与安装判定。
4. **display 元数据不激活插件。** `locale/<lang>.json` 的 `meta.title`/`meta.description` 与顶层 `icon` 只影响卡片与详情页；缺字段回落到 `package.json` 的 name/description。
5. **静态检查不是结论。** 鉴权、生命周期清理、持久化原子性、并发、XSS、真实渲染必须人工或运行实测。

## 3. 四维映射表

| 本框架维度 | 宿主行为 | Standard v2.x | dsh.plus | dshub | dsh-plugin.org | awesome-dsh | VS Code |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S 安全与权限 | 安装即执行代码；icon 路径约束；`!!js` 只在 config/disabled | P4、3.3、3.6、3.7、§9 | — | — | 兼容状态 | 源码异常行为 | 恶意扫描/动态检测/密钥扫描/签名 |
| A 架构与契约 | `dsh.bundle.patch`、patch op 形状、`engines.dsh`、`dsh.client`、`dsh.manifestVersion` | P1/P2、2.x、7.x | 与 DSH 生态相关 | `dsh.bundle` 清单 | `dshTarget`（展示） | `dsh.bundle` 声明、依赖指向原作者 | engines、manifest 分类 |
| F 功能与生命周期 | 导出形态、`ctx.effect`、卸载后 row 消失、HMR 与重启语义 | P3、3.2、3.4、3.5、4.2、5.x、6.x | 真实可用 | L2/L3 构建与运行实测 | — | 真实可用代码、安装实测 | 沙箱运行、阻断列表 |
| E 生态与证据 | 包内 README/LICENSE、`files` 与产物一致 | 6.x、8.x、附录 B | 原创、文档、许可证 | L1 元数据 0–100 | 活跃度、来源可溯 | 描述属实、topic、仓库年龄 | README/LICENSE/CHANGELOG/SUPPORT |

## 4. 整合原则

1. 安全红线优先：S 维任一 P0 命中即终止，不允许其他维度补偿。
2. 契约一致是安装前提：无 bundle patch、patch op 无目标、名称漂移，均视为不可安装。
3. 兼容声明必须可执行：`engines.dsh` 缺失在 dev 模式记 SHOULD，release 模式升 MUST。
4. 静态检查 + 运行实测两条腿：缺一条就降分，缺证据维度上限 3 分。
5. 社区精选不等于官方认证。
6. 分数不是绝对结论：结果依赖形态、目标版本、评测集、运行环境与评审模式。
