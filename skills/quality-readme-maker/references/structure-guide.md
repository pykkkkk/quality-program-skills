# README 结构、徽章与图文规范

## 1. 推荐章节顺序（standard-readme 兼容）

| 顺序 | 章节 | 状态 | 要点 |
| --- | --- | --- | --- |
| 1 | Title | 必填 | 与仓库/包名一致；可加副标题 |
| 2 | Banner | 选填 | 无独立标题，紧随标题，链接本地图片 |
| 3 | Badges | 必填（本技能硬要求） | 无独立标题，逐行分隔，顶部展示 |
| 4 | Short Description | 必填 | < 120 字符，独占一行，与 GitHub/包描述一致 |
| 5 | Long Description | 选填 | 几段话说清动机与适用场景 |
| 6 | Table of Contents | 必填（>100 行） | 覆盖所有二级标题，不含标题自身 |
| 7 | Security | 选填 | Agent/Skill 项目建议必填 |
| 8 | Background | 选填 | 动机、依赖、智识来源 |
| 9 | Install | 必填 | 可复制代码块；非标准依赖加 Dependencies |
| 10 | Usage | 必填 | 最小示例 + 预期输出；CLI 项目加 CLI 子节 |
| 11 | Extra Sections | 选填 | Features / Examples / Use Cases / FAQ / Roadmap / Limitations |
| 12 | API | 选填 | 签名、返回类型、回调、事件、注意事项 |
| 13 | Maintainers | 选填 | 维护者 + 联系方式 |
| 14 | Thanks | 选填 | 致谢 |
| 15 | Contributing | 必填 | 提问渠道、PR 政策、贡献要求、CoC 链接 |
| 16 | License | 必填且最后 | SPDX 标识 + 权利人 + 本地 LICENSE 链接 |

## 2. 徽章规范（硬要求 H5）

必须包含三类，缺一不可：

| 类别 | 作用 | shields.io 示例 |
| --- | --- | --- |
| 版本 | 当前发布版本 | `https://img.shields.io/badge/version-1.2.0-blue` |
| License | 许可证 | `https://img.shields.io/badge/license-MIT-green` |
| 适用平台 | OS/运行时/生态 | `https://img.shields.io/badge/platform-linux%20%7C%20macos%20%7C%20windows-lightgrey` |

可选徽章：CI/build、coverage、downloads、docs、chat、stars。

规则：
- 放在标题与简介之后、正式章节之前，逐行或紧凑排列。
- 每个徽章必须是有效 Markdown 图片链接，指向 shields.io 或本地图片。
- 徽章文本须与项目元数据一致：版本号对 package.json，License 对 LICENSE 文件。
- 避免过量：官方建议过多徽章会让 README 显得杂乱、降低可读性。
- 静态徽章可本地托管，避免外部请求带来的追踪与资源消耗。

## 3. 图文规范（硬要求 H2）

至少 1 张有效图片，推荐组合：

| 类型 | 用途 | 要求 |
| --- | --- | --- |
| Logo / Banner | 品牌识别 | 本地路径，紧随标题，不加独立标题 |
| 功能截图 | 展示实际效果 | 真实来自项目运行，非概念图 |
| GIF / 短视频 | 演示交互流程 | 文件不宜过大，可用 asciinema/vhs 录制终端 |
| 架构图 | 面向开发者 | Mermaid / SVG，说明组件与数据流 |

规则：
- 使用相对路径，保证克隆后仍可用。
- 每张图片必须有 alt 文本，兼顾可访问性。
- 图片文件实际存在且非 0 字节。
- 不要用图片承载关键信息而不提供文字替代。

## 4. 雅俗共赏的三层表达（硬要求 H3）

| 读者层级 | 需求 | 对应内容 |
| --- | --- | --- |
| 小白 | 这是什么、能帮我做什么 | 一句话定位 + 场景化描述 + 截图 |
| 一般用户 | 怎么装、怎么用 | Install + Quick Start + 最小示例 + 预期输出 |
| 开发者 | 怎么扩展、怎么贡献 | API + 架构 + 配置 + Contributing + 深入链接 |

写作技巧：
- 首段不用行话；术语首次出现给解释或链接。
- 用表格组织选项对比，用列表组织步骤。
- 复杂内容用折叠区（`<details>`）收纳，降低视觉噪音。
- 长内容外链到 Wiki/文档站，不在 README 里堆砌。
- 语气友好包容，避免"显然""简单地"等让新手挫败的表达。

## 5. Agent / Skill / MCP 项目专项结构

在通用结构之上，必须额外覆盖：

1. **能力边界声明**：能做什么、不做什么、不适用什么场景。
2. **安全与权限说明**：需要哪些权限、访问哪些数据、是否执行外部命令。
3. **配置示例**：给出 client 配置 JSON（如 MCP 的 `mcpServers`）或 skill 安装命令。
4. **平台差异**：Windows 与 Unix 命令差异（如 `cmd /c` 包装）。
5. **调试方法**：如何验证安装成功、如何查看运行状态（如 MCP Inspector、`--dump-config`）。
6. **免责声明**：演示/参考实现需明确标注非生产就绪。
7. **规范链接**：指向 Agent Skills 或 MCP 官方规范站。

## 6. 文件命名与位置

- 主文件：`README.md`（英文，保留给英语）。
- 中文：`README.zh-CN.md`（BCP 47 语言标签）。
- 位置优先级：`.github/` → 仓库根目录 → `docs/`。
- 超过 500 KiB 会被 GitHub 截断，应拆分。

## 7. 常见反模式

- README 只有一句"见文档"，文档链还是坏的。
- 徽章全是装饰性图标，没有版本/license/平台信息。
- 截图是概念图或与当前版本不符。
- 安装命令引用不存在的包或私有仓库。
- 中英版本信息不对等（英文写支持某功能，中文缺失）。
- 把全部长文档塞进 README，导致首屏看不到定位。
- Agent 项目不写安全边界，用户误以为可以生产使用。
