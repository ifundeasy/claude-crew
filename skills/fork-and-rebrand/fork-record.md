# Fork record template

Read when creating or updating the `FORK.md` of a product fork (`fork-and-rebrand`). Keep it at the repository root and update it in the same change as every upstream bump.

## Upstream
| Field | Value |
|---|---|
| Upstream name and location | |
| Edition forked | Permissive edition, filtered export, or full tree |
| Version | Tag and commit |
| Licences per path | Path pattern → licence file → licence |
| Licence at this version and licence-change check | Licence in force for the pinned version; later versions checked for relicensing (date, result) |
| Counsel's written decision | Date and scope (licence per path, marks plan) |
| Forked on (date) and by (role) | |
| Route record | Link to the `reverse-engineering` route record |

## Removed before the first commit
| Path | Reason (route R3, trademark asset, other) | Reachability check (command, date, result) |
|---|---|---|

Controls that keep removed material unreachable: fresh history or filtered export, no upstream remote with R3 refs, no submodules or large-file pointers to it. State plainly when a control is procedural only.

## Rebrand map
| Old token or asset | New token or asset | Kept occurrences (`keep <reason>`) |
|---|---|---|

## Patches
| ID | File or extension point | Purpose | Applies exactly once (yes/no) | Toggle to stock | Last re-diffed (upstream version, date) |
|---|---|---|---|---|---|

## Notices
LICENSE and NOTICE kept unmodified by policy (checksum); our own NOTICE additions; third-party asset licences (fonts, icons).

## Contributions
Contributor agreement or sign-off terms for upstreaming patches and for outside contributions to the fork; owner and counsel decision (date).

## History
| Date | Upstream version | Change | Role |
|---|---|---|---|
