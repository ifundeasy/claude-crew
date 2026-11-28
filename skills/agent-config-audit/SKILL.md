---
name: agent-config-audit
description: Audit coding-agent configuration read-only — CLAUDE.md and rules bloat and conflicts, settings permission drift, hooks, and bypassable deny rules — with fixes. Use before changing agent config, after an agent ignored a rule, or periodically.
---

# Claude config audit

## Rules
- Read-only. Fixes in the working tree are a separate change after the audit; fixes to user-global files are prepared in `.cache/<YYYYMMDD>_<topic>/` and handed over as one command that backs up the current file, plus its rollback.
- Read `env` blocks, MCP headers, and helper commands as key names only (`jq 'keys'`); never print a value.
- Instructions are guidance; deny rules, fail-closed hooks, the sandbox, and managed settings are enforcement. A must-hold rule that exists only as prose is a finding.
- Check behaviour against the documentation for the installed version (`claude --version`) and cite it.

## Layers and how they combine (verified 2026-11-28)
| Layer | Files | Behaviour |
|---|---|---|
| Instructions | managed `CLAUDE.md`, `~/.claude/CLAUDE.md`, `./CLAUDE.md` or `./.claude/CLAUDE.md`, `CLAUDE.local.md`; subdirectory files on demand | All concatenated, root first; nothing overrides; contradictions make the model pick either; `@` imports do not reduce context cost; block HTML comments are stripped |
| AGENTS.md | `AGENTS.md` per directory | By default read only when no `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` exists at or above the working directory (v2.1.277 or later); `@AGENTS.md` inside CLAUDE.md shares one file |
| Rules | `.claude/rules/**/*.md`, `~/.claude/rules/` | Without `paths`: load at start; with `paths`: load when a matching file is read or edited; `paths` is the only field read; frontmatter that fails to parse loads the rule unconditionally; user and project rules both load |
| Settings | managed > `--settings` > `.claude/settings.local.json` > `.claude/settings.json` > `~/.claude/settings.json` | Scalars: highest level wins; permission arrays merge; a deny at any level beats an allow at any level; project allow rules wait for workspace trust, deny and ask apply at once; "Yes, and don't ask again" writes allow rules to `.claude/settings.local.json` at the repository root |
| Hooks | settings files, plugin `hooks/hooks.json`, skill and agent frontmatter (ignored in plugin agents) | Merge across levels; also run inside subagents; Cursor and Copilot CLI also execute hooks from `.claude/settings*.json` with their own failure rules (`multi-cli-portability`) |
| Subagents | the instruction layers above, unless `omitClaudeMd` | Receive the CLAUDE.md hierarchy and AGENTS.md, not the main conversation |

## Severity
| Severity | Typical findings |
|---|---|
| Critical | Must-hold guard that fails open (exit 1, missing script, timeout without `onFailure: "block"`); secret value in a committed file; `bypassPermissions` or allow-all Bash in committed settings |
| High | Contradicting instructions on safety, commits, data, or secrets; allow rules matching arbitrary commands through a runner (`npx *`, `docker exec *`, `devbox run *`); destructive commands with no deny or ask rule in the committed layer |
| Medium | Instruction file over 200 lines or holding procedures; stale paths or commands; conventions duplicated and drifted across repositories; rules that never load; personal allow rules duplicating committed ones |
| Low | Vague or unverifiable wording, ordering, cosmetic issues |

## Procedure
1. **Inventory.** Every file per layer: path, layer, lines, committed or personal, last change (`git log -1 --format=%cs -- <path>`).
2. **Resolved state.** Ask the orchestrator to run `/context all`, `/permissions`, `/hooks`, and `/status` in an interactive session, and optionally `/doctor prompt-audit` (v2.1.283 or later) for outdated and conflicting instruction content. These show what actually loaded, which can differ from what the files intend.
3. **Instruction files and rules.** Apply [audit-checklist.md](audit-checklist.md): size, derivable content, procedures that belong in skills, file-type rules that belong in path rules, contradictions, and stale references (each path with `test -e`, each command with `command -v` or the task runner).
4. **Permission drift.** Extract `allow`, `ask`, `deny`, `defaultMode`, and `additionalDirectories` per layer with `jq`; build a rule-by-layer matrix; flag broad allows, personal allows that duplicate or widen committed ones (promote or drop), destructive commands without a committed deny or ask, and keys a project file cannot set.
5. **Guards.** For each hook: event, matcher, command, script present and executable, exit code on deny (2, or JSON deny on exit 0), behaviour on crash and timeout, `onFailure`, timeout. Run the script locally with sample JSON on stdin: one allowed call, one blocked call, one malformed input; no model call needed. Hooks and permissions that guard against prompt injection or tool misuse by agents and MCP servers: check against `llm-security`.
6. **Bypassable denies.** Bash deny rules match command text after wrapper stripping: `/bin/rm`, `bash -c '…'`, and `git -C . push` are not caught by `Bash(rm *)` or `Bash(git push *)`. Recommend a PreToolUse hook or the sandbox where the block must hold.
7. **Cross-repository conventions.** For the repositories in scope, compare instruction files, rules, hooks, and agent and skill copies; diff normalised text; name the source of truth and each drifted copy.
8. **Findings.** Highest severity first, each with location (`path:line` or settings key), evidence, consequence, and fix. For a user-global fix, write the finished file to `.cache/` and give one command, for example `cp ~/.claude/settings.json ~/.claude/settings.json.bak-<YYYYMMDD> && cp <prepared file> ~/.claude/settings.json`, with the rollback.

## Output
| # | Severity | Layer | Location | Finding | Consequence | Fix |
|---|---|---|---|---|---|---|

Then: the inventory, the permission matrix, hook test results, prepared user-global files with their command and rollback, and decisions needed with options and one Recommendation.

## Quality checklist
- [ ] Every layer was inventoried, including personal and user-global files read without printing secret values.
- [ ] Every guard hook was tested locally for allow, block, and malformed input, and its failure mode is stated.
- [ ] Each finding has location, evidence, consequence, severity, and a concrete fix.
- [ ] Contradictions name both sources and the one to keep.
- [ ] No file outside the working tree was changed; user-global fixes are prepared files with one command and a rollback.

## Pitfalls
- Treating a deny rule on command text as a security boundary.
- Fixing a recurring miss by adding emphasis to CLAUDE.md instead of a hook or permission rule.
- Auditing only committed files while the personal layer quietly allows what the team denies in practice.

## Sources
Verified 2026-11-28 against Claude Code 2.1.332: https://code.claude.com/docs/en/memory, https://code.claude.com/docs/en/settings, https://code.claude.com/docs/en/permissions, https://code.claude.com/docs/en/hooks, https://code.claude.com/docs/en/debug-your-config, https://code.claude.com/docs/en/best-practices.
