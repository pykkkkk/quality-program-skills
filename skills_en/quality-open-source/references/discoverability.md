# High Discoverability

A repository being "findable" and being "correctly understood" are two different things, determined by different readers looking at different places:

| Reader | Mainly reads | Decides |
|---|---|---|
| GitHub default search | Repository name, About, Topics | Whether it appears in-site and how it ranks |
| Google / Bing | About summary, README body | Whether it appears off-site |
| AI assistants / coding agents | README structure, facts block, `llms.txt` | Whether it can be correctly summarized and cited |

So this step is not "writing copy"; it is placing the project's definition, boundaries, and technical facts where **machines can read and reach them**.

> The 350 / 120 / 60 character limits, 6–10 topics, and other figures in this document are community experience thresholds and existing GitHub product limits, not a published GitHub ranking formula. GitHub has never disclosed search ranking weights; treat them as **checklines**, not as "official rules" to cite.

## 1. Repository Name

- All lowercase, 2–3 descriptive words separated by hyphens: `react-markdown-editor`, `quality-plugin-maker`.
- No placeholder names: `my-project`, `demo`, `test`, `app`, `untitled`, `new-project`.
- Use the same vocabulary in the name, About, and README first paragraph; do not use different synonyms in each place.
- Renaming has a cost (old links, stars, and forks redirect but not at zero cost), so choose the name carefully once for a new repository.

## 2. About Description (Highest Weight)

**Hard constraint**: GitHub allows ≤350 characters; search results typically show about 120 characters; **the first 60 characters** are the highest-value position.

**Promise formula**:

```
<core keyword> for <target users> to <outcome>. <differentiation signal>.
```

Writing requirements:

1. Put the core keyword (tech stack or capability name) in the first 60 characters; do not start with `A tool for` / `A project with`.
2. State "for whom, what it does, what outcome it delivers" in one sentence.
3. End with a short tag-like differentiation phrase: `local-first`, `zero-config`, `no cloud`, `offline`, `single binary`.
4. Keep total length around 120 characters with headroom; no marketing hype (best/strongest/revolutionary).
5. Share the same keyword set with the README's H1 and first paragraph.

Good and bad examples:

| | Wording |
|---|---|
| ❌ | `A project with Electron for managing stuff.` |
| ✅ | `Local-first Markdown vault sync for researchers — plain files, no cloud, zero config.` |
| ❌ | `A tool for keeping health records.` |
| ✅ | `Local-first personal health record tool: log, export, no cloud upload.` |
| ❌ | `Awesome AI-powered next-gen platform for everything.` |
| ✅ | `Batch PDF-to-Markdown converter for archival workflows — offline, OCR optional.` |

## 3. Topics

