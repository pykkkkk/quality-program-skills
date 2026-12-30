# README Structure, Badges, and Visual Conventions

## 1. Recommended Section Order (standard-readme Compatible)

| Order | Section | Status | Key Points |
| --- | --- | --- | --- |
| 1 | Title | Required | Match repository/package name; subtitle optional |
| 2 | Banner | Optional | No separate heading; immediately after Title, linking a local image |
| 3 | Badges | Required (hard requirement of this skill) | No separate heading, separated line by line, shown at the top |
| 4 | Short Description | Required | < 120 characters, on its own line, consistent with GitHub/package description |
| 5 | Long Description | Optional | A few paragraphs explaining motivation and applicable scenarios |
| 6 | Table of Contents | Required (>100 lines) | Cover all level-2 headings, excluding the TOC heading itself |
| 7 | Security | Optional | Recommended as required for Agent/Skill projects |
| 8 | Background | Optional | Motivation, dependencies, intellectual sources |
| 9 | Install | Required | Copyable code block; add Dependencies for non-standard dependencies |
| 10 | Usage | Required | Minimal example + expected output; add CLI subsection for CLI projects |
| 11 | Extra Sections | Optional | Features / Examples / Use Cases / FAQ / Roadmap / Limitations |
| 12 | API | Optional | Signatures, return types, callbacks, events, caveats |
| 13 | Maintainers | Optional | Maintainers + contact information |
| 14 | Thanks | Optional | Acknowledgments |
| 15 | Contributing | Required | Question channels, PR policy, contribution requirements, CoC link |
| 16 | License | Required and last | SPDX identifier + copyright holder + local LICENSE link |

## 2. Badge Conventions (Hard Requirement H5)

All three categories are mandatory:

| Category | Purpose | shields.io Example |
| --- | --- | --- |
| Version | Current release version | `https://img.shields.io/badge/version-1.2.0-blue` |
| License | License | `https://img.shields.io/badge/license-MIT-green` |
| Platform | OS/runtime/ecosystem | `https://img.shields.io/badge/platform-linux%20%7C%20macos%20%7C%20windows-lightgrey` |

Optional badges: CI/build, coverage, downloads, docs, chat, stars.

Rules:
- Place after the title and intro, before formal sections, one per line or compactly arranged.
- Each badge must be a valid Markdown image link pointing to shields.io or a local image.
- Badge text must match project metadata: version number against package.json, license against the LICENSE file.
- Avoid excess: official guidance warns that too many badges clutter a README and reduce readability.
- Static badges may be self-hosted to avoid external requests that introduce tracking and resource costs.

## 3. Visual Conventions (Hard Requirement H2)

At least 1 valid image; recommended combination:

| Type | Purpose | Requirement |
| --- | --- | --- |
| Logo / Banner | Brand identity | Local path, immediately after title, no separate heading |
| Feature Screenshot | Show real results | Genuinely captured from a running project, not a conceptual mockup |
| GIF / Short Video | Demonstrate interactive flow | Keep file size reasonable; terminal recordings may use asciinema/vhs |
| Architecture Diagram | For developers | Mermaid / SVG, explaining components and data flow |

Rules:
- Use relative paths so assets still work after cloning.
- Every image must have alt text for accessibility.
- Image files must actually exist and be non-zero bytes.
- Do not convey key information only through images without a text alternative.

## 4. Three-Layer Expression for Beginners and Experts (Hard Requirement H3)

| Reader Level | Need | Corresponding Content |
| --- | --- | --- |
| Beginner | What is this, what can it do for me | One-sentence positioning + scenario description + screenshot |
| General User | How to install, how to use | Install + Quick Start + minimal example + expected output |
| Developer | How to extend, how to contribute | API + Architecture + Config + Contributing + deep links |

Writing tips:
- Avoid jargon in the opening paragraph; explain or link terms on first use.
- Use tables to organize option comparisons and lists to organize steps.
- Tuck complex content into collapsible sections (`<details>`) to reduce visual noise.
- Link out long content to Wiki/docs sites instead of piling it into the README.
- Keep a friendly and inclusive tone; avoid expressions like "obviously" or "simply" that discourage newcomers.

## 5. Dedicated Structure for Agent / Skill / MCP Projects

On top of the generic structure, the following must also be covered:

1. **Capability boundary statement**: what it does, what it does not do, and where it does not apply.
2. **Security and permissions**: what permissions are needed, what data is accessed, whether external commands are executed.
3. **Configuration example**: client configuration JSON (such as `mcpServers` for MCP) or skill installation command.
4. **Platform differences**: Windows vs Unix command differences (such as `cmd /c` wrapping).
5. **Debugging methods**: how to verify a successful installation and inspect runtime state (such as MCP Inspector, `--dump-config`).
6. **Disclaimer**: demo/reference implementations must be clearly marked as not production ready.
7. **Specification links**: point to the official Agent Skills or MCP specification site.

## 6. File Naming and Placement

- Main file: `README.md` (English, reserved for English).
- Chinese: `README.zh-CN.md` (BCP 47 language tag).
- Placement priority: `.github/` → repository root → `docs/`.
- Content over 500 KiB is truncated by GitHub and should be split.

## 7. Common Anti-Patterns

- README says only "see the docs", and the documentation link is broken.
- Badges are purely decorative icons with no version/license/platform information.
- Screenshots are conceptual mockups or out of sync with the current version.
- Install commands reference nonexistent packages or private repositories.
- English and Chinese versions carry unequal information (English claims support for a feature that Chinese omits).
- All long documentation is stuffed into the README, hiding the positioning above the fold.
- Agent projects omit security boundaries, leading users to assume production readiness.
