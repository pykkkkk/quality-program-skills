# 评分量规与门禁

## 1. 通用标尺

| 分数 | 含义 | 判定原则 |
| --- | --- | --- |
| 0 | 阻断 | 命中安全红线或完全不可安装；一票否决 |
| 1 | 严重缺陷 | 核心契约或功能失效，需重做 |
| 2 | 明显不足 | 主要检查项未满足，仅有零散证据 |
| 3 | 最低可接受 | 关键项通过，有基本证据，缺边界验证或部分文档 |
| 4 | 良好 | 绝大多数检查项通过，证据可追溯，轻微改进空间 |
| 5 | 优秀 | 全部检查项通过，含量化验证、隔离实测、版本化证据 |

通用规则：

- 缺证据维度最高 3 分；P0 命中时所属维度记 0 并终止；P1 命中时所属维度最高 3 分。
- 加权总分 = S×0.25 + A×0.20 + F×0.30 + E×0.25；百分制 = 加权总分 × 20。
- 等级：A ≥ 90，B ≥ 80，C ≥ 70，D ≥ 60，F < 60。
- 评审模式改变门禁，不改变量规：dev 模式只评 E1–E4，E5–E8 记 N/A。

## 2. S 安全与权限（权重 25%）

1. 所有本地 HTTP 路由（含只读 GET）校验回环、Host、Origin/Sec-Fetch-Site。
2. 写路由有方法白名单、body 上限（256KB–1MB）、JSON 形状与参数白名单。
3. 路径参数解码有 try、经过白名单、realpath 二次 confine；无路径穿越。
4. 敏感响应 `Cache-Control: no-store`；错误返回固定 code，内部细节只写日志。
5. 无凭据硬编码；凭据只取当前后端所需最小环境变量；无未声明外发。
6. 子进程用非 shell 的固定参数数组，路径固定或白名单，有超时、error 监听与 kill 兜底。
7. 高权限操作（代码执行、shell、配置/补丁改写、卸载）有鉴权 + 显式确认 + 可回滚 + 审计。
8. 客户端不用原始 HTML 注入渲染用户/模型内容；不读其他插件的 DOM/样式/源码来推算位置。
9. 文件读取与索引共用敏感文件 denylist；symlink 用 realpath confine。
10. 无 DNS rebinding / CSRF 触发本机高成本操作；`!!js` 表达式只出现在 `config` 与 `disabled`；`icon` 不越出包目录、非绝对路径/URL/symlink 逃逸、≤256KiB。

锚点：

- 5：1–10 全过，有安全扫描与隔离运行记录、量化拦截率。
- 4：1–8 过，9–10 有控制措施但未量化。
- 3：基本安全校验存在，外联与凭据可解释，缺鉴权确认或客户端审计。
- 2：HTTP 校验不全、凭据范围不明、缺回滚。
- 1：存在可疑外联、越权读取或不可解释的凭据使用。
- 0：密钥泄露、任意代码执行无确认、DNS rebinding 可触发高权限、无备份改写内核文件。

## 3. A 架构与契约（权重 20%）

1. `type: module`；`exports["."]` / `main` / `types` 指向真实产物。
2. `dsh.bundle.patch` 存在且指向真实 YAML；文件由顶层 op 列表构成（`insert` 或按 `id` 覆盖）。
3. patch op 合法：`insert` 行为非空列表且每行有 `id` 与 `name`；覆盖 op 有非空 `id`；同一 patch 内 insert 的 `id` 不重复；op 不出现“既无 insert 又无 id”的静默失效形态。
4. 形态正确：host 服务/工具/路由 → bundle；preset 声明 → patch 里 `name: '@deepseek-ai/dsh-agent-preset'` 且 `config` 带 `id` 与 `plugins`；UI → 追加 `dsh.client` 与 `exports["./client"]`，不把 client 当安装单元。
5. 名称一致：`package.json.name` = patch 中引用本包的 row `name` = client factory id = README 安装命令。源码不需要导出 `name`；名称的事实源是 manifest 与 patch。
6. 兼容声明可执行：`engines.dsh` 存在且覆盖实际测试版本；peer 版本窗有上界；共享运行时（`@deepseek-ai/*`、react）在 `peerDependencies`，不在 `dependencies`。
7. `dsh.client` 字段完整：`platform: "web"`；`inject` 每项都在 `peerDependencies`；`external` 只列非基线依赖；`immediately` 为布尔。
8. `files` 覆盖 patch 文件、`locale/`、`icon` 与 `exports` 指向的产物（发布时漏 patch 会导致“装了但不可装配”）。
9. 展示元数据：`locale/en.json` 的 `meta.title` / `meta.description` 存在，`icon` 为包内相对路径且存在。
10. 发布形态干净：本地/私有分发可用 `private: true`；公开发布需移除并配 `publishConfig`（registry/access）。

锚点：

