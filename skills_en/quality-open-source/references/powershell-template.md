# PowerShell Upload Instruction Template

Replace `<...>` placeholders when generating instructions; delete sections that are not needed. These instructions are not executed by default.

## Assisted Mode: Leave Only Push

When the user asks to "do all the local work, I will push directly" and the agent has completed local add/commit, give only this command:

```powershell
cd "<absolute path to release directory>"
git push origin <branch>
```

Note: local add + commit is complete, the working tree is clean, and the branch is `ahead N`; the agent will not execute the push.

## Default Mode: Full Instructions

```powershell
# 1) Enter the release directory
cd "<absolute path to release directory>"

# 2) Initialize git (skip if .git already exists)
git init

# 3) Add files (confirm there are no pycache / caches / temporary reports)
git add .
git status

# 4) Commit
git commit -m "Release <project-name> v<version>"

# 5) Link the GitHub repository
git remote add origin https://github.com/<username>/<repo-name>.git

# 6) Handle an initial commit on the remote (e.g. LICENSE) with existing files
git pull origin <branch> --allow-unrelated-histories --no-edit

# 7) Review status
git status

# 8) Push
git branch -M <branch>
git push -u origin <branch>
```

## LICENSE Merge Conflict Handling

If step 6 produces a conflict and the conflicting file is `LICENSE`, keep the existing remote version:

```powershell
git status
git checkout --ours LICENSE
git add LICENSE
git commit -m "Merge remote LICENSE"
```

Then continue with step 8.

## When the User Asks Not to Overwrite Existing Remote Files

Clone first, then copy the release directory contents into the clone to avoid unrelated histories:

```powershell
git clone https://github.com/<username>/<repo-name>.git
Copy-Item -Path "<release-dir>\*" -Destination "<clone-dir>" -Recurse -Force
cd "<clone-dir>"
git add .
git status
git commit -m "Release <project-name> v<version>"
git push origin <branch>
```
