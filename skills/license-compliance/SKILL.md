---
name: license-compliance
description: Determine what third-party licences allow and require — classify each, derive obligations, check compatibility and policy, propose remediation. Not legal advice. Use before adding a dependency, distributing, or open-sourcing, or a licence is flagged.
---

# Licence compliance

## Rules
- Compliance analysis, not legal advice. Every deliverable says so and lists what qualified counsel must review before release: denylisted, unknown, custom, or modified licences; dual-licence choices; copyleft triggered by the distribution model; and any conclusion the release depends on.
- The licence text governs, not the label. Read the licence file of the component at the version in use; a manifest `license` field, a badge, or a scanner result is a lead to confirm.
- Verify licence facts live and cite URL, section, and access date: identifiers and flags at spdx.org/licenses, approval at opensource.org, compatibility at the licence steward's pages (for GNU licences, gnu.org/licenses/license-list.html). Never rely on recall.
- No licence found means no permission. Treat it as all rights reserved until the owner grants one in writing.
- Obligations follow what is done with the component: use, modify, link, distribute, or offer over a network. Name every distribution model before concluding.
- Never choose or change the outbound licence, sign a contributor agreement, grant an exception, or accept a commercial licence. Prepare options for the owner.

## Identify
| Source | Gives | Caveat |
|---|---|---|
| SBOM in SPDX or CycloneDX format from the build (`ci-cd-pipeline`) | Components, versions, declared and concluded licences | Declared is not concluded; `NOASSERTION` means unknown |
| `LICENSE`, `COPYING`, `NOTICE` files in the component | Governing text, required attribution | Vendored subdirectories can carry other licences |
| `SPDX-License-Identifier:` file headers | Per-file licence | A header that conflicts with the licence file is a finding, not a choice |
| Package metadata (npm `license`, PyPI classifiers, Maven `<licenses>`, Cargo `license`) | Declared licence | Often missing, stale, or wrong |
| Container image layers and OS packages | Licences of everything in the image | Shipping an image distributes every package in it |
| Copied snippets, generated code, fonts, icons, images, datasets, model weights | Separate licences or terms | Most often missed |

Record each licence as an SPDX expression: `MIT`, `Apache-2.0 OR MIT`, `GPL-2.0-only WITH Classpath-exception-2.0`. Text not on the SPDX list becomes `LicenseRef-<name>`, with the text copied and checksummed (`source-provenance`). `GPL-2.0` without `-only` or `-or-later` is a deprecated identifier; resolve which one the text grants.

## Classes
SPDX License List 3.29.0 (released 2026-09-16) and steward texts, accessed 2026-11-28. The default policy column is an example; the organisation's policy governs.

| Class | Examples (SPDX) | Core conditions | Example default |
|---|---|---|---|
| Permissive | `MIT`, `BSD-3-Clause`, `ISC`, `Apache-2.0`; public-domain-like `0BSD`, `Unlicense`, `CC0-1.0` (not OSI-approved) | Keep copyright and licence notices. Apache-2.0 Sec. 4: give recipients the licence, mark changed files, keep notices, include the readable `NOTICE` attributions | Allow |
| Weak copyleft | `LGPL-2.1-only`, `LGPL-3.0-only`, `MPL-2.0`, `EPL-2.0` | Changes to the covered files or library stay under the licence; a larger work may use other terms (MPL-2.0 Sec. 3.3). LGPL-2.1 Sec. 6: the work must still run with a modified version of the library that the user installs | Allow with conditions (unmodified or changes published; dynamic linking) |
| Strong copyleft | `GPL-2.0-only`, `GPL-3.0-or-later` | Distributing the work or a derivative requires complete corresponding source under the same licence; a written source offer is valid for at least three years (GPL-2.0 Sec. 3(b), GPL-3.0 Sec. 6(b)) | Review; allow for internal tools and separate programs |
| Network copyleft | `AGPL-3.0-only`; `EUPL-1.2` (Art. 1 counts "providing access to its essential functionalities" as distribution) | A modified version offered to users over a network must offer them its source (AGPL-3.0 Sec. 13) | Deny in network services unless approved |
| Source-available, not open source | `SSPL-1.0`, `BUSL-1.1`, `Elastic-2.0` (no OSI-approved flag; the OSI states the SSPL is not open source, 2021-01-19) | Field-of-use or competing-service restrictions; BUSL-1.1 grants its Change License on the Change Date or the fourth anniversary of the version's first public distribution, "whichever comes first" | Deny unless approved |
| Proprietary or commercial | EULA, subscription, `LicenseRef-*` | The agreement's terms: seats, cores, field, territory, audit | Per agreement (`contract-review`) |
| Content and data | `CC-BY-4.0`, `CC-BY-SA-4.0`, `CC-BY-NC-4.0`, `OFL-1.1`, `ODbL-1.0` | Attribution; share-alike; NC forbids commercial use | Per asset |
| None or unknown | No licence text found | No permission | Deny until resolved |

