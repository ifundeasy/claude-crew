---
name: fork-and-rebrand
description: Fork a permissively licensed product with its notices kept — enterprise parts unreachable in history, a fork record, rebrand with a brand guard, trademark check, upstream patches kept reapplicable. Use when forking, rebranding, or bumping a fork.
---

# Fork and rebrand

Route R1 of `reverse-engineering`: the reference, or the component being forked, is under a permissive licence. Compliance process, not legal advice: counsel confirms the licence per path and version, the marks plan, and the release. **Counsel** means a qualified human lawyer for the jurisdictions in scope. No agent, including `legal-compliance-counsel`, is counsel; its analysis is never an approval, clearance, or opinion. A gate that names counsel stays closed until counsel's dated, written decision is recorded.

## Rules
- **Route first.** Fork only components that `reverse-engineering` routed R1. Everything else in the same repository follows its own route; R3 parts are never opened, except their licence files and SPDX headers, read only to classify them.
- **Licence per path, not per repository.** Each file's licence comes from the nearest licence file or header; a path's location says nothing about its licence, and a moved file keeps its licence. A path with no determinable licence is all rights reserved until counsel rules.
- **Policy: keep LICENSE and NOTICE unmodified**, and add our own notices beside them. This is stricter than Apache-2.0 §4, which requires keeping the notices that pertain to what we ship. Removing a notice that pertains to shipped code breaches the licence; removing any other notice needs counsel.
- **R3 parts are removed before the fork's first commit and are unreachable** in everything we ship: history, tags, packs, submodules, large-file storage, CI caches, container layers, release archives. Prefer the upstream's permissive edition or a filtered export over the mixed tree.
- **Never fetch upstream refs that contain R3 paths** into the fork repository. Upstream comparison happens from the permissive edition or a filtered export.
- **Marks are separate from copyright.** A permissive licence grants no right to the licensor's names, logos, or marks. Rebrand completely; claims such as "compatible with" go through counsel. Trademarks, trade dress or get-up, passing off or unfair competition, and design rights (names and scope differ by jurisdiction) are checked separately from the licence.
- **Patents are only partly covered.** A licence's patent grant (for example Apache-2.0 Sec. 3) covers the contributors' own claims that their contributions, as licensed, would infringe. It does not cover our modifications or third parties' patents, and it ends for us if we bring patent litigation over the work. MIT and BSD-3-Clause carry no express patent grant. Counsel decides, per market, whether a patent review is needed before release.
- **Every rebrand exception is visible**: a `keep <reason>` marker on the same line, checked by the brand guard.
- **Patches stay reapplicable**: the upstream version is pinned, each patch applies exactly once, and the build fails loudly when it does not. Never weaken that assertion to make a bump pass.
- **Upstream documents describe intent, not what runs.** Only code, configuration, and our patches are evidence of behaviour.

## Notice duties of common permissive licences
Verified 2026-12-03 against https://www.apache.org/licenses/LICENSE-2.0, https://opensource.org/license/mit, and https://opensource.org/license/bsd-3-clause; other licences go through `license-compliance`.

| Licence | Duty when redistributing | Marks |
|---|---|---|
| Apache-2.0 (§4, §6) | Give recipients a copy of the licence; modified files carry prominent notices that we changed them; keep the copyright, patent, trademark, and attribution notices of the source form that pertain to any part of what we ship; if the work has a NOTICE file, carry a readable copy of its attribution notices (in a NOTICE file, the source or documentation, or a display the software generates). NOTICE contents do not modify the licence; our own attribution may be added beside them | §6 grants no permission to use the licensor's trade names, trademarks, service marks, or product names, except reasonable and customary use in describing the origin of the work and reproducing the content of the NOTICE file |
| MIT | The copyright notice and permission notice are included in all copies or substantial portions | No grant |
| BSD-3-Clause | Source keeps the notice, conditions, and disclaimer; binaries carry them in documentation or other materials | Clause 3: the names of the copyright holder and contributors may not endorse or promote derived products without specific prior written permission |

