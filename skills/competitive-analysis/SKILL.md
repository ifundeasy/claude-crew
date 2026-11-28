---
name: competitive-analysis
description: Analyse competitors, alternatives, and prior art from live, dated sources — table stakes, differentiators, and gaps. Use when shaping a product or feature, preparing a business case, positioning, or checking whether a solution already exists.
---

# Competitive analysis

## Rules
- Verify live and cite URL and access date for every claim. Mark vendor marketing statements as claims.
- Compare against the user's job, not only feature checklists.
- Learn from public behaviour and material; never copy proprietary code, text, or assets. Clean-room or IP questions go to legal review (`clean-room-protocol`).
- For a capability-by-capability coverage audit against one reference product, use `parity-matrix`.

## Procedure
1. **Scope.** The user job and segment, and the decision this analysis informs.
2. **Identify alternatives:** direct competitors, indirect competitors, substitutes, open-source options, building in-house, and doing nothing (the current workaround).
3. **Collect per alternative:**
   - target users and positioning;
   - capabilities relevant to the job;
   - pricing model and tiers, with date and currency;
   - deployment options, data residency, compliance claims;
   - integrations and ecosystem;
   - notable limits;
   - user sentiment (reviews, forums, issue trackers) with sample quotes and sources;
   - recent direction (changelog, announcements).
4. **Comparison matrix** against the job's key criteria, weighted by importance to the target users.
5. **Insights:**
   - table stakes — what users expect from any option;
   - differentiators — where we can win, and why it is defensible;
   - gaps — what we lack and its importance;
   - not to copy — features or patterns to avoid, and why.
6. **Recommendation** for positioning or scope, with one Recommendation and its reason.

## Output
1. Alternatives with one-line descriptions.
2. Matrix:

   | Criterion (weight) | Us | Alternative A | Alternative B | Do nothing |
   |---|---|---|---|---|

3. Insights, recommendation, and a source list with access dates.

## Quality checklist
- [ ] "Do nothing" and in-house options are included.
- [ ] Every claim has a source and date; marketing claims are labelled.
- [ ] Criteria are weighted by user importance, not by what we are good at.
- [ ] Differentiators state why they are defensible.

## Pitfalls
- Feature-count comparisons that ignore the job.
- Stale pricing or capability data.
- Copying a competitor's feature without understanding why it exists.
