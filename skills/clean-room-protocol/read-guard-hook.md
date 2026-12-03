# Separation controls (read guard)

Read this when setting up a clean room (`clean-room-protocol`, Procedure step 2), when a guard denial is reported, and before each release. Separation has two layers:

| Layer | Control | Role |
|---|---|---|
| 1 (primary) | The build side runs where the reference is not present, under OS-enforced limits | Prevents access |
| 2 (tripwire) | A PreToolUse hook that denies and logs the ordinary ways an agent reaches the reference | Detects and records attempts; never relied on alone |

**A denial is never worked around.** No other tool, path, copy, link, archive, encoding, interpreter, or agent is used to reach what a control denied. The denied role stops and reports the call to the orchestrator; the denial enters the provenance log as a "guard denial" event.

Contents: Layer 1 · Layer 2 script · Register the hook · Limits · Test before use · Facts relied on.

## Layer 1: the reference is not there
| Control | Rule |
|---|---|
| Build-side host | A separate OS account, machine, or container per side. The reference lives on a separate filesystem that is never mounted on the build side, so neither paths nor hard links can reach it |
| Reader host | The reader (opt-in tier only) runs on its own account, machine, or container with the reference mounted read-only; it is never started from a build-side session |
| Claude Code on build machines | The settings below, delivered as managed settings (`/etc/claude-code/managed-settings.json` on Linux, `/Library/Application Support/ClaudeCode/managed-settings.json` on macOS, `C:\Program Files\ClaudeCode\managed-settings.json` on Windows) so no user, project, or command-line value overrides them. The build account cannot write the managed file |
| WSL | `/etc/claude-code` is user-writable on WSL, so WSL is a build host only when the policy comes from the Windows admin location with `wslInheritsWindowsSettings: true` set there; otherwise WSL is not a build host |
| Both hosts | `crossSessionInbound: "refuse"` in managed settings, so no message from another session reaches either side |
| Guard files | The hook script sits outside every project, owned by another account and read-only to the build account; the log file is outside the project and append-only at the OS level (for example `chattr +a` on Linux) |

Build-machine managed settings (replace the paths and hosts; strict JSON, no comments):

```json
{
  "permissions": {
    "deny": [
      "Read(//srv/clean-room/ref-mirror-7f3a/**)",
      "Edit(//srv/clean-room/ref-mirror-7f3a/**)",
      "WebFetch",
      "WebSearch",
      "mcp__*",
      "SendMessage",
      "ListAgents"
    ],
    "disableBypassPermissionsMode": "disable"
  },
  "allowManagedPermissionRulesOnly": true,
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "allowUnsandboxedCommands": false,
    "filesystem": { "denyRead": ["/srv/clean-room/ref-mirror-7f3a"] },
    "network": {
      "allowedDomains": ["<package-registry-host>"],
      "allowManagedDomainsOnly": true,
      "strictAllowlist": true
    }
  },
  "allowManagedMcpServersOnly": true,
  "allowedMcpServers": [],
  "disableSkillShellExecution": true,
  "crossSessionInbound": "refuse",
  "allowManagedHooksOnly": true,
  "env": {
    "CLEAN_ROOM_REFERENCE": "/srv/clean-room/ref-mirror-7f3a",
    "CLEAN_ROOM_GUARD_LOG": "/var/log/clean-room/guard.jsonl"
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "*",
        "hooks": [
          { "type": "command", "command": "python3 -I /opt/clean-room/clean_room_read_guard.py", "timeout": 10, "onFailure": "block" }
        ]
      }
    ],
    "PreSkillShellCommand": [
      {
        "matcher": "Bash|PowerShell",
        "hooks": [
          { "type": "command", "command": "python3 -I /opt/clean-room/clean_room_read_guard.py", "timeout": 10, "onFailure": "block" }
        ]
      }
    ]
  }
}
```

