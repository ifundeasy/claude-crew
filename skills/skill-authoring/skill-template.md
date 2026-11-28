# Skill template

Use when the repository has no skill conventions of its own. Replace every `<…>`; drop sections that do not apply except Quality checklist and Pitfalls.

```markdown
---
name: <equals the directory name>
description: <Verb phrase saying what the skill does, with its key elements — then "Use when <requests and situations>".>
---

# <Title>

## Rules
- <Non-negotiable constraints, most important first.>

## Procedure
1. **<Step>.** <Imperative instruction with the concrete check or command.>
2. **<Step>.** <…>

## <Domain table, if any>
| <Column> | <Column> |
|---|---|

## Output
<A table or template; long templates go in a sibling file: [template.md](template.md).>

## Quality checklist
- [ ] <Verifiable statement about the deliverable.>

## Pitfalls
- <The three most frequent ways this task goes wrong.>
```

## Trigger set (keep beside the eval cases, not in SKILL.md)
| # | Request | Should load | Neighbouring skill if not |
|---|---|---|---|
| 1 | <request in a user's words> | yes | — |
| 6 | <near miss> | no | `<skill>` |

## Sibling file rules
| File type | Name | Linked from SKILL.md as |
|---|---|---|
| Template | `<thing>-template.md` | "Use [<thing>-template.md](<thing>-template.md)." |
| Checklist or reference | `checklist.md`, `reference.md` | "Check each item in [checklist.md](checklist.md)." |
| Script | `scripts/<name>.<ext>` | "Run `scripts/<name>.<ext>` with …"; executed, not read |
