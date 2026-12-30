# English–Chinese Bilingual README Specification

## 1. File Naming (standard-readme i18n Rules)

| Language | File Name | Notes |
| --- | --- | --- |
| English | `README.md` | Reserved for English when multilingual; must not be used for a Chinese file |
| Simplified Chinese | `README.zh-CN.md` | BCP 47 tag zh-CN |
| Traditional Chinese | `README.zh-TW.md` | BCP 47 tag zh-TW |
| Japanese | `README.ja.md` | Prefer non-regional subtags |

Key points from the original rule: when i18n is supported, name files as `README.<BCP47>.md`; when there is only one README and it is not in English, `README.md` may be used directly; in multilingual repositories `README.md` is reserved for English; section headings must be translated into the corresponding language.

## 2. Language-Switch Links (Must Point to Each Other)

Top of the English version:
```markdown
[Simplified Chinese](README.zh-CN.md) | [English](README.md)
```

Top of the Chinese version (link labels are rendered in the target language):
```markdown
[English](README.md) | [Simplified Chinese](README.zh-CN.md)
```

Checks:
- Both files exist and are non-empty.
- Reciprocal links point to the correct paths with no broken links.
- Do not put an English language-switch link in the Chinese README that points to itself.

## 3. Section Alignment Table

English and Chinese versions must correspond one-to-one, in the same order, with consistent meaning. Chinese section titles are the translated equivalents of the English titles listed below (glosses given in English here).

| English Section | Chinese Section (translated equivalent of) | Alignment Requirement |
| --- | --- | --- |
| Title | Title | Keep the project name verbatim; translate the subtitle |
| Badges | Badges | Identical (do not translate badges themselves) |
| Short Description | Short Description | Same meaning; Chinese may be slightly longer without changing the meaning |
| Table of Contents | Table of Contents | Chinese anchors use the translated Chinese headings |
| Install | Install | Commands identical; only prose is translated |
| Usage | Usage | Code blocks identical; comments may be translated |
| Features | Features | Items correspond one-to-one |
| Agent Configuration | Agent Configuration | JSON/commands identical |
| Security | Security | Permissions and boundaries described consistently |
| FAQ | FAQ | Questions and answers semantically consistent |
| Contributing | Contributing | Channels and policy consistent |
| License | License | SPDX identifier identical, not translated |

## 4. Translation Principles

1. **Do not translate facts**: version numbers, commands, package names, API names, badge URLs, and file paths remain verbatim.
2. **Semantic consistency**: if the English version says "supports X", the Chinese version must not omit it or change it to "plans to support X".
3. **Consistent terminology**: use the same translation for the same term throughout; for example, "Agent" may be kept in English or consistently rendered by its standard Chinese equivalent.
4. **Copy code blocks verbatim**: code blocks in both versions must be identical; only the language of comments may differ.
5. **Localized examples**: platform notes relevant to Chinese users may be added to the Chinese version, but existing content from the English version must not be removed.
6. **Consistent links**: external links are identical in both versions; internal relative links point to each language's own version.

## 5. Common Mistakes

| Mistake | Consequence | Fix |
| --- | --- | --- |
| Only `README.md` exists and it is in Chinese | International readers cannot read it; violates the i18n specification | Restore English in `README.md`; store Chinese in `README.zh-CN.md` |
| Chinese version lacks the Security section | Security boundary information is lost | Add it and align with the English version |
| Chinese version turns "does not support" into "supports" | Factual error, classified as P0 | Check sentence by sentence and fix |
| Badges differ between English and Chinese versions | Inconsistent metadata | Copy the badge block verbatim |
| Language-switch link points to the wrong file | Broken link, classified as P1 | Point reciprocal links to the correct paths |
| Commands inside code blocks are translated | Commands become non-executable | Keep code blocks verbatim |

## 6. Bilingual Checklist

- [ ] `README.md` is English and `README.zh-CN.md` is Chinese
- [ ] Reciprocal language-switch links with correct paths at the top of both files
- [ ] Number, order, and meaning of sections correspond one-to-one
- [ ] Code blocks are completely identical
- [ ] Badges are completely identical
- [ ] Descriptions of features, limitations, and security are semantically consistent
- [ ] All links are reachable
