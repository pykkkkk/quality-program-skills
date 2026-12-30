# 高可被检索性（Discoverability）

一个仓库"能被找到"和"能被正确理解"是两件事，由不同的人读不同的地方：

| 读者 | 主要看什么 | 决定 |
|---|---|---|
| GitHub 默认搜索 | 仓库名、About、Topics | 站内能否搜到、排序 |
| Google / Bing | About 摘要、README 正文 | 站外能否搜到 |
| AI 助手 / 编码代理 | README 结构、事实块、`llms.txt` | 能否被正确总结与引用 |

所以这一环节不是"写文案"，而是把项目的定义、边界、技术事实放到**机器读得懂、读得到**的位置。

> 本文里的 350 / 120 / 60 字符、6–10 个 topic 等是社区经验阈值与 GitHub 产品的既有上限，不是 GitHub 公布的排序公式。GitHub 从未公开搜索排序权重；把它们当**检查线**，不要当"官方规则"引用。

## 1. 仓库名

- 全小写，用连字符分隔 2–3 个描述性词：`react-markdown-editor`、`quality-plugin-maker`。
- 不用占位名：`my-project`、`demo`、`test`、`app`、`untitled`、`new-project`。
- 名字里的词要与 About、README 首段用同一套词，不要同义词各写一套。
- 改名有成本（旧链接、star、fork 都会跳转但不是零成本），新仓库定名时一次到位。

## 2. About 描述（权重最高）

**硬约束**：GitHub 允许 ≤350 字符；搜索结果里通常只显示约 120 字符；**前 60 字符**是收益最高的位置。

**承诺公式**：

```
<核心关键词> for <目标用户> to <结果>. <差异化信号>.
```

中文同构：`为 <目标用户> 提供 <核心功能>，<结果>。<差异化>。`

写法要求：

1. 前 60 字符里出现核心关键词（技术栈或功能名），不要以 `A tool for` / `A project with` / `一个项目` 开头。
2. 说清"给谁、做什么、带来什么结果"，一句话说完。
3. 差异化信号用短标签式短语收尾：`local-first`、`zero-config`、`no cloud`、`offline`、`single binary`。
4. 总长压到 120 字符左右，留余量；不写营销词（最强/最好/革命性）。
5. 与 README 的 H1、首段共用同一套关键词。

正反例：

| | 写法 |
|---|---|
| ❌ | `A project with Electron for managing stuff.` |
| ✅ | `Local-first Markdown vault sync for researchers — plain files, no cloud, zero config.` |
| ❌ | `一个健康记录工具。` |
| ✅ | `本地优先的个人健康记录工具：记录、导出、无云端上传。` |
| ❌ | `Awesome AI-powered next-gen platform for everything.` |
| ✅ | `Batch PDF-to-Markdown converter for archival workflows — offline, OCR optional.` |

## 3. Topics

- **6–10 个**（GitHub 单仓库上限 20）。少于 6 等于放弃 `topic:` 检索与 Explore 曝光；超过 10 通常开始稀释相关性。
- 四类混合，每类 1–3 个：
  - 技术栈：`typescript`、`python`、`rust`、`nodejs`
  - 用途：`cli`、`library`、`plugin`、`vscode-extension`
  - 领域：`economics`、`causal-inference`、`pdf`、`devops`
  - 生态/社区：`hacktoberfest`（确实参与时才加）、所属插件生态标签
- 每个 topic 都要能对应仓库里**真实存在**的东西：写了 `ocr` 就得真有 OCR 代码。
- 不加宽泛到无信息量的词：`ai`、`awesome`、`tools`、`software`。
- 不加公司内部或私有项目词。
- 格式：小写、连字符（GitHub 自动规范化，但写的时候就按规范写）。

## 4. README 结构

README 是 Google 与 AI 的主要文本来源，权重来自**结构**而非长度。

### H1 与首段

- H1 一句话，含核心关键词，≤80 字符：`# mdvault — local-first Markdown vault sync for researchers`
- H1 后**立刻**一段自然语言（≤120 词），不要先放徽章墙、目录或大图。
- 首段第一句要能**单独摘出来当定义**，因为它最可能被 AI 原样引用：

  > mdvault is a local-first sync tool for researchers who keep thousands of Markdown notes across laptops and servers.

- 首段写"给谁、做什么、带来什么结果"，不写历史、动机、自夸。

### H2 章节

至少 3 个可识别章节，推荐组合：

