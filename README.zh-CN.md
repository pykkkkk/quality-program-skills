# quality-program-skills — Skill、插件与开源发布的质量门禁

quality-program-skills 是四个本地优先的质量门禁集合，面向 Agent Skill、README、DeepSeek Harness（DSH）插件与开源发布。每个 skill 自带确定性检查、评分量规和可复用模板，帮助团队在发布前审核交付物。

[English](README.md)

[![Version](https://img.shields.io/badge/version-1.1.0-blue)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](README.zh-CN.md)

![quality-program-skills 横幅](assets/banners/quality-program-skills/geo-clean-1280x640.png)

## 目录

- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [安装](#安装)
- [用法](#用法)
- [架构](#架构)
- [环境要求](#环境要求)
- [限制](#限制)
- [安全与权限](#安全与权限)
- [贡献](#贡献)
- [许可](#许可)

## 功能特性

提供两套完整且平行的版本，文件集、规则码、阈值与契约完全一致：

- `skills/` — 中文版
- `skills_en/` — 全英文版

| Skill | 检查内容 |
| --- | --- |
| `quality-open-source` | 隐私痕迹、License 兼容性、学术来源与致谢、可检索性、本地 git 准备；绝不执行 push。 |
| `quality-plugin-maker` | DSH 插件契约（Q1–Q7 + X）、安全红线、安装面判定与发布门禁。 |
| `quality-readme-maker` | 五项硬要求与 TRACE 评分、双语对齐、徽章、配图与改写流程。 |
| `quality-skill-maker` | TRACE 质量模型、结构校验、安全审计、评测集与发布准入。 |

## 快速开始

把需要的 skill 目录复制到 Agent 的 skills 目录，然后在包根目录运行检查脚本（下方以英文版为例）：

```bash
python skills_en/quality-skill-maker/scripts/validate_skill.py skills_en/quality-skill-maker
python skills_en/quality-readme-maker/scripts/self_check.py
python skills_en/quality-open-source/scripts/audit_release.py skills_en/quality-open-source
```

预期结果：`validate_skill.py` 输出 `PASS (0 errors, 0 warnings)`，`self_check.py` 输出 `"passed": true`，`audit_release.py` 输出规则命中项供人工复核，而不是自动判定泄露。

## 安装

环境要求：Windows、macOS 或 Linux 上的 Python 3.10+。不需要包管理器、构建步骤或服务进程。

```bash
# 克隆仓库后，把需要的 skill 目录复制到你的 skills 目录
cp -r skills_en/* <your-skills-dir>/   # 全英文版
# 或：cp -r skills/* <your-skills-dir>/  # 中文版
```

同一个 skills 目录只选一套版本：两套版本的 `name` 相同，同时安装会冲突。Windows PowerShell 请使用 `Copy-Item -Recurse` 代替 `cp`。

## 用法

每个 skill 以 `SKILL.md` 为入口，包含工作流、`references/` 规则与量规、`scripts/` 确定性检查，以及 `assets/` 模板与评分卡。

下方示例使用 `skills/`；把 `skills/` 换成 `skills_en/` 即运行全英文版。

```bash
# 校验 skill 目录
python skills/quality-skill-maker/scripts/validate_skill.py <skill-dir>

# 按五项硬要求检查 README
python skills/quality-readme-maker/scripts/validate_readme.py README.md

# 发布前审核目录
python skills/quality-open-source/scripts/audit_release.py <release-dir>
python skills/quality-open-source/scripts/license_audit.py <release-dir> --json <report.json>
python skills/quality-open-source/scripts/discoverability_audit.py <release-dir> --local-only

# 校验 DSH 插件 bundle 并计算评分卡
python skills/quality-plugin-maker/scripts/validate_plugin.py <plugin-dir> --json
python skills/quality-plugin-maker/scripts/score.py --input <scorecard.json> --format markdown
```

在默认非 UTF-8 的 Windows 控制台中运行时，先设置 `PYTHONIOENCODING=utf-8`。

## 架构

每套版本中的四个 skill 相互独立：无共享运行时代码、无跨 skill 导入、无构建链路。`skills/` 与 `skills_en/` 是同一套契约的平行翻译，而非两套不同实现。脚本直接读取 Markdown、JSON 评分卡与 CSV 评测集。`quality-open-source` 是唯一会生成 git 指令的 skill，且停在 push 之前。

## 环境要求

| 项目 | 值 |
| --- | --- |
| language | Python 3.10+ 脚本，Markdown |
| runtime deps | Python 标准库；`quality-plugin-maker` 可选 PyYAML |
| platform | Windows、macOS、Linux |
| license | MIT |
| current version | 1.1.0 |
| editions | 中文（`skills/`）、全英文（`skills_en/`） |

## 限制

- 静态脚本无法判定运行时行为、生命周期清理、HTTP 鉴权与真实触发率，需要人工或安装实测。
- `quality-open-source` 的规则文本会被 `audit_release.py` 自身的模式库命中，须结合上下文复核，不能自动等同于真实泄露。
- `skills/quality-plugin-maker/scripts/self_check.py` 会在系统临时目录写文件，需要可写的临时目录。
- License 筛查属于工程层面预检，不构成法律意见；GitHub About 与 Topics 已设置，Social preview（1280×640）仍需在仓库 Settings 人工确认。

## 安全与权限

全部脚本在本地运行，仅读取传入路径下的文件；不发起网络请求、不读取用户业务数据、不向 git 远端 push。`quality-open-source` 可生成供你执行的 PowerShell 指令，但绝不会执行 `git push`。分数是依赖评测集与运行环境的观察信号，不是绝对结论。

## 贡献

欢迎提交 Issue 与 Pull Request。每个 skill 保持自包含；修改规则或脚本时同步更新 `SKILL.md` 与 `CHANGELOG.md`，为新检查提供证据，并保持 `skills/` 与 `skills_en/` 同步。提交即表示同意按 [LICENSE](LICENSE) 中的 MIT 许可分发贡献。

## 许可

[MIT](LICENSE) © 2026 quality-program-skills contributors