- **6–10** (GitHub's per-repository cap is 20). Fewer than 6 gives up `topic:` search and Explore exposure; more than 10 usually starts diluting relevance.
- Mix four categories, 1–3 each:
  - Tech stack: `typescript`, `python`, `rust`, `nodejs`
  - Purpose: `cli`, `library`, `plugin`, `vscode-extension`
  - Domain: `economics`, `causal-inference`, `pdf`, `devops`
  - Ecosystem/community: `hacktoberfest` (only when genuinely participating), plugin-ecosystem tags
- Every topic must correspond to something **actually present** in the repository: if you write `ocr`, there must be real OCR code.
- Do not add vague, information-free words: `ai`, `awesome`, `tools`, `software`.
- Do not add internal company or private-project words.
- Format: lowercase, hyphenated (GitHub normalizes automatically, but write it correctly from the start).

## 4. README Structure

The README is the main text source for Google and AI; its value comes from **structure**, not length.

### H1 and First Paragraph

- One-line H1 with core keywords, ≤80 characters: `# mdvault — local-first Markdown vault sync for researchers`
- **Immediately** after the H1, one natural-language paragraph (≤120 words); no badge wall, table of contents, or large image first.
- The first sentence of the first paragraph must **stand alone as a definition**, because it is the most likely text for AI to quote verbatim:

  > mdvault is a local-first sync tool for researchers who keep thousands of Markdown notes across laptops and servers.

- State "for whom, what it does, what outcome it delivers"; no history, motivation, or self-praise.

### H2 Sections

At least 3 recognizable sections; recommended combination:

`Features` / `Quick Start` / `Usage` / `Architecture` / `Requirements` / `Limitations` / `License` / `FAQ`

### Facts Block (What AI Needs Most)

Use **one list or table** to gather directly citable facts, around 5 items:

```markdown
| item | value |
|---|---|
| language | Python 3.10+ |
| runtime deps | requests, pydantic |
| platform | Windows, macOS, Linux |
| license | MIT |
| current version | 1.2.0 |
```

For questions like "should I use this library", AI assistants prioritize grabbing structured lines like these. Without them, the model can only guess from prose.

### Other

- Keep section headings stable (external anchor links such as `#quick-start` will not break).
- Do not write TODO / future plans / internal discussions (checked separately by the release audit).
- Point links to canonical documentation, not local paths or temporary domains.

## 5. `llms.txt` (Advanced, Recommended)

Place a plain-text `llms.txt` in the root directory as a "reading guide" for AI agents. The convention is documented at llmstxt.org with a fixed structure:

```markdown
# mdvault

> Local-first Markdown vault sync for researchers; plain files, no cloud.

- [README](https://github.com/acme/mdvault#readme): overview, install, usage
- [Architecture](https://github.com/acme/mdvault/blob/main/docs/architecture.md): sync model and conflict handling
- [Changelog](https://github.com/acme/mdvault/blob/main/CHANGELOG.md): released versions
```

Rules:

- Line 1 is `# Project Name`; the second block is `> one-line summary`; followed by a link list of `- [Title](URL): description`.
- Only **point to** documentation, do not copy full text; keep the file short.
- Optionally add an `## Optional` section for secondary links.
- Keep facts consistent with About/README; update it when features change.
- Not having llms.txt is not an error; neither marketplaces nor search engines depend on it. It is a bonus, not a substitute.

## 6. Social Preview and Website

- **Social preview**: in Settings → Social preview, upload a 1280×640 image (png/jpg, ≤1 MB) showing the **repository name + one tagline**. It creates brand recognition when shared in chat tools, and OCR can read the text.
- **Website**: if there is a documentation site, demo page, or marketplace page, enter it in About's Website field for search engines and users as an additional authority entry.
- These two items **cannot be read from repository files** and must be confirmed manually; they are marked MANUAL in the script.

## 7. Verdicts and Release Gate

Same scale as the license step: **PASS / CONDITIONAL / FAIL**.

| Level | Specific items | Handling |
|---|---|---|
| **P0 (FAIL)** | No README; README without H1; empty About; placeholder repository name | Must be fixed before committing; no release |
| **P1 (CONDITIONAL)** | No keywords in first 60 characters of About, About >350 characters, vague About opener; Topics <6 or >10; no facts block; <3 recognizable H2 sections; missing first paragraph | Fix, or obtain explicit user acceptance with a recorded reason |
| **P2 (Recommendation)** | No `llms.txt`, no Website, no Social preview; H1 >80 characters; first paragraph >120 words; non-standard naming shape | Record, do not block |

P2 does not block release: repositories without llms.txt are still findable. Do not delay a release just to clear all P2 items.

## 8. Prohibited

- Fabricating keywords or stuffing topics unrelated to the code (a common cause of rejection and demotion).
- Writing About as a marketing slogan or describing unimplemented features.
- Treating `llms.txt` as a promotional page or stuffing full text into it.
- Copying someone else's About/README structure along with their facts.

## 9. Verification

```powershell
# Local files + remote metadata (requires gh to be logged in)
python scripts/discoverability_audit.py <release-dir> --repo <owner>/<repo> --json <release-dir>\discoverability.json

# Local README / llms.txt only
python scripts/discoverability_audit.py <release-dir> --local-only
```

Script coverage: README presence, H1 and its length, first paragraph and its length, H2 count and categories, facts-block item count, `llms.txt` structure and link count, repository-name shape; when `--repo` is given, also About length and leading keywords, Topics count, and Website.

What the script **does not cover**: Social preview, real search ranking of the README, and actual search volume of keywords. These three items require manual confirmation and must not be written as "verified" in the report.
