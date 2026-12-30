# Academic Integrity, Sources, and Acknowledgements

This check protects the intellectual property of paper authors, software authors, and the open-source community. It is not legal advice.

## A. Academic Sources

If a released project uses ideas, algorithms, formulas, metrics, or experimental methods from papers, textbooks, or reports, record:

- Author;
- Title;
- Publication venue;
- Year;
- DOI or stable URL;
- Where it is used: which file, which formula, which design;
- Relationship: directly adopted / adapted / inspired only;
- If a formula was adapted, state clearly what was changed and why.

Prohibited:

- Fabricating citations, authors, or DOIs;
- Substituting "see paper X" for a verifiable complete citation;
- Presenting a paper's formula as your own original formula;
- Citing inaccessible or irrelevant sources.

Verification method:

1. Open the DOI / arXiv / publisher page;
2. Check title, authors, year, venue;
3. Confirm that the source actually supports the claimed use;
4. Record the verification date.

## B. Software, Packages, and Plugins

When using third-party packages, plugins, services, datasets, or code snippets, in addition to license compliance you must acknowledge:

- Name;
- Version or version range;
- License;
- Official repository / package homepage link;
- Purpose within this project;
- Whether it was modified; if so, describe the modifications.

Delivery locations:

- `THIRD_PARTY_NOTICES.md`: licenses, copyright notices, dependency list;
- `ACKNOWLEDGEMENTS.md` or the "Acknowledgements" section of the README: purpose and links;
- If code snippets were copied directly, retain the original copyright header and note the source in the file or in a NOTICE file.

Prohibited:

- Listing only a license name without the project name or link;
- Removing copyright headers from others' code;
- Presenting a package/plugin as "developed in-house";
- Skipping acknowledgement for optional/peer dependencies.

## C. Pre-Release Files

At minimum, provide:

- `THIRD_PARTY_NOTICES.md` (when third-party dependencies exist);
- `REFERENCES.md` or `docs/REFERENCES.md` (when academic sources exist);
- A "References" or "Acknowledgements" entry in the README.

## D. Verdicts

- **P0**: Using a paper's formula/core idea without citation; copying code while removing copyright/license notices; fabricating citations.
- **P1**: Citation cannot be verified; using a third-party package without acknowledgement; license conflicts with the declaration.
- **P2**: Incomplete citation information (missing DOI/year/venue); acknowledgement missing a link or version.
- **P3**: Link readability issues, inconsistent formatting.

## E. Reporting Requirements

The report lists:

- Number of academic sources and verification results;
- Number of third-party packages/plugins, their licenses, and acknowledgement locations;
- P0/P1/P2/P3 item lists;
- Unverified items must not be marked as "verified".
