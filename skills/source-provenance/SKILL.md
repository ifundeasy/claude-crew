---
name: source-provenance
description: Keep research sources traceable to origin — copy or reference each item, log origin, retrieval, and checksum in a sources register, verify on reuse. Use when research or a decision cites material others must re-check, or when merging sources.
---

# Source provenance

## Rules
- Register a source when you first use it, not at the end.
- Copy what you cannot pin; reference what is pinned. A link alone is not provenance for material that can change.
- Checksum every copied file with SHA-256 (`sha256sum <file>`). Use MD5 only to compare with a checksum the publisher gives in MD5, never as evidence of integrity against tampering: MD5 is not acceptable where collision resistance is required (RFC 6151, 2011).
- Secrets are refused: never copy, quote, or checksum a secret value. Record only the location and the fact that a secret is there, and tell the orchestrator.
- Personal data is minimised before copying: copy the excerpt you need, replace names with roles or pseudonymous IDs, and record that you did. Copy a whole transcript or record only when the task explicitly allows it.
- Respect terms of use and licences. Copies are for internal reference, never redistribution. When terms forbid copying or the source sits behind a paywall or login, reference it with a short quote and say why it was not copied.
- Requesting a public archive snapshot sends the URL to a third party: propose it to the orchestrator; never for internal or access-controlled URLs. Cite an existing snapshot when one exists.

## Copy or reference
| Material | Default | Record in addition to the common fields |
|---|---|---|
| Public web page, article, forum post | Copy as a text extract; keep the URL | Published and updated dates; extraction method |
| Public file (PDF, dataset, specification) | Copy byte-exact | Size in bytes; publisher's checksum and whether it matched |
| Versioned standard, law, or licence | Reference by identifier and version; copy the clauses cited | Version or edition, clause numbers |
| Internal file in git | Reference `repository@<full commit SHA>:path:lines` | Commit date; whether the commit is on a shared remote |
| Internal file not committed, or on a local-only commit | Copy | Why it could not be pinned |
| Wiki page, ticket, shared-drive document with revision IDs | Reference URL and revision ID | Last-modified date, owner role |
| Same, without revision IDs | Copy an export or the cited excerpt | Export method |
| Transcript or recording | Reference session ID and timestamps; copy minimal excerpts with speakers as roles | Consent or allowance under which it is used |
| Paywalled or licence-restricted | Reference with a short quote | The restriction |
| Large dataset | Reference with checksum and size; copy a sample if needed | Row count, extraction query |
| Secret or credential | Refuse | Location only |

Read-only checks for internal material: `git rev-parse HEAD`; `git log -1 --format='%H %cs' -- <path>`; `GIT_OPTIONAL_LOCKS=0 git status --porcelain -- <path>` (uncommitted changes, without refreshing the index); `git branch -r --contains <sha>` (on a shared remote).

## Procedure
1. **Set up** the run's inputs folder at the path the orchestrator names (scratch default `.cache/<YYYYMMDD>_<topic>/inputs/`; scratch is never committed, so durable research needs a named folder) and the register `sources.md` next to the deliverable.
2. **Classify** each source with the table above and assign an ID with the area prefix (`W-001`, `R-001`, `D-001`, `T-001`).
3. **Pre-screen** for secrets and personal data before saving anything, using the pattern sets in `sensitive-data-scan`.
4. **Capture.** Copy or reference it. Name copies `<ID>_<short-slug>.<ext>`. Text extracts start with a header: source URL, retrieved at (UTC), method. Binary files must be byte-exact downloads; an agent without write-capable shell access asks the orchestrator to place them.
5. **Checksum** each copy; append `<sha256>  <file name>` to `SHA256SUMS` in the inputs folder.
6. **Register** the row (Output). Retriever is the agent name or a person's role, never a personal name.
7. **Verify on reuse.** Before citing a copy in a later run, run `sha256sum -c SHA256SUMS`; for a reference, confirm the commit or revision still resolves. A mismatch makes the source suspect until explained.
8. **Merge** registers from parallel researchers: deduplicate by URL, commit, or checksum; keep one ID and list the others as aliases; recount independent sources in the synthesis.

## Output
Evidence items use Type `evidence` and IDs `EV-<incident>-<n>`, with a custody log per item (`forensic-evidence-handling`).
Sources register (`sources.md`):

| ID | Title | Type | Origin (URL, `repo@sha:path`, system) | Publisher or owner role | Published or version | Retrieved at (local, UTC) | Retriever | Method | Mode | Local copy | Bytes | SHA-256 | Terms | Sensitivity | Grade | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

- Type: web, file, standard, repository, document, transcript, dataset.
- Method: web fetch extract, byte-exact download, git, export, provided by orchestrator.
- Mode: copied or referenced. Sensitivity: public, internal, confidential, personal data minimised.
- Grade: Admiralty Code reliability and credibility from `desk-research`.

## Quality checklist
- [ ] Every cited source has a register row; every row has origin, retrieval time in UTC, retriever, method, and mode.
- [ ] Every copy has a SHA-256 entry in `SHA256SUMS` and the check passes.
- [ ] Every internal reference is pinned by full commit SHA or revision ID, or was copied with the reason recorded.
- [ ] No secret value appears in any copy, register, or report.
- [ ] Personal data in copies is minimised and the redaction is recorded.
- [ ] Sources not copied because of terms or access are marked with the reason.

## Pitfalls
- Referencing a branch name or "latest" URL: the content moves and the citation silently changes.
- Recording a tool's summarised extract as if it were the original: its checksum proves only the extract, so the method must say so.
- Copying a whole transcript or export full of personal data when two lines were needed.
