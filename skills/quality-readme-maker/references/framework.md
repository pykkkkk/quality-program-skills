# README 质量框架：来源与映射

## 1. 来源体系

### 1.1 GitHub 官方 README 文档

来源：https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes

原文定义：README 用来告诉别人"项目为什么有用、能做什么、怎么使用"。典型信息包括：项目做什么、为什么有用、如何开始、哪里获得帮助、谁维护与贡献。

规则：
- 识别位置：`.github`、仓库根目录、`docs`；多个 README 时按 `.github` → 根 → `docs` 顺序展示。
- 超过 500 KiB 的内容会被截断。
- 自动目录基于标题生成。
- 优先使用相对链接与相对图片路径，便于克隆后仍可用；链接文本必须在同一行。
- README 只放开发者上手所需信息，长文档应放 Wiki 或独立文档站。

### 1.2 awesome-readme（社区精选）

来源：https://github.com/matiassingers/awesome-readme

原文："Elements in beautiful READMEs include, but are not limited to: images, screenshots, GIFs, text formatting, etc."

归纳出的特征：
- 视觉与品牌：logo/banner、截图/GIF/视频、自定义 SVG/图标、配色统一、动画 banner。
- 信息层级：一句话描述、清晰分区、视觉层级、目录、返回顶部、折叠区、语言切换。
- 徽章：build/CI、version、coverage、downloads、license、docs、chat；建议放顶部且不过量。
- 上手路径：installation、quickstart、step-by-step、可复制命令、配置说明、live demo。
- 深度内容：feature list、examples、use cases、FAQ、API 文档、benchmark charts、comparison tables。
- 架构说明：architecture diagram、source code map、folder structure、design decisions、invariants；可放独立 ARCHITECTURE.md。
- 社区治理：contributors、stargazers、contributing、code of conduct、security policy。
- 写作原则：一眼看懂项目是什么；用视觉降低理解成本；README 要能直接上手；复杂信息用表格/目录/折叠；长文档外链；写清动机；友好包容的贡献入口。

### 1.3 standard-readme（规范）

来源：https://github.com/RichardLitt/standard-readme/blob/main/spec.md

章节顺序（Required 标必填）：Title(R) → Banner(O) → Badges(O) → Short Description(R) → Long Description(O) → Table of Contents(R，<100 行可省) → Security(O) → Background(O) → Install(R*) → Usage(R*) → Extra Sections(O) → API(O) → Maintainers(O) → Thanks(O) → Contributing(R) → License(R，必须最后)。

关键规则：
- 文件名 README.md；支持 i18n 时用 `README.de.md`（BCP 47 语言标签），多语言时 `README.md` 保留给英语。
- 标题须与仓库/目录/包名一致，不一致须在 Long Description 说明。
- Short Description < 120 字符、独占一行、不以 `> ` 开头、与包管理器 description 和 GitHub description 一致。
- Badges 无独立标题、逐行分隔；建议 shields.io；避免过度徽章导致杂乱。
- TOC 至少覆盖所有二级标题；不得含坏链；代码示例须像项目代码一样 lint。
- Install 必须有安装代码块；有非标准依赖时加 Dependencies 子节。
- Usage 必须有常见用法代码块；CLI 项目必须有 CLI 子节。
- Contributing 必须说明在哪里提问、是否接受 PR、贡献要求；尽量友好并链接 issues/CoC。
- License 必须写 SPDX 全名或标识、权利人，且为最后一节。

### 1.4 makeareadme（社区指南）

来源：https://www.makeareadme.com/

写作建议：
- Name：自解释的项目名。
- Description：具体说明能做什么，提供背景与陌生概念链接；可加 Features/Background；有替代品时写差异点。
- Badges：用 Shields 展示元数据（如测试是否通过）。
- Visuals：根据项目类型加入截图或视频；GIF 常见。
- Installation：考虑读者是新手，列出具体步骤；有语言版本/OS/手动依赖时加 Requirements。
- Usage：多用示例并展示预期输出；最小可运行示例内联，复杂示例外链。
- Support：告诉读者去哪里求助（issue tracker、聊天室、邮箱）。
- Roadmap / Contributing / Authors / License / Project status：分别说明未来计划、贡献方式、致谢、许可、项目状态。
- "README 可以太长，但太长好过太短；若太长应拆到其它文档而非删信息。"

