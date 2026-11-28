# CLI capability snapshot

Snapshot taken 2026-11-28 from each vendor's live documentation. CLIs change monthly: re-verify every row you rely on, for the installed version, before stating support. "Not documented" means not found in the pages checked, not proven absent.

## Contents
- Instructions and skills
- Subagents
- Hooks and permissions
- Sources

## Instructions and skills
| CLI | Instruction files | Skill locations (project; user) |
|---|---|---|
| Claude Code | `CLAUDE.md` hierarchy, `CLAUDE.local.md`, `.claude/rules/`; `AGENTS.md` only when no CLAUDE file exists at or above the working directory (v2.1.277 or later) | `.claude/skills/`; `~/.claude/skills/`; plugin `skills/`. Does not read `.agents/` |
| Codex CLI | `AGENTS.override.md` or `AGENTS.md` per directory, root down, plus `~/.codex/AGENTS.md`; combined limit `project_doc_max_bytes` (default 32 KiB); configurable fallback names | `.agents/skills` from the working directory up to the repository root; `$HOME/.agents/skills`; `/etc/codex/skills` |
| Gemini CLI | `GEMINI.md` hierarchy; `context.fileName` can list `AGENTS.md` | `.gemini/skills/` or the `.agents/skills/` alias (alias wins); `~/.gemini/skills/` or `~/.agents/skills/`; workspace skills load only in trusted folders |
| GitHub Copilot CLI | Merges `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md`, `.claude/rules/**/*.md` (Git root and working directory) | `.github/skills/`, `.agents/skills/`, `.claude/skills/`; `~/.copilot/skills/`, `~/.agents/skills/` |
| Cursor | `.cursor/rules/*.mdc`; `AGENTS.md` at root and nested | `.agents/skills/`, `.cursor/skills/`, also `.claude/skills/` and `.codex/skills/`; `~/.agents/skills/`, `~/.cursor/skills/`, `~/.claude/skills/`, `~/.codex/skills/` |
| OpenCode (v2) | `AGENTS.md` (global, then each directory toward the workspace), with a `CLAUDE.md` fallback | `.opencode/skills/`, also `.claude/skills/` and `.agents/skills/`; `~/.claude/skills/`, `~/.agents/skills/` |

## Subagents
| CLI | Format and location | Tool limits | Model and effort | Notes |
|---|---|---|---|---|
| Claude Code | Markdown with YAML; `.claude/agents/`, `~/.claude/agents/`, plugin `agents/` | `tools`, `disallowedTools` | `model` alias, ID, or `inherit`; `effort` | Plugin agents ignore `hooks`, `mcpServers`, `permissionMode` |
| Codex CLI | TOML; `.codex/agents/`, `~/.codex/agents/`; requires `name`, `description`, `developer_instructions` | No allowlist; feature switches such as `features.shell_tool = false` | `model`, `model_reasoning_effort` | `sandbox_mode` and `mcp_servers` in an agent file do not override the parent |
| Gemini CLI | Markdown with YAML; `.gemini/agents/`, `~/.gemini/agents/` | `tools` list with Gemini tool names and wildcards | `model`, `temperature`, `max_turns`, `timeout_mins` | Subagents cannot call other subagents; marked experimental |
| GitHub Copilot CLI | `.agent.md` or `.md`; `.github/agents/`, `.claude/agents/`, `~/.copilot/agents/` | `tools` (default all) | `model` or `models`, `reasoningEffort` | Subagents get no `AGENTS.md` or `CLAUDE.md` unless `include-custom-instructions: true` |
| Cursor | Markdown with YAML; `.cursor/agents/`, `.claude/agents/`, `~/.cursor/agents/`, `~/.claude/agents/` | No allowlist; `readonly: true` | `model`: `inherit` or a model ID | `is_background` |
| OpenCode (v2) | Markdown; `.opencode/agents/`, `~/.config/opencode/agents/` | `permissions` rules (action, resource, effect) | `model` as `provider/model` | `mode: subagent` |

## Hooks and permissions
| CLI | Hook configuration | Failure behaviour | Permissions |
|---|---|---|---|
| Claude Code | Settings `hooks`; plugin `hooks/hooks.json`; skill and agent frontmatter | Exit 2 blocks; other exits, missing scripts, and timeouts let the action proceed unless `onFailure: "block"` (v2.1.295 or later) | `permissions` allow, ask, deny; deny wins across levels |
| Codex CLI | `hooks.json` or `[hooks]` in `config.toml` (system, user, trusted project, plugin) | New or changed hooks run only after review and trust; a PreToolUse error, timeout, or malformed response can let the tool run; default timeout 600 s | `.rules` files with `prefix_rule` (experimental) |
| Gemini CLI | `hooks` in `settings.json` | Exit 2 blocks; other exit codes warn and continue; default timeout 60,000 ms; project hooks warn on first sight and when the command changes | Policy engine |
| GitHub Copilot CLI | `.github/hooks/*.json`; `hooks` in `.github/copilot/settings*.json`; also `.claude/settings.json` and `.claude/settings.local.json` | Command `preToolUse`: crash or any non-zero exit denies; timeouts always fail open; HTTP hooks fail open; default 30 s | `--allow-tool` and `--deny-tool` flags, `--allow-all` |
| Cursor | `.cursor/hooks.json`, `~/.cursor/hooks.json`; also Claude Code hooks from `.claude/settings*.json` and `~/.claude/settings.json` (setting on by default) | Exit 2 blocks; other exits proceed unless `failClosed: true` | Not checked |
| OpenCode (v2) | Plugins (code) in `.opencode/plugins/` | Not checked | `permissions` rules per agent |

## Sources
| CLI | Pages (accessed 2026-11-28) |
|---|---|
| Claude Code | https://code.claude.com/docs/en/memory, https://code.claude.com/docs/en/skills, https://code.claude.com/docs/en/sub-agents, https://code.claude.com/docs/en/hooks |
| Codex CLI | https://learn.chatgpt.com/docs/agent-configuration/agents-md, https://learn.chatgpt.com/docs/build-skills, https://learn.chatgpt.com/docs/agent-configuration/subagents, https://learn.chatgpt.com/docs/hooks, https://learn.chatgpt.com/docs/agent-configuration/rules |
| Gemini CLI | https://geminicli.com/llms.txt (sections: Agent Skills, Subagents, Hooks, Project context) |
| GitHub Copilot CLI | https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference, https://docs.github.com/en/copilot/reference/hooks-reference |
| Cursor | https://cursor.com/docs/rules, https://cursor.com/docs/skills, https://cursor.com/docs/subagents, https://cursor.com/docs/hooks, https://cursor.com/docs/reference/third-party-hooks |
| OpenCode | https://opencode.ai/docs/agents, https://opencode.ai/docs/skills, https://opencode.ai/docs/rules, https://opencode.ai/docs/plugins |
