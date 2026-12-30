# README Scoring Rubric and Gates

## 1. General Scale

| Score | Meaning | Judgment Principle |
| --- | --- | --- |
| 0 | Blocking | Fabricated facts, broken links preventing installation, no README |
| 1 | Severe defect | Core information missing or broadly inaccurate; readers cannot get started |
| 2 | Clearly insufficient | Main checks unmet; only scattered information available |
| 3 | Minimum acceptable | Key items pass, can be installed and used, but lacks visuals/bilingual support/badges |
| 4 | Good | Vast majority of checks pass, evidence traceable, minor room for improvement |
| 5 | Excellent | All five hard requirements pass; verifiable, reproducible, covers all three reader types |

General rules:
- Missing evidence caps the score at 3; unverifiable facts are treated as inaccurate.
- Weighted total = T×0.20 + R×0.20 + A×0.15 + C×0.15 + E×0.30; percentage score = total × 20.
- Grades: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, F < 60.
- Any P0 is an automatic veto; any P1 caps its dimension at 3.

## 2. T Trust — Factual Credibility (Weight 20%)

Check items:
1. Project name matches the repository/package name; any mismatch is explained.
2. One-sentence Description < 120 characters and consistent with the package manager/GitHub description.
3. Feature descriptions match actual source code/CLI capabilities, with no exaggerated numbers or API names.
4. Install commands are verifiable (package exists in the registry, command executes).
5. All internal links and image paths are valid; external links are reachable.
6. License, version, and platform information match metadata.
7. Limitations, security warnings, and known issues are stated truthfully.
8. Agent/Skill/MCP projects state capability boundaries, permissions, and security model.

Anchors:
- 5: 1–8 all pass, with a fact-verification table and source paths.
- 4: 1–6 pass, 7–8 explained.
- 3: Basic facts correct, but limitations are missing or facts are not verified item by item.
- 2: Specific unverifiable numbers or API names present.
- 1: Feature descriptions clearly contradict source code.
- 0: Fabricated features or a critical command error preventing installation.

## 3. R Reliability — Structural Reliability (Weight 20%)

Check items:
1. Filename README.md, located at repository root/.github/docs.
2. Section order follows the specification; Title → Description → Badges → TOC → Install → Usage → Contributing → License.
3. Long READMEs (>100 lines) have a TOC covering all level-2 headings.
4. Install has a copyable code block; includes Requirements/Dependencies if there are non-standard dependencies.
5. Usage has a minimal runnable example with expected output; CLI projects have a CLI subsection.
6. Agent projects provide a client configuration JSON example, transport explanation, and debugging methods.
7. No broken links; relative links still work after cloning.
8. Content over 500 KiB is split into separate documents.

Anchors:
- 5: 1–8 all pass, commands tested and executable.
- 4: 1–6 pass, 7–8 explained.
- 3: Install/Usage present but lacks TOC or configuration example.
- 2: Commands not copyable or some links broken.
- 1: No installation instructions.
- 0: README missing or truncated so key information is invisible.

## 4. A Adaptability — Reader Fit (Weight 15%)

Check items:
1. Opening sentence tells a beginner "what this is and what it can do for me".
2. Terms are explained or linked on first use.
3. A general user can complete installation and the first example within 5 minutes.
4. Developers can find entry points for API, architecture, contribution, and deeper documentation.
5. Three-layer expression: overview → getting started → deep dive, with clear hierarchy.
6. Tables, lists, and collapsible sections organize complex information.
7. FAQ, Roadmap, or Limitations included.
8. Friendly and inclusive tone that welcomes contributions.

Anchors:
- 5: 1–8 all pass, all three reader paths clearly defined.
- 4: 1–6 pass, 7–8 explained.
- 3: Clear for developers but hard for beginners, or vice versa.
- 2: No layering; information is piled up.
- 1: Technical details only, no onboarding path.
- 0: Obscure content with no guidance.

## 5. C Convention — Standards Compliance (Weight 15%)

Check items and hard requirements:
1. H4 Bilingual: `README.md` (English) + `README.zh-CN.md` (Chinese), reciprocal language-switch links, aligned sections.
2. H5 Badges: at least three, must include version, license, and applicable platform; shields.io allowed; not excessive.
3. H2 Visuals: at least 1 valid image, local path, alt text, genuinely reflecting the project.
4. File naming and i18n naming comply with BCP 47 (`README.zh-CN.md`).
5. License is the last section, with SPDX identifier and copyright holder.
6. Contributing states where to ask questions, PR policy, and contribution requirements.
7. Code blocks have language tags and pass lint.
8. Security/Disclaimer present (required for Agent projects).

Anchors:
- 5: 1–8 all pass, all five hard requirements met.
- 4: Missing 1 non-hard-requirement check item.
- 3: Missing 1 hard requirement (e.g., no bilingual support or no image).
- 2: Missing 2 hard requirements.
- 1: Missing 3 or more hard requirements.
- 0: No badges, no images, and no bilingual support.

## 6. E Effectiveness — Effective Communication (Weight 30%)

Check items:
1. Can readers answer "what is this and is it for me" within 30 seconds?
2. Can readers run the minimal example within 5 minutes?
3. Is documentation complete enough to use basic features without reading source code?
4. Are there demo/screenshot/GIF assets showing real results?
5. Are support/help channels available?
6. Are there links to deeper documentation (API/architecture/Wiki)?
7. Do Agent projects state applicable and non-applicable scenarios?
8. Is project status stated (active/maintained/archived)?

Anchors:
- 5: 1–8 all pass, plus evidence of the three reader-path tests defined in Phase 6 of `references/rewrite-playbook.md` (`reader-path-results.json`, 3/3 passed).
- 4: 1–6 pass, 7–8 explained, but no real reader-path test performed.
- 3: Basically usable but requires reading source code to supplement.
- 2: Readers need substantial trial and error to use it.
- 1: Readers still do not know how to start after reading.
- 0: Misleading information causes incorrect usage.

## 7. Issue Severity

| Level | Definition | Handling |
| --- | --- | --- |
| P0 | Fabricated facts, critical command error, missing README | Stop immediately; must not be released |
| P1 | Hard requirement unmet or core information missing | Fix, then re-run the affected dimensions |
| P2 | Localized expression or documentation issue with a workaround | Schedule a fix and note it in the report |
| P3 | Wording and formatting details | Handle in regular version iterations |

## 8. Gate Verdict

| Verdict | Condition |
| --- | --- |
| High-Quality README | All five hard requirements met; no P0/P1; percentage score ≥ 85 |
| Release Admissible | No P0; percentage score ≥ 75; hard-requirement gaps explicitly listed |
| Fail | P0 hit, or any hard requirement unmet without listing the gaps |

Hard requirements cannot be compensated by the total score: even with a total of 95, missing bilingual support allows only a "Release Admissible" verdict with the gap listed.