### 1.5 MCP servers（Agent 生态官方仓库）

来源：https://github.com/modelcontextprotocol/servers

Agent 类 README 特征：
- 顶部醒目标注项目定位（reference implementations）与警告（非生产就绪，需自行评估安全）。
- 明确区分官方参考实现与社区实现，链到 MCP Registry。
- Getting Started 分场景：TypeScript 用 npx、Python 用 uvx/pip；给出可直接复制的命令。
- 强调"单独运行 server 没用，必须配置进 client"，给出 Claude Desktop JSON 配置示例；Windows 需 `cmd /c` 包装。
- 解释 transport（stdio vs Streamable HTTP）差异与端口行为，说明"看起来卡住"是正常等待客户端消息。
- 给出 MCP Inspector 调试方法。
- 章节用 emoji 标题（🌟 Reference Servers / 🚀 Getting Started / 🛠️ Creating / 📚 Learn More / 🤝 Contributing / 🔒 Security / 📜 License / 💬 Community / ⭐ Support）。
- 安全章节单列并链接 SECURITY.md；许可证明确说明新贡献 Apache 2.0、存量 MIT。

### 1.6 Anthropic skills（Agent Skills 官方仓库）

来源：https://github.com/anthropics/skills

Agent/Skill 类 README 特征：
- 顶部 Note 指向标准规范站 agentskills.io，声明本仓库是某实现。
- 先定义核心概念：Skills 是"指令、脚本、资源的文件夹，按需加载以提升专项任务表现"。
- 用项目符号列出权威文档链接。
- "About This Repository"说明仓库内容与适用范围。
- Disclaimer 明确"仅供演示与教育目的，需自行测试"。
- 按场景分节：Skill Sets、Try in Claude Code/Claude.ai/API，每个平台给出确切命令或入口。
- "Creating a Basic Skill"给出最小可复制模板（YAML frontmatter + 正文结构）。
- 许可证清晰（Apache 2.0），第三方声明单独文件。

## 2. 五维映射表

| 维度 | GitHub 官方 | awesome-readme | standard-readme | makeareadme | MCP/Anthropic |
| --- | --- | --- | --- | --- | --- |
| T 事实可信 | 描述与用途一致 | 描述准确、benchmark 可查 | Short Description 与包/GitHub 描述一致、无坏链 | 具体说明能做什么、给背景链接 | 警告/免责声明、参考实现定位 |
| R 结构可靠 | 位置与截断规则 | TOC、返回顶部、折叠区 | 章节顺序、Install/Usage 代码块、TOC 覆盖二级标题 | 新手友好步骤、Requirements | 多平台命令、配置示例、Windows 差异 |
| A 读者适配 | 面向首次访问者 | 分层信息、语言切换、友好贡献入口 | 渐进披露、长文外链 | 考虑新手、示例丰富 | 概念定义 → 场景 → 深入链接 |
| C 规范合规 | README 命名与位置 | 徽章不过量 | i18n 命名、SPDX License、必填章节 | README.md 与 License | 顶部 Note、Disclaimer、独立 Security |
| E 有效传达 | 帮访客决定是否使用 | 快速理解/试用/找文档/贡献 | 文档完整到无需看代码 | 快速上手、支持与路线图 | 配置示例与调试工具、平台入口 |

## 3. 整合原则

1. **事实优先**：README 是项目契约；文档定义项目做什么，不是代码旁枝。
2. **五硬要求不可折中**：事实扎实、图文并茂、雅俗共赏、中英双语、≥3 徽章；任一不满足不得称高质量。
3. **渐进披露**：开头一句话定位，中段给可复制上手步骤，末尾放深入链接；长内容外链而非删减。
4. **Agent 项目特殊要求**：必须说明能力边界与安全模型，给出 client 配置示例、transport 说明、调试方法。
5. **双语对齐**：语义一致、结构对齐、语言切换互指，不允许单语版本信息缺失。
6. **分数不是绝对结论**：依赖仓库状态与检查时点，报告须写明限制。
