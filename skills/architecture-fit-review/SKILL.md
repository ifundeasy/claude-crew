---
name: architecture-fit-review
description: Assess whether a change or new subsystem fits the architecture — placement, layering, dependencies, data ownership, coupling — with a fit verdict and alternatives. Use when a change crosses boundaries, adds new technology, or its home is unclear.
---

# Architecture fit review

## Procedure
1. **Learn the intended architecture.** Read architecture documents, decision records, module READMEs, and convention files. Write the intended layers, modules, and dependency rules in a few lines. With no documentation, infer them from the code and label the result **inferred**.
2. **Map the actual structure.** Top-level modules, packages, or services; their responsibilities; their dependencies — imports, calls, shared tables, queues, shared configuration. Use read-only commands (grep imports per package; the language's dependency tool only if already installed). Record cycles and violations that already exist, so they are not blamed on the change.
3. **Locate the change.** The modules it touches or adds and every new dependency it creates: code, data, runtime.
4. **Check fit:**

   | Check | Question |
   |---|---|
   | Responsibility | Does the logic live in the module that owns the concept? |
   | Layering | Do dependencies point only inward or downward (transport → application → domain; the domain depends on nothing outward)? |
   | Dependency direction | Does the change create a cycle, or make a lower layer aware of a higher one? |
   | Data ownership | Does it read or write another module's store directly instead of through its interface? |
   | Reuse | Does a capability for this already exist? Is it being duplicated? |
   | Coupling | Shared mutable state, chatty synchronous calls across boundaries, leaky abstractions? |
   | Consistency | Same patterns as similar features (errors, configuration, auth, persistence)? Is a new pattern justified? |
   | Technology | New language, framework, datastore, or service — backed by a decision record? |
   | Evolvability | Can the feature change or be removed without touching unrelated modules? |

5. **Findings** with severity (Blocker, Major, Minor), file evidence, and a concrete alternative placement or interface.
6. **Verdict:** fits; fits with changes (listed); or does not fit (with the proposed alternative).

## Output
1. Intended vs actual structure in a few lines; a small Mermaid diagram when it clarifies.
2. Findings:

   | # | Severity | Check | Finding (evidence) | Recommendation |
   |---|---|---|---|---|

3. Verdict with its one-line reason.

## Quality checklist
- [ ] Intended architecture is cited or labelled inferred.
- [ ] Pre-existing violations are separated from those the change introduces.
- [ ] Every finding has file evidence and an alternative.
- [ ] New technology is tied to a decision record or flagged.

## Pitfalls
- Judging against an ideal architecture instead of the one the organisation intends.
- Blaming a change for violations that already existed.
- Rejecting a placement without offering a better one.
