---
name: documentation-structure
description: Structure a documentation set and its pages by Diátaxis type, mapped to readers' top tasks, with a docs-as-code workflow. Use when starting or restructuring docs, when a page mixes teaching, steps, facts, and background, or when docs drift from code.
---

# Documentation structure

## Rules
- Document types, their purpose, and their required metadata come from the estate's content-type list in `content-taxonomy`. Where none exists, use the four Diátaxis types that skill names. Do not invent parallel types.
- One type per page. A page that teaches, instructs, describes, and explains at once serves no reader well; split it and link the parts. Diátaxis calls mixing tutorials and how-to guides a common source of documentation problems (diataxis.fr/how-to-guides, accessed 2026-11-28).
- Before creating a page, run the placement and naming steps in `knowledge-base-governance`. Update or link the page that already answers the question instead of writing a second one.
- Organise by the reader's tasks, not by team or code modules — except reference, whose structure mirrors the structure of the product (diataxis.fr/reference, accessed 2026-11-28).
- Docs as code means writing documentation with the same tools as code: issue tracker, version control, plain-text markup, code review, automated tests (writethedocs.org/guide/docs-as-code, accessed 2026-11-28).

## Writing rules per type
| Type | Must contain | Leave out | Done when |
|---|---|---|---|
| Tutorial | The end result, stated first; prerequisites with versions; one path of concrete steps, each with a visible result and the exact expected output | Options, alternatives, background beyond a sentence | A newcomer completes it on a clean environment without help |
| How-to guide | Goal and when to use it; preconditions; numbered steps with conditions before instructions ("If X, do Y"); a verification step; links to reference for options | Teaching basics, history, full option lists | A competent user reaches the goal from the steps alone |
| Reference | Every item in the same structure: name, type, default, allowed values, constraints, example | Instructions, opinion, rationale | Generated from or checked against the source; complete for its scope |
| Explanation | Context, reasons, trade-offs, alternatives considered, links to decision records | Step-by-step instructions, exhaustive facts | A reader can explain why the system behaves as it does |

Titles follow the naming rules in `knowledge-base-governance`. Specialised forms have their own skill: runbooks are operational how-to guides (`runbook-writing`), a README is the entry point that links into the set (`readme-writing`), API docs follow `api-documentation`, architecture views follow `architecture-documentation`, and release notes follow `release-notes`.

## Docs-as-code workflow
| Practice | Rule |
|---|---|
| Location | Docs that must change with the code live in the same repository, next to it (`docs/` or beside the module); the knowledge base links to them |
| Change | A behaviour change and its docs ship in the same pull request; the pull-request template asks "Docs updated, or not needed because …" |
| Review | Reviewed like code: a subject-matter reviewer for accuracy and an editor for `technical-editing`; doc owners declared (for example `CODEOWNERS`) |
| Versioning | Docs are versioned and published with the product; each published version states the product version it describes; versions stay available while supported |
| Checks in CI | Docs build without warnings; internal and external link check; Markdown and prose lint against the style guide (for example markdownlint, Vale); code samples compiled or run; front matter validated against `content-taxonomy` |
| Generated reference | Reference generated from the source (contract, CLI help, configuration schema) is regenerated in CI and never edited by hand |
| Freshness | Owner and last-reviewed date on every page; review cadence by content class from `knowledge-base-governance` |

## Procedure
1. **Scope and readers.** Product and version; reader roles and their top tasks from `information-architecture`, support questions, search queries, or analytics; inventory of existing docs (`documentation-audit` when the set is large).
2. **Set map.** For each top task: the page that serves it, its type, and its status (exists, update, split, missing). One task, one canonical page.
3. **Place and name** every new or split page with `knowledge-base-governance`; set its front matter from `content-taxonomy`.
4. **Skeleton.** Outline each page from its type row; split mixed pages and link the parts to each other.
5. **Entry points.** A landing page with one line per section, phrased as reader tasks; the README links into the set; every page links to the next step and to the related reference.
6. **Docs-as-code check.** Compare the repository and pipeline with the workflow table; list each gap with its cheapest fix. CI changes are proposals to the pipeline owner.
7. **Verify.** Request the docs build and link-check output from the orchestrator; fix all failures in one batch and request one confirming run.

## Output
1. Set map: reader task | page | type | home path | status | owner.
2. Page skeletons (headings only) for each new or split page.
3. Docs-as-code gaps: practice | current state | gap | proposed fix | owner.
4. Open decisions with options and one Recommendation.

## Quality checklist
- [ ] Every page has exactly one type from the estate's content-type list.
- [ ] Every top task maps to one canonical page; gaps are listed with an owner.
- [ ] New pages went through placement and naming; no duplicate was created.
- [ ] Reference pages are generated from or checked against their source.
- [ ] Docs change in the same pull request as the behaviour and pass build and link checks.
- [ ] Each published version states the product version it describes.

## Pitfalls
- A "Getting started" page that is half tutorial and half reference and finishes neither job.
- Docs kept in a wiki away from the code, updated after the release or never.
- Navigation that mirrors the org chart or the code's modules instead of the reader's tasks.
