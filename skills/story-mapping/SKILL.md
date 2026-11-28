---
name: story-mapping
description: Build a user story map — a backbone of activities and steps, stories by necessity, and release slices from a walking skeleton — and split large stories. Use when planning an MVP or feature set, splitting a large story, or aligning a team on scope.
---

# Story mapping

## Procedure
1. **User and goal.** The persona and the goal of the journey.
2. **Backbone.** User activities left to right in narrative order (for example Discover → Sign up → Configure → Use → Review).
3. **Steps** under each activity.
4. **Stories** under each step, top to bottom by necessity. Include what users do not see but the product needs: support tooling, audit, configuration, migration.
5. **Walking skeleton.** The thinnest end-to-end slice that lets one user complete the journey once.
6. **Release slices.** Release 1 = skeleton + what is needed to reach the outcome; later releases add depth. Each slice states its outcome and the metric that shows it.
7. **Check** slices against engineering estimates and capacity with the tech lead and engineering manager.
8. **Record** deferred stories explicitly.

## Splitting large stories
| Split by | Example |
|---|---|
| Workflow step | Create invoice → send invoice → record payment |
| Business rule | Standard tax first, special exemptions later |
| Data variation | One currency first, multi-currency later |
| Interface | Web first, API or mobile later |
| Happy path vs edge cases | Success path first, error recovery next |
| Operation | Read and create first; update and delete later |
| Performance | Make it work, then make it fast |

## Output
1. The map as a table — columns are activities; rows are stories grouped by release.
2. Release table:

   | Release | Outcome | Stories | Metric | Target |
   |---|---|---|---|---|

3. Deferred stories with reasons.

## Quality checklist
- [ ] The backbone follows the user's narrative, not the system's architecture.
- [ ] Release 1 is end-to-end and achieves an outcome.
- [ ] Invisible needs (support, audit, configuration) are on the map.
- [ ] Deferred stories are listed.

## Pitfalls
- Vertical slices by component ("all the backend first").
- An MVP that is a polished first step with no end-to-end journey.
- Forgetting operational stories until launch week.
