# License 审核规范

用途：在开源发布前回答两个问题——项目自身的 license 是否合理，以及是否与所用依赖的 license 冲突。本规范依据 GitHub 官方文档、choosealicense.com 附录与 Open Source Guides 法律章节。

## 0. 法律边界（必须先声明）

GitHub 官方免责声明原文要点："we're not lawyers and that we make mistakes like everyone else"，信息按 "as-is" 提供，不构成法律意见。本技能提供的是**工程层面的合规筛查与风险提示**，不是法律结论。任何 P0/P1 冲突必须由项目方或法务确认后再发布。

## 1. 项目自身 license 合理性

### 1.1 硬检查项

| 编号 | 检查项 | 通过标准 |
| --- | --- | --- |
| L-01 | 存在明确 license | 仓库根目录有 LICENSE / LICENSE.md / LICENSE.txt，且非占位符 |
| L-02 | 使用标准 SPDX 标识 | 使用 SPDX 列表中的标识（MIT、Apache-2.0、GPL-3.0-only 等），无自定义条款 |
| L-03 | 元数据一致 | package.json license、pyproject.toml license、README License 章节、LICENSE 文件四者一致 |
| L-04 | 全文完整 | LICENSE 文件包含完整条款与版权行，不是一行"MIT"或链接 |
| L-05 | 权利人正确 | 版权所有者是项目方，不是依赖作者或模板残留 |
| L-06 | 公开≠开源 | 明白"public repository is not the same as licensing"；只公开无 license 视为未授权 |
| L-07 | 无禁止再分发条款 | license 允许收录、展示、分发；无 `UNLICENSED` 误用 |
| L-08 | 非代码素材 | 图片/字体/数据/视频有各自许可说明，不含 NC 商业限制却声称可商用 |
| L-09 | 变更记录 | 若曾变更 license，保留原 license 与版权声明，且版权主体允许变更 |

### 1.2 选择建议（目标驱动）

| 目标 | 推荐 license | 依据 |
| --- | --- | --- |
| 简单宽松、希望广泛采用 | MIT / BSD-3-Clause / ISC | "short, easily understood"；npm 生态最常见 |
| 希望吸引大企业、需要专利授权 | Apache-2.0 | "express patent license from all contributors" |
| 希望贡献不被用于闭源软件 | GPL-3.0 | strong copyleft |
| 希望也不用于闭源网络服务 | AGPL-3.0 | "network use is distribution" |
| 作为库被任意项目链接 | LGPL-3.0 / MPL-2.0 | weak copyleft，"can be included in projects with any license, provided you follow the additional rules" |
| 明确放弃权利 | CC0 / Unlicense | 注意部分场景不授予专利 |
| 不想开放 | UNLICENSED | 此时不应称为开源项目 |

除非必要，避免自定义或修改标准条款："avoid custom, modified, or non-standard terms, which will serve as a barrier to downstream use"。

## 2. 依赖 license 兼容性

### 2.1 三类依赖的处理原则（Open Source Guides 原文）

| 类别 | 代表 | 原文关键措辞 | 对项目 license 的影响 |
| --- | --- | --- | --- |
| Permissive | MIT、Apache-2.0、ISC、BSD | "allow you to license your project however you want" | 可自由选择，但必须保留版权与许可声明 |
| Strong copyleft | GPL-2.0、GPL-3.0、AGPL-3.0 | "requires you to choose an identical or compatible license for your project" | 高风险：项目可能必须使用相同或兼容 license |
| Weak copyleft | MPL-2.0、LGPL | "can be included in projects with any license, provided you follow the additional rules" | 中风险：遵守额外规则即可 |
| Source-available | BSL、SSPL、部分 CC-BY-NC | "may appear to be under open source licenses but come with usage and business model restrictions" | 高风险：可能不符合 OSI 开源定义 |

兼容性有方向："if license A is compatible with license B, you'll comply with the terms of A while complying with B (but not necessarily vice versa)"。不可假设双向兼容。

### 2.2 项目 license × 依赖 license 判定矩阵

行=项目拟采用 license，列=依赖 license。符号：OK 可兼容（需保留声明）/ COND 有条件（需满足额外规则）/ CONFLICT 高风险冲突 / UNKNOWN 需人工。

