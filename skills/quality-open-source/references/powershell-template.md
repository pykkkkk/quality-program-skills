# PowerShell 上传指令模板

生成指令时替换 `<...>` 占位符；不需要的段落可删除。默认不执行这些指令。

## 代做模式：只留 push

当用户要求「把本地工作全部做好，我直接 push」且 agent 已完成本地 add/commit 时，只给这一条：

```powershell
cd "<发布目录绝对路径>"
git push origin <分支>
```

说明：本地已完成 add + commit，工作区干净，当前 `ahead N`；agent 不会执行 push。

## 默认模式：完整指令

```powershell
# 1) 进入发布目录
cd "<发布目录绝对路径>"

# 2) 初始化 git（若已有 .git 可跳过）
git init

# 3) 添加文件（确认没有 pycache / 缓存 / 临时报告）
git add .
git status

# 4) 提交
git commit -m "Release <项目名> v<版本>"

# 5) 关联 GitHub 仓库
git remote add origin https://github.com/<用户名>/<仓库名>.git

# 6) 处理远程仓库已有文件（如 LICENSE）的 initial commit
git pull origin <分支> --allow-unrelated-histories --no-edit

# 7) 复查状态
git status

# 8) 推送
git branch -M <分支>
git push -u origin <分支>
```

## LICENSE 合并冲突处理

若第 6 步出现冲突且冲突文件是 `LICENSE`，保留远程已有版本：

```powershell
git status
git checkout --ours LICENSE
git add LICENSE
git commit -m "Merge remote LICENSE"
```

然后继续第 8 步。

## 若用户要求「不要覆盖远程已有文件」

改为先 clone 再复制发布目录内容，避免 unrelated histories：

```powershell
git clone https://github.com/<用户名>/<仓库名>.git
Copy-Item -Path "<发布目录>\*" -Destination "<clone 目录>" -Recurse -Force
cd "<clone 目录>"
git add .
git status
git commit -m "Release <项目名> v<版本>"
git push origin <分支>
```
