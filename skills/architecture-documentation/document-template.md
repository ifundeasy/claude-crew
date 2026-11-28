# Architecture — <system>

| Field | Value |
|---|---|
| State | current / target |
| As of | YYYY-MM-DD |
| Owner | |
| Related decisions | DR-<NNN>, … |

## 1. Purpose and scope
<what the system does, for whom; what is out of scope>

## 2. Quality targets
<link to the NFR table; the three to five that shape the design most>

## 3. Context
<Mermaid context diagram>

| External actor / system | Interaction | Protocol | Owner |
|---|---|---|---|

## 4. Containers
<Mermaid container diagram>

| Container | Technology | Responsibility | Data owned | Scaling unit |
|---|---|---|---|---|

## 5. Key runtime flows
<sequence diagrams for the two or three most important flows, including one failure path>

## 6. Deployment
| Environment | Region / location | Topology | Notes |
|---|---|---|---|

## 7. Data
| Store | Data classes | Owner | Retention | Backup / RPO |
|---|---|---|---|---|

## 8. Cross-cutting concerns
<authentication and authorisation, secrets, observability, configuration, error handling>

## 9. Risks and technical debt
<links to the risk register and debt register>

## 10. Glossary
| Term | Meaning |
|---|---|
