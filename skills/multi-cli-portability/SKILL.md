---
name: multi-cli-portability
description: Make agent instructions, skills, subagents, and hooks work across coding CLIs — AGENTS.md and `.agents/skills`, a map of what does not port, thin per-CLI adapters. Use when a repo serves Claude Code and other CLIs, or when porting agent config.
---

# Multi-CLI portability

## Rules
- Verify each capability per CLI and per installed version, live, before claiming support; cite page and date. [cli-matrix.md](cli-matrix.md) is a dated starting point, not evidence.
- One source of truth per artefact; derive adapters from it (import, symlink, or a generation script). Never maintain hand-edited forks.
- Port meaning, not syntax: tool names, model identifiers, effort fields, and hook payloads differ per CLI.
- Enforcement does not port. The same hook file can block in one CLI and fail open in another; re-test every guard in every CLI that loads it.
- Must-hold rules live in instruction files and guards, never only in a CLI's memory feature.

## Portable layers (verified 2026-11-28)
| Artefact | Portable form | Claude Code | Elsewhere |
|---|---|---|---|
| Project instructions | `AGENTS.md` | Read only when no `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` exists at or above the working directory (default, v2.1.277 or later); otherwise `CLAUDE.md` starting with `@AGENTS.md` plus Claude-only notes | Codex, Cursor, Copilot CLI, and OpenCode read it; Gemini CLI when `context.fileName` lists it |
| Skills | `.agents/skills/[name]/SKILL.md`; frontmatter `name`, `description` (≤ 1,024 characters), `license`, `compatibility`, `metadata`, `allowed-tools` only | Does not read `.agents/`; expose each skill under `.claude/skills/` (symlinked folder) or ship it in a plugin | Codex, Gemini CLI, Cursor, Copilot CLI, and OpenCode scan `.agents/skills` |
| Subagents | None; each CLI has its own format | `.claude/agents/*.md`, plugin `agents/` | Cursor and Copilot CLI also read `.claude/agents/`; others need adapters |
| Tool limits | None | `tools` allowlist, `disallowedTools` | Gemini: tool list with its own names; Cursor: `readonly`; Codex: feature switches; OpenCode: permission rules |
| Hooks | None | Settings `hooks`, plugin `hooks/hooks.json` | Formats, events, trust, and failure rules differ; Cursor and Copilot CLI also run hooks from `.claude/settings*.json` |
| Memory | None | Auto memory; agent `memory` scopes | CLI-specific stores |

## Procedure
1. **Targets.** Which CLIs and versions the team uses, and which artefacts each must load. Record them in memory.
2. **Inventory.** Instructions, skills, subagents, hooks, permissions, MCP servers, memory practices, each with its current location.
3. **Verify capabilities** per target: fetch the CLI's documentation index (many publish `llms.txt` and Markdown pages), read the pages for the artefact, and check the installed binary's `--help`. Fill the matrix with source, date, and version; label gaps [UNVERIFIED].
4. **Decide per artefact:** portable layer, adapter, or single-CLI with a stated reason. Record a shared decision with `decision-record`.
5. **Instructions.** `AGENTS.md` is the source. Where a `CLAUDE.md` must exist, its first line is `@AGENTS.md`, followed only by Claude-specific notes. A symlink also works but breaks on Windows clones without symlink support.
6. **Skills.** Spec-compliant frontmatter (`skill-authoring`); Claude Code extensions removed or isolated in a Claude-only copy; tool names in bodies written generically ("search the files") or labelled per CLI; skills under `.agents/skills/` and exposed to Claude Code.
7. **Subagents.** Keep the role body once; generate per-CLI frontmatter from a mapping table: description, tool limits, model, effort or reasoning level, background, memory. Where a CLI lacks a field (for example a tool allowlist), state the weaker guarantee in the adapter and back it with that CLI's permission or sandbox mechanism.
8. **Hooks and permissions.** Port each guard per CLI; reproduce fail-closed behaviour with that CLI's mechanism; test allowed, blocked, malformed, and timed-out input in each CLI. Check hooks that other CLIs pick up from `.claude/settings*.json` under their rules.
9. **Runtime check,** with the orchestrator's approval: start each CLI in the repository and confirm what loaded (Claude Code: `/context all` and `/skills`; others: their equivalent).
10. **Document** the matrix and adapters in the repository and keep them next to the source of truth.

## Output
| Artefact | Source of truth | Claude Code | [CLI] | [CLI] | Evidence (URL, date, version) |
|---|---|---|---|---|---|

Then: adapters created or proposed, capabilities that do not port with the accepted gap, guard test results per CLI, and decisions needed with options and one Recommendation.

## Quality checklist
- [ ] Every claimed capability cites a page, date, and version for that CLI.
- [ ] Each artefact has one source of truth; adapters are derived, not forked.
- [ ] Portable skills use spec-only frontmatter with descriptions within 1,024 characters.
- [ ] Every guard was tested in each CLI that loads it, including failure and timeout.
- [ ] Gaps that cannot port are stated with the weaker guarantee that remains.

## Pitfalls
- Assuming Claude Code reads `.agents/skills` or that every CLI reads `CLAUDE.md`.
- Copying a Claude `tools` line into a CLI that ignores it and treating the agent as restricted.
- Reusing a hook whose exit codes mean "allow" in one CLI and "deny" in another.

## Sources
Verified 2026-11-28: https://code.claude.com/docs/en/memory, https://code.claude.com/docs/en/skills, https://agentskills.io/specification, https://agentskills.io/client-implementation/adding-skills-support; per-CLI pages in [cli-matrix.md](cli-matrix.md).
