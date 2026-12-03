# Contract-phase templates

Read when producing a route record, surface inventory, design contract, feature contract, counsel packet, sizing sheet, attestation, or residual-risk statement for `reverse-engineering`. **Counsel** means a qualified human lawyer for the jurisdictions in scope; no agent is counsel.

Contents: 1 Route record · 2 Surface inventory · 3 Design contract · 4 Feature contract · 5 Counsel packet · 6 Sizing sheet · 7 Attestation · 8 Residual-risk statement

## 1. Route record
| Component | Path or URL | Version | Licence or terms (file, access date) | Licence-change check (later versions, date) | Route | Method | Allowed inputs | Forbidden inputs | Counsel's written decision (date) | Accepted residual risks (owner, date) |
|---|---|---|---|---|---|---|---|---|---|---|

One row per component and version: main code, each enterprise or source-available directory, bundled libraries, documentation, API specification and typings, assets. A component without a licence file is all rights reserved until counsel rules otherwise. For R3 paths, only licence, COPYING, and NOTICE files and SPDX header lines are read, by counsel or `legal-compliance-counsel`, to fill this row. Record any licence bought or written permission obtained, and any election made under an SPDX `OR` expression.

## 2. Surface inventory
| Area | Surface kind | Item | Source (registered ID) | Count method (command, query, or index) | Reference version | Access date | Count | Parity row IDs |
|---|---|---|---|---|---|---|---|---|

Surface kinds to cover in every area: screens and routes, flows, API operations, background jobs, events and webhooks, notifications and emails, file inputs and outputs, settings and limits, permissions and roles, integrations and providers, localisation, embedding surfaces, import and export. A count with no recorded method is not compared.

## 3. Design contract
Sections: our tokens (colour, type, spacing, radius, elevation, motion), set by product-designer · themes (light and dark, contrast ratios) · values per breakpoint (for example 375, 768, 1280 px) and pixel density (1x, 2x) · components chosen and their states · icon list (our own design made without reference to the reference's icons, or a licensed set; source and licence of each) · fonts (licence) · reference measurements, taken from computed styles on the running product, kept as comparison only.

Matching a distinctive combination of the reference's look goes to counsel first. Never: reference class names, stylesheets, icon files, redrawn or traced reference icons, screenshots with proprietary assets.

## 4. Feature contract (one per feature)
| Field | Content |
|---|---|
| Feature ID and name | Our name, not the reference's |
| Parity rows | IDs, fidelity class (F0/F1/F2) |
| Behaviour | Rules and Given/When/Then examples from `behavioral-specification`, each with its observation ID |
| Flows and states | Steps, loading, empty, error, ready, permission-denied |
| Data and permissions | Our entities and roles (from the backend contract) |
| Limits and errors | Values we set; reference values marked "comparison only" |
| Copy | String keys from our copy catalogue |
| Gate grade | Full, light, or none, with the gate lines |
| Sources used | Registered source IDs; the clean-room sentence naming the inputs actually used |
| Release | Version, date, SHA-256, gate decision |

## 5. Counsel packet
Reference and version · purpose and distribution model · route record · terms of service and acceptable-use extracts with clause references and access dates · planned observation (accounts we own, methods, automation, volume) · public interface list needed for compatibility · marks, names, and distinctive get-up list · formats, codecs, and protocols that may be covered by patents · reference content or data the product needs (database-right question) · personal data in any import · export-control and sanctions screening result · read exceptions requested · separation setup and the human operators of each side · residual-risk statement · questions for counsel, each answerable without reading code.

## 6. Sizing sheet
| Row ID | Area | Feature | Layer (sub-task) | Tag (contract, build, integrate, operate, verify) | Anchor size | Calibration factor (build rows only) | Calibrated size | Parity rows | Notes |
|---|---|---|---|---|---|---|---|---|---|

Totals: anchor and calibrated, each split by tag; the anchor's source (task count, period, percentiles); the factor's source and grain; non-coding work in working days on a separate line; overhead options listed separately, never folded into the base.

## 7. Attestation (per change)
- [ ] This change implements contract rows: `<IDs>`.
- [ ] I (person or agent) did not open, search, fetch, or receive reference source, decompiled code, or unreleased specification material.
- [ ] Names, structure, comments, strings, and test data are our own.

## 8. Residual-risk statement
| Risk | Why it remains | Control in place | Accepted by (owner, date) | Counsel reviewed (date) |
|---|---|---|---|---|

Always cover:
- Degree of separation achieved, team size, and the human operators of each side.
- Same-model exposure between specification and build agents.
- Patents: separation, an original contract, and independent creation do not avoid patent claims in many jurisdictions. A patent licence in the reference's licence (for example Apache-2.0 Sec. 3, GPL-3.0 Sec. 11) does not cover a re-implementation and can end on patent litigation. Counsel decides, per market, whether a patent review is needed before release.
- Trademarks, trade dress or get-up, passing off or unfair competition, and design rights (names and scope differ by jurisdiction).
- Terms-of-use and database-right exposure for R4.
- Anything carried in from earlier exposure.

## Pitfalls
- A route record with one row for the whole reference when it has an enterprise directory, or with no version.
- A feature contract that restates the reference's error text instead of a string key.
- A sizing sheet with a total edited by hand.
