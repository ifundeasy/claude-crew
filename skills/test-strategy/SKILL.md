---
name: test-strategy
description: Set a risk-based test strategy for a product or release — quality goals and risks, scope, test levels and types, entry and exit criteria, and ownership. Use when starting a product or release, or when test effort is out of proportion to risk.
---

# Test strategy

## Rules
- Scope follows risk. Score each product risk by likelihood and impact; every high risk has planned tests or a residual risk accepted by a named decider. Selecting, prioritising, and managing tests by risk analysis is risk-based testing (ISTQB CTFL v4.0.1, section 5.2).
- Quality goals are measurable and sourced: acceptance criteria, non-functional requirements (`nfr-specification`), SLOs, contracts. Never invent a target; label proposed values until agreed.
- Prove each behaviour at the lowest level that gives confidence (`automated-testing`); keep end-to-end tests to critical journeys (`e2e-testing`).
- Automation and exploratory testing complement each other; neither replaces the other.
- Every exit criterion can be checked by someone else. "Tested enough" is not a criterion.
- Production is not a test environment: only approved read-only smoke checks and synthetic monitoring run there.

## Product risks
| Risk area | Examples | Typical test response |
|---|---|---|
| Money and billing | Rounding, currency, double charge, tax | Unit tests on every rule; idempotency and replay checks; reconciliation |
| Access and tenant isolation | Missing authorisation, direct object reference, cross-tenant reads | Negative tests per role; leak tests (`multi-tenant-data-isolation`) |
| Data integrity | Lost updates, partial writes, migration errors | Integration tests on the production engine; migration up, down, up |
| Integrations | Contract drift, timeouts, retries, duplicates | Contract tests; fault injection at the boundary |
| Performance and capacity | Peak traffic, large tenants, batch windows | Load tests (`load-testing`) |
| Usability and accessibility | Confusing flows, keyboard traps | Exploratory charters; `accessibility-review` |
| Change hotspots | Frequently changed, complex, or defect-prone modules | Deeper regression (`regression-impact-analysis`) |

Score likelihood and impact on the organisation's scale (`risk-assessment`), or 1–3 each when none exists. Depth by level (guidance): high — several techniques and automation at two levels; medium — one technique, automated; low — smoke or exploratory only, or accept.

## Levels and shape
| Option | Shape | Fits | Trade-off |
|---|---|---|---|
| A. Test pyramid (Cohn 2009; CTFL section 5.1.6) | Many unit, fewer integration or service, few end-to-end | Logic-heavy domains, libraries, back-end services | Fast and isolated; heavy mocking can hide integration defects |
| B. Testing trophy (Kent C. Dodds) | Static analysis base, some unit, most integration, few end-to-end | UI and glue code whose value lies in how parts work together | More realistic; slower tests that need good fixtures |

**Recommendation:** choose per component, not per organisation — A for domain logic, B for UI and integration-heavy services — and keep end-to-end tests to critical journeys in both. Layer names differ between teams; agree on one set and use it consistently (Fowler, "The Practical Test Pyramid").

Check test types against the testing quadrants (Marick; CTFL section 5.1.7): Q1 technology-facing, supporting the team (component and component integration tests, automated in CI); Q2 business-facing, supporting the team (functional, story, and API tests that check acceptance criteria); Q3 business-facing, critiquing the product (exploratory, usability, user acceptance); Q4 technology-facing, critiquing the product (smoke and non-functional tests). An empty quadrant is a gap or an explicit decision.

## Environments and data
| Environment | Used for | Data | Who may run what |
|---|---|---|---|
| Local or ephemeral (per branch, containers) | Unit, integration, component, end-to-end on every change | Synthetic, created per test | Anyone |
| Shared test or staging | Integration with real dependencies, nightly end-to-end, exploratory | Synthetic or masked, refreshed on a schedule with an owner | Teams, as scheduled |
| Performance | Load tests | Production-shaped synthetic volume | Only with approval, limits, and stop conditions |
| Production | Approved read-only smoke checks, synthetic monitoring | Tagged synthetic accounts only | Release or operations owner |

Masked production data needs the data owner's approval and a documented masking method; real personal data never goes into fixtures.

## Entry and exit criteria
Entry criteria cover resources (people, tools, environments, data), testware (testable requirements, cases), and the initial quality of the test object (smoke tests pass). Exit criteria combine thoroughness measures (coverage, unresolved defects) with yes/no criteria. Running out of time is a valid exit only when stakeholders accept the residual risk (CTFL section 5.1.3).

| Level | Entry | Exit |
|---|---|---|
| Story or epic (end-of-unit run) | Acceptance criteria testable (definition of ready); build green | Every criterion has a passing test or recorded check; related suites green with no new flaky tests; no open blocker or major defect |
| Release or milestone | Release candidate deployed to the test environment; feature complete | Regression set green; open defects triaged with decisions; non-functional checks done; residual risks accepted by a named owner |

## Automated or exploratory
| Automate when | Explore when |
|---|---|
| The expected result is deterministic and known | The feature is new, changing, or poorly specified |
| It runs on every change or is regression-prone | Usability, workflow, and error handling under odd conditions matter |
| Many data combinations apply | A large change may break things no scripted test anticipates |

Write exploratory charters and run time-boxed sessions with `test-case-design`.

## Procedure
1. **Context.** Product, release or change, constraints, and quality goals with their sources.
2. **Product risks.** Identify with stakeholders (product, engineering, operations, security, support); score; map to quality characteristics.
3. **Levels, types, techniques** per risk; choose the shape per component.
4. **Environments and data:** what runs where, data source, refresh, and owner.
5. **Entry and exit criteria** per level.
6. **Automation and exploration split;** reuse the project's existing tools before proposing new ones.
7. **Ownership:** who writes, runs, maintains, and triages each level and suite.
8. **Reporting:** progress reports per cycle and a completion report per release (CTFL section 5.3.2).
9. **Gaps and residual risks,** each with options and one **Recommendation**.

## Output
| ID | Product risk | Likelihood | Impact | Tests and techniques | Level(s) | Automated / exploratory | Owner | Residual risk |
|---|---|---|---|---|---|---|---|---|

Then: the shape per component with its reason, the environment and data table, entry and exit criteria, the reporting content (planned versus run, pass, fail, blocked, defects by severity and age, risk and requirement coverage, flaky rate, residual risks, recommendation), and open decisions.

## Quality checklist
- [ ] Every high risk maps to planned tests or an accepted residual risk with its decider.
- [ ] Quality goals are measurable and cite their source; proposed values are labelled.
- [ ] The shape is chosen per component with a reason, and end-to-end tests cover critical journeys only.
- [ ] Every quadrant has tests or an explicit decision not to test.
- [ ] Each environment states its data, owner, and what may run there; production is excluded except approved smoke checks.
- [ ] Entry and exit criteria are checkable for each level.
- [ ] Ownership and reporting cadence are named.

## Pitfalls
- A strategy that lists every test type equally instead of weighting by risk.
- An inverted pyramid of slow end-to-end tests covering logic that unit and integration tests would prove faster.
- Exit criteria that are quietly dropped when the date arrives instead of recording the accepted residual risk.
