---
name: usability-evaluation
description: Evaluate usability with heuristic reviews by independent evaluators and moderated or unmoderated user tests, then rate severity with evidence and prioritise fixes. Use before an expensive build, around launch, or when stakeholders disagree.
---

# Usability evaluation

## Heuristic evaluation
Evaluate against the ten usability heuristics (Nielsen):

1. Visibility of system status
2. Match between the system and the real world
3. User control and freedom
4. Consistency and standards
5. Error prevention
6. Recognition rather than recall
7. Flexibility and efficiency of use
8. Aesthetic and minimalist design
9. Help users recognise, diagnose, and recover from errors
10. Help and documentation

Use three to five evaluators working independently, then merge and deduplicate findings. A heuristic evaluation complements user testing; it does not replace it.

## Usability test
An agent prepares the test (plan, tasks, script) and analyses the session notes or recordings; people run the sessions with participants.

1. **Goals and research questions.** What decisions the test informs.
2. **Participants.** Representative users per user group; about five per group per round finds most major problems — iterate in rounds rather than one large test. Never colleagues as stand-ins.
3. **Tasks.** Realistic scenarios that do not reveal UI labels ("You need to pay last month's invoice", not "Click Payments"). Success criteria defined per task beforehand.
4. **Protocol.** Consent; think-aloud; neutral prompts; a defined assist rule; a post-task ease rating (for example the Single Ease Question, 1–7); a post-test questionnaire (for example the System Usability Scale) when benchmarking.
5. **Capture.** Per task: success (unaided, with help, failed), time, errors, observations with timestamps, anonymised quotes.
6. **Analyse.** Problems with frequency (n of N), evidence, and severity.

## Severity (0–4)
| Rating | Meaning |
|---|---|
| 0 | Not a usability problem |
| 1 | Cosmetic: fix if time allows |
| 2 | Minor: low priority |
| 3 | Major: important to fix, high priority |
| 4 | Catastrophe: must fix before release |

Severity weighs frequency, impact on the task, and persistence (whether users overcome it once learned).

## Output
1. Findings: # | problem | evidence (n of N, quotes, heuristic or task) | severity | recommendation | owner.
2. Task metrics: task | success rate | median time | errors | ease rating.
3. Top three fixes and what to re-test.

## Quality checklist
- [ ] Tasks are realistic and do not reveal the answer.
- [ ] Success criteria were set before sessions.
- [ ] Every finding has evidence and a severity.
- [ ] Participants are anonymised.

## Pitfalls
- Leading tasks or helping participants too early.
- Reporting opinions ("users didn't like the colour") as usability findings.
- One large test instead of several small iterative rounds.
