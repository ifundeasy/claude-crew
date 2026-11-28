---
name: retrospective
description: Facilitate a blameless retrospective for a sprint, project, or incident — review past actions, build a timeline, find system factors, and agree at most three owned actions. Use after an iteration or missed milestone, or when a process is failing.
---

# Retrospective

## Rules
- Blameless: look for system and process factors, not culprits.
- Facts before opinions; the timeline and metrics come first.
- At most three actions. Every action has an owner, a due date, and a success signal.
- Always start by reviewing the previous retrospective's actions.

## Procedure
1. **Set the frame.** Scope, period, participants, and the format:

   | Format | Use when |
   |---|---|
   | Start / Stop / Continue | Routine iteration |
   | Liked / Learned / Lacked / Longed for | End of a project |
   | Sailboat (wind, anchors, rocks, island) | Direction or goal is unclear |
   | Timeline | After an incident or a missed milestone (for incidents use `postmortem`) |

2. **Review previous actions:** done, not done, and why. Unfinished actions are re-committed or explicitly dropped with a reason.
3. **Gather data.** Timeline of key events; metrics from `engineering-metrics`; what went well; what did not; surprises. For iterations, include carry-over causes from `iteration-planning`.
4. **Generate insights.** Group into themes. For the top two or three problems, ask "why" until a factor the team can change appears. Record contributing factors; avoid claiming a single root cause when several factors combined.
5. **Decide actions.** Per problem: options, then one chosen action — specific, owned, dated, with the signal that shows it worked.
6. **Close.** Summarise and record. Actions go into the team's tracker or plan.

## Output
| Section | Content |
|---|---|
| Frame | Scope, period, format |
| Previous actions | Action — status — note |
| Timeline and data | Key events and numbers |
| Themes | Grouped observations |
| Contributing factors | Per top problem |
| Actions (max 3) | Action — owner — due — success signal |

## Quality checklist
- [ ] Previous actions were reviewed first.
- [ ] Observations are facts, with data where available.
- [ ] No more than three actions, each owned, dated, and measurable.
- [ ] Blameless language throughout.

## Pitfalls
- Ten actions that nobody completes.
- Venting without data.
- Never checking whether the last actions worked.
