---
name: team-handover
description: Plan and document onboarding, offboarding, and handovers — an inventory of duties, systems, open work, and access; a transfer plan with sign-off; access and secret-rotation checklists. Use when someone joins, leaves, changes role, or hands work over.
---

# Team handover

## Rules
- Never write secret values into a handover. Name the account, vault, or location only.
- Every item ends with a named successor and a sign-off, or an open item with an owner and a date.
- Revoke departing access by the last working day; rotate every shared secret the person knew.

## Handover and offboarding
1. **Inventory** with [handover-template.md](handover-template.md):
   - recurring duties with cadence (daily, weekly, monthly, yearly — renewals, certificate expiries, reports);
   - systems and services owned;
   - open work and upcoming deadlines;
   - stakeholders and external contacts;
   - tacit knowledge (runbooks, gotchas, where things live);
   - access held: accounts, roles, API keys, shared credentials, data ownership (drives, repositories, cloud resources), on-call slots, approval delegations.
2. **Gap check.** Per item: documented? successor named? Mark gaps.
3. **Transfer plan.** Successor per item (`raci-matrix`), method (document, shadow, reverse shadow), dates, and sign-off criteria.
4. **Access actions.** Per system: revoke, transfer ownership, or rotate — owner and due date for each.
5. **Sign-off.** The successor confirms each item. Everything unconfirmed becomes an open item with owner and date.

## Onboarding
1. **Day 0:** least-privilege access list, equipment, accounts, required reading.
2. **Week 1:** environment set up, codebase and architecture tour, first small change shipped to production.
3. **30 / 60 / 90 days:** expected outcomes, increasing ownership.
4. **Buddy** named; checkpoints scheduled with the manager.

## Output
Handover package (template), access checklist, open-items table.

## Quality checklist
- [ ] No secret values anywhere.
- [ ] Every recurring duty has a successor.
- [ ] Every access item has an action, owner, and due date.
- [ ] Open items have owners and dates.

## Pitfalls
- Undocumented yearly duties (licence renewals, certificate expiries) discovered after the person left.
- Access left active after departure.
- A handover document that nobody signed off.
