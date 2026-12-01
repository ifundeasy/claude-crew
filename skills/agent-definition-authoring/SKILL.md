---
name: agent-definition-authoring
description: Design or fix a Claude Code subagent definition — one non-overlapping role, a delegation-ready description, least-privilege tools, model and effort, checked against live docs. Use when creating, reviewing, splitting, or fixing an agent.
---

# Agent definition authoring

## Rules
- One agent, one accountable role. A request must route to exactly one agent; read every existing description before adding another.
- The repository's authoring conventions win over this skill. Where none exist, use [agent-template.md](agent-template.md).
- Verify every field, default, and limit against the live documentation for the installed version before relying on it, and cite page and date. Claude Code ignores an unknown or misspelled field without an error.
- Least privilege is enforced by `tools`, not by prose. A sentence such as "use Bash read-only" is guidance; back a must-hold limit with a deny rule or a hook (`agent-config-audit`).
- Use family aliases; pin a full model ID only when a probe shows the alias resolves to the wrong version.
- Do not restate the shared principles in a role body; reference them. Two copies drift and then conflict.

## Frontmatter (Claude Code, verified 2026-11-28)
| Field | Use | Notes |
|---|---|---|
| `name` | Required; kebab-case, unique | ≤ 256 characters, no `:`. A plugin agent is invoked as `plugin:name`; a subfolder of the plugin's `agents/` becomes part of the identifier |
| `description` | Required; the delegation trigger | Step 3 |
| `tools` | Explicit allowlist | Omitted means every tool, MCP tools included. Listing Bash grants all of Bash, including file writes |
| `disallowedTools` | Denylist | An entry with a specifier, such as `Bash(git push *)`, removes the whole tool; block single commands with a deny rule |
| `model` | `opus`, `sonnet`, `haiku`, `fable`, a full ID, or `inherit` | Order: per-invocation parameter, this field, `CLAUDE_CODE_SUBAGENT_MODEL`, parent model |
| `effort` | `low`, `medium`, `high`, `xhigh`, `max` | Levels depend on the model; an unsupported level falls back to the highest supported below it; `CLAUDE_CODE_EFFORT_LEVEL` overrides |
| `skills` | Preload | Full content injected at start, first 32 names; skills with `disable-model-invocation: true` cannot be preloaded |
| `memory` | `project`, `local`, or `user` | First 200 lines or 25 KB of `MEMORY.md` load at start; no effect when auto memory is off |
| `maxTurns`, `background`, `isolation`, `omitClaudeMd`, `color` | Optional | `isolation: worktree` for isolated edits (it creates the worktree in `.claude/worktrees/`; where the working agreement keeps worktrees in `.cache/<YYYYMMDD>_worktrees/`, leave it unset and let the orchestrator pass a worktree path); `color` is one of red, blue, green, yellow, purple, orange, pink, cyan |
| `hooks`, `mcpServers`, `permissionMode`, `initialPrompt` | Not in plugin agents | Ignored when the agent loads from a plugin; ship hooks in `hooks/hooks.json` and servers in `.mcp.json` |

No per-agent thinking field exists; subagents inherit the session's thinking configuration, and on current models effort is the main control of how much the model reasons.

## Procedure
1. **Frame the role.** What it owns, decides, and never does; which neighbours receive its hand-offs. Search existing descriptions for the same trigger words and resolve any overlap first.
2. **Location and identity.** Priority, highest first: managed, `--agents`, project `.claude/agents/`, user `~/.claude/agents/`, plugin `agents/`. A same-named agent higher up shadows yours. Name the file after the agent.
3. **Description for the delegator.** Pattern: `<Role>. Use proactively <when, with the nouns a request contains>… <what it produces>. <What it does not do.>` One paragraph; concrete artefacts; negative boundaries that route neighbouring requests away. Keep it short: Claude Code warns when all agents' descriptions together pass 15,000 tokens.
4. **Tools by tier.**

   | Tier | Tools | For |
   |---|---|---|
   | Review | Read, Grep, Glob, Skill, SendMessage | Reviewers and auditors |
   | Document | Review + Write, Edit | Plans, specifications, records |
   | Research | Document + WebFetch, WebSearch | Work that verifies facts live |
   | Inspect | Document + Bash, read-only by instruction | Command evidence without changes |
   | Implement | Inspect + web; Bash for builds and tests in the working tree | Engineers |

   Leave out `Agent` unless the role must delegate; keep `Skill` whenever the body has a Skillset table.
5. **Model and effort** (guidance, not thresholds).

   | Work | Alias | Effort |
   |---|---|---|
   | Judgement under ambiguity: architecture, security, verdicts, platform design | `opus` | `high` |
   | Scoped implementation and analysis | `sonnet` | `high` where verification matters, else `medium` |
   | Mechanical lookups, link checks, file collection | `haiku` | `low` or `medium` |

   The documentation recommends `high` where verification matters or edge cases are likely and warns that `max` is prone to overthinking; test `xhigh` and `max` before adopting them widely. Aliases resolve per provider, and with a family alias a subagent runs on the parent's version when the parent is in the same family.
6. **Reasoning.** Steer it in the body: a `## Reasoning` section that names what the role reasons about and one concrete habit, such as "trace one failure path before recommending".
7. **Skills.** Preload one small shared skill (shared principles, ideally under 150 lines). List every other skill in a Skillset table with its fully qualified name (`plugin:skill`) and load it on demand; a bare name can resolve to a bundled skill or another plugin's skill.
8. **Memory.** `project` by default, shared through version control; `local` when knowledge must stay uncommitted; `user` only for learnings that hold across projects. The body says what to store (what the repository does not show) and what never to store.
9. **Body.** Sections in the repository's order or the template's. Second person, imperative; boundaries as "never" with exact commands wherever Bash is granted; flags to other roles go through the orchestrator.
10. **Validate.** Static checks and `claude plugin validate <dir>` (`agent-evaluation`); run `claude --debug` and search the log for `does not recognize or apply` to catch misspelled fields (v2.1.296 or later). Propose a load-and-model probe for the orchestrator to approve.

## Output
The agent file, plus a design note:

| Field | Value | Reason |
|---|---|---|

Then: the overlap check against existing descriptions, validation commands and results, and the probe proposed with its expected result.

## Quality checklist
- [ ] The description names triggers, outputs, and exclusions, and no other agent's description claims the same request.
- [ ] `tools` is an explicit allowlist at the lowest tier that does the job, and includes `Skill` when a Skillset table exists.
- [ ] `model` is a family alias or `inherit`, `effort` is set, and no unknown or location-ignored field is present.
- [ ] One small shared skill is preloaded; every other skill is fully qualified in the Skillset table and exists.
- [ ] The body has every required section, states its Bash scope, and says what memory must never hold.
- [ ] Static checks and `claude plugin validate` pass; a probe is proposed.

## Pitfalls
- Granting Bash "read-only" in prose and treating it as enforced.
- Preloading several large skills; every start of the agent pays for them in context.
- A description that lists skills instead of the requests that should reach the agent.

## Sources
Verified 2026-11-28 against Claude Code 2.1.332: https://code.claude.com/docs/en/sub-agents, https://code.claude.com/docs/en/model-config, https://code.claude.com/docs/en/skills, https://code.claude.com/docs/en/best-practices.
