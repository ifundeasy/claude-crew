---
name: budget-request
description: Prepare a budget, funding, or purchase request — paste-ready answers per field, business need, sourced costs, risks, and the approval path, unknowns flagged. Use when filling a budget, capital, purchase, or licence form, or answering an approver.
---

# Budget request

## Rules
- The form is the contract: answer every field in its order, under its exact label, within its limits (characters, words, allowed values, format). Count characters for limited fields.
- Paste-ready means plain text unless the form renders formatting; no Markdown tables in free-text fields; amounts with the currency code after the amount and the period (`12,000.00 USD per year`).
- Every figure traces to a quote (with validity date), a price page (URL and access date), a contract, or the business case. Never invent a price, budget code, cost centre, threshold, or approver; write **[TO CONFIRM: <who>]**.
- Internal labour in person-days or FTE; money only when rates are supplied and allowed. External services in money, from the quote.
- Approval route, thresholds, and the number of quotes required come from the organisation's delegation-of-authority and procurement policies; cite them. CAPEX or OPEX classification follows the finance policy; do not decide capitalisation yourself.
- Never submit, sign, accept terms, or contact a supplier. Prepare the package and hand it to the orchestrator.
- Fill requester and personal fields only with what the orchestrator supplies; keep compensation data out.

## Questions approvers ask
| Question | A strong answer contains |
|---|---|
| What is requested? | Item, supplier, quantity, term, total with currency, one-time versus recurring |
| Why is it needed? | The problem, who is affected, evidence in numbers, the objective it serves |
| What if it is not approved? | Quantified consequence and the date it bites |
| What alternatives were considered? | At least two, including do nothing, and why each was not chosen (`business-case`) |
| What are the benefits and how will they be measured? | Metric, baseline, target, date, owner |
| Is it budgeted? | Budget line or cost centre from finance and the remaining amount, or the proposed offset |
| What does it cost over time? | Recurring cost per year, renewal and price-increase terms, notice period, exit costs |
| What are the risks? | Top risks with their mitigation (`risk-assessment`) |
| Which reviews apply? | Data handled, hosting region, security, privacy, and legal reviews with their status |
| Who owns it? | Business owner and technical owner by role; who manages renewal |
| When is it needed? | Need-by date, its reason, and procurement lead time |

## Procedure
1. **Get the form.** Fields, types, limits, required or optional, help text, attachments, and the governing policies. Without the form, use the questions above and say so.
2. **Gather evidence:** business case or justification, quotes, price pages, contract terms, budget status, approver chain. Cost options with `solution-cost-model` when no quote exists.
3. **Cost lines.** Totals per year and over the contract term; one-time versus recurring; tax included or excluded; exchange-rate source and date if converted; auto-renewal, notice period, and escalation clauses.
4. **Draft** each answer to its field limit, leading with the decision-relevant fact.
5. **Tie out.** Totals match across fields, cost lines, attachments, and the business case; every limit is respected; open items are flagged.
6. **Approval path.** Approvers in order with the policy clause that triggers each; quotes or tender required; reviews the purchase triggers (vendor risk, data protection, security, legal); expected lead time.
7. **Hand off** the package: answers, attachments, open items with owners, and the submission steps for the orchestrator.

## Output
1. Answers, in form order. Per field:

   ````markdown
   ### <exact field label> (limit: <n> characters; required)
   ```text
   <paste-ready answer>
   ```
   Characters: <n>. Sources: <refs>.
   ````

2. Cost lines:

   | # | Item | Supplier | Qty | Unit price (source, date) | Currency | Tax | One-time / recurring | CAPEX / OPEX | Term | Y1 | Y2 | Y3 | Total |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|---|

3. Approval path: step | approver (role) | trigger or threshold (policy clause) | status.
4. Open items: **[TO CONFIRM]** item | owner | needed by.
5. Attachments list.

## Quality checklist
- [ ] Every field is answered in order, under its exact label, within its limit.
- [ ] Every amount has a currency, a period, and a source; totals tie across the package.
- [ ] Recurring costs, renewal terms, and exit costs are stated.
- [ ] Approvers and thresholds cite the policy, or are flagged to confirm.
- [ ] No invented codes, prices, or approvers; unknowns are flagged with an owner.
- [ ] Nothing was submitted or sent.

## Pitfalls
- Showing only the first-year cost and hiding renewals or price escalation.
- Quotes that expire before approval completes.
- Justifications that describe the product instead of the business need.
