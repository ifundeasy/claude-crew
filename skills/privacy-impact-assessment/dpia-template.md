# DPIA-<NNN>: <processing name>

Compliance analysis, not legal advice.

| Field | Value |
|---|---|
| Controller | <legal entity> |
| Processing owner | <role> |
| DPO or equivalent role | <role; advice recorded in section 8> |
| Version | <MAJOR.MINOR> |
| Status | screening / draft / awaiting sign-off / signed off / under review |
| Date | YYYY-MM-DD |
| Planned start of processing | YYYY-MM-DD |
| Next review | YYYY-MM-DD, and on the triggers in section 10 |
| Laws in scope | <instrument, article, version, URL, access date — from `regulatory-mapping`> |

## 1. Screening
| Criterion | Met? | Fact relied on |
|---|---|---|

Decision: DPIA required / not required — reason — decided by <role>, <date>.

## 2. Description of the processing
- Purposes:
- Lawful basis per purpose (confirmed by counsel):
- Data subjects (categories, counts):
- Personal data categories (general, specific or special):
- Sources:
- Recipients, processors, and sub-processors (with countries):
- Transfers and mechanism:
- Retention per category and source of the period:
- Systems and locations:

Data flow:

```mermaid
flowchart LR
  A[Data subject] --> B[Collection point]
  B --> C[Application]
  C --> D[Storage]
  C --> E[Processor]
```

## 3. Data inventory confirmation
Scope scanned, date, method (`sensitive-data-scan`), and the differences from the declared inventory.

## 4. Necessity and proportionality
| Data field or category | Purpose | Necessary? Why | Less intrusive alternative considered | Decision |
|---|---|---|---|---|

Transparency notice, rights handling (access, correction, deletion, objection, portability), accuracy, retention, processor contracts, and transfers: one line each with the evidence.

## 5. Risks to individuals
Risk table from the skill.

## 6. Measures
| Measure | Type (legal, organisational, technical) | Control IDs | Risk IDs | Owner role | Due | Status |
|---|---|---|---|---|---|---|

## 7. Residual risk and prior consultation
Residual risk summary. Prior consultation options with one **Recommendation**; final decision by <role>, <date>.

## 8. Consultation
| Consulted (role) | Date | Advice or view | Followed? If not, why |
|---|---|---|---|

## 9. Sign-off
| Role | Decision | Date |
|---|---|---|

## 10. Review triggers
New purpose, new data category, new recipient or transfer, new technology, a related incident, a change in law, or the review date above.

## 11. Items for qualified counsel
| Item | Needed by |
|---|---|
