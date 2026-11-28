---
name: content-taxonomy
description: Design the content taxonomy and metadata of a wiki or docs estate — document types, facets, controlled vocabularies, governed tags, and required metadata. Use when setting up or cleaning a knowledge base, when tags sprawl, or when search is noisy.
---

# Content taxonomy

## Rules
- Every field and facet has a consumer: navigation, a search filter or boost, a review report, or an access rule. Drop a field nobody consumes.
- One question per facet. Values of a single-valued facet are mutually exclusive and cover the whole estate. No "Other" or "Miscellaneous" value without a size limit and a review.
- Every term has a definition (scope note) and an owner; a term without a definition is a candidate, not a term. ANSI/NISO Z39.19 §4.1 asks for an unambiguous, non-redundant definition for every term.
- One preferred term per concept. Variants are entry terms that point to it (USE / USED FOR), never parallel tags. Qualify homographs: "Release (software)", "Release (contract)".
- Choose terms by warrant (Z39.19 §4.1): user warrant (words people search with), literary warrant (words the documents use), organisational warrant (the organisation's own names). Prefer user warrant for anything people see.
- Owners are teams or roles, never only a person.
- Capture automatically what the platform knows (created, modified, path, author); ask authors only for what needs judgement (type, subject, audience).
- Retire a term by making it an entry term that points to its replacement. Never delete a term still attached to documents.

## Vocabulary types
ANSI/NISO Z39.19-2005 (R2010), *Guidelines for the Construction, Format, and Management of Monolingual Controlled Vocabularies*, §2 and §4 (niso.org/publications/ansiniso-z3919-2005-r2010, accessed 2026-11-28). ISO 25964-1:2011 is the international counterpart for thesauri.

| Type | Structure | Use for |
|---|---|---|
| List | Flat set of preferred terms | Small closed facets: document type, lifecycle status, classification |
| Synonym ring | Terms treated as equivalent for retrieval, no hierarchy | Search expansion only; never shown as tags |
| Taxonomy | Preferred terms in broader/narrower (BT/NT) hierarchy | Subject, product or system, organisation unit |
| Thesaurus | Taxonomy plus equivalence (USE/UF), associative (RT), scope notes (SN), history notes (HN), all reciprocal | Large subject vocabularies where indexing consistency and search recall matter |

To exchange a vocabulary between tools, encode it in SKOS (W3C Recommendation, 2009-08-18, w3.org/TR/skos-reference, accessed 2026-11-28): `skos:prefLabel` (at most one per language), `skos:altLabel`, `skos:hiddenLabel` (matched by search, never displayed), `skos:broader`, `skos:narrower`, `skos:related`, `skos:definition`, `skos:scopeNote`, `skos:historyNote`.

## Metadata fields
Map to DCMI Metadata Terms (DCMI Recommendation, 2020-01-20, dublincore.org/specifications/dublin-core/dcmi-terms, accessed 2026-11-28) where a term fits; the rest are local fields.

| Field | Meaning | Value source | DCMI term |
|---|---|---|---|
| Title | Name of the document, per the naming rules in `knowledge-base-governance` | Author | `dcterms:title` |
| Summary | One or two sentences: the question the document answers | Author | `dcterms:description` |
| Document type | From the content-type list | Template default | `dcterms:type` |
| Subject | 1–3 terms from the subject vocabulary | Author, checked by the vocabulary owner | `dcterms:subject` |
| Product or system | Terms from the product or system taxonomy | Author | local |
| Audience | Roles the document is for | Author | `dcterms:audience` |
| Owner | Accountable team or role | Inherited from the space, then set | local |
| Created, modified | Platform dates | Automatic | `dcterms:created`, `dcterms:modified` |
| Last reviewed | Date an owner confirmed the content is correct | Owner, at review | local |
| Content class | Sets the review cadence and end of life | Inherited from type | local |
| Lifecycle status | draft, current, deprecated, archived | Owner | local |
| Replaces, replaced by | Links between superseded and current documents | Owner | `dcterms:replaces`, `dcterms:isReplacedBy` |
| Classification | Confidentiality level from the organisation's policy | Owner | local |

## Procedure
1. **Consumers.** List what the metadata must support: top tasks and filters (from `information-architecture`), review and ownership reports, access rules, the planned migration. Every later field cites one.
2. **Warrant.** Collect existing tags and labels with document counts, section names, frequent and zero-result search queries, the glossary, and terms used in the most-read documents. Request platform exports and search logs from the orchestrator when you cannot read them.
3. **Content types.** For each: purpose, the question it answers, template, required fields, content class. For product documentation start from Diátaxis — tutorial, how-to guide, reference, explanation (diataxis.fr, accessed 2026-11-28) — then add organisational types such as runbook, policy, decision record, postmortem, meeting notes. Keep a type only if it changes a template, a field, or a rule. Runbooks follow `runbook-writing`.
4. **Facets.** For each: the question it answers, single- or multi-valued, vocabulary type, owner.
5. **Vocabularies.** For each term: preferred term, definition, entry terms, broader and related terms, warrant, owner, status. Map every existing tag to a preferred term, merge it, or retire it.
6. **Metadata matrix.** Fields × document types: required, optional, or not applicable; value source; validation (allowed values, ISO 8601 dates).
7. **Test on real documents.** Have two people or agents tag the same sample independently, covering every document type; state sample size and selection. Terms applied inconsistently get a sharper scope note, a merge, or a split. Report the share of documents per value; a value holding most documents, or a growing "Other", means the facet is wrong.
8. **Encode and migrate.** Platform labels, page properties, or front matter ([front-matter-template.md](front-matter-template.md)). Bulk retagging is a dry-run change list for the orchestrator to approve.
9. **Maintain.** Term and facet changes go through the change process in `knowledge-base-governance`; each change gets a dated history note with its reason.

## Output
1. Content types: type | purpose | template | required fields | content class.
2. Facets: facet | question | single or multi | vocabulary type | owner.
3. Vocabulary: preferred term | definition (SN) | used for (UF) | broader (BT) | related (RT) | warrant | owner | status | history note (HN).
4. Metadata matrix: field × type with R / O / –, value source, validation, DCMI term.
5. Tag migration map: old tag | documents | action (map, merge, retire) | new term.
6. Consistency test result with sample size, and open decisions with options and one Recommendation.

## Quality checklist
- [ ] Every field and facet names its consumer.
- [ ] Every term has a definition, warrant, and an owning team or role; homographs are qualified.
- [ ] Each concept has one preferred term; variants are entry terms, not parallel tags.
- [ ] Every document type requires owner, last-reviewed date, and lifecycle status.
- [ ] The scheme was tested on real documents and the result states the sample size.
- [ ] Every existing tag is mapped, merged, or retired.

## Pitfalls
- Facets that mix dimensions ("Engineering", "How-to", "Q3" in one list), so a document fits several values and filters return noise.
- Free tagging without definitions: "infra", "infrastructure", and "ops" become three tags for one concept.
- Too many required fields: authors fill them with defaults and the metadata stops meaning anything.