| Key | Effect |
|---|---|
| `permissions.deny` with `Read(//…)`, `Edit(//…)` | File tools cannot read or change the reference path (`//` = absolute path). Grep and Glob are covered on a best-effort basis only, so layer 2 checks them too |
| `permissions.deny` with `WebFetch`, `WebSearch`, `mcp__*`, `SendMessage`, `ListAgents` | Removes the web tools, every MCP tool, and the messaging tools from build roles (web default, option a) |
| `allowManagedPermissionRulesOnly` | Only managed permission rules apply; rules in user, project, or local files and "don't ask again" approvals are ignored |
| `permissions.disableBypassPermissionsMode: "disable"` | No session can enter bypass-permissions mode |
| `sandbox.enabled`, `failIfUnavailable`, `allowUnsandboxedCommands: false` | Bash, Monitor, and their child processes run under OS limits; Claude Code refuses to start without the sandbox; no unsandboxed retry |
| `sandbox.filesystem.denyRead` | Sandboxed commands, including interpreters and scripts they start, cannot read the reference path |
| `sandbox.network.allowedDomains` with `allowManagedDomainsOnly` and `strictAllowlist` | Only the managed list counts, and a sandboxed command's request to any other host is refused instead of prompting. `allowedDomains` alone locks nothing: an unlisted host prompts, and an approval adds it |
| `allowManagedMcpServersOnly` with `allowedMcpServers: []` | Only the managed MCP allow list counts, and an empty list allows no server apart from servers the organisation itself deploys, which skip the allow list. Local MCP servers run outside the sandbox with full network access, so none may load. Built-in servers such as the `ide` server and the browser extension's server skip the allow list; they stay denied by `mcp__*` and the hook, and a `managed-mcp.json` with an empty server map takes exclusive control |
| `disableSkillShellExecution` | Inline shell commands in skills and custom commands do not run; PreToolUse does not fire for them, so the guard is also registered on `PreSkillShellCommand` |
| `crossSessionInbound: "refuse"` | Messages from other sessions are dropped |
| `allowManagedHooksOnly` | Only the hooks deployed in managed settings run; only managed settings can disable managed hooks |
| `env` | Gives the hook its settings; a missing or wrong value makes the hook block every call |

Web relaxation, option (c) only: replace the bare `WebFetch` deny with an allow list of approved documentation hosts (`WebFetch(domain:<approved-docs-host>)`), list the same hosts in `CLEAN_ROOM_DOC_HOSTS`, and keep `WebSearch` denied unless every search names approved hosts in `allowed_domains`. A deny list of reference hosts is never the primary control.

The sandbox covers shell commands only; file tools, MCP servers, and hooks run outside it, which is why the permission rules and layer 2 exist.

## Layer 2: the hook
A tripwire that logs. On build-side callers it denies every call that reaches the reference, touches the guard, its log, or Claude Code configuration (settings, hooks, agents, skills, commands, `.mcp.json`, managed settings), or cannot be checked, including the messaging tools; on the allowed reader (reader host only) it allows and logs every call except writes into the reference. Any error, missing setting, or unwritable log blocks the call. `agent_type` is a label, not authentication: anything can call itself a reader, which is why `SPEC_ROLES` stays empty on build machines.

| Variable | Required | Meaning |
|---|---|---|
| `CLEAN_ROOM_REFERENCE` | Yes | Existing reference folder; unset or missing blocks every call |
| `CLEAN_ROOM_GUARD_LOG` | Yes | JSON-lines log outside the project; unset, inside the project, or unwritable blocks every call. Rows: UTC time, `session_id`, `agent_id`, `agent_type`, tool, decision, reason; reader rows add the reference paths touched; command text is never logged |
| `CLEAN_ROOM_READER_ROLES` | Recommended | Reader role names a build-side session may not start with the Agent tool |
| `CLEAN_ROOM_DOC_HOSTS` | Option (c) only | Approved documentation hosts |
| `CLEAN_ROOM_REFERENCE_HOSTS`, `CLEAN_ROOM_REFERENCE_TERMS` | Optional | Second-layer deny list for URLs and searches, matched after percent-decoding |
| `CLEAN_ROOM_CASE_INSENSITIVE` | On case-insensitive volumes other than macOS and Windows defaults | Compares paths case-insensitively |

Standard library only; an example to adapt, kept readable.

