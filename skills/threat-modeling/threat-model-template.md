# Threat model: <system, feature, or change>

| Field | Value |
|---|---|
| System version or commit | |
| Date | YYYY-MM-DD |
| Authors | <roles> |
| Reviewed by | <role, independent of the authors> |
| Status | draft / reviewed / superseded by <link> |
| Linked models | <parent or child models> |

## 1. Scope
- In scope:
- Out of scope:
- Security objectives (what must never happen):
- Assumptions (each to confirm with an owner):
- Data classes handled:

## 2. Data flow diagram
```mermaid
flowchart LR
  E1[External entity]
  subgraph Z1 [Trust zone]
    P1[Process]
    D1[(Data store)]
  end
  E1 -- F1 protocol and data --> P1
  P1 -- F2 protocol and data --> D1
```

| ID | Element | Type (external entity, process, data store, data flow) | Trust zone | Evidence |
|---|---|---|---|---|

## 3. Trust boundary crossings
| Flow ID | From zone → to zone | What crosses | Caller authentication | Authorisation enforced at | Input validation |
|---|---|---|---|---|---|

## 4. Assets
| ID | Asset | Classification | Owner | Stored or processed in |
|---|---|---|---|---|

## 5. Threats
| ID | Element or crossing | Category (STRIDE or LINDDUN) | Threat | R | I | Severity | Mitigation | Control | Status | Residual | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|

Categories not applicable, with reasons:

## 6. Abuse cases
| ID | Attacker profile | Abuse case (As …, I …, so that …) | Threat IDs | Negative test |
|---|---|---|---|---|

## 7. Residual risks
| Risk register ID | Threat IDs | Residual severity | Treatment | Owner | Accepted by, date, expiry |
|---|---|---|---|---|---|

## 8. Open questions
| # | Question | Recommended answer | Owner |
|---|---|---|---|

## 9. Maintenance
- Update triggers: new entry point, trust boundary, data class, identity, dependency, or deployment model.
- Last reviewed: YYYY-MM-DD. Next review: YYYY-MM-DD or on trigger.
