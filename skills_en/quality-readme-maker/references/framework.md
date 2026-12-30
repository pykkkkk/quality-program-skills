# README Quality Framework: Sources and Mapping

## 1. Source Bodies of Specification

### 1.1 GitHub Official README Documentation

Source: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes

Definition in the original: a README tells others "why the project is useful, what it can do, and how to use it". Typical information includes: what the project does, why it is useful, how to get started, where to get help, and who maintains and contributes.

Rules:
- Discovery locations: `.github`, repository root, `docs`; when multiple READMEs exist, display in the order `.github` → root → `docs`.
- Content exceeding 500 KiB is truncated.
- The automatic table of contents is generated from headings.
- Prefer relative links and relative image paths so they still work after cloning; link text must be on the same line.
- A README should contain only what developers need to get started; long documentation belongs in the Wiki or a separate documentation site.

### 1.2 awesome-readme (Community Curated List)

Source: https://github.com/matiassingers/awesome-readme

Original quote: "Elements in beautiful READMEs include, but are not limited to: images, screenshots, GIFs, text formatting, etc."

Distilled characteristics:
- Visuals and branding: logo/banner, screenshots/GIF/video, custom SVG/icons, consistent color palette, animated banners.
- Information hierarchy: one-sentence description, clear sections, visual hierarchy, table of contents, back-to-top, collapsible sections, language switch.
- Badges: build/CI, version, coverage, downloads, license, docs, chat; recommended at the top and not in excess.
- Onboarding path: installation, quickstart, step-by-step, copyable commands, configuration instructions, live demo.
- In-depth content: feature list, examples, use cases, FAQ, API documentation, benchmark charts, comparison tables.
- Architecture notes: architecture diagram, source code map, folder structure, design decisions, invariants; may live in a separate ARCHITECTURE.md.
- Community governance: contributors, stargazers, contributing, code of conduct, security policy.
- Writing principles: make it obvious at a glance what the project is; use visuals to reduce comprehension cost; make the README directly actionable; organize complex information with tables/TOC/collapsible sections; link out long documentation; state the motivation; provide a friendly and inclusive contribution entry point.

### 1.3 standard-readme (Specification)

Source: https://github.com/RichardLitt/standard-readme/blob/main/spec.md

Section order (R = required): Title(R) → Banner(O) → Badges(O) → Short Description(R) → Long Description(O) → Table of Contents(R, optional under 100 lines) → Security(O) → Background(O) → Install(R*) → Usage(R*) → Extra Sections(O) → API(O) → Maintainers(O) → Thanks(O) → Contributing(R) → License(R, must be last).

Key rules:
- Filename README.md; with i18n support use `README.de.md` (BCP 47 language tag), and reserve `README.md` for English when multilingual.
- Title must match the repository/directory/package name; if not, explain this in Long Description.
- Short Description < 120 characters, on its own line, not starting with `> `, and consistent with the package manager description and GitHub description.
- Badges have no separate heading and are separated line by line; shields.io is recommended; avoid excessive badges that cause clutter.
- TOC must cover at least all level-2 headings; no broken links; code examples must be linted like project code.
- Install must contain an installation code block; add a Dependencies subsection for non-standard dependencies.
- Usage must contain a code block for common usage; CLI projects must include a CLI subsection.
- Contributing must state where to ask questions, whether PRs are accepted, and contribution requirements; be welcoming and link to issues/CoC.
- License must state the full SPDX name or identifier and the copyright holder, and must be the last section.

### 1.4 makeareadme (Community Guide)

Source: https://www.makeareadme.com/

Writing advice:
- Name: a self-explanatory project name.
- Description: concrete statement of what it does, with background and links for unfamiliar concepts; optional Features/Background; if alternatives exist, state the differences.
- Badges: use Shields to show metadata (such as whether tests pass).
- Visuals: add screenshots or video according to project type; GIFs are common.
- Installation: assume the reader is a newcomer and give concrete steps; add Requirements when there are language version/OS/manual dependencies.
- Usage: use plenty of examples and show expected output; inline the minimal runnable example and link out complex ones.
- Support: tell readers where to ask for help (issue tracker, chat room, email).
- Roadmap / Contributing / Authors / License / Project status: state future plans, how to contribute, acknowledgments, licensing, and project status respectively.
- "A README can be too long, but too long is better than too short; if it is too long, split it into other documents rather than deleting information."

