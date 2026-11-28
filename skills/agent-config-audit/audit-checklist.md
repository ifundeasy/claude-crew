# Configuration audit checklist

## Instruction files (CLAUDE.md, CLAUDE.local.md, AGENTS.md)
- Under 200 lines per file (documented target); every line is something Claude cannot derive from the code: exact build, test, and lint commands; misleading places; decisions not in the repository; corrections given twice.
- No multi-step procedure (move to a skill) and no rule for one file type or directory (move to a path-scoped rule).
- Instructions are concrete and checkable ("Run `npm test` before committing"), not vague ("test your changes").
- No contradiction with another instruction file, a rule, a skill, an agent body, or the shared principles. Grep imperatives (`never`, `always`, `must`, `do not`) per topic: commits, pushes, secrets, file locations, language, reporting, memory.
- Every referenced path exists and every command runs in this repository.
- `CLAUDE.md` and `AGENTS.md` both present: confirm which one loads by default and whether the CLAUDE.md imports `@AGENTS.md`; a sentence telling Claude to "read AGENTS.md" is not an import.
- `CLAUDE.local.md` present in a repository that relies on `AGENTS.md`: it stops AGENTS.md loading for that person unless the setting reads both.
- No secrets, internal hostnames that should not leave the team, or personal data.
- A `CLAUDE.md` at a plugin root is not loaded; instructions for a plugin go in a skill.

## Rules (`.claude/rules/`, `~/.claude/rules/`)
- One topic per file with a descriptive name.
- `paths` is the only frontmatter field read; other fields are ignored silently.
- Frontmatter parses (a parse failure loads the rule everywhere); globs match real files; brace patterns stay within the expansion budget.
- User and project rules do not contradict; both load and neither overrides.

## Settings and permissions
| Check | Why |
|---|---|
| `permissions.deny` or `ask` covers destructive commands in the committed layer (force push, history rewrite, recursive delete, volume deletion, infrastructure apply) | Personal layers differ per person |
| No `Bash`, `Bash(*)`, or runner wildcards (`npx *`, `docker exec *`, `devbox run *`, `mise exec *`) in allow | Runners execute whatever follows |
| `Bash(find *)`, `Bash(watch *)` style allows | Some forms still prompt; they look broader than they are |
| Personal allows that duplicate committed ones | Promote to the committed file or drop |
| Personal allows that widen committed intent | Deny still wins, but the gap shows unwritten practice |
| `defaultMode` of `auto` or `bypassPermissions` in a project file | Ignored there; set in user or managed settings or by flag |
| `env` keys: names only | Values may be secrets; telemetry export variables are ignored from project files |
| `enabledPlugins` and `extraKnownMarketplaces` | Every plugin and marketplace is known and intended |
| MCP configuration | No inline tokens; servers are known; secrets come from the environment or a helper |

## Hooks
| Check | Expected for a guard |
|---|---|
| Script path exists and is executable | A missing script is a non-blocking error: the action proceeds |
| Deny signal | Exit 2, or exit 0 with a JSON deny; exit 1 is non-blocking |
| Crash and timeout | `onFailure: "block"` (Claude Code 2.1.295 or later) where the block must hold |
| Timeout value | Short enough not to stall every tool call; long enough not to time out under load |
| Decision printed before any background work, background output redirected | Late or captured output is not honoured |
| Matcher covers every tool that reaches the resource (Bash, Edit, Write, MCP tools) | Guards on Bash alone miss file tools |
| Same hook under Cursor or Copilot CLI | Their failure rules differ; a hook that relies on exit 1 being harmless can block there |
| Local test with sample JSON: allowed, blocked, malformed | Behaviour shown, not assumed |

## Cross-repository conventions
- List each shared convention (instruction text, rule, hook, agent, skill) with its source of truth.
- Diff copies after normalising whitespace; report every drifted copy with the lines that differ.
- Prefer one source imported or symlinked over copies; record the choice with `decision-record` when teams share it.