## Obligations by distribution model
| Model | Examples | What triggers |
|---|---|---|
| Internal use | Build tools, CI, internal services | GPL obligations attach to conveying; "Mere interaction with a user through a computer network, with no transfer of a copy, is not conveying" (GPL-3.0 Sec. 0). AGPL-3.0 Sec. 13 still reaches modified versions used over a network; whether employee-only use counts is for counsel |
| Network service | SaaS, public API | AGPL-3.0 Sec. 13 and EUPL-1.2 for modified versions; SSPL-1.0 and Elastic-2.0 service restrictions; licence notices for any client-side code delivered to browsers or apps |
| Distributed binary | Mobile or desktop app, on-premises install, appliance, firmware, published container image | Licence texts and notices shipped; Apache-2.0 `NOTICE`; copyleft source or written offer; LGPL relinking; GPL-3.0 Sec. 6 Installation Information for User Products |
| Source release | Open-sourcing a repository | Outbound licence compatible with every inbound licence; headers; `NOTICE` and third-party notices; no proprietary, confidential, or secret content |

## Compatibility
- Combining code into one work requires every inbound licence to permit the outbound licence.
- Examples (gnu.org/licenses/license-list.html, accessed 2026-11-28): Apache-2.0 is compatible with GPLv3, not with GPLv2; MPL-2.0 is compatible with the GPL through its Sec. 3.3 unless marked "Incompatible With Secondary Licenses"; GPLv2 by itself is not compatible with GPLv3, while "GPLv2 or later" is.
- `-only` and `-or-later` differ, and a `WITH` exception changes the obligations; keep both in the expression.
- Whether two parts form one work (static or dynamic linking, plug-ins, separate processes, containers) decides many outcomes; when it does, it is a question for counsel, not a conclusion.

## Policy
| List | Content | Handling |
|---|---|---|
| Allow | Classes approved for every distribution model | Use; obligations such as attribution still apply |
| Allow with conditions | Classes approved under stated conditions | Record the conditions per component and check them at release |
| Review | Strong copyleft, unknown, custom, dual-licensed, content with NC or share-alike | Counsel and the policy owner decide per component |
| Deny | Classes forbidden for a distribution model | Remediate before release |

If no policy exists, draft one as a proposal for the owner; never apply a draft as policy. An exception names the component, version, scope, approver, and expiry date.

## Procedure
1. **Scope.** Product and version, outbound licence, every distribution model, and the policy in force.
2. **Inventory** from the SBOM or manifests and lock files the orchestrator supplies: component, exact version, origin, and use (linked, modified, vendored, copied snippet, separate process, build-time only).
3. **Identify** each licence from its text at that version; write the SPDX expression; flag mismatches with declared metadata.
4. **Classify** and apply the policy.
5. **Obligations** per distribution model, and compatibility with the outbound licence.
6. **Findings.** Severity: blocker (denied or no licence in a shipped scope), major (an obligation not met), minor (incomplete notices or metadata).
7. **Remediate.** Per finding, options with one Recommendation: replace (`dependency-evaluation`), remove, comply (add notices, publish source, make the offer), isolate (counsel confirms), buy a commercial licence, or ask the owner to relicense or grant an exception. Record significant choices with `decision-record`.
8. **Attribution.** Draft the third-party notices file: component, version, licence, copyright lines, and `NOTICE` text.
9. **Counsel list.** Items for qualified counsel with the point by which each is needed (before release, before open-sourcing).

## Output
Licence register:

| Component | Version | Origin | Use | Shipped in | SPDX expression | Evidence (path or URL, date) | Class | Policy | Obligations | Met | Finding and severity | Remediation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

Then: the non-legal-advice statement, findings with options and one Recommendation, the third-party notices draft, items for qualified counsel, and sources.

## Quality checklist
- [ ] Every shipped component has a licence read from its text at the version in use; metadata mismatches are noted.
- [ ] Every distribution model is named and its obligations derived.
- [ ] Every conclusion cites the licence section or steward page with an access date.
- [ ] Unknown, custom, and missing licences are flagged, never assumed permissive.
- [ ] Every finding has a severity and options with one Recommendation.
- [ ] The non-legal-advice statement and the counsel review list are present.

## Pitfalls
- Trusting a manifest field or scanner verdict without reading the licence text.
- Missing non-code and indirect content: fonts, icons, images, datasets, model weights, copied snippets, OS packages in images.
- Treating `-only` and `-or-later` as the same, or dropping a `WITH` exception from the expression.
