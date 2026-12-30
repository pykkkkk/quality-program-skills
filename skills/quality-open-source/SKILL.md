---
name: quality-open-source
version: 1.0.0
metadata:
  version: "1.0.0"
  updated: "2026-12-30"
description: 在把本地项目上传到 GitHub 前，整理目录、进行开源审核，过滤隐私信息、开发过程讨论、对话记录与未来计划，审核项目 license 与依赖 license 兼容性，检查仓库可被搜索与 AI 检索的程度（仓库名、About、Topics、README 结构、llms.txt），执行本地 git add/commit，并生成只需 git push 的 PowerShell 指令。当用户要求整理项目准备开源、开源审核、license 审核、可检索性/GitHub SEO/About 与 Topics 优化、上传 GitHub 前检查、过滤隐私、生成 git/PowerShell 指令或"把本地工作都做好只留 push"时使用。本 skill 不执行 git push。
---

# Open Source Check — 开源前审核与上传准备

## Overview

把「开发中的项目目录」转成「可公开仓库内容」：复制可发布文件、过滤不应公开的内容、做静态审计，并给出可执行的 PowerShell 指令。

**硬性边界**：不执行 `git push`。本地 `git add` / `git commit` 属于可代做的准备工作，在用户明确要求「把本地工作全部做好」「我直接 push」时执行；默认仍只给指令。即使代做本地提交，也绝不代替用户推送。**职责边界**：本技能只负责开源发布规范、License 合规、隐私保护、发布目录清洁与元数据可检索性，不评价社区收录、市场排名或第三方评分；不以社区分数决定是否放行。

**默认模式 vs 代做模式**：
- 默认：Step 4 生成完整 PowerShell 指令块，用户自己执行 add / commit / push；
- 代做模式：用户明确说「全部做好，我直接 push」时，执行 Step 4A 完成本地 add + commit，然后只给一条 `git push origin <分支>`。

## 工作流

### Step 1 — 确认发布范围

向用户确认三件事（缺失时先问，不要猜）：
1. 源目录：要发布的本地文件夹绝对路径；
2. 仓库信息：GitHub 用户名与仓库名（用于 `origin` URL）；
3. 默认分支：`main` 或 `master`。

识别并排除以下不应进入发布目录的内容：
- 版本控制与平台数据：`.git/`、`.workbuddy/`、`.vscode/`、`.idea/`；
- Python/Node 产物：`__pycache__/`、`*.py[cod]`、`node_modules/`、`*.egg-info/`；
- 运行产物与密钥：`.env*`、`*.bak.*`、缓存目录、运行输出目录；
- 开发过程文档：设计草案、调研记录、评估记录、会议/对话摘录、待办与未来计划；
- 个人信息：本机绝对路径、用户名、邮箱、截图/剪贴板文件。

### Step 2 — 生成发布目录

默认发布到 `<源目录>/dist/<repo-name>/`，**复制而非移动**原文件。

若源目录已存在可直接发布的结构（如 skill 根目录含 `SKILL.md`），只复制该结构及必要文档；不要把父级的开发文档带进去。

缺失时补两份文件：
- `README.md`：项目用途、安装、用法、结构、限制、许可；H1 含核心关键词，首段写清给谁/做什么/带来什么结果，并有一段事实块（技术栈、依赖、平台、许可证、版本）；不包含未来计划、内部讨论、个人信息；
- `.gitignore`：至少覆盖 `__pycache__/`、`*.py[cod]`、运行缓存、`.env*`、备份文件。

删除或重写源文件中的以下痕迹：
- 个人路径（`C:/Users/...`、`D:/...`）、账号名、邮箱；
- 日期化版本记录、开发状态、「试点/骨架/冒烟/当前环境/已安装」等开发措辞；
- CHANGELOG 的版本标题写 `unreleased` / `未发布` / `local, not published`（打 tag 后必须改成正式版本号与日期）；
- CHANGELOG 未按发布说明结构（标题 + 一句话概览 + 新增 / 修复 / 验证），见 `references/changelog-format.md`；
- README 徽章、安装命令或版本引用仍指向旧版本；
- README 出现 `platform` 徽章；
- 对内部文档（`DESIGN.md`、`RESEARCH.md` 等未发布文件）的引用；
- TODO / 未来计划 / 预留接口说明。

### Step 2.7 — License 审核（独立必经环节）

检查项目自身的 license 是否合理，以及是否与所用依赖的 license 冲突。完整规则见 `references/license-audit.md`。

