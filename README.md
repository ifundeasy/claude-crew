# claude-crew

**36 role-based agents** (senior level and above, modelled on an enterprise IT organisation), the **181 skills** they share, and a **working agreement** for Claude Code. The active session is the orchestrator: it plans, delegates to the agents, verifies their work, and asks the user only what evidence and agent discussion cannot settle, plus approvals for anything irreversible or outward-facing.

| | |
|---|---|
| Version | 0.3.6 |
| Agents | 36 in 8 categories. Opus / xhigh: 3, Opus / high: 12, Sonnet / high: 18, Sonnet / medium: 3 |
| Skills | 181, including `operating-principles` (preloaded by every agent), `orchestration` (the main-session playbook), `session-manager` (move or delete sessions), `workspace-cleanup` (free disk), `workspace-progress` (where are we), and `reverse-engineering` (re-implement, fork, or reach parity with another product) |
| Install | One prompt to Claude Code (`SETUP.md`) into a project or globally; or load the folder as a plugin |
| Language | English in every file; replies in English, or in the user's language through `CLAUDE.local.md` |
| Status | Built and verified 2026-11-29 |

If claude-crew helps you, star [the repository](https://github.com/ifundeasy/claude-crew) so others can find it, and fork it to build your own crew.

## Install
Ask Claude Code, in any session:

```text
install claude setup from https://raw.githubusercontent.com/ifundeasy/claude-crew/main/SETUP.md
```

This command never changes: `main` always means "the newest release". `SETUP.md`:
1. finds the newest release tag (`vMAJOR.MINOR.PATCH`);
2. shows the repository and commit, and asks you to confirm before running anything;
3. asks up to four questions, including how claude-crew should update itself (see [Updates](#updates));
4. shows a dry run, and applies the plan only after you agree.

Unreleased commits on `main` are never installed.

To pin a version, put a release tag or a commit SHA in the URL instead of `main`. Auto-update never moves a pin:

```text
install claude setup from https://raw.githubusercontent.com/ifundeasy/claude-crew/v0.3.0/SETUP.md
```

Requirements: `git` 2.18 or later, Python 3.8 or later (`python3` on PATH, for the permission guard and the updater), and Claude Code 2.1.295 or later.

### Scenarios
| Scenario | You choose | Result |
|---|---|---|
| a. Global | Global, then bare minimum or full with categories | `~/.claude/CLAUDE.md`, `~/.claude/settings.json`, and, for full, agents and skills in `~/.claude/agents/` and `~/.claude/skills/`. No local files, `.gitignore`, `.cache/`, or `trash/` |
| b. Project, bare minimum | Project, then bare minimum | `.claude/settings.json`, `.claude/settings.local.json`, `CLAUDE.md`, `CLAUDE.local.md`, `.gitignore` entries, `.cache/`, `trash/` |
| b. Project, full | Project, then full, then categories | The bare minimum plus the agents of the chosen categories, the skills in their Skillset tables, and the skills those reference directly (for example 64 skills for `agent-platform`, 123 for `security`, 181 for all) |
| b. Project, global already installed | Project, then bare minimum (`SETUP.md` recommends it when the global profile is full) | The project files of the bare minimum; agents and skills come from the global install. Choose full only for categories the global install lacks, or when teammates who clone the repository without a global install should get the agents |
| Existing setup | Combine (recommended) or replace | Combine merges and keeps your values. Replace swaps the configuration and keeps agent memory, `CLAUDE.local.md`, `settings.local.json`, auto memory, and your own agents |
| Update | Automatic by default (see Updates), or run the same prompt again; it installs the newest release | Detected from `.claude/.claude-crew.json`; `SETUP.md` shows the previous profile, categories, and agent-teams choice and offers to keep them; saved limits are reused; files you edited are kept unless you choose otherwise |

Categories (`python3 install/install.py --list-categories`):

| Id | Category | Agents |
|---|---|---|
| `leadership` | Leadership and architecture | 4 |
| `product` | Product and design | 2 |
| `business` | Business, data, and knowledge, including FinOps (`finops-analyst`) | 6 |
| `engineering` | Software engineering | 5 |
| `infrastructure` | Infrastructure and operations, including cloud cost optimisation | 5 |
| `security` | Security | 9 |
| `governance` | Governance, quality, and legal | 4 |
| `agent-platform` | Agent platform | 1 |

Same names resolve differently for agents and skills (Claude Code docs, checked 2026-11-28):

| Kind | Wins | Loses |
|---|---|---|
| Agents | Project `.claude/agents/` | User `~/.claude/agents/`, then plugin |
| Skills | User `~/.claude/skills/` | Project `.claude/skills/` |

Plugin agents and skills are scoped (`agent-crew:`), so they never collide with bare names.

### What the installer guarantees
- **Dry run first**: `--dry-run` prints every file it would create, update, or remove, and changes nothing.
- **Backup before write**: every changed or removed file is stored first in `backup.zip` inside `trash/<YYYYMMDD-HHMMSS+HHMM>-claude-backup/` (project) or `~/.claude/backups/claude-crew-<YYYYMMDD-HHMMSS+HHMM>/` (global), in local time with its UTC offset. `MANIFEST.json` records file modes, symlinks, and the hash of every file as written, and the folder holds nothing Claude Code could load.
- **Rollback**: a failed write rolls back automatically (exit code 6). One command restores a backup: `python3 install/install.py --restore <backup folder>` (add `--dry-run` to preview it). A restore never discards a file:
  - a file you changed since the install is first saved into `pre-restore-<n>.zip`;
  - installed files still as written move into `parked-<n>.zip`;
  - installed files you changed, such as `settings.local.json`, stay in place.
- **Managed blocks**: in `CLAUDE.md`, `CLAUDE.local.md`, and `.gitignore`, the installer owns only the text between its `claude-crew` markers. Everything outside them is yours. If you edit inside a block, the installer keeps your version and reports a conflict (`--on-conflict replace` overwrites it); unbalanced markers stop the run with exit code 5.
- **State is never replaced**: `.claude/agent-memory*/`, `CLAUDE.local.md` text, `.claude/settings.local.json`, auto memory in `~/.claude/projects/`, credentials, sessions, and plugins.
- **Idempotent**: a second run with the same choices changes nothing.
- **One run at a time**: a lock file `<.claude>/.claude-crew.lock` stops a second run (exit code 3).
- **Symlinks kept**: a linked `CLAUDE.md` or `settings.json` is updated through the link; a dangling link stops the run.
- **Line endings and BOM kept**: CRLF files stay CRLF; a BOM stays.
- **Machine limits**: the installer measures CPU cores and RAM, within the process's CPU affinity and cgroup v2 limits so a container's quota counts, and writes the caps into `CLAUDE.md` and `env.CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` (subagents = 20, Claude Code's own default, whatever the machine: subagents run inside Claude Code and cost tokens, not local CPU or RAM; heavy jobs = max(1, min(cores ÷ 2, (RAM GB − 4) ÷ 2)), leaving half the CPU and 4 GB of RAM to the user). Heavy jobs assume about 2 GB each. When you ask for N agents, the working agreement spawns all N, in waves above the cap. Override with `--max-agents N` and `--max-heavy-jobs N`. In combine mode, a `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` you already set wins: `CLAUDE.md` shows it and the manifest saves it as your override.
- **Integrity**: files are checked against `SHA256SUMS` before anything is planned, and every file under `agents/`, `skills/`, `templates/`, `install/`, and `.claude-plugin/` must be listed there (`__pycache__` and `.pyc` excepted).

### Manual use
```bash
python3 install/install.py --list-categories
python3 install/install.py --scope project --target . --profile full --categories engineering,security --dry-run
python3 install/install.py --scope project --target . --profile full --categories engineering,security
python3 install/install.py --scope global --profile minimal --mode combine
python3 install/install.py --restore trash/<stamp>-claude-backup
```
Flags:
- `--mode auto|fresh|replace|combine` (default `auto`).
- `--on-conflict keep|replace`, for agent or skill files, or managed blocks, that you changed.
- `--agent-teams` / `--no-agent-teams`, remembered on later runs.
- `--auto-update auto|notify|off`, how claude-crew updates itself; omit it to keep the current policy (off when none was chosen).
- `--permissions strict|ask|yolo`, the permission mode crew-guard enforces; omit it to keep the current mode (none at all means strict).
- `--max-agents N|auto` and `--max-heavy-jobs N|auto`, which override the default agent cap (20) and the measured heavy-job limit; overrides are remembered and `auto` clears them.
- `--dry-run`, also with `--restore`.
- `--json`.

Exit codes:
- 0: done.
- 2: usage error.
- 3: an existing setup needs `--mode`, or another run holds the lock.
- 4: integrity failure in the source.
- 5: a file the installer must read is invalid, including broken `claude-crew` markers or a dangling symlink.
- 6: a file operation failed; the output says whether the changes were rolled back.
- 130: interrupted, after an automatic rollback.

### Use as a plugin
```bash
claude --plugin-dir /path/to/claude-crew        # load the plugin for one session
claude plugin validate /path/to/claude-crew     # manifest and component validation
```
As a plugin, agents and skills are scoped: `@agent-agent-crew:tech-lead`, `/agent-crew:risk-assessment`. The installer instead copies them under their bare names. The plugin is named `agent-crew`, not `claude-crew`, because Claude Code reserves plugin names that start with `claude-` for Anthropic's own plugins (`claude plugin validate`, 2026-11-28).

## Updates
claude-crew updates itself to the newest release, meaning a tag shaped `vMAJOR.MINOR.PATCH`. Unreleased `main` commits and pre-releases are never installed.

| Policy | What happens | Choose |
|---|---|---|
| `auto` (recommended) | At most once per 24 h, at session start, a detached background run installs the newest release; the next session shows a one-line result | `--auto-update auto` |
| `notify` | The next session says a release is available; you run `ccrew update` | `--auto-update notify` |
| `off` | Nothing runs; update by running the install prompt again | `--auto-update off` |

To change the policy later, run `ccrew update policy auto|notify|off`. To update now, run `ccrew update`; to only check, run `ccrew update --check`. The policy and the last result live in `<.claude>/claude-crew/update.json`, which is git-ignored in a project and kept per user. The last run's output is in `update.log` beside it.

**How an update runs**:
1. `git ls-remote` finds the newest tag.
2. The tag is cloned shallowly into `~/.cache/claude-crew/<YYYYMMDD>_<tag>`.
3. The checked-out commit must equal the tag's commit.
4. That release's installer runs in `--mode combine`, with your earlier choices.

An update never blocks or delays a session: the hook returns in milliseconds and has a 10 s limit.

**Risk.** Auto-update runs new code from the repository on your machine, unattended: the installer of the new release. These safeguards apply:

| Safeguard | What it covers |
|---|---|
| Release tags only | Work in progress on `main` never reaches you |
| Tag and commit must match | A moved or substituted ref is refused |
| `SHA256SUMS` check by the installer | A damaged or partly altered download is refused (exit code 4). The check can't prove the release itself is honest, because the checksums come from the same repository |
| Backup before write, one-command restore | Every changed file is stored first; the result line and `update.log` name the restore command |
| Your changes kept | Files you edited are not overwritten; the result line lists them |
| Single run, at most daily, no deletes | Two sessions never update at once, and the updater deletes nothing itself |

If that's not acceptable, choose `notify` or `off`, or pin a tag or commit in the install URL; a pinned install should use `off`. In a project, an update changes tracked files (`.claude/`, `CLAUDE.md`), so review it with `git diff` before you commit.

## Sessions

Claude Code stores sessions per project folder, so a session started in folder A is not listed when you resume in folder B. `sessions.py` moves sessions between project folders and deletes them; the `session-manager` skill drives it from a conversation ("move sessions a,b from X to Y", "delete session z in X").

```
ccrew sessions list    --dir <folder>            # or: python3 <config>/claude-crew/sessions.py ...
ccrew sessions delete  <id>... --from <folder> --purge   # for good: no backup, no trash; only when you ask
python3 <config>/claude-crew/sessions.py list    --dir <folder>
python3 <config>/claude-crew/sessions.py move    <id>... | --all --from <folder> --to <folder> [--map OLD=NEW ...] [--dry-run] [--json]
python3 <config>/claude-crew/sessions.py delete  <id>... --from <folder> [--dry-run] [--json]
python3 <config>/claude-crew/sessions.py restore <backup.tar.gz> [--dry-run]
```

`<config>` is `$CLAUDE_CONFIG_DIR` or `~/.claude`; a project install uses `.claude/claude-crew/sessions.py`. Folders are always required and resolved to absolute paths; the target must exist and differ from the source. Python 3.8+, standard library only.

| | Move | Delete |
|---|---|---|
| Transcript, subagent files, tool results, title | moved to the target project | moved to `<config>/trash/<stamp>/` |
| Project path in transcripts (`cwd`, `snapshot.workingDirectory`, `live_cwd`, `trackingPath`, `trackedFileBackups` keys) | rewritten, exact path prefix only (`/a/b` never touches `/a/bc`) | n/a |
| `history.jsonl`, `jobs/<id>/state.json`, `memory/.pending-context-update` | rewritten in place | lines dropped, job state trashed |
| `file-history`, `session-env`, `tasks`, `security` (keyed by id) | stay | moved to trash |

When the session's folder is a parent of the folder that really moved (a session started in `~/p` that worked in `~/p/app`), or the session worked in several folders, add `--map OLD=NEW` for each extra folder. The longest matching prefix wins: `--from ~/p --to ~/n/app --map ~/p/app=~/n/app --map ~/p/tool=~/n/tool` sends `~/p/app/x` to `~/n/app/x`, `~/p/tool` to `~/n/tool`, and anything else under `~/p` to `~/n/app`. Without `--map`, paths under `~/p/app` would become `~/n/app/app/...`. A map whose OLD is a symlink also matches the resolved path. Two file-history keys that would end up the same keep the second one unchanged, so nothing is lost; for the same reason, after a `--map` move a plain move back is not an exact inverse. The dry run marks a map that matches nothing and a map target that does not exist yet. Relative paths stored in a transcript are not rewritten.

A background session (one with `jobs/<id>/state.json`) is managed by Claude Code's daemon, which keeps its own folder for it: it can start the session again in the old folder and write that folder back into `state.json` (observed 2026-11-30). The tool prints a note for such a session; after you resume it, run `/cd <target>` in it once.

Safety:
- A live session (`sessions/<pid>.json` with a running pid) is stopped first: SIGTERM to its process, then its child processes and its background terminal host, SIGKILL after 5 s. `--dry-run` lists it as `stop` and stops nothing.
- A process is signalled only when its identity is proven: the Linux `/proc` start time equals the recorded `procStart`, the pid namespace (`pidDomain`) is the same, and every signal re-checks the start time, so a reused pid is never hit. A live session that cannot be proven (macOS, Windows, no `procStart`, another pid namespace) is refused as before (exit 3; `--all` skips it): close it first.
- The session running the command (`$CLAUDE_CODE_SESSION_ID`, or a session whose process is an ancestor of the command) is never stopped: exit 3; `--all` skips it.
- Before any change, every file the command touches goes into `<config>/backups/sessions-<YYYYMMDD-HHMMSS+HHMM>.tar.gz`, and the restore command is printed. A failed step is rolled back from that backup (exit 5).
- Nothing is removed: deletes go to the trash. Writes are atomic. `--dry-run` prints the exact plan and writes nothing. Repeating a finished command is a no-op.
- Exit codes: 0 ok, 2 usage, 3 refused (the session running the command, a live session that did not stop or cannot be verified, already in the target), 4 not found, 5 I/O error.

Restore with `python3 <config>/claude-crew/sessions.py restore <backup>`: it puts the backed-up files back and moves what the operation created to the trash; the restore itself writes a backup, so it can be undone.

To move the session you are in, use Claude Code's built-in `/cd <path>` in it; the tool does not stop the session that runs it.

## Agent watchdog

The orchestrator treats every agent as suspect until it shows progress. `agent_watch.py` (next to the guard) reads the end of each subagent transcript of the current session and flags an agent that has not finished when it:

| Verdict | Trigger |
|---|---|
| stalled | no output for 15 minutes or more (`--stall-min`); a foreground tool call times out after 10, so this is never normal progress |
| erroring | its last model turn was an API error, or its last 5 tool results were errors |
| looping | the same tool call 4 times in a row |

```
python3 <config>/claude-crew/agent_watch.py status [--json]      # running agents, suspects (exit 3 when any)
python3 <config>/claude-crew/agent_watch.py wait                 # in the background: exits 3 on a suspect, 0 when none runs
python3 <config>/claude-crew/agent_watch.py ack <id>... | --all  # handled: not reported again until it writes again
```

The installer registers a PostToolUse hook on the Agent tool. When an agent was launched in the background and no watcher runs for the session, the hook tells the orchestrator to start `wait` in the background; the harness wakes the orchestrator when `wait` exits. The `orchestration` skill (Watchdog) and the working agreement say what to do then: diagnose at once, mitigate (answer or nudge the agent, kill its hung command, stop and re-brief it, split its work, or take the step over), ack, restart the watcher, and tell the user. One watcher runs per session (an `flock` held for its whole life); state lives in `~/.cache/claude-crew/agent-watch/` (mode 0700, a symlink there is refused, files are replaced and never written through a link). Every field the report quotes from a transcript is shortened, stripped of control and format characters, and quoted as data. Polling the agent's own background job is never counted as looping, and a repeated call counts only when its result repeats too. The hook never blocks a tool call, and the guard classifies `agent_watch.py` as read in every mode, but only the copy in the real runtime folder.

## Cleanup

`cleanup.py` (next to the guard; also `ccrew cleanup`) frees disk from what builds, tests, agents, and containers leave behind. It prints a plan and changes nothing without `--apply`; the `workspace-cleanup` skill drives it from a conversation ("cleanup", "free disk").

```
ccrew cleanup [--only worktrees,branches,build,cache,lang,docker] [--json]   # dry run
ccrew cleanup --apply                                                        # act on the default plan
ccrew cleanup --apply --deps --unused-images --remove-volume <name>          # opt-ins: ask first
```

| Section | Removed by default | Kept and reported |
|---|---|---|
| worktrees | Merged into the default branch (or the same tree: squash merge), clean, unlocked, not in use, untouched for a day, inside the project, with its branch; entries whose folder is gone, with their merged branch | Locked, in use, unmerged, uncommitted, holding ignored files that are not build output (a local `.env`), touched within a day, outside the project; a worktree outside `.cache/<YYYYMMDD>_worktrees/` is flagged |
| branches | Local branches merged into the default branch | Protected names (`main`, `master`, `develop`, `release/*`, ...), checked-out and unmerged branches, every remote branch |
| build | `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `*.egg-info`, `.next`, `.turbo`, coverage files, Go test binaries; `dist/`, `build/`, `target/`, `coverage/`, and Go binaries only when git ignores them | Tracked files, nested repositories, symlinks; virtual environments and `node_modules` only with `--deps` |
| cache | `.cache/` entries untouched for 7 days (`--keep-days`), empty folders; entries untouched for a day and not named `<YYYYMMDD>_<topic>` are moved into that layout | Entries a project file names (tracked or untracked files, `CLAUDE.md`, `CLAUDE.local.md`, `.claude/` instructions), globs in `.cache/KEEP`, entries in use (Linux), holding worktrees, named like a credential or backup, or holding such a file, a mount point, or a git clone (a repository with a remote: reported, removed by hand) |
| lang | Go build cache above 5 GiB (`--go-cache-limit`) when no Go build runs, golangci-lint cache, `uv cache prune`, `pip cache purge`, `pnpm store prune`; each runs from the filesystem root with its cache folder passed and printed, so no project config redirects it | Go module cache (only with `--deps`); npm cache (reported); a uv folder without `CACHEDIR.TAG` |
| docker | On local engines: dangling images (`docker image prune -f`), tags older than a repository's newest 2 (`--keep-tags`) and than a day, exited testcontainers, anonymous volumes, compose networks, build cache unused for 24 h | Images a container uses or this project's files pin, named volumes (data), hand-made networks, stopped containers; other unused images unless `--unused-images`; remote engines unless named with `--context` |

Safety: the project sections refuse the filesystem root and the home folder, and skip `build` and `cache` in a folder with no git repository and no project file. Every path is reached again right before it is removed or moved, one folder at a time without following a symlink (Python 3.11+; older versions re-check the resolved path). Worktree and branch removals re-check everything first, with full `refs/heads/` names so a tag cannot stand in for a branch. Git runs without optional locks, signatures, hooks, or fsmonitor, with the repository's own filter drivers disarmed (a worktree whose drivers cannot be disarmed is kept); no git runs inside a clone in `.cache/`. A glob that could expand to `--apply` is classified as destroy. A busy tool is named by program and pid only, never its command line, and every printed name is escaped. Removal is final: only regenerable output and unclaimed scratch qualify, so nothing goes to trash. Docker is machine-wide but local by default: each local engine once, a remote one only with `--context NAME`. Exit codes: 0 ok, 2 usage or an unsafe folder, 5 an action failed (the others still ran).

## Progress

`progress.py` (next to the guard; also `ccrew progress`) answers "where are we?" from the project's plan files and the default branch's history. It is read-only: it writes nothing, fetches nothing, and runs git with `--no-optional-locks`. The `workspace-progress` skill drives it from a conversation ("progress?", "sudah sampai mana?") and adds the running agents and the decisions that wait on you.

```
ccrew progress [--json]                 # milestones and programs, bars, estimates, what is in flight
ccrew progress M2                       # one node: its programs, or its open tasks when its children are tasks
ccrew progress --plan docs/roadmap.md   # read these files instead of the usual places (repeatable)
```

Output (text; `--json` has the same data):

```text
Plan: 6 of 11 items done (54%); 1 running, 1 blocked, 2 todo, 1 unknown

Item                       Progress         Status   Estimate
-------------------------  ---------------  -------  --------------
1 finished milestone (M1)  ██████████ 100%  done     -
First release (M2)         █████░░░░░ 50%   running  est 2026-12-23
  └ Storage (M2.P1)        ██████░░░░ 66%   running  est 2026-12-14
  └ Reports (M2.P2)        ░░░░░░░░░░ 0%    todo     est 2026-12-23
Scale (M3)                 ░░░░░░░░░░ 0%    todo     est 2026-12-28
```

Below the table it lists what runs and what is blocked, what is in flight, the plan out of date, unknown statuses, and the estimate basis.

| Part | How it works |
|---|---|
| Plan files | Markdown under `plan/`, `plans/`, `.plan/`, `docs/plan/`, `docs/plans/` (two levels), plus `ROADMAP.md` and `PLAN.md` at the root. Nothing outside the project folder is read: symlinks are not followed and a symlinked parent is skipped, `--plan` included. Without `--dir` it uses the top of the git repository you are in. Table outer pipes are optional |
| Work items | Rows of tables with a `Status` column whose first cell is an ID: letter-prefixed numbers joined by dots (`M1`, `M1.P2`, `M1.P2.E3.T4`). The ID prefix is the hierarchy; a missing parent row is made from its children. Optional columns: Owner, Estimate, Due or Target, Done (a date) |
| Statuses | Case-insensitive prefixes, English and Indonesian: done (selesai, a lone ✅), running (in progress, wip, berjalan, proses), review (ready for review), blocked (waiting, menunggu, a lone ⛔), deferred (on hold, ditunda), todo (planned, belum); superseded, abandoned, cancelled, dropped rows are not counted; anything else is listed as unknown |
| Roll-up | Progress of a node = done leaves / counted leaves under it. A row with no child rows is a leaf |
| Git cross-check | A commit subject on the default branch that cites a task ID (exact upper-case token, or a range such as `M1.P2.E3.T4-T6`) marks it landed. Commits mark tasks, not milestones: only IDs at depth 2 or deeper can land, so "draft the M3 plan" does not finish M3; a `Revert "..."` subject undoes the next older citation of that task (a revert of a revert cites it again), and a commit dated outside 1970-9999 still lands its task, without a date. A task landed but not done in the plan counts as done and is listed as "plan out of date". Other branches never count |
| Pace and estimate | Items landed per working day over the last 14 days (dated by the Done column, else the first citing commit). Work is taken to go in plan order, so estimates accumulate: a row finishes when the open items of everything before it plus its own are done at the pace (a milestone ends with its last open program; finished rows have none), in working days from today, labelled as an estimate with its basis; none when fewer than 3 items landed; blocked and deferred items stay in the queue |
| In flight | Commits not pushed on the default branch, linked worktrees (paths relative; those outside `.cache/<YYYYMMDD>_worktrees/` flagged), local branches not merged into the default branch |

Exit codes: 0 ok, 2 usage (or an unknown ID), 3 no plan found (the expected layout is printed). The guard classifies every form as read.

## Permission modes
crew-guard is a PreToolUse hook that the installer registers. It decides every tool call from one mode. You pick the mode at install time and can switch it at any time with `ccrew`. strict and ask only ever block or ask; they never approve anything. Whatever they don't block follows Claude Code's own rules (your default mode and prompts), so a command the guard misreads is never auto-approved. Only yolo approves. In strict, nothing that might be dangerous runs without your decision: what the guard recognises as dangerous is blocked, and what it cannot classify is asked about whenever Claude Code itself would not ask.

| Class | Examples | strict (default) | ask | yolo |
|---|---|---|---|---|
| read | `kubectl get`, `gcloud … list`, `aws … describe-*`, `git status`, `cat README.md` | Claude Code's normal rules | normal rules | runs |
| change | `kubectl apply`, `gcloud … create`, `aws … put-*`, `git push`, `terraform apply`, `vault kv put`, `npm publish` | blocked | asks you | runs |
| destroy | `kubectl delete`, `aws s3 rm`, `terraform destroy`, `git push --force`, `git reset --hard`, `rm`, `docker system prune` | blocked | asks you | runs |
| secret | `cat .env`, `op read`, `vault kv get`, `gcloud secrets versions access`, `aws secretsmanager get-secret-value`, `printenv`, `export` | blocked | blocked | runs |
| everything else | file edits, `npm test`, `python3 script.py`, CLIs outside the catalog | asks you when your Claude Code mode wouldn't (bypassPermissions, acceptEdits, auto, dontAsk); otherwise Claude Code's normal prompts | the same | runs |

```text
ccrew mode                       # the mode in effect here, and the file it comes from
ccrew mode ask --local           # this project only (.claude/claude-crew.local.json, git-ignored)
ccrew mode yolo --global         # every project without a local mode
ccrew status                     # mode, where the guard is registered, CLIs found
ccrew detect                     # catalog CLIs on this machine's PATH
ccrew doctor                     # end-to-end check of the guard; exit 1 on a problem
```

Inside Claude Code, type `! ccrew mode ask --local`. The new mode applies from the next tool call, even in sessions that are already running. If `ccrew` isn't on your PATH, run `python3 ~/.claude/claude-crew/ccrew.py`, or `.claude/claude-crew/ccrew.py` in a project install.

- **Where the mode comes from**:
  1. the nearest `.claude/claude-crew.local.json`, searching upward from the project folder;
  2. otherwise `~/.claude/claude-crew/mode.json`;
  3. otherwise strict.

  A local mode beats the global one whether it is stricter or looser. An unreadable mode file means strict, never the looser mode from the next file.
- **CLIs covered**: 55 catalog groups and 264 program names:
  - shell core, git, gh, glab;
  - gcloud, gsutil, bq, aws, az, doctl;
  - kubectl, oc, helm, kustomize;
  - terraform, tofu, terragrunt, pulumi;
  - vault, op (1Password), sops;
  - docker, podman, compose;
  - psql, mysql, sqlite3, mongosh, redis-cli;
  - package publishing;
  - Firebase, Vercel, Netlify, Fly, Wrangler, Supabase, Stripe, Heroku;
  - ssh, scp, rsync, curl, wget, claude.

  The catalog applies whether or not a CLI is installed. `ccrew detect` and the install preview list the ones on your PATH.
- **How a command is read**:
  - Compound commands (`&&`, `;`, pipes), `$(…)`, `sh -c`, `xargs`, `find -exec`, heredocs, and wrappers (`sudo`, `env`, `timeout`, `nice`) are taken apart.
  - Flags before the verb count (`kubectl -n prod delete`).
  - `--help`, and a `--dry-run` that really is dry, make a command a read.
  - The most dangerous part decides. A command the guard can't parse counts as destroy.
  - A variable it can't resolve, in a cloud or cluster CLI, counts as change, so in strict `kubectl get pods -n $NS` is blocked. Write the value literally, or set it earlier in the same command (`NS=prod; kubectl get pods -n $NS`). SQL that the guard can't see (a file, a pipe, an interactive prompt) counts as destroy.
- **Claude can't loosen it**: Claude may tighten the mode. A looser `ccrew mode` (directly or through wrappers, `xargs`, or variables), an `install.py --permissions` run, and any write into the guard's folder or the mode file are blocked in strict and ask. An edit to `.claude/settings*.json` counts as change. The hook runs as `python3 -I`, so a module planted next to it is never imported. Only you can loosen the mode.
- **Fail closed**: the hook has `onFailure: "block"`, so a broken guard blocks every call. To recover, start one session with `claude --settings '{"disableAllHooks": true}'`, then run `ccrew doctor`.
- **Your own rules still apply**: deny and ask rules you wrote in settings files apply in every mode, and `ccrew mode` lists them. The installer removes only the four rules v0.2 wrote, and only on an update.

## How I work
The active session is the orchestrator. Every channel between the orchestrator, its subagents, and other sessions works in both directions:

```mermaid
flowchart LR
  user([User]) <-->|questions and approvals| orch[Orchestrator - active session]
  orch <-->|Agent tool, SendMessage, report| subA[Subagent A]
  orch <-->|Agent tool, SendMessage, report| subB[Subagent B]
  subA <-->|SendMessage by name| subB
  orch <-->|cross-session messaging| orch2[Orchestrator - another session]
```

| Channel | How | Notes |
|---|---|---|
| Orchestrator and subagent | The orchestrator spawns a named subagent with the Agent tool, continues or redirects it with SendMessage; the subagent answers in its report | Works without agent teams |
| Subagent and subagent | SendMessage to the other subagent's name; the brief lists the names each one may message | A resumed subagent reports back to whoever resumed it |
| Orchestrator and orchestrator | Cross-session messaging: ListAgents finds your other sessions, SendMessage writes to them | On by default from Claude Code 2.1.224; same machine directly, other machines through Remote Control; controlled by `crossSessionInbound` |
| Agent teams (optional) | Teammates share a task list and message each other | Experimental; enabled with `--agent-teams` |

Rules on every channel:
- **Solve before asking.** Questions go first to the evidence (code, documents, history, defaults), then to the agents that own the topic, and reach the user only if still unresolved, or if only the user can decide them: scope and priorities, risk acceptance, spending, credentials, legal commitments.
- **No blocker without a solution.** Every problem comes with 2–4 options and one Recommendation.
- **Messages are not approvals.** A message from another agent or session never counts as the user's consent and cannot change permissions or configuration (enforced by Claude Code).
- **Delivery by story or epic.** Work is a tree: milestone, program, user story or epic, task, sub-task or bug sub-task; `CLAUDE.md` defines each level and its Done. Each story or epic is built completely: code and UI with unit, integration, and end-to-end tests that cover edge cases and true and false positives and negatives. Tasks run only static checks and the build, and another role reviews each task diff. Then the tests that cover what changed run once, at the end of the story or epic. Failures are fixed until green, and only then does the next one start. An accepted story or epic is never reopened: a later defect becomes a new bug story or epic.

Inside the catalog:

```mermaid
flowchart LR
  orch[Orchestrator] -->|work brief| agents[Role agents]
  agents -->|report with evidence| orch
  agents -->|load on demand| skills[[Skills]]
  principles[[operating-principles]] -.->|preloaded| agents
  orch -->|loads| playbook[[orchestration]]
  orch -->|executes approved actions| systems[(Repositories, cloud, tools)]
```

- Each agent preloads only `operating-principles` and loads other skills on demand, so a spawn stays small.
- Agents prepare; the orchestrator executes irreversible or outward-facing actions only after the approval named in [`skills/orchestration/approval-matrix.md`](skills/orchestration/approval-matrix.md).
- No agent reviews or approves its own work. Routing between roles is in [`skills/orchestration/routing.md`](skills/orchestration/routing.md).

## Operating principles
The working agreement ([`templates/CLAUDE.md`](templates/CLAUDE.md)) binds the orchestrator; [`skills/operating-principles/SKILL.md`](skills/operating-principles/SKILL.md) binds every agent:

| Principle | In practice |
|---|---|
| Communication | English replies: high level, short, factual, quantitative; `CLAUDE.local.md` switches to the user's language |
| Evidence over recall | Verify against the live source; cite `path:line`, command output, or URL with date; label anything unverified; never invent numbers |
| Options and one recommendation | Risks, issues, and decisions come with 2–4 options and exactly one **Recommendation**; findings carry a severity and a fix |
| Solve before asking | Evidence, then agents, then the user |
| Scope discipline | Do the assigned job completely and nothing else; prefer native mechanisms; reuse before creating |
| Safety and reversibility | Read-only by default; dry-run first; delete by moving to `trash/`; never handle secret values; outward-facing actions only after approval |
| Testing | Tests written with the code; run once at the end, only for what changed; edge cases and true and false positives and negatives |
| Efficiency | Parallel tool calls; temporary files in `.cache/<YYYYMMDD>_<topic>/` |
| Machine limits | At most the measured number of subagents and heavy jobs; heavy jobs niced and capped; end-to-end tests measure the machine and report peak CPU and RAM; the user never feels lag |
| Engineering quality | Complexity stated and never quadratic on unbounded input; no code smells; modular and reusable; libraries chosen by `dependency-evaluation`; container images pinned to version and digest |
| Formats | Diagrams always in plain Mermaid; dates `YYYY-MM-DD`; times in the device's local time zone with the offset (`2026-11-28 05:08 +07:00`), with UTC kept beside machine and evidence times; currency `12,345.67 USD` |
| Handoff and report | Goal, scope, inputs, acceptance, constraints before starting; report as Result, Details, Evidence, Open items, Files |
| Memory | Store only what the code, documents, and history do not show; no secrets or personal data |

## Reverse engineering
Re-implementing, forking, porting, or reaching parity with another product starts with the `reverse-engineering` skill, before anyone opens, observes, or estimates the reference. It is compliance process, not legal advice. Counsel, a qualified human lawyer for the jurisdictions in scope, decides the route and the release in writing; no agent, including `legal-compliance-counsel`, is counsel.

| Route | Reference | Method |
|---|---|---|
| R1 | Permissive base | Fork with LICENSE and NOTICE kept, enterprise parts removed and unreachable in history, rebranded with a brand guard (`fork-and-rebrand`) |
| R2 | Copyleft base (weak copyleft by default too) | Contract-first clean room: a specification side writes the contract, a separate build side never sees the reference (`clean-room-protocol`) |
| R3 | Source-available or enterprise-licensed parts | Never read (policy; only licence files are read, to classify); the features are re-derived from public material or deferred |
| R4 | Closed SaaS | Public documentation and observation on our own account within the vendor's terms and acceptable-use policy, after counsel clears them |

Routes are set per component and version. Then a contract phase per area (surface inventory, feature contracts, our own backend and design contracts, parity rows, our own copy), gates before code for big features, bottom-up sizing against a measured anchor, commercial-readiness rows when the result is sold, mechanical separation (agents count as people; a read-guard hook and no web access on the build side; an attestation per change), a residual-risk statement that names same-model exposure and patents (a clean room does not reduce patent risk), and a numeric definition of done for the parity floor. The working agreement carries the rules that must always hold.

## Design decisions
| Decision | Choice | Reason |
|---|---|---|
| Packaging | One source (`agents/`, `skills/`), two delivery paths: the installer copies into `.claude/` with bare names; the plugin loads them scoped | The installer allows category selection and project-over-global precedence; the plugin suits quick trials |
| Permissions | One PreToolUse hook (crew-guard) decides from a mode file; no mode rules in settings | Settings rules merge across files and a deny or ask in any file always applies, so a project could never be looser than the global setting. A hook reads the nearest mode file, so local beats global in both directions; it fails closed |
| Installer | Python 3.8+ standard library, plan first, backup before write, managed blocks, manifest with hashes | Deterministic, testable (168 tests), reversible with one command |
| Model | Family alias only (`opus`, `sonnet`) | Aliases track the newest version; verified at build: `opus` ran as `claude-opus-5-5`, `sonnet` as `claude-sonnet-5-5` |
| Reasoning depth | `effort` in frontmatter plus a "Reasoning" section in each body | There is no per-agent thinking field; effort is the calibrated control and the body sentence is documented thinking steering |
| Effort tiers | Opus / xhigh for long-horizon roles (incident response, threat hunting, penetration testing); Opus / high for other judgment and security roles; Sonnet / high for engineering and analysis; Sonnet / medium for research and writing; `max` only per invocation | Per Anthropic guidance, `xhigh` suits long-running agentic work (over 30 minutes) and `max` is for frontier problems with small gains at high cost |
| Preloading | Only `operating-principles` | Preloaded skills are injected in full at every spawn; others load on demand |
| Skill names in agent tables | Fully qualified (`agent-crew:<name>`); the installer strips the prefix | Bare names collide with built-in and other plugins' skills (found with `code-review`, so the skill is named `code-change-review`) |
| Skill design | Standalone skills shared across agents | One competency, one skill; 466 agent-to-skill links reuse them |
| Tools | Least privilege per role (table below) | Reviewers cannot write; analysts have no shell; only implementers change code |
| Git | Agents commit locally only when told; never push, open pull requests, or publish | Outward-facing actions belong to the orchestrator after approval |
| Browsers | Agents never drive the user's real browser through browser MCP tools; headless test runners (Playwright, Lighthouse) are allowed within the machine limits | Browser MCP tools act in the user's own browser session |
| Plugin limits | No `hooks`, `mcpServers`, or `permissionMode` in agent files | Claude Code ignores them for plugin agents; safety comes from tool lists and the approval matrix |

### Tool sets
| Set | Tools | Used for |
|---|---|---|
| R | Read, Grep, Glob, Skill, SendMessage | Independent reviewers (quality-compliance-reviewer) |
| D | R + Write, Edit | Document producers without a shell |
| DW | D + WebFetch, WebSearch | Document producers that verify external facts |
| DB | D + Bash (read-only inspection) | Analysis on local material |
| DBW | DB + WebFetch, WebSearch | Read-only investigation with external sources |
| IMP | D + Bash + WebFetch, WebSearch | Implementers: change code and run builds and tests in the working tree, never destructive, never deploy |

## Agent catalog
Agents are grouped by category. "Send it" and "Not for" come from the routing table in `skills/orchestration/routing.md`; Shell, Writes, and Web show the tool set.

### Leadership and architecture (4)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 1 | `engineering-manager` | opus / high | Single-team sequencing, capacity, risks, tech debt, metrics, status, hiring, performance evidence, handovers, retrospectives | Code, systems, product scope | yes | yes | no | 14 |
| 2 | `tech-lead` | opus / high | Technical plans, implementation briefs, API contracts, code and design review, spikes, dependency choices, migrations | Writing production code, delivery dates | yes | yes | yes | 15 |
| 3 | `solution-architect` | opus / high | Cross-system design, architecture fit, NFRs, integration, sizing, cost models, build vs buy | Implementation, security verdicts | yes | yes | yes | 14 |
| 4 | `delivery-program-manager` | sonnet / high | Multi-team cadence, RAID log, cross-team dependencies, iteration planning, steering packs, change control | Scope, technical approach, people decisions | no | yes | no | 14 |

### Product and design (2)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 5 | `product-manager` | opus / high | Problem framing, PRDs, acceptance criteria, discovery, prioritisation, roadmap, story maps, product metrics, release notes, parity scope | Implementation, delivery dates | no | yes | yes | 16 |
| 6 | `product-designer` | opus / high | Flows, information architecture, screen specifications, interaction states, design system, accessibility, UX copy, usability evaluation | Production code | no | yes | yes | 12 |

### Business, data, and knowledge (6)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 7 | `business-analyst` | sonnet / high | Business cases, elicitation, process maps, stakeholder and gap analysis, budget and funding requests | Final financial or purchase decisions | no | yes | yes | 13 |
| 8 | `data-analyst` | sonnet / high | Business, product, and engineering metrics, variance, reconciliation, forecasts, data quality, dashboards | Cloud or SaaS cost (finops-analyst); changing data or systems | yes | yes | yes | 9 |
| 9 | `finops-analyst` | sonnet / high | Cloud, SaaS, and AI cost visibility, allocation, showback and chargeback, anomalies, forecasts and budgets, unit economics, commitment and rate strategy, FinOps KPIs, policies, maturity | Changing resources or buying commitments | yes | yes | yes | 12 |
| 10 | `research-analyst` | sonnet / medium | Evidence gathering across web, repositories, documents, transcripts; provenance; synthesis; feasibility. Spawn one per source area | Making the decision | yes | yes | yes | 7 |
| 11 | `information-architect` | sonnet / medium | Where a document belongs and what it is called; taxonomy; documentation audits; knowledge-base governance | Writing document content | no | yes | no | 7 |
| 12 | `technical-writer` | sonnet / medium | Writing and editing documentation, runbooks, READMEs, API references | Deciding placement (information-architect) | no | yes | yes | 11 |

### Software engineering (5)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 13 | `backend-engineer` | sonnet / high | Server-side implementation, tests, debugging, refactoring, instrumentation, profiling | Schema ownership, deploys | yes | yes | yes | 14 |
| 14 | `frontend-engineer` | sonnet / high | Components and pages from design specifications, web performance, end-to-end tests | Design decisions | yes | yes | yes | 15 |
| 15 | `database-engineer` | sonnet / high | Schema, migrations, queries, indexes, row-level security, retention mechanics, backup design | Running DDL on shared databases, application logic | yes | yes | yes | 11 |
| 16 | `qa-engineer` | sonnet / high | Test strategy and design, regression selection, flaky tests, acceptance verdicts, load tests (approved environments only) | Production code | yes | yes | yes | 14 |
| 17 | `ai-llm-engineer` | opus / high | Prompts, evaluations, RAG, model selection and routing, LLM security, LLM tracing | Rolling out model changes (you own rollout) | yes | yes | yes | 21 |

### Infrastructure and operations (5)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 18 | `devops-platform-engineer` | sonnet / high | Pipelines, images, Kubernetes manifests, infrastructure-as-code with saved plans, deployment strategy, secret wiring, infra review | Applying or deploying (you do, after approval) | yes | yes | yes | 15 |
| 19 | `cloud-infrastructure-engineer` | sonnet / high | Read-only cloud inventory, idle resources, usage optimisation proposals (commitment strategy goes to finops-analyst), dependency maps. One per provider or account | Any change to cloud resources | yes | yes | yes | 7 |
| 20 | `systems-engineer` | sonnet / high | Host diagnostics, hardware vs software, host performance, log timelines, host change procedures | Running privileged commands (you run the approved batch) | yes | yes | yes | 10 |
| 21 | `site-reliability-engineer` | sonnet / high | SLOs, alerting design, resilience tests and game days (authorised only), toil reduction | Production alert or capacity changes without approval | yes | yes | yes | 23 |
| 22 | `release-change-manager` | sonnet / high | Release plans, versioning, change requests, readiness checks, go/no-go records, announcement drafts | Tagging, merging, deploying, approving changes | yes | yes | no | 9 |

### Security (9)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 23 | `security-architect` | opus / high | Threat models, security architecture reviews, IAM and key reviews, security requirements, GO/NO-GO on change artifacts | Verdicts on artifacts it authored | yes | yes | yes | 13 |
| 24 | `appsec-engineer` | opus / high | Secure code review, dependency vulnerability triage, secret scanning, hardening checks | Exploiting live systems | yes | yes | yes | 14 |
| 25 | `offensive-security-engineer` | opus / xhigh | Authorised penetration tests and exploit-to-test regression cases (written authorisation required) | Anything out of scope, disclosure | yes | yes | yes | 14 |
| 26 | `cloud-security-engineer` | opus / high | Cloud baselines, central logging, key management, network exposure reviews | Applying baseline changes | yes | yes | yes | 12 |
| 27 | `detection-engineer` | sonnet / high | Detection rules, alert routing, suppressions, ATT&CK coverage | Deploying or muting rules | yes | yes | no | 14 |
| 28 | `siem-engineer` | sonnet / high | SIEM platform health, retention, snapshots, upgrades, log-source onboarding, parsers, scheduled scanners | Production SIEM writes | yes | yes | yes | 16 |
| 29 | `threat-hunter` | opus / xhigh | Hypothesis-driven hunts, entity baselines, AI-assisted triage design | Containment, contacting attacker infrastructure | yes | yes | yes | 16 |
| 30 | `detection-validation-engineer` | sonnet / high | Battle tests, emulations, purple-team exercises, detection gate evidence (authorised only) | Tuning or disabling rules | yes | yes | yes | 16 |
| 31 | `incident-responder` | opus / xhigh | Incident analysis, scoping, timelines, evidence handling, postmortems, communication drafts | Executing containment or sending messages | yes | yes | yes | 18 |

### Governance, quality, and legal (4)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 32 | `quality-compliance-reviewer` | sonnet / high | Independent gate before anything is published: naming, versions, number ties, sources, sensitive data | Fixing what it finds | no | no | no | 7 |
| 33 | `legal-compliance-counsel` | opus / high | Licences, clean-room protocol, regulatory mapping, contract review (compliance analysis, not legal advice) | Signing, accepting terms | no | yes | yes | 10 |
| 34 | `grc-analyst` | opus / high | Control mapping and evidence, questionnaires, vendor risk, access reviews, policies, DPIAs | Submitting attestations, changing access | no | yes | yes | 12 |
| 35 | `clean-room-parity-analyst` | sonnet / high | Behavioural specifications and parity matrices of a reference product, in a separate specification workspace | Seeing reference source or our implementation code | no | yes | yes | 9 |

### Agent platform (1)

| # | Agent | Model / effort | Send it | Not for | Shell | Writes | Web | Skills |
|---|---|---|---|---|---|---|---|---|
| 36 | `agent-platform-engineer` | opus / high | Agents, skills, rules, hooks, plugin and configuration audits, agent evaluation, multi-CLI portability | Editing user-global settings (it prepares; the user applies) | yes | yes | yes | 12 |

## Skill catalog
"Used by" counts the agents that list the skill in their Skillset table; skills also reference each other.

| Skill | Used by (agents) | Purpose |
|---|---|---|
| `acceptance-criteria` | 6 | Write testable acceptance criteria for a user story or requirement |
| `acceptance-verification` | 3 | Give an independent, evidence-backed acceptance verdict for a story, feature, fix, or release |
| `access-review` | 1 | Prepare and close a user access review (recertification) |
| `accessibility-review` | 3 | Review a design or an implemented UI against WCAG 2.2 level AA (or the organisation's stated target) |
| `agent-config-audit` | 1 | Audit coding-agent configuration read-only |
| `agent-definition-authoring` | 1 | Design or change a subagent definition |
| `agent-evaluation` | 1 | Verify agents, skills, and their configuration at three levels |
| `alert-routing` | 3 | Design or change how alerts reach people |
| `alerting-design` | 2 | Design service alerts that page only for user harm |
| `anomaly-baselining` | 1 | Build baselines for users, hosts, services, cloud principals, and network flows, and compare observed… |
| `api-contract-design` | 3 | Design or change an API or event contract contract-first (REST with OpenAPI, gRPC with protobuf, GraphQL,… |
| `api-documentation` | 1 | Write API reference and guides from the contract |
| `architecture-documentation` | 2 | Document a system's architecture so others can build, operate, and change it |
| `architecture-fit-review` | 1 | Assess whether a change, new module, or new subsystem fits the existing architecture |
| `automated-testing` | 9 | Design and write automated unit, integration, and contract tests in any language |
| `backlog-prioritization` | 1 | Prioritise a backlog or set of initiatives transparently with one explicit method |
| `backup-restore` | 7 | Design and prove database backups |
| `behavioral-specification` | 1 | Specify the observable behaviour of one capability area of a reference product for clean-room… |
| `budget-request` | 2 | Prepare a funding, budget, or purchase request |
| `business-case` | 3 | Build a decision-ready business case |
| `capacity-planning` | 3 | Calculate a team's net capacity in person-days for a period from roster, allocation, working days, public… |
| `change-management` | 2 | Run change enablement for a production change in ITIL 4 terms (verified live) |
| `change-security-review` | 2 | Give an independent GO or NO-GO security verdict on one exact change artifact |
| `ci-cd-pipeline` | 2 | Design or change a CI/CD pipeline as code |
| `clean-room-protocol` | 2 | Run a clean-room re-implementation of a reference product's behaviour without copying its expression |
| `cloud-cost-analysis` | 2 | Analyse cloud and SaaS cost and usage from billing exports and invoices |
| `cloud-cost-optimization` | 2 | Propose cloud cost optimisations from evidence |
| `cloud-inventory` | 3 | Collect a read-only inventory of cloud resources per provider, account, and region with list, describe,… |
| `cloud-security-baseline` | 1 | Assess and define the security baseline of a cloud organisation and its accounts, subscriptions, or… |
| `code-change-review` | 12 | Review a diff or set of changed files against its brief for correctness, security, error handling, data… |
| `competitive-analysis` | 5 | Analyse competitors, alternatives, and prior art for a product or feature |
| `component-implementation` | 1 | Build UI components and pages from the designer's screen specification, interaction-state matrix, and… |
| `container-build` | 2 | Write or fix a container image build |
| `content-taxonomy` | 2 | Design the content taxonomy and metadata of a knowledge base or documentation estate |
| `contract-review` | 2 | Review vendor and customer terms against a stated policy with a checklist |
| `control-mapping` | 1 | Map an organisation's controls to the frameworks and obligations in scope |
| `cost-allocation` | 1 | Allocate cloud, SaaS, and shared technology costs to business units, products, and cost centres as… |
| `cross-team-dependencies` | 1 | Identify, record, and manage dependencies between teams, vendors, and approvers |
| `dashboard-design` | 4 | Design or review a dashboard or analytical report for a named audience |
| `data-quality-check` | 2 | Check whether a dataset is fit for use before analysis |
| `data-reconciliation` | 3 | Reconcile reported figures to their source of truth |
| `data-retention` | 3 | Implement a data retention schedule in the data layer |
| `decision-record` | 18 | Structure a decision as context, weighted criteria, real options with trade-offs and reversibility, and… |
| `deliverable-qa` | 1 | Gate a deliverable before it is published, sent, or handed over |
| `delivery-planning` | 3 | Break an initiative into milestones and work packages with owners, range estimates, dependencies, and a… |
| `dependency-evaluation` | 16 | Evaluate whether to adopt a library, framework, tool, or external service |
| `dependency-vulnerability-triage` | 1 | Triage SCA and image vulnerability findings into recorded decisions |
| `deployment-strategy` | 3 | Choose and specify how a change reaches production and how it comes back |
| `design-review` | 3 | Review a proposed design or architecture before it is built |
| `design-system` | 2 | Define, extend, or audit a design system |
| `desk-research` | 4 | Answer a question from existing material |
| `detection-coverage-mapping` | 4 | Map detection rules and telemetry to the current MITRE ATT&CK release |
| `detection-rule-authoring` | 5 | Write or change a detection rule as tested, reviewable content |
| `detection-testing` | 2 | Battle-test detection rules end to end with independent cases (BT IDs) from each rule's specification and… |
| `documentation-audit` | 1 | Audit a documentation estate or knowledge base |
| `documentation-structure` | 1 | Structure a documentation set and its pages |
| `e2e-testing` | 3 | Design, write, and maintain browser end-to-end tests for critical user journeys, in any runner (for… |
| `engineering-metrics` | 4 | Measure delivery performance and team health with DORA metrics (deployment frequency, lead time for… |
| `exploit-to-test` | 1 | Turn each confirmed security break into the smallest deterministic failing regression test at the right… |
| `feasibility-study` | 1 | Assess whether a proposal can be done, and under what conditions, before committing to it |
| `finops-governance` | 1 | Run the FinOps practice |
| `flaky-test-triage` | 1 | Detect, classify, contain, and fix flaky tests |
| `forecasting` | 2 | Forecast cost or usage for the rest of a period from actuals |
| `forensic-evidence-handling` | 2 | Preserve digital evidence so it stays authentic, complete, and usable in legal or disciplinary proceedings |
| `fork-and-rebrand` | 4 | Fork a permissively licensed product under a compliance process counsel approves: notices kept, enterprise parts unreachable, fork record, brand guard, trademark check, reapplicable patches |
| `gap-analysis` | 2 | Compare current and target state per capability across people, process, technology, data, and governance |
| `hiring-loop` | 2 | Design and run a structured hiring loop for a role |
| `host-diagnostics` | 1 | Diagnose a misbehaving host from live, read-only evidence |
| `iam-policy-review` | 2 | Review identity and access policies on AWS, Google Cloud, Azure, and Kubernetes for least privilege |
| `idle-resource-detection` | 1 | Detect unused and idle cloud resources read-only |
| `implementation-workflow` | 6 | Implement one brief or plan step end to end in an existing codebase, in any language |
| `incident-communication` | 1 | Draft incident communications for approval |
| `incident-response` | 2 | Run a security or operational incident from declaration to closure under a named human incident commander,… |
| `incident-timeline` | 1 | Reconstruct an incident as one UTC timeline from every evidence source, built on the `log-analysis`… |
| `information-architecture` | 2 | Structure content and features so people find them |
| `infra-review` | 1 | Review infrastructure changes read-only |
| `infrastructure-as-code` | 3 | Write, change, or restructure infrastructure as code with Terraform, OpenTofu, or similar tools |
| `integration-design` | 1 | Design how systems exchange data and commands |
| `interaction-states` | 2 | Enumerate and specify every state a screen or component can be in |
| `iteration-planning` | 2 | Plan and close a sprint or iteration |
| `key-management` | 2 | Design or review cloud encryption key management for AWS KMS, Google Cloud KMS, and Azure Key Vault or… |
| `knowledge-base-governance` | 2 | Govern a knowledge base or documentation estate |
| `kubernetes-manifests` | 2 | Write or change Kubernetes manifests, Helm charts, and Kustomize overlays that are safe to run |
| `license-compliance` | 1 | Determine what third-party licences allow and require |
| `llm-assisted-triage` | 3 | Use a language model to summarise and enrich security alerts without letting it decide |
| `llm-evaluation` | 2 | Evaluate model-backed features so prompt, model, setting, tool, and retrieval changes ship on evidence |
| `llm-observability` | 1 | Make model-backed features observable without leaking what they process |
| `llm-security` | 2 | Secure features and agents built on language models |
| `load-testing` | 2 | Plan, run, and analyse load tests safely in any tool (for example k6, Gatling, Locust, JMeter) |
| `log-analysis` | 6 | Answer what happened, when, and in what order from logs, read-only |
| `log-source-onboarding` | 1 | Onboard a log source into a SIEM end to end |
| `logging-architecture` | 2 | Design or review the central security log architecture of a cloud estate |
| `migration-planning` | 5 | Plan a schema, data, or system migration that stays reversible until the last step |
| `model-selection` | 1 | Choose, route, and upgrade language models on evidence |
| `multi-cli-portability` | 1 | Make agent instructions, skills, subagents, and hooks work across coding CLIs |
| `multi-tenant-data-isolation` | 3 | Keep each tenant's data isolated in a shared system |
| `network-exposure-review` | 2 | Inventory and review what a cloud estate exposes to the internet, read-only from configuration and… |
| `nfr-specification` | 4 | Elicit and quantify non-functional requirements as measurable quality-attribute scenarios |
| `observability-instrumentation` | 4 | Instrument code so its production behaviour can be understood |
| `operating-principles` | all (preloaded) | Shared operating principles for every agent in this plugin and for the orchestrator that delegates to them |
| `orchestration` | main session, 1 | Run multi-agent work from the main session with the claude-crew role agents |
| `parity-matrix` | 2 | Audit how far our product covers a reference product |
| `pentest-scoping` | 1 | Build and check the written authorisation record and rules of engagement for a penetration test of the… |
| `performance-profiling` | 1 | Diagnose and fix a performance problem by measurement |
| `performance-review` | 1 | Prepare fair, evidence-based performance feedback for an engineer |
| `performance-troubleshooting` | 1 | Find why a host, VM, or container is slow or overloaded with the USE method |
| `policy-writing` | 1 | Draft or revise policies, standards, and procedures as one governed set |
| `postmortem` | 2 | Write a blameless postmortem after a security or operational incident |
| `privacy-impact-assessment` | 1 | Run a data protection impact assessment (DPIA) |
| `process-mapping` | 1 | Map a business process as-is and to-be |
| `product-discovery` | 3 | Validate problems and solution ideas before building |
| `product-metrics` | 2 | Define how product success is measured |
| `product-requirements` | 1 | Write or update a product requirements document (PRD) |
| `program-governance` | 1 | Set up and run governance for a multi-team programme |
| `prompt-engineering` | 1 | Write and change prompts for model-backed features as versioned code |
| `purple-team-exercise` | 1 | Plan, run, score, and report a purple-team exercise |
| `query-optimization` | 1 | Make a slow query or data-access path fast by measurement |
| `raci-matrix` | 4 | Assign clear ownership of work items, decisions, or recurring processes with a RACI matrix (Responsible,… |
| `rag-design` | 1 | Design, build, or change retrieval-augmented generation |
| `raid-log` | 1 | Keep one register of a programme's risks, assumptions, issues, and dependencies |
| `readme-writing` | 1 | Write a project README that takes a new reader from "what is this" to a working result |
| `refactoring` | 2 | Change the structure of code without changing its observable behaviour |
| `regression-impact-analysis` | 1 | Work out what a change can break and choose the minimal sufficient regression set |
| `regulatory-mapping` | 3 | Identify which laws, regulations, and contractually binding standards apply to a system or activity, and… |
| `release-notes` | 3 | Write release notes and changelog entries built from the actual merged changes for a version range |
| `release-planning` | 1 | Plan how and when versions ship |
| `release-readiness` | 1 | Check whether one specific release or change is ready to go, on evidence |
| `requirements-elicitation` | 1 | Elicit, analyse, and trace requirements |
| `research-synthesis` | 1 | Turn collected evidence into decision-ready findings |
| `resilience-testing` | 1 | Plan, run, and report resilience experiments and game days |
| `resource-dependency-mapping` | 4 | Map cloud resources to the services and owners that use them from read-only configuration and existing… |
| `retrospective` | 6 | Facilitate a blameless retrospective for a sprint, milestone, project, or incident follow-up |
| `reverse-engineering` | main session, 5 | Plan and run a re-implementation, fork, port, or parity effort under a compliance process counsel approves: licence route, contract before code, separation guards, sizing, verification |
| `risk-assessment` | 17 | Identify, score, and treat risks (delivery, technical, security, operational, financial, people,… |
| `roadmap-planning` | 2 | Build and maintain an outcome-based product or programme roadmap |
| `root-cause-debugging` | 5 | Find and fix the root cause of a bug, failing test, crash, hang, or wrong output |
| `runbook-writing` | 9 | Write operational runbooks that an on-call engineer can follow under pressure |
| `schema-design` | 1 | Design or change a relational schema from access patterns and invariants |
| `screen-specification` | 2 | Specify a screen or view so it can be built without guessing |
| `secret-scanning` | 1 | Detect secrets in repositories, full git history, hosted-repository alerts, CI logs, container images, and… |
| `secrets-management` | 7 | Keep secrets out of code, images, state, logs, and CI output and deliver them safely |
| `secure-code-review` | 2 | Review a diff or component for security defects as an independent reviewer |
| `secure-coding` | 5 | Write and change code that resists common attacks, mapped to the OWASP Top 10:2025 |
| `security-architecture-review` | 1 | Review a system or solution design for security as an independent reviewer |
| `security-finding-report` | 3 | Write confidential security test reports and finding records consistent with `secure-code-review` |
| `security-hardening` | 2 | Define or check application and platform hardening baselines against guidance verified live |
| `security-requirements` | 1 | Derive testable security requirements for a system or feature from its threat model, applicable regulatory… |
| `security-scanning-pipeline` | 1 | Run scheduled security scanners as a pipeline |
| `sensitive-data-scan` | 8 | Scan outputs before they are published or shared for secret values (token and key patterns, private keys,… |
| `session-manager` | 0 | Move or delete Claude Code sessions between project folders, with a backup and restore (installed with every full profile) |
| `siem-operations` | 1 | Operate a SIEM safely |
| `skill-authoring` | 1 | Write or change an agent skill (SKILL.md) |
| `slo-definition` | 2 | Define SLIs and SLOs from user journeys |
| `solution-cost-model` | 5 | Estimate the run cost and total cost of ownership of a solution |
| `source-provenance` | 7 | Keep every research source traceable to its origin |
| `stakeholder-analysis` | 1 | Identify and analyse the stakeholders of a change |
| `status-reporting` | 7 | Write a concise status report or stakeholder update |
| `story-mapping` | 1 | Build a user story map |
| `suppression-management` | 2 | Manage allow-list, suppression, silence, and inhibition entries for detection rules as one register |
| `system-change-procedure` | 1 | Prepare a host change as a minimal, reversible, approved procedure |
| `system-sizing` | 6 | Size compute, storage, network, and data-store capacity from explicit workload assumptions |
| `team-handover` | 1 | Plan and document onboarding, offboarding, and handovers of responsibilities |
| `tech-debt-assessment` | 2 | Inventory, classify, and prioritise technical and design debt by impact, interest, and effort from… |
| `technical-editing` | 2 | Edit technical documents in ordered passes |
| `technical-plan` | 2 | Turn a requirement, feature, or roadmap slice into a technical plan engineers can execute |
| `technical-spike` | 3 | Answer one specific technical unknown with a time-boxed experiment |
| `test-case-design` | 5 | Derive test cases from requirements and acceptance criteria with ISTQB black-box and experience-based… |
| `test-strategy` | 1 | Set a risk-based test strategy for a product, release, or change |
| `third-party-risk-assessment` | 1 | Run third-party risk in both directions |
| `threat-hunting` | 2 | Run a hypothesis-driven threat hunt for attacker activity that existing detections miss |
| `threat-modeling` | 6 | Build or update a threat model for a system, feature, or change |
| `toil-reduction` | 2 | Find, measure, and reduce toil |
| `usability-evaluation` | 1 | Evaluate a design or product's usability |
| `user-flow-design` | 1 | Map user and task flows around a user goal |
| `ux-writing` | 4 | Write and review interface copy |
| `variance-analysis` | 2 | Explain the change in cost or another metric between periods, or between actual and budget or forecast |
| `web-app-pentest` | 1 | Test an authorised web application or API against the OWASP Web Security Testing Guide v4.2 and the OWASP… |
| `web-performance` | 1 | Measure and improve the user-perceived performance of a web front end |
| `work-brief` | 2 | Write a self-contained implementation brief (handoff contract) for one unit of work |
| `workspace-cleanup` | 0 | Free disk: build output, language caches, stale `.cache/` scratch, merged worktrees and branches, unused Docker objects (installed with every full profile) |
| `workspace-progress` | 0 | Answer "progress?" in one screen: milestones and programs with bars and labelled estimates, what runs, what is blocked, decisions waiting on the user (installed with every full profile) |

## Repository layout
```text
claude-crew/
├── SETUP.md                     install guide that Claude Code follows
├── install/install.py           installer (Python 3.8+, standard library)
├── install/test_install.py      installer tests
├── install/guard/               crew-guard hook, the ccrew command, and the CLI catalog (permissions.json)
├── install/test_guard.py        guard classification tests
├── install/test_ccrew.py        ccrew tests
├── install/e2e_guard.py         end-to-end check of the guard on real Claude Code (run by hand)
├── install/test_update.py       updater tests (local bare repository, no network)
├── install/test_sessions.py     session mover tests (fake config folder)
├── install/test_agent_watch.py  agent watchdog tests (fake config folder)
├── install/test_cleanup.py      cleanup tests (temporary git repositories, fake docker)
├── install/test_cleanup_qa.py   independent QA tests for cleanup: boundaries, odd names, repository shapes
├── install/test_progress.py     progress tests (temporary git repositories, fixed clock)
├── install/categories.json      8 categories and their agents
├── templates/                   CLAUDE.md, CLAUDE.local.md, project-context.md, global-personal.md, settings, .gitignore entries
├── .gitattributes               LF line endings for text; binary rules
├── .claude-plugin/plugin.json   plugin manifest
├── agents/                      36 agent definitions
├── skills/                      181 skill folders: SKILL.md plus optional templates
├── scripts/check-catalog.py     catalog consistency checks
├── scripts/release.py           writes SHA256SUMS
├── SHA256SUMS                   checksums of every file the installer reads
├── LICENSE                      MIT
└── README.md
```

## Authoring rules
**Agent file.** Frontmatter in this order: `name` (equals the file name), `description` (one paragraph: when to use, what it does, what it does not do), `model` (family alias), `effort`, `tools` (least privilege), `skills: [operating-principles]`, `memory: project`, `color`. Body sections, all required: opening paragraph, Reasoning, Responsibilities, Skillset (fully qualified names), When invoked (steps 4–6 standard), Boundaries, Output, Memory.

**Skill file.** `name` equals the folder name; `description` states what it does and when to use it, kept to 250 characters or fewer so more skills keep their description in the session's skill listing (hard limit 1,536). Sections: Rules and Procedure as needed, Output, and always Quality checklist and Pitfalls. Under 500 lines; long templates go to a sibling file linked relatively.

**Never name a skill** after a built-in or common skill: `security-review`, `simplify`, `init`, `run`, `loop`, `schedule`, `review`, `debug`, `help`, `plan`, `status`, `cleanup`, `verify`, `doctor`, `batch`, `ship`, `dataviz`, `systematic-debugging`, and similar.

**Diagrams** are always plain Mermaid in a fenced `mermaid` block: no colours, `style`, `classDef`, or HTML in labels.

**After every change** run `python3 scripts/check-catalog.py`, the installer tests, and `python3 scripts/release.py` to refresh `SHA256SUMS`; the installer refuses a source whose checksums do not match or whose files are missing from `SHA256SUMS`.

**Facts with versions** (standards, frameworks, vendor features) are verified live and cited with the access date. Thresholds that no standard sets are labelled as guidance.

**Jurisdiction-neutral.** The plugin is used in many countries, so no rule defaults to one country's or region's law, regulator, identifier format, currency, or language. Rules say "the applicable law" or "the jurisdictions in scope", and obligations come from `regulatory-mapping`, confirmed by counsel. Specific laws appear only as labelled examples that span several regions (for example EU and UK, the Americas, and Asia-Pacific), never as a single-country list. National identifier, phone, and currency patterns are configurable per jurisdiction, with examples from several countries. Legal text is paraphrased in English. International standards (ISO/IEC, OWASP, PCI DSS, WCAG, NIST frameworks) are fine as references.

## Verification
| Check | Command | What it proves |
|---|---|---|
| Catalog consistency | `python3 scripts/check-catalog.py` | Every table skill exists; names match folders; required sections and standard lines present; links resolve; no orphan skills; no collision-prone references; skill descriptions of 250 characters or fewer; every `agent-crew:` reference names an existing agent or skill; every agent has a routing row; README agent and skill counts match; no fields plugins ignore. Exits 1 on any issue |
| Plugin validation | `claude plugin validate .` | Manifest and components load |
| Installer tests | `python3 -m unittest discover -s install -p 'test_*.py'` | 755 tests: installer (199: fresh, combine, replace, update, restore safety, rollback, lock, symlinks, managed blocks, line endings and BOM, machine limits, guard, update, and watchdog hooks, SETUP.md rules), guard (146, including every bypass from the appsec reviews), ccrew (24), updater (63, local bare repository), session mover (91), agent watchdog (37), cleanup (61 plus 17 independent QA tests: temporary repositories and a fake Docker engine, one negative test per review finding), progress (117: status words, ID patterns, roll-up, commit tokens and ranges, pace, cumulative estimates and working-day maths, discovery, control characters, read-only proof, temporary repositories and a fixed clock) |
| Guard end to end | `python3 install/e2e_guard.py` | 14 checks on real Claude Code (claude -p, haiku): each mode with read, destroy, and secret calls; default strict; the model cannot loosen the mode; a broken guard blocks every call; a mode switch reaches a running session |
| Checksums | `python3 scripts/release.py --check` | `SHA256SUMS` matches the files |
| Runtime probe | `claude -p --plugin-dir . --model haiku -- "Delegate to agent-crew:<agent> …"` asking for the model used, skills visible, and instruction conflicts | The alias resolves to the newest model, every table skill is visible, no conflicting instructions |

At build time all 36 agents were probed: every one resolved to the expected model and saw every skill in its table; the instruction conflicts the probes found were fixed.

## Known limitations
- crew-guard trusts claude-crew's own tools (`ccrew`, `sessions.py`, `update.py`, `agent_watch.py`, `cleanup.py`, `progress.py`) only in their real place: a bare `ccrew` or the file PATH runs for it, and scripts inside `<config>/claude-crew/`, `<project>/.claude/claude-crew/`, or the guard's own folder. A same-named file anywhere else is classified like any other program, and after a `cd` in the same command a relative path is never trusted.
- crew-guard reads the command text Claude writes, and shell text can be written in endless ways. It was hardened through three independent bypass reviews, but no text classifier is complete. That is why strict never approves anything and asks about whatever it cannot classify. The guard can't see what a script or interpreter does: `python3 deploy.py`, SQL in a file, or a program that calls `kubectl` itself. In strict those are asked about, and in ask they get Claude Code's normal prompts. Secret detection covers file readers, the Read tool, and MCP path inputs, not every program that can print a file.
- Facts were verified on 2026-11-28; standards move (for example MITRE ATT&CK v20.1, OWASP Top 10:2025, OWASP Top 10 for LLM Applications 2026, CVSS v4.0, WCAG 2.2, ISO/IEC 27001:2022, NIST SP 800-61 Rev. 3). Re-verify before relying on a version-specific detail.
- iso.org, EUR-Lex, eCFR, and some national legislation portals block automated reading; citations from them come from secondary sources and are labelled as such.
- The legal skills give multi-jurisdiction examples, not a complete map of the world's laws. `regulatory-mapping` finds the laws in scope for each case, and counsel confirms them.
- The main session's skill listing is limited to about 1% of the context window, shared with every other installed plugin. With many plugins, some `agent-crew` skills appear by name only (measured 2026-11-28 in this environment, with 175 skills then: 132 name-only). Agents are not affected, because their Skillset tables name each skill in full. To show more descriptions, raise `skillListingBudgetFraction` in settings, or turn off plugins you do not use.
- `legal-compliance-counsel` and `grc-analyst` produce compliance analysis, not legal advice.
- `SHA256SUMS` catches a corrupted or partial download, not a malicious one: it travels in the same repository. Pin the install URL to a tag or commit you trust.
- Global installs get no `CLAUDE.local.md` or `settings.local.json` (Claude Code reads those only in projects). To get replies in another language, add the rule to `## Personal rules` in `~/.claude/CLAUDE.md`, outside the markers.
- With both a global and a project install, the working agreement loads twice: the project `CLAUDE.md` repeats the global block (about 10.3 KB, an estimated 2.6k tokens per session). The copies match, so nothing conflicts, and the project copy keeps the agreement in the repository for teammates without a global install.
- Installed agents use bare names (`backend-engineer`, `tech-lead`), which other repositories may also use. Claude Code does not watch the `.claude/agents/` of folders added with `/add-dir`; after a global install or update in a running session, those agents can drop out until the session restarts, and the ones that share a name with a global agent then resolve to the global version (observed 2026-11-28). Restart running sessions after an install, start Claude from the root of a repository that has its own agents, or use the plugin, whose names are scoped.
- Agent teams are experimental in Claude Code; with `--agent-teams`, every subagent Claude names starts as a teammate.

## License
MIT. See [LICENSE](LICENSE).

## Changelog
| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-11-28 | Initial catalog: 35 agents, 175 skills, orchestration playbook |
| 0.3.6 | 2026-12-03 | Reverse engineering: `reverse-engineering` routes every component and version by its licence before anyone looks (R1 permissive → fork, R2 copyleft → contract-first clean room, R3 source-available or enterprise → never read, R4 closed SaaS → public docs and observation within the terms), then a contract phase, a source ladder, gates before code, bottom-up sizing with calibration at matching granularity, commercial-readiness rows, mechanical separation, and verification; counsel means a qualified human lawyer, never an agent; patents and same-model exposure are named residual risks. `fork-and-rebrand` keeps notices, proves enterprise parts unreachable in history, keeps a fork record, guards the old brand, checks trademarks, and applies patches exactly once. `clean-room-protocol` gains a layered read guard (separate host and managed sandbox first, a logging PreToolUse hook second, reviewed against 119 adversarial cases); `behavioral-specification`, `parity-matrix` (fidelity classes F0–F2, verified vs implemented, deltas, walk record), `license-compliance`, `screen-specification`, `acceptance-verification`, `api-contract-design`, and `migration-planning` extended to match; wired into 7 agents, the routing table, and the working agreement. `ccrew progress` and the `workspace-progress` skill: a read-only roll-up of the project plan (Markdown tables with hierarchical IDs such as `M1.P2.E3.T4`) into milestones and programs with progress bars, cross-checked against commit subjects on the default branch (commits mark tasks, not milestones; reverts un-land), cumulative estimates in plan order with their basis, and what is in flight; the guard classifies every form as read |
| 0.3.5 | 2026-12-01 | `ccrew cleanup` and the `workspace-cleanup` skill: a dry-run-first sweep of build output (Go, Python, JavaScript), language caches (Go, golangci-lint, uv, pip, pnpm), `.cache/` scratch (stale entries removed, entries a project file names or `.cache/KEEP` lists kept, the rest moved into `<YYYYMMDD>_<topic>/`), merged worktrees and local branches, and unused Docker images, anonymous volumes, compose networks, and build cache; named volumes are only listed. The guard classifies the dry run as read and `--apply` as destroy. The working agreement places git worktrees in `.cache/<YYYYMMDD>_worktrees/<name>/` |
| 0.3.4 | 2026-12-01 | Security fixes from the v0.3.3 review: the guard trusts its own tools only in the real runtime folder (a planted `agent_watch.py`, `sessions.py`, `update.py`, or `ccrew` elsewhere was read-class, CWE-427) and reads interpreter flags such as `python3 -I`; the watchdog state cannot be redirected through symlinks (CWE-59), report fields are cleaned and quoted (no forged lines), one watcher per session is enforced with `flock`, polling is not looping, agents without a meta file and very long transcript lines are handled |
| 0.3.3 | 2026-12-01 | Agent watchdog: `agent_watch.py` flags background agents that are stalled (no output for 15 minutes), erroring, or looping; a PostToolUse hook on the Agent tool makes the orchestrator start it; the working agreement and the `orchestration` skill (Watchdog) say how to diagnose and mitigate |
| 0.3.2 | 2026-11-30 | `sessions move --map OLD=NEW` (repeatable, longest prefix wins) for a session whose folder is a parent of the folder that moved, or that worked in several folders; without it, paths under a moved subfolder became `<target>/<sub>/...` |
| 0.3.1 | 2026-11-29 | `sessions move/delete/restore` stop a live session first (SIGTERM to its process, children, and background terminal host; SIGKILL after 5 s; only when the start time and pid namespace prove the process, re-checked before every signal; otherwise refused as before) instead of refusing it; only the session running the command is refused; the "CLIs found" line no longer lists local tools (sort, tree, uniq, service, ...) |
| 0.3.0 | 2026-11-29 | Permission modes (strict default, ask, yolo) through one fail-closed PreToolUse hook, crew-guard, with a catalog of 60+ CLI groups, `ccrew mode --local/--global`, and three independent bypass reviews; agent cap 20 whatever the machine, plus a "spawn N" rule; permanent install command (`main/SETUP.md` resolves the newest release) and auto-update (auto, notify, off); `ccrew sessions` and the `session-manager` skill move or delete sessions between project folders, with backup, restore, and `--purge` |
| 0.2.2 | 2026-11-28 | Work-item tree in the working agreement and `orchestration`: milestone, program, user story or epic, task, sub-task or bug sub-task, each with an owner, Ready, and Done, agreed in a two-round discussion between delivery-program-manager, product-manager, tech-lead, backend-engineer, and qa-engineer. Tests run once per story or epic; tasks run static checks and the build and get a review by another role; defect routing. Wording aligned in 5 agents and 12 skills |
| 0.2.1 | 2026-11-28 | `SETUP.md` detects an existing global install and recommends the bare minimum for a project; it reminds the user to restart running sessions. README: install scenario for a project on top of a global install, agent and skill precedence, and three known limitations (duplicate working agreement, bare-name collisions with `/add-dir` agents, global reply language) |
| 0.2.0 | 2026-11-28 | One-prompt install (`SETUP.md`, `install/`, `templates/`); working agreement; epic delivery and test rules; solve-before-asking escalation; Mermaid and currency formats; `code-review` renamed `code-change-review`; jurisdiction-neutral legal skills; skill descriptions ≤250 characters; `finops-analyst` (36 agents) and `finops-governance` (176 skills); machine limits measured at install; engineering-quality and image-pinning rules; installer hardened after an independent review; project renamed from koding-server to claude-crew, plugin name `agent-crew` |