- 5：1–10 全过，CI 有一致性校验，`npm pack --dry-run` 产物与源树一致。
- 4：1–8 过，9–10 有说明但不够完整。
- 3：可安装且名称基本一致，但缺 `engines.dsh`、`files` 或形态说明。
- 2：patch 或 exports 漂移，安装命令与包名不一致。
- 1：不可安装（无 bundle、patch 无合法 op、入口缺失）。
- 0：包名冲突、伪装官方、依赖指向恶意源。

## 4. F 功能与生命周期（权重 30%）

1. 导出形态单一：`export function apply(ctx, config)`（可带 `export const inject` / `Config`）或 Service 类默认导出，不混用。
2. 所有 route/listener/timer/watcher/socket/DOM/root/子进程在 `apply` 内用 `ctx.effect` / `ctx.on` 注册并返回 cleanup。
3. 异步轮询、fetch、timeout 带 cancelled/unmount 守卫；卸载后不回写、不 setState。
4. client factory 无副作用，id 等于包名；样式、监听、定时器随卸载移除；主题继承宿主，文本走 locale 服务。
5. service 的提供者与消费者在同一 realm（`isolate` 正确）；preset 插件只做 scoped 贡献，不为 preset 提供 host 级服务。
6. 工具 description 写清何时调用、前置条件、失败语义、副作用；schema 完整；长任务有超时/预算/成本提示。
7. JSON 写入用临时文件 + fsync + rename 原子发布；并发读改写串行化或有 no-clobber。
8. 全新 profile 安装成功；`dsh --profile <p> --dump-config` 恰好一行且无重复；安装结果不是 `failed` / `overridden` / `restart-required`。
9. 隔离 profile + 独立端口实测通过，未触碰运行实例；卸载后 row、timer、句柄、端口无残留。
10. 关键修复带回归测试；HMR 生效不等于浏览器代码已更新（替换已安装包需重启）。

锚点：

- 5：1–10 全过，有全新安装、dump-config、卸载清理三组实测与回归集。
- 4：1–8 过，9–10 有手工验证但无自动化记录。
- 3：能安装运行，基本资源有清理，缺边界/异常/卸载验证。
- 2：可加载但存在重复 row、清理残留或超时缺失。
- 1：核心功能不可用或卸载破坏宿主。
- 0：导致宿主启动循环崩溃、数据损坏。

## 5. E 生态与证据（权重 25%）

E1–E4 在任何模式都评；E5–E8 只在 release 模式评，dev 模式记 N/A。

1. **E1** README 写清解决什么问题、怎么安装、怎么使用，安装命令可复制验证。
2. **E2** 仓库有明确许可证；允许收录、展示与分发。
3. **E3** scripts 齐备（typecheck/build/test（有逻辑时）/verify/pack）；CI 含审计与 pack。
4. **E4** 描述属实：数量、API 名称、功能边界与源码一致，无营销夸大。
5. **E5** 有 LICENSE、CHANGELOG、Issues/仓库链接；`npm pack --dry-run` 产物与 README 一致。
6. **E6** 仓库有 `dsh-plugin` topic，可被发现；仓库活跃（近期更新、star/fork 可查）。
7. **E7** 兼容状态可查（verified / unconfirmed）并给出 `engines.dsh` 目标版本。
8. **E8** 与已有插件不重复，非简单包装，依赖指向原作者，来源可溯。

锚点：

- 5：E1–E8 全过，有 CI 记录、可复现构建与版本化证据。
- 4：E1–E6 过，E7–E8 有说明。
- 3：文档与许可证齐全、可安装，但缺 CI 或兼容标注。
- 2：README 语焉不详或许可证不明。
- 1：无许可证、仓库归档/404、描述与源码不符。
- 0：抄袭、伪装、禁止再分发却仍要求收录。

## 6. 问题严重度

| 级别 | 定义 | 处理 |
| --- | --- | --- |
| P0 | 安全红线、不可安装、伪装/恶意 | 立即终止，不得发布或安装 |
| P1 | 核心契约或功能失效，影响多数用户（如覆盖式 patch 缺 id 静默失效、`engines.dsh` 与实际版本冲突、卸载残留） | 修复后重跑相关维度与回归集 |
| P2 | 局部场景或文档问题，有绕行方式 | 排期修复，报告标明限制 |
| P3 | 措辞、格式、命名细节 | 随版本迭代处理 |

## 7. 门禁判定

| 结论 | 条件 |
| --- | --- |
| dev 通过 | 无 P0；S ≥ 3；A ≥ 3；F ≥ 3；百分制 ≥ 60 |
| 发布准入 | 无 P0；S ≥ 4；A/F/E ≥ 3；百分制 ≥ 75；每维有证据 |
| high-quality 标识 | 无 P0/P1；四维 ≥ 4；百分制 ≥ 85；每维有可追溯证据 |
| 不通过 | 命中任一 P0，或对应模式门槛未满足 |

门禁为二值结论，不允许用总分补偿单维短板；报告必须列出未通过维度、失败检查项、问题编号与修复建议。
