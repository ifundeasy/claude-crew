---
name: information-architecture
description: Structure content and features so people find them — top tasks, content inventory, mental-model grouping, navigation, labels, card sorting, and tree testing. Use when designing or reorganising navigation, docs structure, or confusing naming.
---

# Information architecture

## Rules
- Organise by users' tasks and mental models, not by the org chart or the system's architecture.
- Labels use the users' words; one term per concept across the product.
- Every item has one canonical home; elsewhere it is cross-linked, not duplicated.
- Prefer broad and shallow over deep and narrow, with clear labels at every level.

## Procedure
1. **Top tasks.** What users come to do, how often, and how important it is to them; source from analytics, search logs, support tickets, or research.
2. **Inventory.** Every content item or feature with owner, usage, and status (keep, merge, retire).
3. **Grouping.** Draft categories from tasks. When uncertain, run an open card sort to learn users' groupings, then a closed card sort to validate a proposal. Small samples are directional only; say so.
4. **Hierarchy and navigation.** Global navigation for top tasks; local navigation within sections; contextual links between related items; search and filters for large sets.
5. **Labels and vocabulary.** A glossary: preferred term, synonyms to avoid, definition, owner.
6. **Validate** with a tree test on the top tasks: success rate, directness, and time per task, against a target set before testing.
7. **Placement rules** for future content: "an item belongs under X when …". For a documentation estate, use `knowledge-base-governance` for placement, naming, and review rules and `content-taxonomy` for metadata.
8. **Reorganisation plan.** Redirects for moved URLs, link updates, search index refresh, and communication to users.

## Output
1. Inventory table: item | owner | usage | status | new home.
2. Proposed structure as a nested list or plain Mermaid tree.
3. Glossary.
4. Validation results against targets.
5. Placement rules and the migration plan.

## Quality checklist
- [ ] The structure is derived from top tasks, with sources.
- [ ] Every item has one canonical home.
- [ ] Labels are in users' language and match the glossary.
- [ ] The structure was validated, or its validation is planned with a target.
- [ ] Moved items have redirects.

## Pitfalls
- Mirroring the organisation chart in the navigation.
- "Miscellaneous" or "Other" categories that grow without limit.
- Reorganising without redirects, breaking every bookmark and link.
