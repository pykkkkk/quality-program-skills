# Sensitive Information and Development Traces Checklist

During scanning, matches are grouped by the following categories. A hit does not automatically mean deletion is required; judge it in context. However, **privacy, secrets, real email addresses/account names, and local absolute paths must be removed or generalized**.

## 1. Privacy & Identity
- Local paths: `C:\Users\...`, `C:/Users/...`, `D:\...`, `/home/<user>/...`
- Usernames, nicknames, GitHub account names (unless the user explicitly asks to keep them in the README/URL)
- Email addresses, phone numbers, WeChat IDs, other contact details
- Files from screenshots, clipboards, or temporary download directories

## 2. Platform & Local State
- `.git/`, `.dsh/`, `.workbuddy/`, `.vscode/`, `.idea/`, `node_modules/`
- `__pycache__/`, `*.py[cod]`, `*.egg-info/`, temporary build artifacts in `dist/`
- `.env*`, tokens, API keys, cookies, certificates, `*.bak.*`

## 3. Development Process & Conversation Traces
- Dated version logs: entries like `v0.1.0 (2026-11-18)`
- Development status words: pilot, skeleton, smoke, current environment, installed, to be verified, development process, exploration, research notes
- Conversation words: user requested, user provided, I suggest, conversation, this round, last time
- Internal document references: `DESIGN.md`, `RESEARCH.md`, `EVALUATION_*.md`, meeting notes, TODO lists
- Release status: CHANGELOG / version headings using `unreleased`, `not published`, `local, not published` (must be replaced with a formal version and date after tagging)

## 4. Future Plans
- Future, follow-up, to-do, reserved, planned, Roadmap (unless a formal section of a public roadmap confirmed by the user)
- `TODO`, `FIXME`, `XXX`, `NotImplementedError` (may be retained as formal interface documentation, but wording must be confirmed)

## 5. Items That May Be Kept
- Official project name, `version: x.y.z`, license headers
- Public repository URLs (after user confirmation)
- Reader-facing "Limitations" section (not a future plan)
- Sample data required for reproducible experiments (after de-identification)
