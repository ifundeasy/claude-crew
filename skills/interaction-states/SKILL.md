---
name: interaction-states
description: Enumerate and specify every screen or component state — empty, loading, error, offline, hover, focus, and more — with what users see and how they recover. Use when designing or reviewing UI, writing UI acceptance criteria, or auditing missing states.
---

# Interaction states

## Screen states
| State | Trigger | Design guidance |
|---|---|---|
| First use | No data has ever existed | Explain the value and offer the primary action to start |
| Empty result | Filters or search return nothing | Say why it is empty and how to change it (clear filters) |
| Loading | Data is being fetched | Keep the layout stable (skeletons); show progress for long operations; never block the whole page when a region suffices |
| Partial | Some data or a section failed | Show what loaded; mark what failed with a retry |
| Ideal | Normal data | The designed default |
| Overflow | Long names, many items, large numbers | Truncation rule with full text accessible; pagination or virtualisation; number formatting |
| Error | Field, form, page, or system error | Field errors next to fields; keep user input; say what happened and how to fix it |
| Offline or degraded | Network or dependency unavailable | Say what still works; queue or block actions explicitly |
| Permission denied | User lacks rights | Explain and offer a path (request access); do not reveal sensitive resources' existence |
| Not found | Resource deleted or wrong link | Explain and offer a way back |
| Read-only | Viewable, not editable | Clear visual difference; explain why if not obvious |
| Disabled action | Preconditions unmet | Explain what is needed to enable it |
| Success | Action completed | Confirm what happened; offer undo where possible |
| Concurrent change | Data changed by someone else | Detect stale data; show the conflict and how to resolve it |
| Session expired | Authentication lapsed | Preserve input; re-authenticate and return to the same place |

## Component states
| State | Visual | Accessible state |
|---|---|---|
| Default | Base style | — |
| Hover | Subtle change (pointer devices only) | — |
| Focus visible | Clear focus indicator with at least 3:1 contrast | Focus is never obscured by sticky elements |
| Active / pressed | Pressed style | `aria-pressed` for toggles |
| Selected / checked | Selected style, not colour alone | `aria-selected` / `aria-checked` |
| Disabled | Reduced emphasis, still legible | `disabled` or `aria-disabled` with an explanation |
| Invalid | Error style plus text, not colour alone | `aria-invalid` and a linked error message |
| Loading | Spinner or progress in place | `aria-busy`; status announced |
| Read-only | Distinct from disabled | `readonly` |

## Procedure
1. List the screens and components in scope.
2. Walk each through both catalogues. Mark a state N/A only with a reason.
3. Specify content (copy via `ux-writing`), behaviour, and recovery for each applicable state.
4. Turn the matrix into acceptance criteria (`acceptance-criteria`).

## Output
State matrix per screen: state | applies? | what the user sees | what the user can do | recovery. Component state table per new or changed component.

## Quality checklist
- [ ] Every catalogue state is specified or marked N/A with a reason.
- [ ] Errors keep user input and state how to recover.
- [ ] No state relies on colour alone.
- [ ] Accessible states are specified for components.

## Pitfalls
- Designing only the ideal state.
- A generic error message for every failure.
- Losing the user's input on error or session expiry.