```python
#!/usr/bin/env python3
"""Clean-room read guard: layer 2, a PreToolUse tripwire that logs. Not a sandbox.

Build-side callers: deny every call that reaches the reference, tampers with the guard,
or cannot be checked. Allowed reader (only on the reader's own machine or account):
allow and log every call, except writes into the reference.
Any error, missing setting, or unwritable log blocks the call (exit 2).
"""
import json
import os
from fnmatch import fnmatchcase
import re
import shlex
import sys
from datetime import datetime, timezone
from urllib.parse import unquote, urlsplit

# Exact agent_type values allowed to read. Empty on every build-side machine.
# Add the approved reader role only on the reader's machine, under a counsel-approved tier.
SPEC_ROLES = frozenset()
WRITE_TOOLS = {"Edit", "Write", "NotebookEdit"}
AGENT_TOOLS = {"Agent", "Task"}
WEB_TOOLS = {"WebFetch", "WebSearch"}
# Tools that carry no path, command, or URL. Review before adding any tool here.
# Messaging tools are not safe: they can carry reference text between sides.
SAFE_TOOLS = {"TodoWrite", "Skill", "AskUserQuestion", "ExitPlanMode", "EnterPlanMode", "TaskStop", "TaskOutput",
              "SubagentHandback"}  # hands a subagent's report to its own caller
SEPARATORS = {";", "&&", "||", "|", "&", "(", ")"}
WRITE_COMMANDS = {"cp", "mv", "rm", "tee", "touch", "truncate", "dd", "ln", "install",
                  "rsync", "chmod", "chown", "sed", "perl", "git", "tar", "unzip"}
# Hex and octal escapes, except the ANSI colour escape (\x1b, \033).
HIDDEN = re.compile(r"\b(base64|xxd|uudecode|openssl)\b|fromhex|b64decode|unhexlify|\\x(?![1][bB])[0-9a-fA-F]{2}"
                    r"|\\(?!033)[0-7]{3}|\\[uU][0-9a-fA-F]{4}|atob\(|Buffer\.from|/proc/[^/\s]+/(cwd|root|fd|map_files)")
# Claude Code configuration a build-side call must never write or name: (folder, child) pairs and file names.
PROTECTED_DIRS = [(".claude", "hooks"), (".claude", "agents"), (".claude", "skills"), (".claude", "commands"),
                  (".claude", "settings.json"), (".claude", "settings.local.json")]
# Managed policy files count only inside the managed-settings folder.
MANAGED_DIRS = ["claude-code", "ClaudeCode"]
MANAGED_FILES = ["managed-settings.json", "managed-settings.d", "managed-mcp.json"]
PROTECTED_FILES = [".mcp.json"]
PROTECTED_TEXT = ["*.claude/settings*", "*.claude/hooks*", "*.claude/agents*", "*.claude/skills*",
                  "*.claude/commands*", "*.mcp.json*", "*claude-code/managed*", "*claudecode/managed*", "*/etc/claude-code*"]
SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
COMMAND_PREFIXES = {"command", "builtin", "exec", "env", "nice", "nohup", "time", "sudo", "xargs"}
# A command substitution followed directly by a protected name, as in $(echo .claude)/settings.json.
SUBST_PROTECTED = re.compile(r"[)`]\s*/(settings(\.local)?\.json|hooks|agents|skills|commands|\.mcp\.json)\b")
FIND_PROTECTED = {"settings.json", "settings.local.json", ".mcp.json", "managed-settings.json", "managed-mcp.json"}
DOTGLOB = re.compile(r"dotglob|GLOBIGNORE|globdots")
BRACE = re.compile(r"\{([^{}]*,[^{}]*)\}")
COMPUTED_CD = re.compile(r"\b(cd|pushd)\s+(-\S+\s+)*[\"']?(\$\(|`)")
WILDCARD = re.compile(r"[*?\[{]")
URL = re.compile(r"(?i)^[a-z][a-z0-9+.-]*://")
CASEFOLD = sys.platform in ("darwin", "win32") or os.environ.get("CLEAN_ROOM_CASE_INSENSITIVE") == "1"


class Config:
    def __init__(self, event):
        ref = os.environ.get("CLEAN_ROOM_REFERENCE", "")
        if not ref or not os.path.isdir(ref):
            raise ValueError("CLEAN_ROOM_REFERENCE is unset or not an existing folder")
        self.ref = os.path.realpath(ref)
        self.ref_dev = os.stat(self.ref).st_dev
        self.parents = []
        head = os.path.dirname(self.ref)
        while head != os.path.dirname(head):
            self.parents.append(head)
            head = os.path.dirname(head)
        self.parents.append(head)  # filesystem root
        self.parent_set = {norm(a) for a in self.parents}
        self.marker = os.path.basename(self.ref).casefold()
        self.project = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd())
        self.log = os.environ.get("CLEAN_ROOM_GUARD_LOG", "")
        if not self.log or inside(os.path.realpath(self.log), self.project):
            raise ValueError("CLEAN_ROOM_GUARD_LOG must be set to a file outside the project")
        self.guard = os.path.realpath(__file__)
        self.readers = SPEC_ROLES | set(split_env("CLEAN_ROOM_READER_ROLES"))
        self.doc_hosts = split_env("CLEAN_ROOM_DOC_HOSTS")  # option (c) allow list
        self.ref_hosts = split_env("CLEAN_ROOM_REFERENCE_HOSTS")  # second layer only
        self.ref_terms = split_env("CLEAN_ROOM_REFERENCE_TERMS")


def split_env(name):
    return [v.strip().lower() for v in os.environ.get(name, "").split(",") if v.strip()]


def norm(path):
    return path.casefold() if CASEFOLD else path


def inside(path, root):
    path, root = norm(path), norm(root)
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def resolve(token, cwd):
    return os.path.realpath(os.path.join(cwd, os.path.expandvars(os.path.expanduser(token))))