1. 运行审核脚本：
   ```powershell
   python scripts/license_audit.py <发布目录> --json <发布目录>\license-audit.json
   ```
2. 脚本自动完成：
   - 项目 license 识别：LICENSE 文件、package.json、pyproject.toml、README License 章节四处一致性；
   - 依赖发现：Node（package.json + lockfile）、Python（requirements/pyproject）、Go（go.mod）、Rust（Cargo.toml）；
   - 兼容性判定：permissive / strong copyleft / weak copyleft / source-available 四类矩阵；
   - 输出 SBOM 清单与 PASS / CONDITIONAL / FAIL / INCONCLUSIVE 结论。
3. 判定处理：
   - **FAIL**（缺 license 或 MIT 项目依赖 GPL/AGPL 等强 copyleft）：必须回到 Step 2 调整项目 license 或替换依赖，不得进入提交步骤；P1 冲突须由项目方或法务确认。
   - **CONDITIONAL**（weak copyleft 或需保留声明）：在报告中列出条件，确认能在发行物中保留第三方 LICENSE 后放行。
   - **INCONCLUSIVE**（存在 UNKNOWN 依赖）：不得推断为安全，必须查上游 LICENSE 后重跑。
   - **PASS**：写入报告并保留 `license-audit.json` 作为证据。
4. 若存在第三方依赖，发布目录中保留 `LICENSES/` 或 `THIRD_PARTY_NOTICES.md`，列出依赖名称、版本、license 与版权声明。
5. 明确声明这是工程层面筛查，不是法律意见。

### Step 2.8 — 学术规范、来源与致谢（独立必经环节）

如果项目使用了论文、教材、报告中的思想、算法、公式、指标或实验方法，必须给出可核验的参考文献；如果使用了第三方包、插件、服务、数据集或代码片段，除了 License 合规，还必须说明使用了什么、版本、用途和官方链接。完整检查清单见 `references/academic-integrity.md`。

1. **学术引用**：作者、标题、venue、年份、DOI/稳定 URL；写清使用位置以及是“直接采用 / 改写 / 仅受启发”；改写公式要说明改动。
2. **禁止**：编造引用或 DOI；用“参考某论文”代替完整引用；把论文公式写成原创；引用与用途无关。
3. **软件与代码致谢**：名称、版本、License、官方仓库链接、用途；复制代码片段必须保留版权头与来源说明。
4. **交付文件**：有学术来源时提供 `REFERENCES.md` 或 `docs/REFERENCES.md`；有第三方依赖时提供 `THIRD_PARTY_NOTICES.md`，并在 README 或 `ACKNOWLEDGEMENTS.md` 给出致谢入口。
5. **核验**：逐条打开 DOI/arXiv/仓库页面，核对标题、作者、年份、版本和用途；未核验项不得写成“已通过”。
6. **判定**：论文思想/公式无引用、复制代码删版权头、伪造引用为 P0；引用不可核验、第三方包未致谢为 P1。

### Step 2.9 — 可检索性（独立必经环节）

发布出去不等于能被搜到、被 AI 正确引用。本环节检查仓库名、About、Topics、README 结构与 `llms.txt`，完整规则、正反例与阈值见 `references/discoverability.md`。

1. 运行审计脚本（本地文件 + 远端元数据）：
   ```powershell
   python scripts/discoverability_audit.py <发布目录> --repo <owner>/<repo> --json <发布目录>\discoverability.json
   ```
   未推送过、还读不到远端元数据时用 `--local-only`，只核对 README 与 `llms.txt`，并在报告中写明 About/Topics 未核对。
2. 脚本核对：README 与 H1、首段长度、H2 数量与类别、事实块条目、`llms.txt` 结构、仓库名形态；给了 `--repo` 再核对 About 长度与前置关键词、Topics 数量、Website。
3. 人工核对（脚本读不到，不得写成"已验证"）：Settings → Social preview 是否有 1280×640 图。
4. 判定与处理：
   - **FAIL（P0）**：无 README、README 无 H1、About 为空、仓库名是 `my-project` 这类占位名 → 修完再提交。
   - **CONDITIONAL（P1）**：About 前 60 字符无关键词、About 超 350 字符、Topics 少于 6 或多于 10、无可识别 H2、缺事实块 → 修；用户明确接受时记录理由后放行。
   - **PASS**：P2（`llms.txt`、Website、Social preview、H1/首段偏长）只记录建议，不阻断发布。
