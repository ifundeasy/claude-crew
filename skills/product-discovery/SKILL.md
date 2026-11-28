---
name: product-discovery
description: Validate problems and solution ideas before building — map assumptions by risk, test the riskiest cheaply via interviews or prototypes, and decide to persevere, pivot, or stop. Use when an idea is unproven or stakeholders disagree on user needs.
---

# Product discovery

## Rules
- Evidence strength: observed behaviour > reported past behaviour > opinions about the future (weakest).
- Test the riskiest assumption first, with the cheapest adequate method.
- Define success criteria before running a test.
- In problem interviews, ask about past behaviour, never hypothetical futures, and never pitch the solution.
- Participants' personal data: minimum needed, consent recorded, anonymised IDs in all outputs.

## Procedure
1. **Frame.** The desired outcome, the target users, and the decision this discovery informs.
2. **Assumption map.** List assumptions in four categories and rate each by importance and existing evidence; the riskiest are important with little evidence.

   | Category | Question |
   |---|---|
   | Value | Will they want it, and choose it over what they do today? |
   | Usability | Can they figure out how to use it? |
   | Feasibility | Can we build and run it with our skills, time, and technology? |
   | Viability | Does it work for the business — cost, legal, sales, support? |

3. **Test plan** per riskiest assumption: method, sample, success criterion, time box.

   | Method | Good for | Typical sample |
   |---|---|---|
   | Problem interviews | Understanding needs and current behaviour | 5–8 per segment |
   | Analytics or log analysis | Measuring current behaviour at scale | All relevant users |
   | Support ticket mining | Finding and sizing pain points | Recent months of tickets |
   | Survey | Quantifying a known issue | Statistically meaningful sample |
   | Prototype usability test | Finding usability problems | 5 users per round |
   | Fake door or smoke test | Measuring demand before building | Real traffic |
   | Concierge or Wizard of Oz | Testing value with manual delivery | A handful of users |
   | Technical spike | Feasibility (`technical-spike`, with the tech lead) | — |

4. **Interviews.** Use [interview-guide.md](interview-guide.md).
5. **Capture.** Notes per session with verbatim quotes under anonymised IDs, observations, and surprises.
6. **Synthesise.** Group observations into themes; write insights as "<user> <does or needs> <what> because <reason>", each with evidence count, segments, and confidence (high, medium, low).
7. **Frame opportunities.** Outcome → opportunities (user needs) → candidate solutions → experiments.
8. **Decide.** Persevere, pivot, or stop, with the evidence; update the PRD and the assumption map.

## Output
1. Assumption map: assumption | category | importance | evidence | risk.
2. Test plan: assumption | method | sample | success criterion | time box.
3. Insights: insight | evidence | n | segments | confidence.
4. Decision with its evidence.

## Quality checklist
- [ ] The riskiest assumptions were tested first.
- [ ] Success criteria were set before testing.
- [ ] Every insight has an evidence count and a confidence level.
- [ ] Quotes are anonymised.

## Pitfalls
- Asking "Would you use this?" and treating yes as validation.
- Only talking to users who already agree.
- Discovery that never changes a decision.
