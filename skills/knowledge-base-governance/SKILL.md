---
name: knowledge-base-governance
description: Govern a knowledge base — ownership per space and page, review cadences, document placement and naming, archiving, redirects, and freshness metrics. Use when deciding where a document belongs or what to call it, or when ownership or reviews lapse.
---

# Knowledge-base governance

## Rules
- One canonical home per topic; everywhere else links to it.
- Every space and page has one accountable owner, a team or role. A page inherits its space owner until assigned. Assign roles with `raci-matrix`.
- Placement and naming follow written rules. A case no rule covers becomes a new rule through the change process, never a one-off.
- A review is an owner confirming the content is correct and setting the last-reviewed date. An edit is not a review.
- Archive before delete. Retention periods and legal holds come from the records or legal owner; never assume them.
- Every move, merge, or rename keeps the old URL working with a redirect.
- Records — decision records, postmortems, approved policies — are superseded by a new record, never rewritten or deleted.

## Roles
| Role | Accountable for |
|---|---|
| Knowledge-base owner (information architect or steward) | Structure, placement and naming rules, vocabularies, metrics, the change process |
| Space owner | Scope of the space, page owners, review compliance |
| Page owner | Accuracy, reviews, archive proposals |
| Contributor | Writing and editing within the rules |
| Records or legal owner | Retention periods, legal holds, deletion approval |

## Content classes
Cadences are starting points to agree with owners, not a standard. Set each from how fast the subject changes and what being wrong costs.

| Class | Examples | Review trigger | Starting cadence (guidance) | End of life |
|---|---|---|---|---|
| Policy | Policies, standards, procedures with approval | Policy change | Set by the policy owner | Superseded version kept as a record |
| Operational | Runbooks, on-call guides, access procedures | Change to the system or process; after each incident that used it | 3 months | Archive when the system retires |
| Reference | API reference, configuration, architecture | Each release; generate from source where possible | Each release | Archive with the version |
| Task | How-to guides, tutorials, onboarding | Product or process change | 6 months | Merge or archive when the task disappears |
| Explanation and record | Concepts, designs, decision records, postmortems | Concepts: change in understanding; records: none | Concepts 12 months; records never | Records kept and marked superseded |
| Transient | Meeting notes, announcements, status updates | None | None | Archive after an agreed period |

## Placement and naming (one document)
1. **Duplicate check.** Search titles, subject terms, and two or three distinctive phrases. If a page already answers the question, propose updating or linking it instead of a new page.
2. **Classify.** Document type and content class (`content-taxonomy`), audience, owning team, lifecycle status.
3. **Home.** Apply the estate's placement rules in order; the first match wins. Default rules when none exist:

   | Order | If the document … | It belongs in |
   |---|---|---|
   | 1 | Must change together with code (API reference, configuration, README) | The repository next to the code; the knowledge base links to it |
   | 2 | Is a record (decision, postmortem, approved policy) | The record collection for its type, numbered or dated |
   | 3 | Serves one product or system | That product's or system's space, in the section for its type |
   | 4 | Serves one team's own work | The team's space |
   | 5 | Applies across the organisation | The organisation-wide space for its subject |
   | 6 | Is transient | The owning team's notes section, with an archive date |

   No rule matches: propose a new rule. Never create a "Misc" or "Other" section.
4. **Name.** Check wording with `ux-writing`.
   - Task types (how-to, runbook, tutorial) start with a verb: "Rotate database credentials".
   - Reference and explanation name the subject: "Payment API error codes", "How invoice retries work".
   - Records follow their collection's numbering or start with the ISO date.
   - Use preferred terms from the vocabulary. No "new", "final", "v2", "draft", personal names, or team names unless the team is the subject. Unique across the estate.
   - Slugs: lowercase, hyphen-separated, stable; no edit dates or versions unless the content itself is versioned.
5. **Metadata.** Required fields for the type, including owner, content class, and last-reviewed date.
6. **Answer** in a few lines (Output). A full redesign or audit is out of scope for this path; switch to `information-architecture` or `documentation-audit`.

## Archiving and deletion
- **Archive:** read-only, out of navigation and default search, banner with date, reason, and replacement link; URL kept.
- **Archive triggers:** superseded; system, product, or process retired; class end of life reached; owner confirms the content is no longer valid. A page that misses two consecutive reviews goes to the space owner to keep or archive.
- **Delete** only trivial pages, or archived pages past their retention period with no legal hold, approved by the page owner and the records owner. Personal-data removal requests follow the privacy process. Deletions are prepared as a list and approved by people; agents never delete.
- **Data in systems:** retention, archival, and deletion of records held in databases, backups, caches, and search indexes follow `data-retention`.

## Change process
| Change | Proposer | Approver | Required with the request |
|---|---|---|---|
| New space or top-level section | Anyone | Knowledge-base owner | Purpose, owner, placement rule, no overlap with existing spaces |
| Move, merge, rename | Page or space owner | Space owner; knowledge-base owner across spaces | Redirects, link updates, notice to readers |
| New or changed term or facet | Anyone | Vocabulary owner | Definition, warrant, mapping of existing tags, history note |
| Archive | Page owner | Space owner | Reason, replacement link |
| Delete | Page owner | Space owner and records owner | Retention check, no legal hold |

Record structural decisions with `decision-record`.

## Metrics
Targets are set by the knowledge-base owner; report each metric as a trend across audits from `documentation-audit`.

| Metric | Formula | Source |
|---|---|---|
| Freshness | Pages reviewed within cadence ÷ pages with a cadence | Metadata |
| Owner coverage | Pages owned by a current team or role ÷ all pages | Metadata, team list |
| Search click-through (proxy for findability) | Searches followed by a result click ÷ searches | Search analytics |
| Zero-result rate | Searches with no result ÷ searches, with the top queries listed | Search analytics |
| Task findability | Success rate on top tasks in a tree test or first-click test | `information-architecture` validation |
| Orphan rate | Pages with no inbound link ÷ pages | Link graph |
| Broken links | Broken links and pages affected | Link check |
| Open duplicate groups | Count | Latest audit |

## Output
- **Governance charter:** scope, roles (RACI), content classes, placement and naming rules, archiving and deletion rules, change process, metrics with targets and owners, effective date.
- **Placement decision:** home path | title | type and class | required metadata | rule applied | duplicates found | links to add from related pages.

## Quality checklist
- [ ] Every space and page has one accountable team or role.
- [ ] Every content class has a review trigger, a cadence, and an end of life; guidance cadences are labelled.
- [ ] Placement rules are ordered, cover the estate, and have no catch-all section.
- [ ] Retention periods and legal holds are sourced from their owner.
- [ ] Every move, merge, and archive keeps URLs working.
- [ ] Every metric has a formula, a source, and a period.

## Pitfalls
- Individuals as owners: when they leave, their pages become orphans. Assign teams or roles.
- Review cadences with no reminder or report: last-reviewed dates age silently.
- Governance so heavy that people keep knowledge in private notes instead.
