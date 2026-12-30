# quality-open-source 1.0.0

公开版本统一为 1.0.0，提供 GitHub 开源前审核、隐私过滤、License 合规、学术来源与可检索性检查。

## 新增

- Step 2.7 License 审核：项目自身 license 识别、依赖发现与四类兼容性判定矩阵，输出 SBOM 与 PASS / CONDITIONAL / FAIL / INCONCLUSIVE 结论。
- Step 2.8 学术规范、来源与致谢：核验论文引用与第三方包致谢，区分 P0 / P1 问题。
- Step 2.9 可检索性：核对仓库名、About、Topics、README 结构、事实块与 `llms.txt`，给出 PASS / CONDITIONAL / FAIL 判定。
- `scripts/audit_release.py`、`scripts/license_audit.py`、`scripts/discoverability_audit.py` 三个审计脚本。

## 修复

- `scripts/audit_release.py` 改为只检查相对路径中的排除目录名，避免在包含平台目录的绝对路径下扫描 0 文件。
- Step 3 不再依赖宿主私有 `quick_validate.py`，改用本包 `quality-skill-maker/scripts/validate_skill.py` 做 Skill 结构校验；`SKIP_DIRS` 与排除清单补 `.dsh/`；frontmatter 移除平台私有 `agent_created` 标记。
- `scripts/license_audit.py` 的 README License 章节改为只匹配独立成行的标题，避免误命中目录中的 `(#license)` 锚点链接而把声明判为 UNKNOWN。
- `scripts/audit_release.py` 的发布说明结构检查改为按版本号标题切段，兼容 `# <项目名> <版本号>` + `## 新增/修复/验证` 的发布说明结构。
- 移除个人化配置、演化记录与本机绝对路径。

## 验证

- `python -m py_compile` 检查三个脚本通过；`audit_release.py`、`license_audit.py`、`discoverability_audit.py --local-only` 已在发布目录实测并留存报告。
- 静态审计不能替代法律意见；About、Topics 与 Social preview 待仓库创建后人工核对。
