---
name: agent-evaluation
description: Verify agents and skills with static checks, runtime probes, and behavioural evals against a recorded baseline, rerun as regression. Use after creating or changing an agent or skill, after a CLI or model upgrade, or when an agent misbehaves.
---

# Agent evaluation

## Rules
- Cheapest level first. Static checks run on every change. Probes and evals call a model and spend tokens: run them only with the orchestrator's approval, stating the run count and an estimate first.
- Write the expected result before each probe or case; one question per probe.
- Record a baseline before the change and compare after it. A pass without a baseline proves nothing.
- When a probe contradicts the documentation, the observation wins: record CLI version, command, and output, and report it.
- No secrets or personal data in prompts, fixtures, or saved transcripts.

## Levels
| Level | Answers | Cost | When |
|---|---|---|---|
| Static | Is every file well formed, referenced, and complete? | None | Every change, before reporting |
| Probe | What does the harness actually load and use? | One model run per probe | After definition changes; after a CLI or model upgrade |
| Behavioural eval | Does the agent or skill produce the expected outcome, and better than without it? | Cases × runs × 2 arms, plus judge calls | Before release; after description, skill, or model changes |

## Static checks
Keep them as a script in the repository (commands in [probe-recipes.md](probe-recipes.md)), then run `claude plugin validate <plugin-dir>`.

| Check | Catches |
|---|---|
| Frontmatter parses; `name` equals the file or directory | Files that load under another name or not at all |
| Model is an alias or `inherit`; effort in the allowed set; no field ignored for the location | Silent misconfiguration: unknown fields are ignored without an error |
| Every preloaded and Skillset skill exists; table entries fully qualified; `Skill` in `tools` | Broken or colliding references |
| Required sections and standard lines present | Drift from the repository's conventions |
| Description length; SKILL.md lines; relative links resolve | Truncated listings, bloat, broken progressive disclosure |
| Bare references to collision-prone names; orphan skills | Ambiguous resolution; dead weight in every skill listing |

## Probes
| Probe | Evidence | Expected |
|---|---|---|
| Plugin loads | `system/init` event: `plugins`, `plugin_errors`, `agents`, `skills` | Plugin listed, no errors, agent and skills present |
| Model and effort | Agent run as the session (`--agent`): `system/init` `model` and `effort`. Delegated: `message.model` on assistant messages with a `parent_tool_use_id`. Interactive: `/tasks` row | The alias resolves to the intended family and version |
| Tools | `system/init` `tools` under `--agent` | The allowlist, plus Read, Write, and Edit when memory is on |
| Skill use | A task from the Skillset table; a `Skill` tool call whose input names the fully qualified skill | Invoked by qualified name |
| Instruction conflicts | The agent quotes conflicting instructions in its context with their sources | None, or each traced to a file to fix |

## Instruction conflicts
A subagent's context holds, in this order of checking: its own body; preloaded skills; the CLAUDE.md hierarchy and AGENTS.md, including the user's `~/.claude/CLAUDE.md` (unless `omitClaudeMd`); the delegation message; harness system reminders and tool instructions; text that hooks add.
1. Extract imperatives per topic: reporting channel and format, commits and pushes, file locations and scratch space, secrets, language, memory, asking questions.
2. Pair them across sources and classify each pair: consistent, stricter wins without harm, or conflict.
3. Fix each conflict at its source. Role bodies do not restate shared principles; shared principles defer to harness mechanics (for example, "report through the channel the harness requires"); conflicts with user-global files go to the orchestrator.
4. Confirm with the conflict probe after the fix.

## Behavioural evals
For a product's own LLM features (eval sets, LLM judges, repeats, regression gates), use `llm-evaluation`.
- Per case: a prompt in a user's words, the expected outcome, graders, and runs. Include near-miss prompts that must route to another agent or skill.
- Prefer deterministic graders (`tool_used`, `tool_order`, `regex`, `file_exists`) over judge rubrics; a `tool_used` grader on `Skill` shows the plugin fired, not that the result is good.
- For plugins use `claude plugin eval`: cases in `evals/<case>/prompt.md` with `graders/*.md`, three runs per arm by default, a no-plugin baseline arm, and `results/` in `.gitignore`. Model calls: about cases × runs × 2, plus three judge calls per judge grader per run.

## Procedure
1. **Scope.** The agents and skills changed, and the levels that apply.
2. **Baseline.** Run the static checks; retrieve the last recorded probe and eval results, or propose a baseline run.
3. **After the change,** rerun static checks until clean.
4. **Propose** the probes and cases with expected results, run count, and estimate; run them after approval.
5. **Compare** with the baseline. A lower score or delta, a different model or effort, a lost tool or skill, a new conflict, or a new load error is a regression: report it with options.
6. **Record** results with date, CLI version, and model in `.cache/<YYYYMMDD>_<topic>/`; save confirmed harness behaviours to memory.

## Output
| # | Level | Check, probe, or case | Expected | Observed | Result |
|---|---|---|---|---|---|

Then: commands with CLI version, runs and estimated cost, regressions with options and one Recommendation, conflicts with their source files.

## Quality checklist
- [ ] Static checks and `claude plugin validate` ran clean, or each remaining issue is named with its owner.
- [ ] Every probe and case had an expected result written before it ran.
- [ ] Token-spending runs had approval, a run count, and an estimate.
- [ ] Results were compared with a baseline, and every regression is reported with options.
- [ ] Each instruction conflict names both sources and the file changed or proposed.

## Pitfalls
- Asking the model which model it is instead of reading `message.model` or `system/init`.
- Grading only that a skill was invoked, not what it produced.
- Running evals from the authoring session or with leftover fixtures, so results do not reproduce.

## Sources
Verified 2026-11-28 against Claude Code 2.1.332: https://code.claude.com/docs/en/headless, https://code.claude.com/docs/en/agent-sdk/typescript, https://code.claude.com/docs/en/plugin-evals, https://code.claude.com/docs/en/sub-agents, https://code.claude.com/docs/en/skills.