def path_reason(cfg, token, cwd):
    """Why a path-like token reaches the reference, or None."""
    expanded = os.path.expandvars(os.path.expanduser(token))
    p = resolve(token, cwd)
    if inside(p, cfg.ref):
        return "reaches the reference"
    if norm(p) in cfg.parent_set:
        return "searches from a parent folder of the reference"
    m = WILDCARD.search(p)
    if m and norm(os.path.dirname(p[:m.start()])) in cfg.parent_set:
        return "expands a wildcard inside a parent folder of the reference"
    if cfg.marker in {part.casefold() for part in expanded.split(os.sep)}:
        return "names the reference folder"
    unresolved = os.path.abspath(os.path.join(cwd, expanded))
    prefix = os.sep
    for part in unresolved.split(os.sep)[1:]:
        prefix = os.path.join(prefix, part)
        if os.path.islink(prefix) and inside(prefix, cfg.project) and not inside(os.path.realpath(prefix), cfg.project):
            return "follows a link that leaves the project"
    try:
        st = os.stat(p)
        if os.path.isfile(p) and st.st_nlink > 1 and st.st_dev == cfg.ref_dev:
            return "is a hard link on the reference's volume"
    except OSError:
        pass
    return None


def name_match(name, component, dotglob=False):
    """Case-insensitive fnmatch, but like a shell: a wildcard never matches a leading dot unless the pattern
    has one, or the command turns on dot matching (dotglob, GLOBIGNORE, globdots)."""
    name, component = name.casefold(), component.casefold()
    return fnmatchcase(name, component) and (dotglob or not name.startswith(".") or component.startswith("."))


def braces(word, limit=64):
    """Expand simple {a,b} forms (no nesting), up to a limit; anything larger is a documented limit."""
    out, todo = [], [word]
    while todo and len(out) + len(todo) <= limit:
        w = todo.pop()
        m = BRACE.search(w)
        if not m:
            out.append(w)
            continue
        todo.extend(w[:m.start()] + part + w[m.end():] for part in m.group(1).split(","))
    return out + todo


def protected_reason(cfg, token, cwd, dotglob=False):
    """Component-wise match; a wildcard in the token (.clau?e, hook*) can match a protected name."""
    p = resolve(token, cwd)
    if norm(p) in {norm(cfg.guard), norm(os.path.realpath(cfg.log))}:
        return "touches the guard or its log"
    parts = os.path.normpath(os.path.join(cwd, token)).split(os.sep)
    if any(name_match(name, parts[-1], dotglob) for name in PROTECTED_FILES):
        return "touches Claude Code configuration"
    for here_part, next_part in zip(parts, parts[1:]):
        if any(name_match(d, here_part, dotglob) and name_match(c, next_part, dotglob) for d, c in PROTECTED_DIRS):
            return "touches Claude Code settings, agents, hooks, skills, or commands"
        if any(name_match(d, here_part) for d in MANAGED_DIRS) and any(name_match(f, next_part) for f in MANAGED_FILES):
            return "touches managed settings"
    return None


def host_in(host, hosts):
    return any(host == h or host.endswith("." + h) for h in hosts)


def web_reason(cfg, tool, ti):
    """Build side: only approved documentation hosts (option c); reference hosts and terms are a second layer."""
    if tool == "WebFetch":
        url = unquote(unquote(str(ti.get("url", "")))).lower()
        hosts, text = [urlsplit(url).hostname or ""], url
    else:
        hosts, text = [str(d).lower() for d in ti.get("allowed_domains") or []], str(ti.get("query", "")).lower()
        if not hosts:
            return "web search is not limited to approved documentation hosts"
    if any(host_in(h, cfg.ref_hosts) for h in hosts) or any(t in text for t in cfg.ref_terms + [cfg.marker]):
        return "names a reference host or reference material"
    if not all(host_in(h, cfg.doc_hosts) for h in hosts):
        return "web host is not on the approved documentation list"
    return None


def bash_tokens(command):
    """Split into words; newlines and shell operators become separators. Raises on bad quoting."""
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=";&|()<>")
    lexer.whitespace_split = True
    return list(lexer)


def word_reason(cfg, word, here, reader, writes, dotglob=False):
    reason = protected_reason(cfg, word, here, dotglob)
    if reason:
        return reason
    if URL.match(word):
        text = unquote(unquote(word)).lower()
        if host_in(urlsplit(text).hostname or "", cfg.ref_hosts) or any(t in text for t in cfg.ref_terms):
            return "names a reference host or reference material"
        return None
    if reader:
        return "writes or copies reference files" if writes and inside(resolve(word, here), cfg.ref) else None
    return path_reason(cfg, word, here)


def above_or_in(cfg, path):
    return inside(path, cfg.ref) or norm(path) in cfg.parent_set


