---
name: architecture-documentation
description: Document a system's architecture — C4 views, deployment, runtime and data flows, quality targets, and decision links, with Mermaid diagrams. Use when describing or onboarding people to a system, preparing a design review, or refreshing stale docs.
---

# Architecture documentation

## Rules
- Diagrams are code (Mermaid), versioned next to the system they describe.
- Plain diagrams: no colours, `style`, or `classDef`; no HTML tags such as `<br>` in labels. Keep labels short so they render everywhere.
- One diagram, one level of abstraction. Every box states name, technology, and responsibility; every arrow states intent and protocol.
- Label each document **current state** or **target state** with a date. Describe the final state, not the history; history lives in version control and decision records.
- Verify against the running system and the code, not memory; cite the evidence for anything non-obvious.

## Views
| View | Shows | Audience |
|---|---|---|
| Context (C4 level 1) | The system, its users, and external systems | Everyone |
| Container (C4 level 2) | Deployable units and data stores, with technology and protocols | Engineers, operators |
| Component (C4 level 3) | Major components inside one container | Engineers of that container |
| Deployment | Environments, regions, networks, scaling units | Operators, security |
| Runtime | Sequence of a key flow, including failure paths | Engineers, reviewers |
| Data | Stores, flows, ownership, classification, retention | Security, privacy, data teams |

Write only the views the audience needs; context and container views are almost always needed.

## Procedure
1. Define audience and purpose; pick the views.
2. Gather evidence: code structure, deployment configuration, infrastructure definitions, existing documents, decision records.
3. Draw the context view, then the container view; add others as needed.
4. Write the narrative with [document-template.md](document-template.md).
5. Link decision records and contracts instead of repeating them.
6. Check every element against the evidence; mark anything unverified.

## Mermaid example (container level)
```mermaid
flowchart LR
  customer([Customer]) -->|HTTPS: places orders| web[Web app - Next.js]
  web -->|REST/JSON: order API| api[Order service - Go]
  api -->|SQL| db[(Orders database - PostgreSQL)]
  api -->|publishes order.paid| bus[[Event bus - Kafka]]
  bus -->|consumes order.paid| ship[Shipping service - Go]
```

## Quality checklist
- [ ] Each document is labelled current or target state, with a date.
- [ ] Every box has name, technology, and responsibility; every arrow has intent and protocol.
- [ ] Diagrams are plain Mermaid and render without HTML.
- [ ] Decisions and contracts are linked, not duplicated.
- [ ] Unverified elements are marked.

## Pitfalls
- One giant diagram mixing every level.
- Documentation describing the intended system as if it were the running one.
- Unlabelled arrows that hide synchronous coupling.
