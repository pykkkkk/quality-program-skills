# 发布前逐项检查表

## 目录
- [ ] 发布目录是复制出来的独立副本，不改动源目录
- [ ] 不含 `.git/`、`.dsh/`、`.workbuddy/`、`.vscode/`、`.idea/`
- [ ] 不含 `__pycache__/`、`*.py[cod]`、`node_modules/`、`*.egg-info/`
- [ ] 不含 `.env*`、`*.bak.*`、token、key、证书、缓存与运行输出
- [ ] 不含设计草案、调研记录、评估报告、对话摘录、待办与未来计划文档

## 文件
- [ ] 有 `README.md`，且只含面向读者的内容
- [ ] 有 `.gitignore`，覆盖常见产物
- [ ] 有 `LICENSE`（或远程仓库已有，clone 后保留）
- [ ] 版本记录不含日期化开发日志
- [ ] CHANGELOG 的版本标题不含 `unreleased` / `未发布` / `local, not published`；已发布的 tag 必须配正式版本号与日期
- [ ] CHANGELOG 使用发布说明结构：标题 + 一句话概览 + 新增 / 修复 / 验证（见 `changelog-format.md`）
- [ ] README 徽章、安装命令与版本引用与 `package.json` 版本一致
- [ ] 不加 `platform` 徽章；只保留版本、许可证与必要的兼容性徽章
- [ ] 脚本/代码中无个人路径、账号、邮箱、本机状态措辞
- [ ] 「限制 / Limitations」写的是当前能力边界，不是未来承诺

## License 审核
- [ ] `python scripts/license_audit.py <发布目录> --json <发布目录>\license-audit.json` 已运行
- [ ] 项目 license 使用标准 SPDX 标识，LICENSE 文件完整且权利人正确
- [ ] package.json / pyproject.toml / README License / LICENSE 四处一致
- [ ] 依赖 license 已发现；无 FAIL 级冲突（MIT 项目依赖 GPL/AGPL 等）
- [ ] CONDITIONAL / UNKNOWN 项已逐条确认并记录理由
- [ ] 存在第三方依赖时保留 `LICENSES/` 或 `THIRD_PARTY_NOTICES.md`
- [ ] 已声明筛查不是法律意见，P1 冲突已交项目方或法务确认

## 学术规范与致谢
- [ ] 论文/教材/报告的思想、算法、公式、指标已记录作者、标题、venue、年份、DOI/URL
- [ ] 已说明使用位置与“直接采用 / 改写 / 仅受启发”
- [ ] 引用可打开核验，无编造作者、DOI 或标题
- [ ] 第三方包/插件/数据集的名称、版本、License、官方链接、用途已记录
- [ ] `THIRD_PARTY_NOTICES.md` 与 README/ACKNOWLEDGEMENTS 的致谢入口存在
- [ ] 复制代码片段保留原版权头与来源说明
- [ ] 有学术来源时存在 `REFERENCES.md` 或 `docs/REFERENCES.md`

## 可检索性
- [ ] `python scripts/discoverability_audit.py <发布目录> --repo <owner>/<repo>` 已运行，结论为 PASS 或 CONDITIONAL
- [ ] About 与 Topics 的未核对项（`--local-only` 或 gh 未登录时）已在报告中写明，未写成"已验证"
- [ ] 仓库名全小写、连字符、含描述性关键词，不是 `my-project` / `demo` 这类占位名
- [ ] About 非空，前 60 字符含核心关键词，总长 ≤350 字符（建议压到 120 左右）
- [ ] About 用「为谁 + 做什么 + 结果 + 差异化」写法，不以 `A tool for` / `一个项目` 开头，无营销词
- [ ] Topics 6–10 个，覆盖技术栈 / 用途 / 领域，每个都对应真实存在的功能
- [ ] Topics 未堆砌与代码无关的宽泛词或内部词
- [ ] README 有 H1 且含关键词，其后立刻是自然语言首段（≤120 词），不是徽章墙
- [ ] README 首段第一句能单独摘出来当项目定义
- [ ] README 有 ≥3 个可识别 H2（功能 / 快速开始 / 用法 / 架构 / 环境要求 / 许可）
- [ ] README 有事实块：技术栈、依赖、平台、许可证、当前版本
- [ ] 有 `llms.txt` 时符合 `# 项目名` + `> 摘要` + 链接列表结构（P2，可选）
- [ ] 有文档站或演示页时已填进 About 的 Website
- [ ] Social preview 已上传 1280×640 图片，图上含仓库名与标语（人工确认）

## 审计
- [ ] `python scripts/audit_release.py <发布目录>` 输出 `NO_SENSITIVE_MATCHES`，或用户明确接受剩余命中
- [ ] Python 项目：`python -m py_compile <发布目录>\scripts\*.py` 通过
- [ ] Skill 项目：`python skills/quality-skill-maker/scripts/validate_skill.py skills/<skill-name>` 通过（逐目录校验）
- [ ] 发布目录不含 `__pycache__/`、`.pyc` 等编译产物

## 交付
- [ ] 给出发布目录绝对路径
- [ ] 说明过滤掉的内容类别
- [ ] 给出可检索性结论（PASS / CONDITIONAL / FAIL）与残留 P0/P1 项
- [ ] 给出完整 PowerShell 指令块
- [ ] 明确说明未执行上传