## Procedure
1. **Confirm the route.** Read the route record from `reverse-engineering`. List every licence file, header, and NOTICE tree-wide, including buried ones in vendored directories and asset folders (fonts, icons). Each vendored component gets its own fork record in `license-compliance`.
2. **Choose the base.** Prefer the upstream's permissive edition or a filtered export. Record the exact upstream version (tag and commit) and the licence in force for that version.
3. **Remove R3 parts** before the first commit, then prove reachability: search every ref, tag, and pack of the fork for the removed paths and for distinctive file names; inspect submodules, large-file pointers, CI caches, image layers, and release archives. If history cannot be shown clean, start a fresh history from the cleaned tree and keep the upstream history out of the fork. A control that is only a rule, with nothing technical preventing access, is the weakest kind; when it is the only one, the fork record says so.
4. **Write the fork record** ([fork-record.md](fork-record.md)): upstream, version, licences per path, removed paths with reasons, reachability result, rebrand map, patch list, owner.
5. **Rebrand.** Build the rebrand map from an inventory of old identity: product and short names, logos and favicons, domains and URLs, package and module names, image labels, environment-variable and header prefixes, error codes, email templates, CLI names, telemetry endpoints, documentation, screenshots. Replace each; old prefixes may stay readable for compatibility while new ones are written with the new brand, each kept occurrence marked `keep <reason>`.
6. **Install the brand guard** ([brand-guard.md](brand-guard.md)) in pre-commit and CI; it reports zero unmarked tokens before release.
7. **Marks and get-up.** legal-compliance-counsel lists marks, names, distinctive colours and layouts, and domains for trademarks, trade dress or get-up, passing off or unfair competition, and design rights; counsel clears our name in the markets in scope and rules on nominative use and any "compatible with" claim. A non-affiliation statement goes where counsel advises.
8. **Outbound licence.** Our additions may carry our licence; the combined distribution honours the upstream licence. Obligations by distribution model (binary, container, hosted) come from `license-compliance`, including latent copyleft in dependencies.
9. **Patch maintenance.** Prefer extension points, configuration, and overrides over editing upstream files. Keep patches as an ordered series with a purpose line each and, where feasible, a toggle that restores stock behaviour. Before a bump, re-read the licence at the new version; if it changed, re-route with `reverse-engineering` before fetching anything. On every upstream bump: re-pin, re-apply, re-diff each patch, re-run the brand guard and the licence sweep, update the fork record, and triage upstream security advisories (`dependency-vulnerability-triage`).
10. **Contributions.** Sending a patch upstream, or accepting outside contributions to the fork, may need a contributor agreement or sign-off; its terms go to the owner and counsel, and agents never sign or accept them.

## Output
The fork record, the brand-guard report (token count zero, exceptions with reasons), the reachability evidence, and the patch status table:

| Patch | Purpose | Upstream version | Applies exactly once | Re-diffed on bump (date) | Toggle | Owner role |
|---|---|---|---|---|---|---|

## Quality checklist
- [ ] Route R1 confirmed per path; every licence and NOTICE file found and kept unmodified; Apache-2.0 changed-file notices present.
- [ ] R3 parts removed before the first commit and shown unreachable in history, tags, submodules, caches, layers, and archives.
- [ ] Fork record complete and current.
- [ ] Brand guard runs in pre-commit and CI and reports zero unmarked tokens; every `keep` has a reason.
- [ ] Counsel cleared marks, naming, and any compatibility claim.
- [ ] Upstream pinned; every patch applies exactly once; each was re-diffed on the last bump.

## Pitfalls
- Cloning the mixed upstream tree and deleting the enterprise directory in a later commit: it stays readable in history.
- Treating a permissive licence as permission to use the upstream's name or logo.
- A brand guard that skips images, file names, or container labels.
- A patch whose pattern silently stops matching after an upstream bump, or an assertion relaxed to make the bump pass.
- Deleting or rewriting the upstream NOTICE while rebranding.