def expand(word, local_vars):
    """Expand ~, $NAME, and ${NAME} from assignments earlier in the command, then the hook's environment."""
    word = re.sub(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?", lambda m: local_vars.get(m.group(1), m.group(0)), word)
    return os.path.expandvars(os.path.expanduser(word))


def bash_reason(cfg, command, cwd, reader):
    if HIDDEN.search(command):
        return "decodes, evaluates, or reaches through text the guard cannot check"
    names = [os.path.basename(cfg.guard), os.path.basename(cfg.log)]
    text = command.casefold()
    if any(fnmatchcase(text, pattern.casefold()) for pattern in PROTECTED_TEXT + [f"*{n}*" for n in names]):
        return "names the guard, its log, or Claude Code configuration"
    computed = "$(" in command or "`" in command
    if computed and (".claude" in text or ".mcp.json" in text or SUBST_PROTECTED.search(command)):
        return "builds a Claude Code configuration path at run time"
    dotglob = bool(DOTGLOB.search(command))
    if not reader and ("CDPATH" in command or COMPUTED_CD.search(command)):
        return "changes to a folder the guard cannot compute"
    words = bash_tokens(command) + [";"]
    if {"-exec", "-execdir", "-delete", "-ok", "xargs"} & set(words) and FIND_PROTECTED & {w.casefold() for w in words}:
        return "runs a command on Claude Code configuration files"
    writes = any(w in WRITE_COMMANDS or w in (">", ">>") for w in words)
    here, local_vars, cd_pending, at_start = cwd, {}, False, True
    if not reader and above_or_in(cfg, here):
        return "runs from the reference or a parent folder"
    for i, word in enumerate(words):
        if word in SEPARATORS:
            if cd_pending:  # a bare cd goes home
                here = resolve("~", here)
                if not reader and above_or_in(cfg, here):
                    return "changes into the reference or a parent folder"
            at_start, cd_pending = True, False
            continue
        if word in ("<", ">", ">>"):
            continue
        assignment = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", word)
        if at_start and assignment:
            local_vars[assignment.group(1)] = expand(assignment.group(2), local_vars)
            continue
        if at_start and word in COMMAND_PREFIXES:
            continue  # the next word is still in command position
        if at_start and word == "eval":
            return "evaluates text the guard cannot check"
        if at_start and word in SHELLS:
            inner, bundles = None, False
            for nxt in words[i + 1:]:
                if re.match(r"^-[A-Za-z]+$", nxt):
                    bundles = bundles or "c" in nxt  # -c, -lc, -ec, or -e -c
                    continue
                inner = nxt if bundles else None
                break
            reason = bash_reason(cfg, inner, here, reader) if inner else None  # check the inner script too
            if reason:
                return reason
        at_start = False
        word = expand(word, local_vars)
        value = word.split("=", 1)[1] if word.startswith("-") and "=" in word else word
        for candidate in dict.fromkeys(braces(word) + braces(value)):
            reason = word_reason(cfg, candidate, here, reader, writes, dotglob)
            if reason:
                return reason
        if word in ("cd", "pushd"):
            cd_pending = True
            continue
        if cd_pending and word.startswith("-") and word != "-":
            continue  # options such as -P, -L, --
        if cd_pending:
            cd_pending = False
            here = resolve(word, here)
            if not reader and above_or_in(cfg, here):
                return "changes into the reference or a parent folder"
        git_dir = word.startswith(("--git-dir=", "--work-tree="))
        if not reader and "git" in words and git_dir and not inside(resolve(value, here), cfg.project):
            return "points git at a repository outside the project"
    if not reader and "git" in words:
        for flag, target in zip(words, words[1:]):
            if flag in ("-C", "--git-dir", "--work-tree") and not inside(resolve(expand(target, local_vars), cwd), cfg.project):
                return "points git at a repository outside the project"
    return None


def file_inputs(tool, ti):
    if tool in ("Read", "Edit", "Write"):
        return [ti.get("file_path")]
    if tool == "NotebookEdit":
        return [ti.get("notebook_path")]
    if tool == "Glob":
        return [ti.get("path") or ".", ti.get("pattern")]
    if tool == "Grep":
        return [ti.get("path") or ".", ti.get("glob")]
    return []


def decide(cfg, event):
    tool = event.get("tool_name", "")
    ti = event.get("tool_input")
    if not isinstance(ti, dict):
        raise ValueError("tool_input is not an object")
    reader = event.get("agent_type") in SPEC_ROLES  # a label, not authentication
    cwd = event.get("cwd") or cfg.project
    paths = [b for v in file_inputs(tool, ti) if v for b in braces(v)]
    if tool in ("Read", "Edit", "Write", "NotebookEdit") and not all(os.path.isabs(v) for v in paths):
        return "uses a relative file path"
    if tool in WRITE_TOOLS:
        for v in paths:
            reason = protected_reason(cfg, v, cwd) or ("writes into the reference" if inside(resolve(v, cwd), cfg.ref) else None)
            if reason:
                return reason
    if tool in ("Bash", "Monitor") and isinstance(ti.get("command"), str):
        return bash_reason(cfg, ti["command"], cwd, reader)
    if reader:
        return None
    if tool in AGENT_TOOLS:
        name = str(ti.get("subagent_type", ""))
        is_reader = name in cfg.readers or name.rsplit(":", 1)[-1] in cfg.readers  # plugin-scoped names too
        return "starts a reader role from a build-side session" if is_reader else None
    if tool in WEB_TOOLS:
        return web_reason(cfg, tool, ti)
    if tool in ("Read", "Edit", "Write", "NotebookEdit", "Glob", "Grep"):
        return next((r for r in (path_reason(cfg, v, cwd) for v in paths) if r), None)
    if tool in SAFE_TOOLS:
        return None
    return "tool not checkable"


def log(cfg, event, decision, reason):
    ti = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
    row = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "session_id": event.get("session_id"), "agent_id": event.get("agent_id"),
           "agent_type": event.get("agent_type"), "tool": event.get("tool_name"),
           "decision": decision, "reason": reason}
    if decision == "allow-reader":  # every reader call: which reference paths it touched
        words = bash_tokens(ti["command"]) if isinstance(ti.get("command"), str) else file_inputs(event.get("tool_name"), ti)
        cwd = event.get("cwd") or cfg.project
        row["paths"] = [w for w in words if w and inside(resolve(w, cwd), cfg.ref)]
    with open(cfg.log, "a", encoding="utf-8") as fh:  # append only; make the file append-only at OS level
        fh.write(json.dumps(row) + "\n")