| 项目 \ 依赖 | MIT/BSD/ISC | Apache-2.0 | MPL-2.0 | LGPL | GPL-2.0 | GPL-3.0 | AGPL-3.0 | CC-BY-NC/SSPL/BSL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MIT | OK | OK | COND | COND | CONFLICT | CONFLICT | CONFLICT | CONFLICT |
| Apache-2.0 | OK | OK | COND | COND | CONFLICT | OK* | CONFLICT | CONFLICT |
| BSD-3-Clause | OK | OK | COND | COND | CONFLICT | CONFLICT | CONFLICT | CONFLICT |
| MPL-2.0 | OK | OK | OK | COND | CONFLICT | CONFLICT | CONFLICT | CONFLICT |
| LGPL-3.0 | OK | OK | COND | OK | CONFLICT | OK* | COND | CONFLICT |
| GPL-3.0 | OK | OK | COND | OK | COND | OK | COND | CONFLICT |
| AGPL-3.0 | OK | OK | COND | OK | COND | OK | OK | CONFLICT |
| GPL-2.0 | OK | OK | COND | OK | OK | COND | CONFLICT | CONFLICT |

\* Apache-2.0 与 GPL-3.0 单向兼容（Apache-2.0 代码可并入 GPL-3.0 项目，反之不成立）。此表为工程筛查用简化矩阵，不替代法律意见。

### 2.3 关键判定规则

1. 依赖是 MIT/BSD/ISC/Apache-2.0：通常安全，但必须在发行物中保留其 LICENSE 与版权声明。
2. 依赖是 GPL-2.0/GPL-3.0/AGPL-3.0：
   - 若以源码合并/静态链接/派生作品方式使用 → 项目需采用相同或兼容 license（CONFLICT 若项目为 MIT）。
   - AGPL 额外触发网络使用即分发（"network use is distribution"）。
   - 仅作为独立进程调用、动态链接的具体情形需人工判断，脚本不得自动判定为安全。
3. 依赖是 LGPL/MPL-2.0：可与其他 license 共存，但需满足文件级 copyleft、动态链接、修改说明等额外规则。
4. 依赖是 CC-BY-NC、SSPL、BSL 等：标记为 source-available，与开源项目目标冲突，需人工确认。
5. 无法识别的依赖 license：标记 UNKNOWN，不推断为安全；必须查看上游仓库或包的 LICENSE 文件。

## 3. 依赖发现方法

按优先级尝试，不可用时如实降级：

1. Node：`package.json` 的 `dependencies` / `devDependencies` / `peerDependencies`；优先用 lockfile 中的版本与 license 字段；无 lockfile 时用 `npm ls --json --all` 或 `npm view <pkg> license`（需网络，仅在用户授权时执行）。
2. Python：`pyproject.toml` `[project] dependencies`、requirements.txt、Pipfile；用 importlib.metadata 读取已安装发行包的 metadata License / License-Expression；无法读取时按包名映射常见 license 但不作为结论。
3. Rust：`Cargo.toml` dependencies；`cargo metadata --format-version 1` 可给出每个 crate 的 license（需 cargo 环境）。
4. Go：`go.mod`；`go list -m -json all` 可给出 license（需 go 环境）。
5. 其他：扫描 vendor/、third_party/、LICENSES/ 目录与 NOTICE 文件。

注意：devDependencies 通常不进入发行物，风险较低；但若它们被打包进产物，仍需审核。脚本必须区分 `runtime` 与 `dev` 依赖。

## 4. 审核输出格式

脚本输出 JSON 与人类可读摘要，至少包含：

| 字段 | 说明 |
| --- | --- |
| project_license | 识别到的项目 license 与来源 |
| metadata_consistency | 四元数据一致性检查结果 |
| dependencies | 每个依赖的名称、版本、license、类型（runtime/dev）、来源、判定 |
| conflicts | 冲突列表，含级别（P0/P1/P2）、规则编号、说明 |
| unknown | 无法识别的依赖列表 |
| sbom | 建议生成的 SBOM 清单（名称、版本、license） |
| verdict | PASS / CONDITIONAL / FAIL / INCONCLUSIVE |

判定规则：
- FAIL：项目 license 缺失或与强 copyleft 依赖冲突且无法规避。
- CONDITIONAL：存在 weak copyleft 或需保留声明的条件项。
- INCONCLUSIVE：存在 UNKNOWN 依赖或无法读取元数据；不得自动判为 PASS。
- PASS：无冲突、无 UNKNOWN、元数据一致、声明保留完整。

## 5. 与其他步骤的关系

- 本环节在 Step 2（生成发布目录）之后、Step 3（静态审计）之前执行，编号 Step 2.7。
- 若发现 P0/P1 冲突，必须回到 Step 2 调整 license 或替换依赖；不得直接进入提交步骤。
- 审核结果写入发布报告，并随发布目录保留 `LICENSES/` 或 `THIRD_PARTY_NOTICES.md`（如存在第三方依赖）。