### 1.5 MCP servers (Official Agent Ecosystem Repository)

Source: https://github.com/modelcontextprotocol/servers

Characteristics of Agent READMEs:
- Prominently state the project's positioning at the top (reference implementations) along with a warning (not production ready; evaluate security yourself).
- Clearly distinguish official reference implementations from community implementations, and link to the MCP Registry.
- Split Getting Started by scenario: TypeScript uses npx, Python uses uvx/pip; provide directly copyable commands.
- Emphasize that "running the server alone is useless; it must be configured into a client", give a Claude Desktop JSON configuration example; Windows requires `cmd /c` wrapping.
- Explain transport differences (stdio vs Streamable HTTP) and port behavior, noting that "appearing to hang" is normal waiting for client messages.
- Provide MCP Inspector debugging instructions.
- Use emoji section headings (🌟 Reference Servers / 🚀 Getting Started / 🛠️ Creating / 📚 Learn More / 🤝 Contributing / 🔒 Security / 📜 License / 💬 Community / ⭐ Support).
- Give Security its own section and link SECURITY.md; License explicitly states Apache 2.0 for new contributions and MIT for existing code.

### 1.6 Anthropic skills (Official Agent Skills Repository)

Source: https://github.com/anthropics/skills

Characteristics of Agent/Skill READMEs:
- Top Note points to the standards site agentskills.io and declares that this repository is one implementation.
- Define core concepts first: Skills are "folders of instructions, scripts, and resources that are loaded on demand to improve performance on specialized tasks".
- List authoritative documentation links as bullets.
- "About This Repository" explains repository contents and scope.
- Disclaimer states clearly that it is "for demonstration and educational purposes only; test it yourself".
- Split sections by scenario: Skill Sets, Try in Claude Code/Claude.ai/API, with exact commands or entry points for each platform.
- "Creating a Basic Skill" gives a minimal copyable template (YAML frontmatter + body structure).
- Clear licensing (Apache 2.0), with third-party notices in a separate file.

## 2. Five-Dimension Mapping Table

| Dimension | GitHub Official | awesome-readme | standard-readme | makeareadme | MCP/Anthropic |
| --- | --- | --- | --- | --- | --- |
| T Trust (Factual Credibility) | Description matches purpose | Accurate description, verifiable benchmarks | Short Description matches package/GitHub description, no broken links | Concrete capabilities and background links | Warnings/disclaimers, reference implementation positioning |
| R Reliability (Structural Reliability) | Discovery and truncation rules | TOC, back-to-top, collapsible sections | Section order, Install/Usage code blocks, TOC covers level-2 headings | Beginner-friendly steps, Requirements | Multi-platform commands, config examples, Windows differences |
| A Adaptability (Reader Fit) | For first-time visitors | Layered information, language switch, friendly contribution entry | Progressive disclosure, long docs linked out | Newcomer-friendly, example-rich | Concept definition → scenarios → deep links |
| C Convention (Standards Compliance) | README naming and placement | Not excessive badges | i18n naming, SPDX License, required sections | README.md and License | Top Note, Disclaimer, standalone Security |
| E Effectiveness (Effective Communication) | Helps visitors decide whether to use | Quick understanding/trying/finding docs/contributing | Documentation complete enough to skip reading source | Quick start, support, roadmap | Config examples and debugging tools, platform entry points |

## 3. Integration Principles

1. **Facts first**: the README is the project contract; documentation defines what the project does, not a side branch of the code.
2. **Five hard requirements are non-negotiable**: solid facts, visually rich, accessible to beginners and experts, English–Chinese bilingual, ≥3 badges; if any is unmet, the README cannot be called high quality.
3. **Progressive disclosure**: one-sentence positioning at the top, copyable getting-started steps in the middle, deep-dive links at the end; link out long content rather than deleting it.
4. **Special requirements for Agent projects**: must state capability boundaries and security model, and provide client configuration examples, transport explanations, and debugging methods.
5. **Bilingual alignment**: consistent meaning, aligned structure, reciprocal language-switch links; no information loss in a single-language version.
6. **Scores are not absolute conclusions**: they depend on repository state and the time of inspection; reports must state this limitation.
