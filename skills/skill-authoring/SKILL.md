---
name: skill-authoring
description: Write or change an agent skill (SKILL.md) — reuse check, trigger set, collision-free name, a description within limits, a lean body, static checks, and a with-and-without test. Use when creating, splitting, renaming, reviewing, or fixing a skill.
---

# Skill authoring

## Rules
- Reuse before create: search existing skills by name and description, and extend or cross-reference one that already covers the competency.
- One skill, one competency that a real request names. The body is standing instructions in the imperative, not narration; it stays in context for the rest of the session once loaded.
- The repository's skill conventions win (sections, length targets). Where none exist, use [skill-template.md](skill-template.md).
- Put the most important instructions first: after compaction Claude Code re-attaches only the first 5,000 tokens of each invoked skill.
- State versioned facts (limits, fields, standards, prices) only after verifying them live; cite the source and an absolute date. Never write relative time ("recently", "next quarter").
- A rule that must hold every time belongs in a hook or permission rule, not only in a skill (`agent-config-audit`).

## Frontmatter (verified 2026-11-28)
| Field | Rule | Limit and source |
|---|---|---|
| `name` | Lowercase letters, digits, hyphens; no leading, trailing, or doubled hyphen; equals the directory name | ≤ 64 characters (Agent Skills spec) |
| `description` | What it does, in one sentence with its key elements, then "Use when …"; third person; key use case first; no angle brackets (they display as `&lt;`; use square brackets) | Claude Code truncates description plus `when_to_use` at 1,536 characters in the listing; the Agent Skills spec and claude.ai uploads cap it at 1,024 |
| `disable-model-invocation: true` | Workflows with side effects that only a person may start | Also removes the description from context and blocks preloading into subagents |
| `user-invocable: false` | Background knowledge that is not a command, such as shared principles | Hidden from the `/` menu |
| `allowed-tools` | Pre-approves tools for the invoking turn only | Restricts nothing |
| `when_to_use`, `paths`, `context`, `agent`, `model`, `effort`, `hooks`, `arguments` | Claude Code extensions | Omit in skills meant for other clients |

Portable frontmatter (other clients, claude.ai uploads, the Skills API): `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` only; uploads reject any other key with a hard error.

## Names and collisions
| Collision | Effect | Avoid by |
|---|---|---|
| Bundled skill or built-in command (`/debug`, `/code-review`, `/review`, `/simplify`, `/security-review`, `/init`, `/run`, `/loop`, `/schedule`, `/plan`, `/status`, `/verify`, and more) | A personal or project skill of that name replaces the command; a plugin skill's bare name works only while no other command uses it | Specific names; check the `/` menu and the commands reference |
| Another plugin's skill of the same name | Both load under their own prefix; bare references become ambiguous | Fully qualified names in agent Skillset tables |
| Reserved names | `synced` and `anthropic-skills` do not load outside a plugin; your `ship`, `ship-local`, or `steward` never loads where `/ship` exists; names containing `anthropic` or `claude` are rejected by claude.ai and Skills API uploads | Never using them; avoid `anthropic` and `claude` in any skill that may be uploaded |

## Procedure
1. **Trigger set.** Write five requests that must load the skill and three near misses that must not (they belong to a neighbouring skill). Use the words people actually type.
2. **Collision check.** List the skills directory, the `/` menu or commands reference for bundled names, and `/skills` for other installed plugins.
3. **Frontmatter.** Name and description per the tables; count the description's characters.
4. **Body.** Rules, a numbered imperative Procedure, domain tables, an Output template, a Quality checklist, and Pitfalls, or the repository's order. Tables over prose, numbers over adjectives.
5. **Progressive disclosure.** Move templates, long checklists, and reference tables into sibling files linked by relative path from SKILL.md, one level deep, each saying when to read it. Give a reference file over 100 lines a contents list. Scripts are executed, not loaded. Keep SKILL.md under 500 lines, within the repository's target range.
6. **Cross-reference.** Between skills of one plugin, bare names in backticks; in agent Skillset tables, fully qualified `plugin:skill`. Add the skill to every agent that needs it, or propose the line to the file's owner.
7. **Static checks** (`agent-evaluation`): frontmatter parses, name equals directory, description length, links resolve, line count, required sections, no bare collision-prone references; then `claude plugin validate <dir>`.
8. **Behaviour test**, with the orchestrator's approval because it spends tokens. Run each trigger and near miss in a fresh session with and without the skill; authoring context hides gaps. Plugin skills: `claude plugin eval` with its no-plugin baseline and a `tool_used` grader on `Skill` matching the fully qualified name. Personal or project skills: set the skill to `"off"` in `skillOverrides` for the baseline run.
9. **Tune.** A missed trigger: add the request's words to the description. A false trigger: narrow the description or add invocation control. Rerun only the failed cases, then the full set once.

## Output
| Item | Value |
|---|---|
| Name and directory | |
| Description length | N characters (limit 1,536; 1,024 when portable) |
| SKILL.md lines; sibling files | |
| Invocation control | default, `disable-model-invocation`, or `user-invocable: false` |
| Trigger results | n/5 loaded, n/3 near misses not loaded; with versus without |
| Agents and skills updated or proposed | |

## Quality checklist
- [ ] No existing skill covers the competency; the name collides with no bundled, built-in, or installed skill.
- [ ] The description states what and when, in third person, key use case first, within the applicable limit.
- [ ] SKILL.md is under 500 lines; long material sits in sibling files linked one level deep.
- [ ] Versioned facts carry a source and an absolute date.
- [ ] Static checks pass and every agent that needs the skill lists it fully qualified.
- [ ] Trigger and near-miss prompts were tested in a fresh session with and without the skill, or the test is proposed with its run count.

## Pitfalls
- A description that says what the skill is about but not when to use it.
- Testing in the session that wrote the skill, where context fills the gaps the file leaves.
- Copying a whole checklist into SKILL.md instead of linking a sibling file.

## Sources
Verified 2026-11-28 against Claude Code 2.1.332: https://code.claude.com/docs/en/skills, https://code.claude.com/docs/en/plugin-evals, https://agentskills.io/specification, https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices.
