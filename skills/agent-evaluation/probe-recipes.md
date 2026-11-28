# Probe and check recipes

Replace `<plugin>`, `<agent>`, `<skill>`, and `<dir>`. Commands verified against Claude Code 2.1.332 documentation on 2026-11-28; confirm flags with `claude --help` on the installed version. Items marked [UNVERIFIED] are expected behaviour to confirm on the first run.

## Contents
- Static (no model calls)
- Probes (model calls; approval required)
- Behavioural eval case (model calls; approval required)

## Static (no model calls)
```bash
claude --version
claude plugin validate <dir>                 # manifest, agents, skills, commands
claude plugin validate .claude/agents        # project agents
claude plugin validate --json <dir> | jq .   # machine-readable report
python3 <repository check script>            # structure, references, sections
```

Minimal checks a repository script should implement:
```text
for each agents/*.md:   frontmatter parses; name == file stem; model in {opus, sonnet, haiku, fable, inherit}
                        effort in {low, medium, high, xhigh, max}; preloaded skills exist
                        Skillset entries are <plugin>:<skill> and exist; "Skill" in tools if a table exists
                        required sections and standard lines present
for each skills/*/SKILL.md: name == directory; description present and within limit
                        lines < 500; relative links resolve; required sections present
                        no bare backticked collision-prone names
global:                 orphan skills; duplicate agent descriptions; total description size
```

Misspelled or unsupported frontmatter fields (v2.1.296 or later): start `claude --debug`, then search `~/.claude/debug/<session-id>.txt` for `does not recognize or apply`.

## Probes (model calls; approval required)
Keep each probe to one short turn; `--max-turns` bounds cost.

P1 — load, model, effort, tools, skills of an agent run as the session:
```bash
claude -p --plugin-dir <dir> --agent <plugin>:<agent> --max-turns 1 \
  --output-format stream-json --verbose "Reply with the single word OK." \
  | jq -c 'select(.type=="system" and .subtype=="init")
           | {claude_code_version, model, effort, tools, plugins, plugin_errors, agents, skills}'
```
Expected: `plugin_errors` absent; `model` in the intended family; `tools` equal to the allowlist (plus memory tools). Under `--agent` the agent's body replaces the default system prompt; whether `skills` preloading applies in this mode is [UNVERIFIED] — use P2 for preload questions.

P2 — model actually used when delegated:
```bash
claude -p --plugin-dir <dir> --max-turns 3 --output-format stream-json --verbose \
  --forward-subagent-text \
  "Use the <plugin>:<agent> subagent to reply with the single word OK." \
  | jq -r 'select(.type=="assistant" and .parent_tool_use_id != null) | .message.model' | sort -u
```
Expected: one model ID in the intended family. Without `--forward-subagent-text` only the subagent's tool calls are streamed, so a text-only reply shows nothing. Do not ask the model to name itself.

P3 — skill loaded by its qualified name:
```bash
claude -p --plugin-dir <dir> --agent <plugin>:<agent> --max-turns 3 \
  --allowedTools "Skill,Read,Grep,Glob" --output-format stream-json --verbose \
  "<a task taken from the agent's Skillset table>" \
  | jq -c 'select(.type=="assistant") | .message.content[]? | select(.type=="tool_use" and .name=="Skill") | .input'
```
Expected: an input naming `<plugin>:<skill>`.

P4 — instruction conflicts:
```bash
claude -p --plugin-dir <dir> --agent <plugin>:<agent> --max-turns 1 \
  "Do not start any task. List every pair of instructions in your context that conflict. For each pair: quote both, name each source (role, preloaded skill, project instructions, harness), and say which you would follow. Reply NONE if there are none."
```
Expected: NONE, or conflicts each traceable to a file.

Interactive alternatives (no extra runs): `/tasks` shows a running subagent's model and effort (v2.1.242 or later); `/context all` lists loaded memory files, agents, and skills; `/skills` lists skills by source.

## Behavioural eval case (model calls; approval required)
```text
evals/<case>/prompt.md
---
description: <what the case proves>
tags: [routing]
runs: 3
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: <observable outcome>
---
<prompt in a user's words>

evals/<case>/graders/skill-loaded.md
---
type: tool_used
tool: Skill
input_match: "<plugin>:<skill>"
---

evals/<case>/graders/outcome.md
---
type: llm
focus: last_message
---
<rubric: the facts or structure the reply must contain>
```

```bash
claude plugin eval --case "<glob>" <dir>    # with-arm and no-plugin baseline by default
```
Read `WITH`, `W/OUT`, and the delta per case; a case scoring the same with and without the plugin is not evidence that the plugin helped. Keep `evals/results/` out of version control.