`Features` / `Quick Start` / `Usage` / `Architecture` / `Requirements` / `Limitations` / `License` / `FAQ`

中文对应：功能特性 / 快速开始 / 用法 / 架构 / 环境要求 / 限制 / 许可 / 常见问题。

### 事实块（AI 最需要的部分）

用**一个列表或表格**集中列出可被直接引用的事实，5 项左右：

```markdown
| item | value |
|---|---|
| language | Python 3.10+ |
| runtime deps | requests, pydantic |
| platform | Windows, macOS, Linux |
| license | MIT |
| current version | 1.2.0 |
```

AI 助手在"这个库要不要用"这类问题上，优先抓的就是这种结构化行。缺了它，模型只能从散文里猜。

### 其他

- 章节标题保持稳定（外链锚点 `#quick-start` 不会失效）。
- 不写 TODO / 未来计划 / 内部讨论（发布审计已单独检查）。
- 链接指向 canonical 文档，不要指向本地路径或临时域名。

## 5. `llms.txt`（进阶，推荐）

根目录放一个纯文本 `llms.txt`，给 AI 代理一份"阅读指南"。约定见 llmstxt.org，结构固定：

```markdown
# mdvault

> Local-first Markdown vault sync for researchers; plain files, no cloud.

- [README](https://github.com/acme/mdvault#readme): overview, install, usage
- [Architecture](https://github.com/acme/mdvault/blob/main/docs/architecture.md): sync model and conflict handling
- [Changelog](https://github.com/acme/mdvault/blob/main/CHANGELOG.md): released versions
```

规则：

- 第 1 行 `# 项目名`；第 2 段 `> 一句话摘要`；后面是 `- [标题](URL): 说明` 的链接列表。
- 只**指向**文档，不复制全文；文件本身要短。
- 可选加 `## Optional` 分区放次要链接。
- 与 About/README 的事实保持一致；改了功能要同步改它。
- 没有 llms.txt 不是错，市场与搜索引擎都不依赖它；它是加分项，不是替代品。

## 6. Social preview 与 Website

- **Social preview**：Settings → Social preview 上传 1280×640（png/jpg，≤1 MB），图上放**仓库名 + 一句标语**。分享到聊天工具时形成品牌印象，OCR 也能读到文字。
- **Website**：有文档站、演示页、市场页就填进 About 的 Website 字段；这是给搜索引擎和用户的额外权威入口。
- 这两项**无法从仓库文件读取**，只能人工确认；脚本里标为 MANUAL。

## 7. 判定与放行

与 license 环节同一套口径：**PASS / CONDITIONAL / FAIL**。

| 等级 | 具体项 | 处理 |
|---|---|---|
| **P0（FAIL）** | 无 README；README 无 H1；About 为空；仓库名是占位名 | 必须修完再提交；不放行 |
| **P1（CONDITIONAL）** | About 前 60 字符无关键词、About >350 字符、About 空泛开头；Topics <6 或 >10；无事实块；可识别 H2 <3；首段缺失 | 修，或由用户明确接受并记录理由 |
| **P2（建议）** | 无 `llms.txt`、无 Website、无 Social preview；H1 >80 字符；首段 >120 词；命名形态不规范 | 记录，不阻断 |

P2 不阻断发布：没有 llms.txt 的仓库照样能被搜到。不要为了把 P2 清零而拖延发布。

## 8. 禁止事项

- 编造关键词、堆砌与代码无关的 topic（这是被打回与被降权的共同原因）。
- 把 About 写成营销口号，或写未实现的功能。
- 把 `llms.txt` 当宣传页或塞全文。
- 抄别人的 About/README 结构连事实一起抄。

## 9. 核验方式

```powershell
# 本地文件 + 远端元数据（需 gh 已登录）
python scripts/discoverability_audit.py <发布目录> --repo <owner>/<repo> --json <发布目录>\discoverability.json

# 只看本地 README / llms.txt
python scripts/discoverability_audit.py <发布目录> --local-only
```

脚本覆盖：README 存在性、H1 与长度、首段与长度、H2 数量与类别、事实块条目数、`llms.txt` 结构与链接数、仓库名形态；给了 `--repo` 再核对 About 长度与前置关键词、Topics 数量、Website。

脚本**不覆盖**：Social preview、README 在真实搜索里的排名、关键词的实际搜索量。这三项由人工确认，报告里不得写成"已验证"。