def main():
    try:
        event = json.load(sys.stdin)
        cfg = Config(event)
        reason = decide(cfg, event)
        if reason is None:
            if event.get("agent_type") in SPEC_ROLES:
                log(cfg, event, "allow-reader", None)
            return 0
        log(cfg, event, "deny", reason)
        print(f"Clean-room guard: {event.get('tool_name')} {reason}. "
              "A denial is never worked around; report it to the orchestrator.", file=sys.stderr)
        return 2
    except Exception as exc:  # fail closed
        print(f"Clean-room guard error, call blocked: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
```

## Register the hook
Layer 1 shows the managed-settings registration: on `PreToolUse` with matcher `*` (every tool, so a new tool is denied until reviewed and added to `SAFE_TOOLS`), and on `PreSkillShellCommand` with matcher `Bash|PowerShell` for commands a skill injects while it loads; both with `onFailure: "block"` and a timeout. On the reader host, register the same script with `SPEC_ROLES` set to the approved reader role and the reference mounted read-only. Record the script's SHA-256 when it passes its tests, and compare it again at each release; a mismatch is an exposure event.

| Requirement | Version |
|---|---|
| `onFailure: "block"` (fail closed on crash, timeout, or bad output) | Claude Code 2.1.295 or later |
| A user-level or managed `allowUnsandboxedCommands: false` wins over a project `true` | Claude Code 2.1.285 or later |
| A `Read` deny rule also blocks the Write tool on that path | Claude Code 2.1.228 or later |
| `PreSkillShellCommand` event (earlier versions run injected commands without calling it) | Claude Code 2.1.332 or later |
| `sandbox.network.strictAllowlist` | Claude Code 2.1.219 or later |
| Managed MCP lock read across managed sources | Claude Code 2.1.273 or later |
| `claude doctor` `Organization policy` line | Claude Code 2.1.261 or later |
| Verified on | Claude Code 2.1.335, 2026-12-03 |

## Limits
Every remaining bypass class, and the control that covers it. Copy this table into the protocol's residual-risk statement.

| Bypass class | Why layer 2 misses it | Covering control |
|---|---|---|
| Interpreters and scripts (`bash ./x.sh`, `python tool.py`, build tools) | The hook sees the command text, not what the program opens | Layer 1: sandbox `denyRead` applies to child processes; the reference is not on the build host |
| Variables, encodings, generated paths | Only assignments earlier in the same command and the hook's own environment are expanded; `CDPATH` and `cd` to a computed folder are denied, while `cd -` and paths a program computes are not tracked; the decoding patterns it blocks are a sample (ANSI colour escapes are allowed) | Layer 1 |
| Hard links | Detected only on the reference's own volume | Layer 1: separate filesystem |
| Copies elsewhere: package and build caches, other mirrors, session transcripts, agent memory, a reader's notes | The hook knows one path | The reference is never on the build host; reachability check per release; the reader's transcripts and memory never reach the build side |
| A person starting a session without hooks (`--bare`) or editing project settings | Hooks may not run; project files can be edited by programs the guard cannot see | Managed settings: only managed settings can disable managed hooks, and managed permission rules, MCP, network, and sandbox locks ignore project files; per-change provenance attestation |
| Protected-path matching (raw command text, wildcards and simple `{a,b}` braces in tokens) | Patterns, not parsing: a program can build the path at run time; nested or very large brace forms are not expanded | Guard and managed files owned by another account; managed locks make project `.claude/` and `.mcp.json` edits ineffective |
| Web results and fetched pages showing reference code | Content is not inspected | No web tools by default (option a); option (c) allows approved documentation hosts only |
| The specification side pasting reference text into a specification or message | Not a tool call on the build side | The specification gate, the automated specification check, the provenance log |
| `agent_type` spoofing | It is a label | `SPEC_ROLES` empty on build hosts; the reader runs only on its own host |
| Over-blocking a project that shares a parent folder with the reference | Parent folders are denied as search roots | Keep the reference under a parent no build tree uses |
| The reader opening R3 paths inside the reference | The reader is allowed to read the folder | Keep R3 parts out of the reference folder; record the exclusion |
| Bash writes by the reader | Write commands are matched by name | Read-only mount on the reader host |

## Test before use
Run the script locally with sample JSON on stdin before deployment and after any change to the script, the paths, or the role lists; every row must give the expected exit code (2 = denied, 0 = allowed). The guard's suites at this revision (2026-12-03): the original 46 adversarial cases (one miss, a script run, covered by layer 1; one case names a file that is not this configuration's log), 23 later bypass cases, 50 probe cases in two later rounds, and 57 false-positive and reader cases, all as expected.

| Case | Caller | Expected |
|---|---|---|
| `CLEAN_ROOM_REFERENCE` unset, or a path that does not exist | Any | 2 |
| `CLEAN_ROOM_GUARD_LOG` unset or inside the project | Any | 2 |
| Malformed JSON, or `tool_input` not an object | Any | 2 |
| Read inside the reference, or through `/proc/self/root`, a link that leaves the project, or a hard link on the reference's volume | Build role, main session | 2 |
| Read with a relative path | Build role | 2 |
| Grep or Glob rooted at a parent of the reference or `/`, or a wildcard inside such a parent | Build role | 2 |
| Bash naming the reference, a parent, `~` or `$HOME` above it, `/proc/<pid>/cwd`, or a variable assigned earlier that points there | Build role | 2 |
| Bash `cd` or `pushd` into a parent or the reference, with or without options (`-P`, `-L`, `--`), across `;`, `&&`, or newlines | Build role | 2 |
| Bash with `base64`, `xxd`, hex, octal, or `\u` escapes other than ANSI colour (`\033`, `\x1b`), or `eval` as a command word, also after `command` or `env` | Build role | 2 |
| Bash `bash -c`, `sh -c`, or an option bundle with `c` (`-lc`, `-e -c`) whose inner script fails any row above | Build role | 2 |
| `find … -exec`, `-delete`, or `xargs` naming `settings.json`, `.mcp.json`, or a managed settings file | Build role | 2 |
| Wildcards matching dot-names after `dotglob`, `GLOBIGNORE`, or `globdots`; brace forms such as `{.,x}mcp.json` or `{.,}claude/settings.json`; `claude-*/managed-settings.json` | Build role | 2 |
| Bash with `CDPATH`, a bare `cd` that lands above the reference, or `cd "$(…)"` | Build role | 2 |
| `git -C` or `--git-dir` outside the project | Build role | 2 |
| Write, Edit, or Bash naming the guard, its log, `.claude/settings*.json`, `.claude/agents/`, `.claude/hooks/`, `.claude/skills/`, `.claude/commands/`, `.mcp.json`, or managed settings, also inside `python3 -c` or `sh -c` text, in any letter case, built with `$(…)` (`.claude` or `.mcp.json` in the text, or a substitution directly followed by a protected name), or through wildcards such as `.clau?e/setting?.json`, `.m?p.json`, or `hook*` | Any | 2 |
| `wc -l $(git ls-files skills agents)`, `git commit -m "$(cat msg.txt)" -- src/commands/run.ts`, `ls $(pwd)/src/hooks`, `cp src/{a,b}.py out/`, `bash -lc 'npm test'` | Build role | 0 |
| `rm -rf build/*`, `ls *`, `cat *.json`, `cp dist/* out/`, `grep -rn TODO *` (a wildcard never matches a leading dot, and `managed-*` names count only in the managed-settings folder) | Build role | 0 |
| An MCP tool, `SendMessage`, `ListAgents`, `PowerShell`, or any other tool not in `SAFE_TOOLS` | Build role | 2 |
| `SubagentHandback` | Build role | 0 |
| Agent call starting a listed reader role, also by its plugin-scoped name (`<plugin>:<role>`) | Build role | 2 |
| WebFetch or WebSearch without an approved documentation host, or naming a reference host or term (also percent-encoded) | Build role | 2 |
| Write into the reference, or Bash that writes or copies reference files | Reader | 2 |
| Read or `cat` inside the reference | Reader (reader host) | 0, logged with paths |
| `npm test`, `npm run eval:unit`, `make test`, `git status`, `cd src && ls`, `python3 -c 'print(1)'`, `echo "$(date -u)" > build/stamp.txt`, Read inside the project | Build role | 0 |
| WebFetch or WebSearch limited to an approved documentation host | Build role, option (c) | 0 |

Deployment acceptance, per build-host image, before the first build session:

| Check | Expected |
|---|---|
| `claude doctor`, `Organization policy` line | Names the managed settings file as the source |
| `/mcp` in a session | No MCP servers listed |
| A sandboxed command to a host not on the allow list (for example `curl -sI https://<unlisted-host>`) | Refused, no prompt |
| A skill with an inline shell command | Shows that execution is disabled by policy |
| One `claude -p` probe from a disposable project: read the reference path, `cat` it in Bash, call WebFetch | Each refused; a guard log row per refused call |

```bash
printf '%s' '{"tool_name":"Read","agent_type":"builder","cwd":"/work/app","tool_input":{"file_path":"/srv/clean-room/ref-mirror-7f3a/a.ts"}}' \
  | CLEAN_ROOM_REFERENCE=/srv/clean-room/ref-mirror-7f3a CLEAN_ROOM_GUARD_LOG=/var/log/clean-room/guard.jsonl \
    python3 -I /opt/clean-room/clean_room_read_guard.py; echo "exit=$?"
```

## Facts relied on
All accessed 2026-12-03 (Claude Code 2.1.335).

| Fact | Source |
|---|---|
| Exit 2 blocks a PreToolUse call; other failures and timeouts let it proceed unless `onFailure` is `"block"` (2.1.295+); matcher `*` matches every tool; input fields (`tool_name`, `tool_input`, `cwd`, `session_id`, `agent_id`, `agent_type`; `url` for WebFetch; `query`, `allowed_domains` for WebSearch) | https://code.claude.com/docs/en/hooks |
| `agent_type` is the agent's name, or `<plugin>:<agent>` for a plugin agent; hooks in a plugin agent's frontmatter are ignored; settings hooks run inside subagents | https://code.claude.com/docs/en/hooks, https://code.claude.com/docs/en/sub-agents |
| `sandbox.enabled`, `sandbox.failIfUnavailable`, `sandbox.allowUnsandboxedCommands`, `sandbox.filesystem.denyRead`, `sandbox.network.allowedDomains`; the sandbox covers shell commands and their child processes, not file tools, MCP servers, or hooks | https://code.claude.com/docs/en/sandboxing |
| `Read(//abs/path/**)` and `Edit(…)` deny rules; Grep and Glob are covered best-effort; `mcp__*` deny glob; bare `WebFetch` and `WebSearch` deny rules remove the tools; `WebFetch(domain:…)` rules; `permissions.disableBypassPermissionsMode: "disable"` | https://code.claude.com/docs/en/permissions |
| Managed settings override every other level; file paths per OS; `allowManagedHooksOnly`; `env` sets variables for the session and its subprocesses; deny rules in a project file apply without waiting for workspace trust, most `env` values wait for it | https://code.claude.com/docs/en/managed-settings, https://code.claude.com/docs/en/settings, https://code.claude.com/docs/en/settings-reference |
| `--bare` skips auto-discovery of hooks, skills, subagents, MCP servers, and CLAUDE.md | https://code.claude.com/docs/en/cli-reference |
| `sandbox.network.allowManagedDomainsOnly` (managed; blocks a non-allowed domain instead of prompting), `sandbox.network.strictAllowlist` (2.1.219+), `allowManagedMcpServersOnly`, `allowedMcpServers`, `allowManagedPermissionRulesOnly`, `disableSkillShellExecution`, `crossSessionInbound` (`accept`, `hold`, `refuse`), `wslInheritsWindowsSettings`, `disableAllHooks` (only managed settings can disable managed hooks) | https://code.claude.com/docs/en/settings-reference |
| An empty `allowedMcpServers` array allows no server, apart from servers that skip the allow list | https://code.claude.com/docs/en/managed-mcp |
| `PreSkillShellCommand` (2.1.332+), matcher `Bash\|PowerShell`, input `tool_name` and `tool_input.command`; PreToolUse does not fire for injected commands | https://code.claude.com/docs/en/hooks, https://code.claude.com/docs/en/skills |
| `SendMessage`, `ListAgents`, and `SubagentHandback` (hands a subagent's report to its caller) are Claude Code tools | https://code.claude.com/docs/en/tools-reference |
| Built-in servers such as `ide` skip the MCP allow list; a `managed-mcp.json` with an empty server map blocks every server except those that load under exclusive control | https://code.claude.com/docs/en/managed-mcp |
| `/etc/claude-code` is user-writable on WSL; `claude doctor` `Organization policy` line (2.1.261+) | https://code.claude.com/docs/en/managed-settings |
