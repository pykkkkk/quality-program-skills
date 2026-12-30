# quality-program-skills 1.1.0

新增全英文版四个 Skill（`skills_en/`），与中文版（`skills/`）保持相同文件集、规则码、阈值与契约。

## 新增

- `skills_en/` 下提供 `quality-open-source`、`quality-plugin-maker`、`quality-readme-maker`、`quality-skill-maker` 的全英文版，共 69 个文件，与中文版逐文件对应。
- 中英 README 与 `llms.txt` 更新为双语版本说明，版本徽章升至 1.1.0。

## 修复

- 英文版 `quality-open-source` 的发布说明结构检查同步为 Added / Fixed / Verified，与英文 `changelog-format.md` 自洽；中文检测词仅保留于功能性正则并附英文注释。

## 验证

- 四个英文 Skill 的 `validate_skill.py` 校验 4/4 PASS（0 errors、0 warnings）；`quality-readme-maker` 英文自检 13/13 通过。
- 英文版插件夹具正负例退出码 0/0/1/1；`audit_release.py` 与 `discoverability_audit.py --local-only` 在发布目录实测 PASS。
- 中文版功能与门禁阈值未改动，两套版本文件集逐文件对齐。

---

# 历史版本

# quality-program-skills 1.0.0

发布四个独立、本地优先的质量门禁 Skill，覆盖开源发布、DSH 插件、README 与 Skill 交付前的审核与评分。

## 新增

- `quality-open-source`：隐私痕迹扫描、License 与依赖兼容性审核、学术致谢核查、可检索性检查与本地 git 准备指令。
- `quality-plugin-maker`：DSH 插件静态契约检查（Q1–Q7 + X）、安全红线、四夹具正负例回归与发布准入评分。
- `quality-readme-maker`：README 五项硬要求校验、TRACE 评分、中英双语对齐、徽章与配图检查及改写手册。
- `quality-skill-maker`：TRACE 质量模型、结构校验、安全扫描、评测集与评分卡、发布准入流程。
- 根目录提供中英双语 `README.md` / `README.zh-CN.md`、`LICENSE`（MIT）、`.gitignore` 与 `llms.txt`。
- 横幅按「去 AI 味 UI 细节」收敛为单一视觉重心：删除 CTA 与嵌套框，以不等大纯色几何块表达结构，输出 1280×640 / 1500×500 PNG 与 HTML/CSS 源文件，位于 `assets/banners/quality-program-skills/`；README 使用 `geo-clean-1280x640.png`。

## 修复

- 移除个人化配置、本机绝对路径与个人演化记录，统一四个 Skill 与包级版本为 1.0.0。
- 四个 Skill 统一置于仓库根目录的 `skills/` 下，README 与 `llms.txt` 中的相对路径同步更新。
- `license_audit.py` 的 README License 章节只匹配独立成行的标题，不再误命中目录中的 `(#license)` 锚点。
- `audit_release.py` 的发布说明结构检查改为按版本号标题切段，与 `changelog-format.md` 保持一致。

## 验证

- License 审核：PASS（MIT 各处声明一致，依赖 0 项），退出码 0。
- 可检索性审核（`--local-only`）：PASS，无 P0/P1 未修复项；GitHub About、Topics 与 Social preview 待建仓后人工确认。
- README 校验：0 hard FAIL、0 WARN；3 徽章、1 有效配图、17 链接、中英双向对齐。
- 四个 Skill 结构校验：4/4 PASS（0 errors、0 warnings）；`skills/quality-readme-maker/scripts/self_check.py` 11/11 通过。
- 脚本编译：12 个 `scripts/*.py` 全部通过 `py_compile`，已清理 `__pycache__`。
- 隐私扫描：真实个人信息 0 项；规则文本与模式库的自命中已按上下文核对保留。