5. About 用承诺公式：`<核心关键词> for <目标用户> to <结果>. <差异化信号>.`，前 60 字符放关键词，总长压到 120 字符左右。
6. README 必须有一段**事实块**（表格或列表：技术栈、依赖、平台、许可证、版本），这是 AI 引用率最高的部分；H1 后立刻用自然语言写定位，不要先放徽章墙。
7. 禁止：编造关键词、堆砌与代码无关的 topic、把 `llms.txt` 当宣传页、About 写未实现的功能。

### Step 3 — 静态审计

运行扫描脚本检查残留：

```powershell
python scripts/audit_release.py <发布目录>
```

脚本按类别输出命中项：隐私信息、开发过程、对话/内部文档、未来计划、发布状态（`unreleased` / `未发布`）、版本一致性（README 与 package 版本）、发布说明结构（新增/修复/验证）、密钥/构建产物。发现命中时回到 Step 2 清理，直到输出 `NO_SENSITIVE_MATCHES` 或用户明确接受残留项。

同时校验（如适用）：

```powershell
python -m py_compile <发布目录>\scripts\*.py
python <发布目录>\skills\quality-skill-maker\scripts\validate_skill.py <发布目录>\skills\<skill-name>
```

第二条使用本包自带的Skill结构校验脚本，仅用于 skill 类项目，不依赖任何宿主私有脚本；逐个校验 `skills/` 下的每个目录。

### Step 4A — 代做本地提交（仅代做模式）

当用户明确要求「把本地工作全部做好，我直接 push」时：

1. 确认发布目录中 git 身份与远程已正确：
   ```powershell
   git config user.name
   git config user.email
   git remote -v
   ```
   若身份缺失，先询问用户要用的 name/email，不自行猜测。
2. 只 `git add` 已审核过的文件，避免 `git add .` 带入未审核内容：
   ```powershell
   git add <明确文件列表>
   git status
   ```
3. 提交，并按变更类型写信息（文档用 `docs:`，功能用 `feat:`，修复用 `fix:`）：
   ```powershell
   git commit -m "docs: update README and add references"
   ```
4. 验证状态，必须显示工作区干净、`ahead N`：
   ```powershell
   git log --oneline -3
   git status -sb
   ```
5. 只给用户一条指令：`git push origin <分支>`。说明本地已完成 add/commit，用户不需要再执行这些步骤。

若提交因身份缺失失败，不要反复重试；向用户索要身份信息后再提交。若 git 报 LF/CRLF 警告，说明是换行符提示，可忽略。

### Step 5 — 生成 PowerShell 指令（默认模式）

按 `references/powershell-template.md` 生成完整指令块，交给用户执行。**不要自己执行。**

必须包含：`git init`、`git add .`、`git status`、`git commit`、`git remote add origin`、`git pull origin <branch> --allow-unrelated-histories --no-edit`、`git branch -M <branch>`、`git push -u origin <branch>`，以及 LICENSE 合并冲突的处理片段。

### Step 6 — 报告

输出：发布目录绝对路径、过滤掉的内容类别、审计结果、license 审核结论与冲突清单、学术来源数量与核验结果、第三方包/插件致谢位置、可检索性结论（PASS/CONDITIONAL/FAIL、P0/P1 待修项、Social preview 人工确认结果）、当前是默认模式还是代做模式、PowerShell 指令块。明确说明**未执行 git push**。

## Resources

### references/
- `sensitive-patterns.md` — 敏感信息与开发痕迹清单
- `powershell-template.md` — PowerShell 上传指令模板
- `release-checklist.md` — 发布前逐项检查表
- `changelog-format.md` — 发布说明结构与版本一致性规则
- `license-audit.md` — license 合理性与依赖兼容性规则、判定矩阵、发现方法
- `academic-integrity.md` — 学术引用、第三方致谢与知识产权检查
- `discoverability.md` — 可检索性规则：仓库名、About 承诺公式、Topics 取值、README 结构、事实块、`llms.txt`、Social preview，含正反例与 P0/P1/P2 判定

### scripts/
- `audit_release.py` — 扫描发布目录中的敏感模式并输出报告
- `license_audit.py` — 项目 license 与依赖 license 兼容性审核，输出 SBOM 与判定
- `discoverability_audit.py` — 可检索性审计：README 结构、事实块、`llms.txt`、仓库名形态，可选 `--repo` 核对 About/Topics/Website
