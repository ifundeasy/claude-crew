#!/usr/bin/env python3
"""crew-guard: claude-crew's PreToolUse hook. One decision point for the user's permission mode.

The mode (strict, ask, or yolo) comes from the nearest .claude/claude-crew.local.json, else the global
claude-crew/mode.json, else strict. Each tool call is classified as read, unknown, change, destroy, or secret
(permissions.json holds the CLI catalog). strict and ask only ever restrict: they deny or ask, and leave
everything else to Claude Code's own rules, so a classification mistake can never make Claude Code looser than it
is without the guard. Only yolo allows. Anything the guard cannot parse, and anything that hides its target
behind an unresolved variable, is treated as the dangerous case; an internal error denies the call (fail closed).
The hook runs as `python3 -I`, so nothing planted next to it can be imported. Standard library only; Python 3.8+.
"""
from __future__ import annotations

import fnmatch
import json
import os
import posixpath
import re
import shlex
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG_PATH = HERE / "permissions.json"
MODES = ("strict", "ask", "yolo")
DEFAULT_MODE = "strict"
MODE_RANK = {"strict": 0, "ask": 1, "yolo": 2}  # a request for a looser mode than the current one is the model loosening itself
SEVERITY = {"read": 0, "unknown": 1, "change": 2, "destroy": 3, "secret": 4}
# strict and ask never allow: reads follow Claude Code's normal rules, so a misread command is never auto-approved.
DECISIONS = {
    "strict": {"read": None, "unknown": None, "change": "deny", "destroy": "deny", "secret": "deny"},
    "ask": {"read": None, "unknown": None, "change": "ask", "destroy": "ask", "secret": "deny"},
    "yolo": {"read": "allow", "unknown": "allow", "change": "allow", "destroy": "allow", "secret": "allow"},
}
LOCAL_MODE_FILE = Path(".claude") / "claude-crew.local.json"
GLOBAL_MODE_FILE = Path("claude-crew") / "mode.json"
MAX_DEPTH = 128  # nesting deeper than this is treated as destroy; each level costs O(n), so the bound keeps it linear
MAX_COMMAND_CHARS = 200_000
SUBST = "\x00subst\x00"  # stands in for $(...), `...`, <(...) inside a word
SQ_DOLLAR = "\x01"  # a "$" inside single quotes: literal, never an expansion
PSUBST = "\x05psubst\x05"  # <(...) or >(...): a /dev/fd path, classified on its own, not a hidden argument
QUOTED_BRACE = {"{": "\x02", ",": "\x03", "}": "\x04"}  # braces and commas inside quotes are never expanded

SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "mksh", "ash", "fish", "busybox"}
INTERPRETERS = {"python", "python3", "node", "deno", "perl", "ruby", "php", "lua"}
KEYWORDS = {"if", "then", "else", "elif", "fi", "do", "done", "while", "until", "!", "{", "}", "esac", "coproc"}
HEADERS = {"for", "case", "select", "function"}
# Programs that print what they read. A secret path argument makes them secret.
READERS = {"cat", "less", "more", "head", "tail", "grep", "egrep", "fgrep", "rg", "ag", "sed", "awk", "gawk", "mawk",
           "nawk", "cut", "strings", "xxd", "od", "hexdump", "base64", "source", ".", "cp", "scp", "sftp", "rsync",
           "tac", "nl", "sort", "uniq", "wc", "diff", "diff3", "sdiff", "cmp", "comm", "join", "paste", "fold", "rev",
           "column", "split", "csplit", "zcat", "zgrep", "bzcat", "xzcat", "jq", "yq", "md5sum", "sha1sum",
           "sha256sum", "sha512sum", "bat", "batcat", "view", "vim", "vi", "nano", "emacs", "curl", "wget", "http",
           "https", "xh", "gsutil", "aws", "dd", "install", "openssl", "gpg", "iconv", "tr", "expand", "unexpand",
           "fmt", "pr", "look", "tee", "git"}
GIT_READERS = {"show", "diff", "cat-file", "grep", "blame", "log", "archive"}
AWKS = {"awk", "gawk", "mawk", "nawk"}
ECHOS = {"echo", "printf", "print"}
ENV_DUMPERS = {"export", "declare", "typeset", "readonly", "set", "local"}
SECRET_VAR = re.compile(r"\$\{?[A-Za-z0-9_]*(TOKEN|SECRET|PASSW|API_?KEY|PRIVATE|CREDENTIAL)[A-Za-z0-9_]*", re.I)
SECRETISH = re.compile(r"env|secret|token|cred|passw|\.pem|\.key|id_rsa|id_ed25519|\.ssh|netrc|npmrc|tfstate", re.I)
SAFE_ENV_SUFFIXES = {"example", "sample", "template", "dist", "defaults", "schema"}
PRIVATE_KEY_PREFIXES = ("id_rsa", "id_dsa", "id_ecdsa", "id_ed25519")
SSH_PUBLIC = {"known_hosts", "known_hosts.old", "config", "authorized_keys", "environment"}
SECRET_SUFFIXES = (".aws/credentials", ".netrc", ".npmrc", ".pypirc", ".git-credentials", ".vault-token",
                   ".docker/config.json", ".kube/config", ".config/gcloud/credentials.db",
                   ".config/gcloud/application_default_credentials.json", ".config/gh/hosts.yml",
                   ".claude/.credentials.json", ".pgpass", ".my.cnf", ".s3cfg", ".boto", ".terraformrc",
                   ".config/op/config", ".htpasswd")
SECRET_EXTENSIONS = (".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".tfstate", ".tfstate.backup", ".kdbx",
                     ".ovpn", ".asc", ".gpg")
# A glob is a secret read only when it can reach a secret: dotfile patterns against dotfile secrets (the shell's `*`
# never matches a leading dot), plain patterns only inside a secret folder or when the pattern names a secret.
DOT_PROBES = (".env", ".env.local", ".env.production", ".envrc", ".netrc", ".npmrc", ".pypirc", ".git-credentials",
              ".vault-token", ".pgpass", ".credentials.json", ".my.cnf", ".s3cfg", ".boto")
PLAIN_PROBES = ("id_rsa", "id_ed25519", "id_ecdsa", "x.pem", "x.key", "credentials", "terraform.tfstate", "environ",
                "config.json", "hosts.yml", "x.p12", "x.kdbx")
SECRET_DIRS = (".ssh", ".aws", ".kube", ".docker", ".gnupg", "gh", "gcloud", "op")
SECRET_NAME_HINT = re.compile(r"env|secret|cred|key|pem|token|tfstate|id_|passw|p12|pfx|kdbx", re.I)
SAFE_VARS = {"HOME", "PWD", "OLDPWD", "USER", "LOGNAME", "TMPDIR", "TMP", "TEMP", "SHELL", "CLAUDE_PROJECT_DIR",
             "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_RUNTIME_DIR", "HOSTNAME"}
RISKY_ASSIGNMENT = re.compile(r"^(GIT_\w+|\w*PAGER|EDITOR|VISUAL|LD_\w+|DYLD_\w+|PYTHON\w*|NODE_OPTIONS|BASH_ENV|ENV|"
                              r"PROMPT_COMMAND|PERL5OPT|PERL5LIB|RUBYOPT|LESSOPEN|LESSCLOSE|IFS|PATH)=")
SQL_DESTROY = re.compile(r"\b(drop|truncate|delete|dropdatabase|deleteone|deletemany|findoneanddelete|remove)\b", re.I)
SQL_CHANGE = re.compile(r"\b(insert|insertone|insertmany|update|updateone|updatemany|alter|create|createindex|"
                        r"createcollection|grant|revoke|merge|replace|replaceone|upsert|copy|findoneandupdate|"
                        r"bulkwrite|renamecollection)\b", re.I)
SQL_SHELL_ESCAPE = re.compile(r"\\(!|i\s|ir\s|o\s|copy\b|g\s*\||include)|\bsystem\s*\(|\bsource\s", re.I)
AWK_STRING = re.compile(r'"(?:\\.|[^"\\])*"')
# Checked after string literals become S: a pipe to or from a command, output to a file, system(), getline from a file.
AWK_EXEC = re.compile(r"system\s*\(|S\s*\|\s*getline|getline\s*<|\|\s*&|\|\s*S|>\s*>?\s*S|fflush\s*\(\s*S")
MAX_SED_SCRIPT = 8000  # longer sed scripts are not inspected: destroy
MCP_READ = {"get", "list", "search", "fetch", "read", "query", "find", "describe", "show", "status", "view", "lookup",
            "count", "snapshot", "take", "navigate", "wait", "hover", "console", "network", "tabs", "resize"}
MCP_DESTROY = {"delete", "remove", "destroy", "purge", "drop", "revoke", "uninstall", "wipe", "truncate", "archive"}
MCP_SECRET_WORDS = {"secret", "secrets", "token", "tokens", "credential", "credentials", "password", "passwords",
                    "passphrase", "apikey", "privatekey"}
MCP_SQL_HINTS = ("sql", "query", "statement")
MCP_COMMAND_KEYS = {"command", "cmd", "script", "cli_command", "shell_command", "commandline", "command_line"}
MCP_PATH_HINTS = ("path", "file", "uri", "dir", "filename")
NON_PROMPTING_MODES = {"bypassPermissions", "acceptEdits", "auto", "dontAsk"}  # Claude Code itself will not ask
REASSIGNS = re.compile(r"\b(for|read|readarray|mapfile|getopts|let|declare|typeset|local|export|eval|source|unset)\b|"
                       r"printf\s+(-\w+\s+)*-v|\(\(|\]=")
EXEC_CONFIG_KEY = re.compile(r"^(core\.(sshcommand|fsmonitor|pager|editor|askpass|hookspath|gitproxy)|alias\..+|"
                             r"diff\.(.+\.)?(command|textconv|external)|credential\.(.+\.)?helper|sequence\.editor|"
                             r"gpg\.(.+\.)?program|pager\..+|merge\..+\.driver|filter\..+\.(clean|smudge|process)|"
                             r"(uploadpack|receivepack)\..+|remote\..+\.(uploadpack|receivepack|proxy)|"
                             r"protocol\..+|url\..+\.insteadof|http\.proxy|include\.path|includeif\..+)=", re.I)
EXEC_ASSIGNMENT = re.compile(r"^(GIT_SSH_COMMAND|GIT_PAGER|GIT_EDITOR|GIT_ASKPASS|GIT_EXTERNAL_DIFF|GIT_PROXY_COMMAND|"
                             r"GIT_SSH|PAGER|EDITOR|VISUAL|SSH_ASKPASS|BROWSER|LESSOPEN|LESSCLOSE|PROMPT_COMMAND|BASH_ENV|"
                             r"ENV)=(.*)$")
# Launchers run the command that follows them: name -> (subcommands that launch, value options, positionals to skip).
LAUNCHERS = {
    ("npx", None): ({"-p", "--package", "--registry", "--cache", "--userconfig"}, 0),
    ("pnpx", None): ({"-p", "--package"}, 0), ("bunx", None): ({"-p", "--package"}, 0),
    ("uvx", None): ({"--from", "--with", "--python", "-p"}, 0),
    ("npm", "exec"): ({"-p", "--package", "-w", "--workspace"}, 0), ("npm", "x"): ({"-p", "--package"}, 0),
    ("pnpm", "dlx"): ({"-p", "--package"}, 0), ("pnpm", "exec"): (set(), 0), ("yarn", "dlx"): ({"-p", "--package"}, 0),
    ("yarn", "exec"): (set(), 0), ("bun", "x"): (set(), 0),
    ("uv", "run"): ({"--with", "--python", "-p", "--project", "--directory", "--env-file", "--extra", "--group",
                     "--package", "--with-requirements", "--index"}, 0),
    ("pipx", "run"): ({"--spec", "--python", "--index-url"}, 0), ("poetry", "run"): (set(), 0),
    ("pipenv", "run"): (set(), 0), ("hatch", "run"): (set(), 0), ("pdm", "run"): (set(), 0), ("rye", "run"): (set(), 0),
    ("conda", "run"): ({"-n", "--name", "-p", "--prefix", "--cwd"}, 0), ("mamba", "run"): ({"-n", "--name", "-p"}, 0),
    ("aws-vault", "exec"): ({"--duration", "-d", "--region", "--mfa-token", "-t"}, 1),
    ("doppler", "run"): ({"-p", "--project", "-c", "--config", "--mount", "--token", "--name-transformer"}, 0),
    ("direnv", "exec"): (set(), 1), ("mise", "exec"): (set(), 0), ("mise", "x"): (set(), 0),
    ("rtx", "exec"): (set(), 0), ("asdf", "exec"): (set(), 0), ("devbox", "run"): ({"-c", "--config"}, 0),
    ("chamber", "exec"): (set(), 0), ("infisical", "run"): ({"--env", "--path", "--projectId"}, 0),
    ("teller", "run"): (set(), 0), ("dotenv", None): ({"-e", "-c", "-v", "-p"}, 0),
    ("env-cmd", None): ({"-f", "--file", "-e", "--environments", "-r", "--rc-file"}, 0), ("cross-env", None): (set(), 0),
}
LAUNCHER_NEEDS_DASHDASH = {("mise", "exec"), ("mise", "x"), ("rtx", "exec"), ("chamber", "exec"), ("teller", "run")}
SECRET_SERVER = re.compile(r"vault|warden|1password|onepassword|bitwarden|keychain|keepass|secret|pass|"
                           r"(^|[_\-.])(op|bw)($|[_\-.])", re.I)
# Wrappers: name -> (options that take a value, positional words to skip before the wrapped command)
WRAPPERS = {
    "sudo": ({"-u", "-g", "-h", "-p", "-C", "-D", "-r", "-t", "-U", "-T", "--user", "--group", "--host", "--prompt",
              "--close-from", "--chdir", "--role", "--type", "--other-user", "--command-timeout"}, 0),
    "doas": ({"-u", "-C"}, 0),
    "pkexec": ({"--user"}, 0),
    "nice": ({"-n", "--adjustment"}, 0),
    "ionice": ({"-c", "-n", "-p", "-P", "-u", "--class", "--classdata", "--pid", "--pgid", "--uid"}, 0),
    "timeout": ({"-s", "-k", "--signal", "--kill-after"}, 1),
    "time": ({"-f", "--format", "-o", "--output"}, 0),
    "nohup": (set(), 0), "setsid": (set(), 0), "unbuffer": (set(), 0), "chronic": (set(), 0), "builtin": (set(), 0),
    "exec": ({"-a"}, 0),
    "stdbuf": ({"-i", "-o", "-e", "--input", "--output", "--error"}, 0),
    "taskset": ({"--cpu-list"}, 1),
    "flock": ({"-w", "--wait", "--timeout", "-E", "--conflict-exit-code"}, 1),
    "xargs": ({"-n", "-I", "-P", "-d", "-E", "-L", "-s", "-a", "--max-args", "--replace", "--max-procs", "--delimiter",
               "--eof", "--max-lines", "--max-chars", "--arg-file", "--process-slot-var"}, 0),
    "parallel": ({"-j", "--jobs", "-S", "--sshlogin", "--joblog", "-a", "--arg-file", "--delay", "--timeout"}, 0),
}
SSH_VALUE_OPTS = {"-b", "-c", "-D", "-E", "-e", "-F", "-I", "-i", "-J", "-L", "-l", "-m", "-O", "-o", "-p", "-Q", "-R",
                  "-S", "-W", "-w", "-B"}
DOCKER_VALUE_OPTS = {"-e", "--env", "-u", "--user", "-w", "--workdir", "--env-file", "--detach-keys", "-v", "--volume",
                     "-p", "--publish", "--name", "--network", "--net", "--mount", "--entrypoint", "-l", "--label",
                     "--platform", "-h", "--hostname", "--add-host", "--cpus", "-m", "--memory", "--gpus", "--pull",
                     "--restart", "--log-driver", "--log-opt", "--cap-add", "--cap-drop", "--device", "--ulimit",
                     "--shm-size", "--tmpfs", "--dns", "--expose", "--ipc", "--pid", "--security-opt", "--runtime",
                     "--stop-signal", "--stop-timeout", "--health-cmd", "--cidfile", "--group-add", "--link"}
GIT_EXEC_OPTIONS = ("--upload-pack", "--receive-pack", "--exec", "-O", "--open-files-in-pager", "--ext-diff",
                    "--textconv", "--config-env", "--exec-path")
DRY_RUN_VALUES = {"", "client", "server", "true", "all"}
# The mode and the guard itself: the model must not change them (only the user, through ccrew).
RUNTIME_FILES = {"crew_guard.py", "ccrew.py", "permissions.json", "mode.json", "update.py", "sessions.py",
                 "agent_watch.py", "cleanup.py", "progress.py", "update.json", "update.lock", "update.log"}
RUNTIME_TOOLS = {"ccrew", "ccrew.py", "update.py", "sessions.py", "agent_watch.py", "cleanup.py", "progress.py"}
RUNTIME_SCRIPTS = RUNTIME_TOOLS - {"ccrew"}
SCRIPT_NAMES = RUNTIME_SCRIPTS | {"install.py"}
PY_FLAGS = re.compile(r"^-[IuBEsSOqbdvRP]+$")  # interpreter flags without a value, allowed before the script
CHANGES_DIR = re.compile(r"(^|[\s;&|(`{])(cd|pushd|popd)(\s|$|[;&|)])")
GUARD_MARKS = ("/.claude/claude-crew", "claude-crew.local", "claude-crew/mode", "claude-crew/crew_guard",
               "claude-crew/ccrew", "claude-crew/permissions", "claude-crew/update", "claude-crew/sessions",
               "claude-crew/agent_watch", "claude-crew/cleanup", "claude-crew/progress")
SETTINGS_MARKS = (".claude/settings", "managed-settings")
READ_ONLY = {"cat", "less", "more", "head", "tail", "wc", "grep", "egrep", "fgrep", "rg", "ag", "jq", "ls", "stat",
             "file", "diff", "cmp", "md5sum", "sha256sum", "bat", "batcat", "view", "test", "[", "[["}
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
HARMLESS_OUTPUTS = {"/dev/null", "/dev/stdout", "/dev/stderr", "-"}


class ParseError(Exception):
    """The command cannot be read reliably; the caller treats it as destroy."""


# ---------------------------------------------------------------- catalog

class Rule:
    __slots__ = ("cls", "words", "conds", "unless")

    def __init__(self, raw):
        self.cls = raw[0]
        self.words = raw[1].lower().split() if raw[1] else []
        conds = list(raw[2]) if len(raw) > 2 else []
        self.conds = [c for c in conds if not c.startswith("!")]  # any of these must hold
        self.unless = [c[1:] for c in conds if c.startswith("!")]  # none of these may hold


_CATALOG = None


def catalog():
    """(exact program -> entry, [(glob, entry)]), loaded once."""
    global _CATALOG
    if _CATALOG is None:
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        exact, globs = {}, []
        for name, spec in data["clis"].items():
            entry = {"name": name, "rules": [Rule(r) for r in spec.get("rules", [])],
                     "unknown_verb": spec.get("unknown_verb", "unknown"), "sql_options": spec.get("sql_options"),
                     "value_flags": set(spec.get("value_flags", [])), "verb_at_start": spec.get("verb_at_start", False),
                     "resource": spec.get("unknown_verb", "unknown") == "change"}
            for prog in spec["programs"]:
                if any(ch in prog for ch in "*?["):
                    globs.append((prog, entry))
                else:
                    exact[prog] = entry
        _CATALOG = (exact, globs)
    return _CATALOG


def lookup(prog: str):
    exact, globs = catalog()
    if prog in exact:
        return exact[prog]
    for pattern, entry in globs:
        if fnmatch.fnmatchcase(prog, pattern):
            return entry
    return None


# ---------------------------------------------------------------- helpers

def worst(classes) -> str:
    result = "read"
    for cls in classes:
        if SEVERITY.get(cls, SEVERITY["destroy"]) > SEVERITY[result]:
            result = cls if cls in SEVERITY else "destroy"
    return result


def has_glob(text: str) -> bool:
    return any(ch in text for ch in "*?[")


def is_secret_path(path) -> bool:
    if not isinstance(path, str) or not path.strip():
        return False
    norm = path.strip().strip("'\"").replace("\\", "/").rstrip("/")
    if "/proc/" in norm and norm.endswith("environ"):
        return True
    parts = norm.split("/")
    name = parts[-1].lower()
    if has_glob(name):
        return secret_glob(name, [p.lower() for p in parts[:-1]])
    if name in (".env", ".envrc") or name.startswith(PRIVATE_KEY_PREFIXES) and not name.endswith(".pub"):
        return True
    if name.startswith(".env."):
        return name.rsplit(".", 1)[-1] not in SAFE_ENV_SUFFIXES
    if name.endswith(SECRET_EXTENSIONS) and not name.endswith(".pub"):
        return True
    if len(parts) > 1 and parts[-2] == ".ssh" and name not in SSH_PUBLIC and not name.endswith(".pub"):
        return True
    low = norm.lower()
    return any(low == s or low.endswith("/" + s) for s in SECRET_SUFFIXES)


def secret_glob(name: str, folders) -> bool:
    """A glob that can match a secret file: the shell's * never matches a leading dot."""
    if name.startswith("."):
        return any(fnmatch.fnmatchcase(probe, name) for probe in DOT_PROBES)
    in_secret_folder = bool(folders) and (folders[-1] in SECRET_DIRS or ".ssh" in folders or ".aws" in folders)
    if in_secret_folder:
        return True
    if SECRET_NAME_HINT.search(name.replace("*", "").replace("?", "")):
        return any(fnmatch.fnmatchcase(probe, name) for probe in PLAIN_PROBES + DOT_PROBES)
    return False


def path_candidates(token: str):
    """A token may carry a path after '@' or '=@' (curl -d @.env), after '=' (dd if=.env), or after ':' (scp, git show)."""
    yield token
    if token.startswith("@"):
        yield token[1:]
    for sep in ("=@", "=", ":"):
        if sep in token:
            yield token.split(sep, 1)[1]


def has_expansion(token: str) -> bool:
    return "$" in token or SUBST in token or "`" in token


def split_flags(args, value_flags=frozenset()):
    """(flag tokens, positional words) before a lone '--'; a value flag's next token is not positional."""
    flags, positional, i = [], [], 0
    while i < len(args):
        a = args[i]
        if a == "--":
            break
        if a.startswith("-") and len(a) > 1:
            flags.append(a)
            if a in value_flags and i + 1 < len(args):
                i += 1
        else:
            positional.append(a)
        i += 1
    return flags, positional


def flag_matches(pattern: str, token: str) -> bool:
    if not token.startswith("-") or len(token) < 2:
        return False
    if len(pattern) == 2 and pattern[0] == "-" and pattern[1] != "-":  # single letter: also grouped short flags
        if token.startswith("--"):
            return False
        letter = pattern[1]
        return token[1] == letter or (token[1:].isalpha() and letter in token[1:])
    name = token.split("=", 1)[0]
    return fnmatch.fnmatchcase(name, pattern) or fnmatch.fnmatchcase(token, pattern)


def option_values(args, names):
    """Values of the named options: '-X VAL', '-XVAL', '-X=VAL', '--name=VAL', '--name VAL', and a short option that
    ends a group ('-tAc VAL')."""
    values = []
    for i, a in enumerate(args):
        if a == "--":
            break
        nxt = args[i + 1] if i + 1 < len(args) else None
        for name in names:
            if a == name and nxt is not None:
                values.append(nxt)
            elif a.startswith(name + "="):
                values.append(a[len(name) + 1:])
            elif len(name) == 2 and name[1] != "-" and a.startswith("-") and not a.startswith("--") and len(a) > 2:
                # a short option inside a group: -XVAL, -qO-, -tAc VAL (the letters before it are flags)
                idx = a.find(name[1], 1)
                if idx == 1 or (idx > 1 and a[1:idx].isalpha()):
                    rest = a[idx + 1:]
                    if rest:
                        values.append(rest)
                    elif nxt is not None:
                        values.append(nxt)
    return values


def condition_holds(cond: str, after, args) -> bool:
    if cond == "nopos":
        return not after
    if cond == "pos2":
        return len(after) >= 2
    if cond.startswith("arg:"):
        return any(fnmatch.fnmatchcase(w.lower(), cond[4:].lower()) for w in after)
    if cond.startswith("opt:"):
        names, _, pattern = cond[4:].partition("=")
        return any(fnmatch.fnmatchcase(v.upper(), pattern.upper()) for v in option_values(args, names.split(",")))
    head = args[:args.index("--")] if "--" in args else args
    return any(flag_matches(cond, t) for t in head)


def phrase_at(words, positional, pos) -> bool:
    if pos + len(words) > len(positional):
        return False
    return all(fnmatch.fnmatchcase(positional[pos + k].lower(), w) for k, w in enumerate(words))


def rule_holds(rule: Rule, after, args) -> bool:
    if rule.conds and not any(condition_holds(c, after, args) for c in rule.conds):
        return False
    return not any(condition_holds(c, after, args) for c in rule.unless)


GLOB_TOKEN = re.compile(r"[*?\[]")


def glob_flags(entry):
    """The literal flags an entry's rules test (`--apply`, `-d`), computed once per entry."""
    if "glob_flags" not in entry:
        entry["glob_flags"] = sorted({c for r in entry["rules"] for c in r.conds + r.unless
                                      if c.startswith("-") and not GLOB_TOKEN.search(c)})
    return entry["glob_flags"]


def match_rules(entry, args):
    """The rule class for a catalog program, as match_literal_rules, with globs resolved to the worst case.

    The shell expands an unquoted glob against file names, so `*pply` or `[-]-apply` becomes `--apply` when a
    file of that name exists. Each flag the rules test that a glob token can match is tried in its place, and the
    most severe result wins. O(G * F) extra matches for G glob tokens and F tested flags.
    """
    def severity(c):
        return SEVERITY.get(entry["unknown_verb"] if c is None else c, 1)

    cls, after = match_literal_rules(entry, args)
    for i, token in enumerate(args):
        if token == "--":
            break
        if not GLOB_TOKEN.search(token):
            continue
        for flag in glob_flags(entry):
            if not fnmatch.fnmatchcase(flag, token):
                continue
            alt, alt_after = match_literal_rules(entry, args[:i] + [flag] + args[i + 1:])
            if alt != "sql" and severity(alt) > severity(cls):
                cls, after = alt, alt_after
    return cls, after


def match_literal_rules(entry, args):
    """The rule class for a catalog program, or None when no rule applies.

    At the earliest position where a phrase matches, rules are tried longest phrase first, then rules with
    conditions before unconditional fallbacks, then the most severe; the first that holds wins. A CLI whose verb
    always comes first (verb_at_start) is matched at that position only.
    """
    _, positional = split_flags(args, entry["value_flags"])
    last = 0 if entry["verb_at_start"] else len(positional)
    for pos in range(0, last + 1):
        candidates = [r for r in entry["rules"]
                      if (r.words and phrase_at(r.words, positional, pos)) or (not r.words and pos == 0)]
        candidates.sort(key=lambda r: (-len(r.words), not (r.conds or r.unless), -SEVERITY.get(r.cls, 3)))
        for rule in candidates:
            after = positional[pos + len(rule.words):]
            if rule_holds(rule, after, args):
                return rule.cls, after
    return None, positional


def downgrade(cls: str, args) -> str:
    """--help, and a --dry-run that really is dry, turn change or destroy into read; secret never changes."""
    if cls not in ("change", "destroy"):
        return cls
    head = args[:args.index("--")] if "--" in args else args
    for t in head:
        if t == "--help":
            return "read"
        if t == "--dry-run" or t.startswith("--dry-run="):
            if t.partition("=")[2].lower() in DRY_RUN_VALUES:
                return "read"
    return cls


def classify_sql(text: str) -> str:
    if SQL_SHELL_ESCAPE.search(text) or SQL_DESTROY.search(text):
        return "destroy"
    if SQL_CHANGE.search(text):
        return "change"
    return "read"


def expand_braces(word: str):
    """Unquoted brace expansion: '-{delete,print}' -> ['-delete', '-print'], 'x{1..3}' -> ['x1', 'x2', 'x3'].
    A range it cannot expand marks the word as an expansion."""
    rng = re.search(r"\{(-?\d+|[A-Za-z])\.\.(-?\d+|[A-Za-z])(\.\.-?\d+)?\}", word)
    if rng and not re.search(r"\{([^{}]*,[^{}]*)\}", word[:rng.start()]):
        a, b = rng.group(1), rng.group(2)
        if a.lstrip("-").isdigit() and b.lstrip("-").isdigit():
            lo, hi = int(a), int(b)
            items = [str(v) for v in (range(lo, hi + 1) if lo <= hi else range(lo, hi - 1, -1))]
        elif a.isalpha() and b.isalpha():
            lo, hi = ord(a), ord(b)
            items = [chr(v) for v in (range(lo, hi + 1) if lo <= hi else range(lo, hi - 1, -1))]
        else:
            return [word + SUBST]
        if len(items) > 256:
            raise ParseError("brace expansion too large")
        out = []
        for item in items:
            out.extend(expand_braces(word[:rng.start()] + item + word[rng.end():]))
        return out
    if re.search(r"\{[^{}]*\.\.[^{}]*\}", word):
        return [word + SUBST]
    match = re.search(r"\{([^{}]*,[^{}]*)\}", word)
    if not match:
        return [word]
    head, tail = word[:match.start()], word[match.end():]
    out = []
    for option in match.group(1).split(","):
        out.extend(expand_braces(head + option + tail))
        if len(out) > 256:
            raise ParseError("brace expansion too large")
    return out


def decode_ansi_c(body: str) -> str:
    """The value of $'...' (ANSI-C quoting)."""
    simple = {"n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "e": "\x1b", "E": "\x1b", "f": "\f", "v": "\v",
              "\\": "\\", "'": "'", '"': '"', "?": "?"}
    out, i = [], 0
    while i < len(body):
        ch = body[i]
        if ch != "\\" or i + 1 >= len(body):
            out.append(ch)
            i += 1
            continue
        nxt = body[i + 1]
        if nxt in simple:
            out.append(simple[nxt])
            i += 2
        elif nxt == "x":
            m = re.match(r"[0-9a-fA-F]{1,2}", body[i + 2:])
            out.append(chr(int(m.group(0), 16)) if m else "x")
            i += 2 + (len(m.group(0)) if m else 0)
        elif nxt in "01234567":
            m = re.match(r"[0-7]{1,3}", body[i + 1:])
            out.append(chr(int(m.group(0), 8)))
            i += 1 + len(m.group(0))
        elif nxt in "uU":
            m = re.match(r"[0-9a-fA-F]{1,8}", body[i + 2:])
            out.append(chr(int(m.group(0), 16)) if m and int(m.group(0), 16) < 0x110000 else nxt)
            i += 2 + (len(m.group(0)) if m else 0)
        else:
            out.append("\\" + nxt)
            i += 2
    return "".join(out)


# ---------------------------------------------------------------- lexer

class Segment:
    __slots__ = ("words", "inputs", "outputs", "heredocs", "expanded_heredocs", "herestrings", "piped")

    def __init__(self):
        self.words, self.inputs, self.outputs = [], [], []
        self.heredocs, self.expanded_heredocs, self.herestrings = [], [], []
        self.piped = False  # stdin comes from the previous command in a pipeline

    def empty(self) -> bool:
        return not (self.words or self.inputs or self.outputs or self.heredocs or self.herestrings)


def match_paren(text: str, i: int) -> int:
    """Index of the ')' closing the '(' at text[i], honouring quotes and nesting."""
    depth, n, j = 0, len(text), i
    while j < n:
        ch = text[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "'":
            k = text.find("'", j + 1)
            if k < 0:
                raise ParseError("unterminated quote")
            j = k + 1
            continue
        if ch == '"':
            j = end_double_quote(text, j)
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return j
        j += 1
    raise ParseError("unbalanced parenthesis")


def end_double_quote(text: str, i: int) -> int:
    """Index after the '"' that closes the one at text[i]."""
    j, n = i + 1, len(text)
    while j < n:
        ch = text[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "$" and text.startswith("$(", j):
            j = match_paren(text, j + 1) + 1
            continue
        if ch == "`":
            j = closing_backtick(text, j) + 1
            continue
        if ch == '"':
            return j + 1
        j += 1
    raise ParseError("unterminated quote")


def closing_backtick(text: str, i: int) -> int:
    j = i + 1
    while j < len(text):
        if text[j] == "\\":
            j += 2
            continue
        if text[j] == "`":
            return j
        j += 1
    raise ParseError("unterminated backtick")


def substitutions(body: str):
    """$(...), $((...)) contents, and `...` inside text the shell expands (a heredoc body, an arithmetic expression)."""
    found, j = [], 0
    while j < len(body):
        if body.startswith("$((", j):
            end = match_paren(body, j + 1)
            found.extend(substitutions(body[j + 3:end]))
            j = end + 1
            continue
        if body.startswith("$(", j):
            end = match_paren(body, j + 1)
            found.append(body[j + 2:end])
            j = end + 1
            continue
        if body[j] == "`":
            end = closing_backtick(body, j)
            found.append(body[j + 1:end])
            j = end + 1
            continue
        j += 1
    return found


class Lexer:
    """Splits a shell command into simple-command segments and the nested commands it runs."""

    def __init__(self, text: str):
        self.text, self.i = text, 0
        self.segs, self.nested, self.pending = [Segment()], [], []
        self.word, self.in_word, self.quoted, self.target = [], False, False, None
        self.heredoc_strip = False

    def new_segment(self):
        self.end_word()
        if not self.segs[-1].empty():
            self.segs.append(Segment())

    def end_word(self):
        if not self.in_word:
            return
        raw, quoted, target = "".join(self.word), self.quoted, self.target
        self.word, self.in_word, self.quoted, self.target = [], False, False, None
        words = expand_braces(raw)
        restore = str.maketrans({v: k for k, v in QUOTED_BRACE.items()})
        words = [w.translate(restore) for w in words]
        seg = self.segs[-1]
        if target == "in":
            seg.inputs.extend(words)
        elif target == "heredoc":
            self.pending.append((seg, words[0], self.heredoc_strip, quoted))
        elif target == "out":
            seg.outputs.extend(words)
        elif target == "herestring":
            seg.herestrings.extend(words)
            if any(SECRET_VAR.search(w) for w in words):
                seg.inputs.extend(words)  # a here-string of a secret variable reveals it
        elif target == "dup":
            pass
        elif not quoted and raw in ("{", "}"):
            self.new_segment()
        else:
            seg.words.extend(words)

    def add(self, s: str, quoted: bool = False):
        if quoted:
            s = s.translate(str.maketrans(QUOTED_BRACE))
        self.word.append(s)
        self.in_word = True

    def read_heredocs(self):
        text = self.text
        for seg, delim, strip, quoted in self.pending:
            lines = []
            while self.i < len(text):
                end = text.find("\n", self.i)
                line = text[self.i:] if end < 0 else text[self.i:end]
                self.i = len(text) if end < 0 else end + 1
                if (line.lstrip("\t") if strip else line) == delim:
                    break
                lines.append(line)
            body = "\n".join(lines)
            seg.heredocs.append(body)
            if not quoted:
                seg.expanded_heredocs.append(body)
                self.nested.extend(substitutions(body))
        self.pending = []

    def redirect(self):
        text, i = self.text, self.i
        if self.in_word and "".join(self.word).isdigit() and not self.quoted:
            self.word, self.in_word = [], False  # a file-descriptor number, not an argument
        self.end_word()
        for op, target, strip in (("<<<", "herestring", False), ("<<-", "heredoc", True), ("<<", "heredoc", False),
                                  ("<&", "dup", False), ("<>", "out", False), ("<", "in", False),
                                  (">>", "out", False), (">|", "out", False), (">&", "dup", False), (">", "out", False)):
            if text.startswith(op, i):
                self.i = i + len(op)
                self.target, self.heredoc_strip = target, strip
                if target == "dup" and not re.match(r"\s*[0-9-]", text[self.i:]):
                    self.target = "out"  # '>& file' writes to a file
                return

    def run(self):
        text, n = self.text, len(self.text)
        while self.i < n:
            ch = text[self.i]
            if ch == "#" and not self.in_word:
                end = text.find("\n", self.i)
                self.i = n if end < 0 else end
                continue
            if ch in " \t\r":
                self.end_word()
                self.i += 1
                continue
            if ch == "\n":
                self.new_segment()
                self.i += 1
                if self.pending:
                    self.read_heredocs()
                continue
            if ch == "\\":
                if self.i + 1 < n and text[self.i + 1] == "\n":
                    self.i += 2
                    continue
                if self.i + 1 < n:
                    self.add(text[self.i + 1], quoted=True)
                self.i += 2
                continue
            if ch == "$" and text.startswith("$'", self.i):
                end = self.i + 2
                while end < n and text[end] != "'":
                    end += 2 if text[end] == "\\" else 1
                if end >= n:
                    raise ParseError("unterminated quote")
                self.add(decode_ansi_c(text[self.i + 2:end]).replace("$", SQ_DOLLAR), quoted=True)
                self.quoted = True
                self.i = end + 1
                continue
            if ch == "'":
                end = text.find("'", self.i + 1)
                if end < 0:
                    raise ParseError("unterminated quote")
                self.add(text[self.i + 1:end].replace("$", SQ_DOLLAR), quoted=True)
                self.quoted = True
                self.i = end + 1
                continue
            if ch == '"':
                self.double_quote()
                continue
            if ch == "$" and text.startswith("$((", self.i):
                end = match_paren(text, self.i + 1)
                self.nested.extend(substitutions(text[self.i + 3:end]))
                self.add("0")
                self.i = end + 1
                continue
            if ch == "$" and text.startswith("$(", self.i):
                end = match_paren(text, self.i + 1)
                self.nested.append(text[self.i + 2:end])
                self.add(SUBST)
                self.i = end + 1
                continue
            if ch == "$" and text.startswith("${", self.i):
                end = text.find("}", self.i)
                if end < 0:
                    raise ParseError("unterminated parameter expansion")
                inner = text[self.i:end + 1]
                self.nested.extend(substitutions(inner))
                self.add(inner if ":" not in inner and "/" not in inner else SUBST)
                self.i = end + 1
                continue
            if ch == "`":
                end = closing_backtick(text, self.i)
                self.nested.append(text[self.i + 1:end])
                self.add(SUBST)
                self.i = end + 1
                continue
            if ch in "<>" and text.startswith("(", self.i + 1) and not self.in_word:
                end = match_paren(text, self.i + 1)
                self.nested.append(text[self.i + 2:end])
                self.add(PSUBST)
                self.i = end + 1
                continue
            if ch == "&":
                if text.startswith("&&", self.i):
                    self.new_segment()
                    self.i += 2
                elif text.startswith("&>", self.i):
                    self.end_word()
                    self.i += 3 if text.startswith("&>>", self.i) else 2
                    self.target = "out"
                else:
                    self.new_segment()
                    self.i += 1
                continue
            if ch in "|;()":
                op = text[self.i:self.i + 2]
                self.new_segment()
                self.i += 2 if op in ("||", "|&", ";;", ";&") else 1
                if ch == "|" and op != "||":
                    self.segs[-1].piped = True
                continue
            if ch in "<>":
                self.redirect()
                continue
            self.add(ch)
            self.i += 1
        self.end_word()
        return [s for s in self.segs if not s.empty()], self.nested

    def double_quote(self):
        text, j, n = self.text, self.i + 1, len(self.text)
        self.quoted, self.in_word = True, True
        while j < n:
            ch = text[j]
            if ch == "\\" and j + 1 < n and text[j + 1] in '$`"\\\n':
                if text[j + 1] != "\n":
                    self.add(text[j + 1], quoted=True)
                j += 2
                continue
            if ch == "$" and text.startswith("$((", j):
                end = match_paren(text, j + 1)
                self.nested.extend(substitutions(text[j + 3:end]))
                self.add("0")
                j = end + 1
                continue
            if ch == "$" and text.startswith("$(", j):
                end = match_paren(text, j + 1)
                self.nested.append(text[j + 2:end])
                self.add(SUBST)
                j = end + 1
                continue
            if ch == "`":
                end = closing_backtick(text, j)
                self.nested.append(text[j + 1:end])
                self.add(SUBST)
                j = end + 1
                continue
            if ch == '"':
                self.i = j + 1
                return
            self.add(ch, quoted=True)
            j += 1
        raise ParseError("unterminated quote")


# ---------------------------------------------------------------- Bash classification

_CURRENT_MODE = None  # set by run(); without it every request for a mode other than strict counts as loosening
_ENV = {}  # the hook's environment, set by run(): CLAUDE_CONFIG_DIR locates the settings it protects
_CWD = ""  # the tool call's working directory, set by run()
_CMD_CHANGES_DIR = False  # the command being classified changes directory: relative script paths cannot be trusted


def script_index(args) -> int:
    """Index of the script an interpreter runs (after flags like -I or -u), or -1 for -c, -m, or anything else."""
    for index, arg in enumerate(args):
        if PY_FLAGS.match(arg):
            continue
        return -1 if arg.startswith("-") else index
    return -1


def trusted_runtime_dirs() -> set:
    """Where claude-crew's runtime really lives: next to this guard, <config>/claude-crew, <project>/.claude/claude-crew."""
    home = _ENV.get("HOME") or os.path.expanduser("~")
    config = _ENV.get("CLAUDE_CONFIG_DIR") or os.path.join(home, ".claude")
    dirs = {os.path.dirname(os.path.realpath(__file__)), os.path.join(os.path.expanduser(config), "claude-crew")}
    if _ENV.get("CLAUDE_PROJECT_DIR"):
        dirs.add(os.path.join(_ENV["CLAUDE_PROJECT_DIR"], ".claude", "claude-crew"))
    return {os.path.realpath(d) for d in dirs}


def own_tool(token: str) -> bool:
    """True when a claude-crew tool name means the real runtime, not a same-named file elsewhere (CWE-427):
    a bare `ccrew` found on PATH, the file PATH would run for `ccrew`, or a script inside a trusted runtime folder."""
    if has_expansion(token):
        return False
    name = os.path.basename(token).lower()
    if name == "ccrew":
        if "/" not in token:
            return True
        found = shutil.which("ccrew", path=_ENV.get("PATH") or os.environ.get("PATH"))
        return bool(found) and os.path.realpath(os.path.expanduser(token)) == os.path.realpath(found)
    if name not in RUNTIME_SCRIPTS:
        return False
    path = os.path.expanduser(token)
    if not os.path.isabs(path):
        if _CMD_CHANGES_DIR:
            return False
        path = os.path.join(_CWD or os.getcwd(), path)
    return os.path.dirname(os.path.realpath(path)) in trusted_runtime_dirs()


def classify_bash(command, depth: int = 0) -> str:
    if not isinstance(command, str):
        return "destroy"
    if depth > MAX_DEPTH or len(command) > MAX_COMMAND_CHARS:
        return "destroy"
    if not command.strip():
        return "unknown"
    command = command.replace(SQ_DOLLAR, "$")  # a string handed to sh -c, eval, or ssh is expanded there
    global _CMD_CHANGES_DIR
    if depth == 0:
        _CMD_CHANGES_DIR = bool(CHANGES_DIR.search(command))
    try:
        segments, nested = Lexer(command).run()
        variables, raw_values, classes = {}, [], []
        stable = not REASSIGNS.search(command)  # for, read, printf -v, export...: a value can change out of sight
        upstream = []
        for seg in segments:
            if seg.words and all(re.match(r"^[A-Za-z_][A-Za-z0-9_]*\+?=", w) for w in seg.words):
                remember(seg.words, variables, raw_values)
                classes.append(assignment_class(seg.words, depth))
                continue
            seg.words = [resolve(w, variables, stable) for w in seg.words]
            seg.inputs = [resolve(w, variables, stable) for w in seg.inputs]
            seg.outputs = [resolve(w, variables, stable) for w in seg.outputs]
            classes.append(classify_segment(seg, depth))
            if feeds_reader(seg.words) and SECRETISH.search(" ".join(upstream)):
                classes.append("secret")  # names chosen upstream and read by xargs or while-read: assume a secret
            upstream.extend(seg.words)
        classes += [classify_bash(inner, depth + 1) for inner in nested]
        if ("((" in command or "$[" in command) and any("$(" in v or "`" in v for v in raw_values):
            classes.append("destroy")  # arithmetic evaluates a stored $(...)
    except (ParseError, ValueError, RecursionError):
        return "destroy"
    return worst(classes)


def remember(words, variables: dict, raw_values: list) -> None:
    for w in words:
        name, _, value = w.partition("=")
        appended = name.endswith("+")
        name = name.rstrip("+")
        raw_values.append(value.replace(SQ_DOLLAR, "$"))
        variables[name] = None if appended or has_expansion(value) or name in variables else value


def assignment_class(words, depth: int) -> str:
    """VAR=value alone: a risky name (GIT_SSH_COMMAND, PAGER, LD_PRELOAD...) is unknown, or what its value runs."""
    classes = []
    for w in words:
        m = EXEC_ASSIGNMENT.match(w)
        if m:
            classes += ["unknown", classify_bash(m.group(2).replace(SQ_DOLLAR, "$"), depth + 1)]
        elif RISKY_ASSIGNMENT.match(w):
            classes.append("unknown")
    return worst(classes)


def resolve(word: str, variables: dict, stable: bool = True) -> str:
    """Substitute variables set earlier in the same command, and the harmless well-known ones; leave the rest.
    Nothing is resolved when the command can reassign variables in other ways (stable is False)."""
    if not stable:
        return word

    def sub(m):
        name = m.group(1) or m.group(2)
        if name in variables:
            return variables[name] if variables[name] is not None else m.group(0)
        if name in SAFE_VARS:
            return "/safe-var"
        return m.group(0)
    return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)", sub, word)


def feeds_reader(words) -> bool:
    """xargs <reader> or `while read`: the names come from upstream, out of sight."""
    names = [os.path.basename(w).lower() for w in words]
    if names[:1] == ["xargs"]:
        return any(n in READERS for n in names[1:])
    return names[:2] == ["while", "read"] or names[:1] == ["read"]


def classify_segment(seg: Segment, depth: int) -> str:
    inputs_cls = "secret" if any(is_secret_path(t) or SECRET_VAR.search(t) for t in seg.inputs) else "read"
    heredoc_cls = "secret" if any(SECRET_VAR.search(b) for b in seg.expanded_heredocs) else "read"
    # Writing a file through a redirect is never auto-allowed: Claude Code's own write checks decide it.
    outputs_cls = "unknown" if any(t not in HARMLESS_OUTPUTS for t in seg.outputs) else "read"
    prefix = seg.words[:len(seg.words) - len(drop_assignments(seg.words))]
    risky = assignment_class(prefix, depth) if prefix else "read"
    return worst([inputs_cls, heredoc_cls, outputs_cls, risky, tamper_class(seg), classify_words(seg.words, seg, depth)])


def tamper_class(seg: Segment) -> str:
    """Writing the mode, the guard, or settings from Bash. Read-only programs may look at them."""
    words = drop_assignments(seg.words)
    prog = os.path.basename(words[0]).lower() if words else ""
    token = words[0] if words else ""
    at = script_index(words[1:]) if prog in INTERPRETERS else -1
    if at >= 0 and os.path.basename(words[1 + at]).lower() in RUNTIME_TOOLS:
        token = words[1 + at]
        prog = os.path.basename(token).lower()
    if prog in RUNTIME_TOOLS and not own_tool(token):
        prog = "untrusted-" + prog  # a same-named file elsewhere: arbitrary code, checked like any program
    texts = [posixpath.normpath(w.replace("\\", "/")).lower() if "/" in w else w.lower() for w in seg.words + seg.outputs]
    git_read = prog == "git" and bool(set(split_flags(words[1:], {"-C", "-c"})[1][:1]) & (GIT_READERS | {"status", "ls-files"}))
    writes = bool(seg.outputs) or (prog not in READ_ONLY and not git_read)
    if not writes or prog in RUNTIME_TOOLS:
        return "read"  # claude-crew's own tools: their subcommands are classified by the catalog
    if prog in ("ln", "cp", "mv", "rsync") and any(t.rstrip("/").endswith(".claude") for t in texts[1:]):
        return "change"  # a link or copy of the whole config folder sidesteps path checks
    if any("$claude_config_dir" in t or "${claude_config_dir}" in t for t in texts):
        return "change"
    if any(mark in t for t in texts for mark in GUARD_MARKS):
        return "secret"
    if any(mark in t for t in texts for mark in SETTINGS_MARKS):
        return "change"
    return "read"


def drop_assignments(words):
    i = 0
    while i < len(words) and re.match(r"^[A-Za-z_][A-Za-z0-9_]*\+?=", words[i]):
        i += 1
    return words[i:]


def skip_options(args, value_opts):
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            return args[i + 1:]
        if not a.startswith("-") or a == "-":
            break
        if a in value_opts:
            i += 2
            continue
        i += 1  # a flag, or a value attached to it: -oL, -n10, --user=x
    return args[i:]


def mode_request_class(key: str, args, via_xargs: bool):
    """`ccrew mode X` and `install.py --permissions X`: tightening is fine, loosening is the model raising itself."""
    if key in ("ccrew", "ccrew.py"):
        if "mode" not in args[:1] and not (via_xargs and not args):
            return None
        rest = args[1:]
        literal = [a for a in rest if a in MODES]
        if via_xargs or any(has_expansion(a) for a in rest) or (not literal and any(not a.startswith("-") for a in rest)):
            return "secret"
        wanted = literal[-1] if literal else None
    elif key == "install.py":
        values = option_values(args, ["--permissions"])
        if not values and not any(a.startswith("--permissions") for a in args):
            return None
        wanted = values[-1] if values else None
        if via_xargs or wanted not in MODES:
            return "secret"
    else:
        return None
    if wanted is None:
        return "read"
    current = _CURRENT_MODE if _CURRENT_MODE in MODES else DEFAULT_MODE
    return "secret" if MODE_RANK[wanted] > MODE_RANK[current] else "read"


def classify_words(words, seg: Segment, depth: int, floor: str = "read", via_xargs: bool = False) -> str:
    if depth > MAX_DEPTH:
        raise ParseError("too deep")
    words = drop_assignments(words)
    while words and words[0] in KEYWORDS:
        words = words[1:]
    if not words:
        return floor
    if words[0] in HEADERS or words[0].endswith("()"):
        return floor
    prog_token, args = words[0], words[1:]
    if has_expansion(prog_token):
        return "destroy"
    prog = os.path.basename(prog_token) or prog_token
    key = prog.lower()
    at = script_index(args) if key in INTERPRETERS else -1
    if at >= 0 and os.path.basename(args[at]).lower() in SCRIPT_NAMES:
        prog_token, key, args = args[at], os.path.basename(args[at]).lower(), args[at + 1:]
    requested = mode_request_class(key, args, via_xargs)
    if requested is not None and (requested != "read" or own_tool(prog_token)):
        return worst([floor, requested])
    if key in RUNTIME_TOOLS and not own_tool(prog_token):
        return worst([floor, "unknown"])  # a same-named file elsewhere runs arbitrary code (CWE-427)

    # wrappers run the command that follows them
    if key == "env":
        return classify_env(args, seg, depth, floor, via_xargs)
    if key == "command" and any(a in ("-v", "-V") for a in args[:2]):
        return worst([floor, "read"])
    if key == "command":
        return classify_words(skip_options(args, set()), seg, depth, floor, via_xargs)
    if key == "watch":
        rest = skip_options(args, {"-n", "--interval", "-q", "--equexit"})
        if any(a in ("-x", "--exec") for a in args[:len(args) - len(rest)]):
            return classify_words(rest, seg, depth, floor, via_xargs)
        return worst([floor, classify_bash(" ".join(shlex.quote(r) for r in rest), depth + 1)]) if rest else floor
    if key == "trap":
        if args and args[0] not in ("-p", "-l") and not args[0].startswith("-"):
            return worst([floor, classify_bash(args[0], depth + 1)])
        return floor
    if key in ("script", "flock") and option_values(args, ["-c", "--command"]):
        return worst([floor, "unknown"] + [classify_bash(c, depth + 1) for c in option_values(args, ["-c", "--command"])])
    if key == "parallel":
        return classify_parallel(args, seg, depth, floor)
    launched = launcher_command(key, args)
    if launched is not None:
        command, nested_cmd = launched
        classes = [floor, "unknown"] + ([classify_bash(nested_cmd, depth + 1)] if nested_cmd else [])
        if command:
            classes.append(classify_words(command, seg, depth + 1, via_xargs=via_xargs))
        return worst(classes)
    if key in WRAPPERS:
        value_opts, skip = WRAPPERS[key]
        rest = skip_options(args, value_opts)
        rest = rest[skip:] if len(rest) >= skip else []
        new_floor = floor
        if key in ("sudo", "doas", "pkexec"):
            new_floor = worst([floor, "change"])
        if key in ("xargs", "parallel"):
            new_floor = worst([floor, "unknown"])  # the arguments come from stdin, out of sight
        if not rest:
            return new_floor
        return classify_words(rest, seg, depth, new_floor, via_xargs or key in ("xargs", "parallel"))
    if key == "su":
        commands = option_values(args, ["-c", "--command"])
        inner = [classify_bash(c, depth + 1) for c in commands]
        return worst([floor, "change"] + inner)

    return worst([floor, classify_program(key, args, seg, depth)])


def launcher_command(key: str, args):
    """(the command a launcher runs, a command string it runs) for npx, uv run, aws-vault exec, ..., else None."""
    if key in ("npm", "pnpm", "yarn", "bun"):  # their own options may come before the subcommand
        args = skip_options(args, {"--dir", "-C", "--filter", "-F", "--prefix", "-w", "--workspace", "--cwd"})
    sub_ = args[0].lower() if args else None
    spec = LAUNCHERS.get((key, sub_)) or LAUNCHERS.get((key, None))
    if spec is None:
        return None
    if (key, sub_) in LAUNCHERS:
        args = args[1:]
    value_opts, skip = spec
    strings = option_values(args, ["-c", "--call", "--command"]) if key in ("npx", "pnpx", "doppler") else []
    if "--" in args:
        return args[args.index("--") + 1:], " ".join(strings)
    if (key, sub_) in LAUNCHER_NEEDS_DASHDASH:
        return [], " ".join(strings)
    rest = skip_options(args, value_opts)
    rest = drop_assignments(rest[skip:] if len(rest) >= skip else [])
    return rest, " ".join(strings)


def classify_parallel(args, seg, depth, floor):
    value_opts, _ = WRAPPERS["parallel"]
    rest = skip_options(args, value_opts)
    classes = [floor, "unknown"]
    if rest and rest[0] in (":::", "::::"):
        classes += [classify_bash(cmd, depth + 1) for cmd in rest[1:] if cmd not in (":::", "::::", ":::+")]
        return worst(classes)
    command = rest[:rest.index(":::")] if ":::" in rest else rest
    if command:
        classes.append(classify_words(command, seg, depth + 1, via_xargs=True))
    return worst(classes)


def classify_env(args, seg, depth, floor, via_xargs):
    i, split_words = 0, []
    while i < len(args):
        a = args[i]
        if a in ("-S", "--split-string") and i + 1 < len(args):
            split_words = shlex.split(args[i + 1])
            i += 2
            continue
        if a.startswith("--split-string="):
            split_words = shlex.split(a.partition("=")[2])
            i += 1
            continue
        if a in ("-u", "--unset", "-C", "--chdir"):
            i += 2
            continue
        if a.startswith("-") and a != "-":
            i += 1
            continue
        break
    assignments = split_words + args[i:]
    rest = drop_assignments(assignments)
    if not rest:
        return "secret"  # env with no command prints the environment
    prefix = assignments[:len(assignments) - len(rest)]
    risky = assignment_class(prefix, depth) if prefix else "read"
    return worst([risky, classify_words(rest, seg, depth, floor, via_xargs)])


GREPS = {"grep", "egrep", "fgrep", "rg", "ag", "zgrep"}


def reads_secret(key: str, args, seg: Segment) -> bool:
    if key not in READERS:
        return False
    if key == "git":
        _, positional = split_flags(args, {"-C", "-c", "--git-dir", "--work-tree"})
        if not positional or positional[0] not in GIT_READERS:
            return False
    candidates = list(args)
    if key in GREPS and not option_values(args, ["-e", "--regexp", "-f", "--file"]):
        positional = [a for a in args if not a.startswith("-")]
        if positional:
            candidates.remove(positional[0])  # the first word is the pattern, not a file
    for a in candidates:
        if any(is_secret_path(p) for p in path_candidates(a)):
            return True
    return False


def classify_program(key: str, args, seg: Segment, depth: int) -> str:
    classes = []
    if key in SHELLS:
        return classify_shell(args, seg, depth)
    if key == "eval":
        return classify_bash(" ".join(args), depth + 1)
    if key in ("source", "."):
        return "secret" if any(is_secret_path(a) for a in args) else "unknown"
    if key == "printenv":
        return "secret"
    if key in ENV_DUMPERS and env_dump(key, args):
        return "secret"  # prints every variable, exported or not
    if key == "ps" and args and not args[0].startswith("-") and "e" in args[0]:
        return "secret"  # BSD-style `ps e`/`eww` shows each process's environment
    if key in ECHOS:
        return "secret" if any(SECRET_VAR.search(a) for a in args) else "read"
    if any(is_secret_path(a) for a in args if "/proc/" in a):
        return "secret"
    if reads_secret(key, args, seg):
        return "secret"
    if key in AWKS:
        program = " ".join(a for a in args if not a.startswith("-"))
        if "ENVIRON" in program:
            return "secret"
        if re.search(r"\|\s*&|\|\s*getline", program) or AWK_EXEC.search(AWK_STRING.sub("S", program)):
            return "destroy"  # a command piped into getline (also through a variable), system(), output to a file
        for target in re.findall(r'getline[^<;}]*<\s*"((?:\\.|[^"\\])*)"', program):
            if is_secret_path(target):
                return "secret"
    if key == "jq" and any(re.search(r"(^|[^\w.])\$?ENV\b|(^|[^\w.$])env\b", a) for a in args if not a.startswith("-")):
        return "secret"
    if key == "sed":
        expressions = option_values(args, ["-e", "--expression"])
        scripts = expressions or split_flags(args, {"-e", "-f", "--expression", "--file", "-l", "-s"})[1][:1]
        if option_values(args, ["-f", "--file"]):
            classes.append("unknown")  # a sed script file is not visible
        classes += [sed_script_class(s) for s in scripts]
    if key == "git":
        classes.append(git_exec_class(args, depth))
    if key in ("find", "fd", "fdfind"):
        tails = exec_tails(key, args)
        classes += [classify_words(tail, seg, depth + 1) for tail in tails] + (["unknown"] if tails else [])
    if key == "ssh":
        classes.append(classify_ssh(args, depth))
    if key in ("docker", "podman", "nerdctl", "docker-compose", "podman-compose", "kubectl", "oc", "op") and "--" in args:
        classes.append(classify_words(args[args.index("--") + 1:], seg, depth + 1))
    elif key in ("docker", "podman", "nerdctl", "docker-compose", "podman-compose"):
        inner = container_command(key, args)
        if inner:
            classes.append(classify_words(inner, seg, depth + 1))
    if key == "gcloud":
        classes += [classify_bash(c, depth + 1) for c in option_values(args, ["--command"])]
    if key in ("curl", "wget", "http", "https", "xh", "gh") and any(
            has_expansion(v) for v in option_values(args, ["-X", "--request", "--method"])):
        classes.append("change")  # a method the guard cannot read could be DELETE

    entry = lookup(key)
    if entry is None:
        classes.append("unknown")
        return worst(classes)
    if entry["sql_options"] is not None:
        return worst(classes + [classify_sql_client(key, args, seg)])
    cls, after = match_rules(entry, args)
    if cls == "sql":
        cls = classify_sql(" ".join(after))
    if cls is None:
        cls = entry["unknown_verb"]
    cls = downgrade(cls, args)
    if any(has_expansion(a) for a in args):
        # A variable or substitution can hide the verb, a flag, or the target: assume it changes something.
        cls = worst([cls, "change" if entry["resource"] else "unknown"])
    classes.append(cls)
    return worst(classes)


def env_dump(key: str, args) -> bool:
    if key == "set":
        return not args
    if key in ("export", "readonly", "local"):
        return not args or args == ["-p"]
    names = [a for a in args if not a.startswith(("-", "+"))]
    return not names and (not args or any(re.match(r"^[-+][a-zA-Z]*[px]", a) for a in args))  # declare -p, -x, -px


def container_command(key: str, args):
    """The command a container runs: docker [compose|container] exec|run [opts] <target> CMD..."""
    rest = args
    if key in ("docker", "podman", "nerdctl"):
        rest = skip_options(rest, {"-H", "--host", "--context", "-c", "--config", "-l", "--log-level"})
        if rest[:1] in (["compose"], ["container"]):
            rest = skip_options(rest[1:], {"-f", "--file", "-p", "--project-name", "--env-file", "--profile",
                                           "--project-directory"})
    if not rest or rest[0] not in ("exec", "run"):
        return []
    rest = skip_options(rest[1:], DOCKER_VALUE_OPTS | {"--index"})
    return rest[1:] if len(rest) > 1 else []


def git_exec_class(args, depth: int) -> str:
    """git options and -c settings that name a program to run: unknown at least, or what that program does."""
    classes = []
    for value in option_values(args, ["-c"]):
        if EXEC_CONFIG_KEY.match(value):
            classes += ["unknown", classify_bash(value.partition("=")[2], depth + 1)]
    if any(a == "--config-env" or a.startswith("--config-env=") for a in args):
        classes.append("unknown")
    for value in option_values(args, ["--upload-pack", "--receive-pack", "--exec", "-O", "--open-files-in-pager"]):
        classes += ["unknown", classify_bash(value, depth + 1)]
    if any(flag_matches(o, a) for a in args for o in ("--ext-diff", "--textconv", "-O", "--open-files-in-pager")):
        classes.append("unknown")
    return worst(classes)


def sed_script_class(script: str) -> str:
    """A linear scan of a sed script: the e command or s///e runs a shell command; w writes a file."""
    if len(script) > MAX_SED_SCRIPT:
        return "destroy"
    i, n, at_command, result = 0, len(script), True, "read"
    while i < n:
        ch = script[i]
        if ch in " \t":
            i += 1
            continue
        if ch in ";\n{}!":
            at_command = True
            i += 1
            continue
        if at_command and (ch.isdigit() or ch in "$,~+"):
            i += 1
            continue
        if at_command and ch == "/":  # an address /regex/
            i = skip_delimited(script, i + 1, "/")
            continue
        if at_command and ch == "\\" and i + 1 < n:  # an address \cREGEXc
            i = skip_delimited(script, i + 2, script[i + 1])
            continue
        if at_command and ch in "sy" and i + 1 < n:
            delim = script[i + 1]
            j = skip_delimited(script, i + 2, delim)
            j = skip_delimited(script, j, delim)
            flags = re.match(r"[a-zA-Z0-9]*", script[j:]).group(0)
            if ch == "s" and "e" in flags:
                return "destroy"
            if ch == "s" and "w" in flags:
                result = "unknown"
            i, at_command = j + len(flags), False
            continue
        if at_command and ch == "e":
            return "destroy"
        if at_command and ch in "wW":
            result = "unknown"
        if at_command and ch in "aic":  # text commands: the rest of the line is text
            end = script.find("\n", i)
            i = n if end < 0 else end
            continue
        at_command = False
        i += 1
    return result


def skip_delimited(text: str, i: int, delim: str) -> int:
    """Index after the unescaped delimiter that ends a part starting at i."""
    while i < len(text):
        if text[i] == "\\":
            i += 2
            continue
        if text[i] == delim:
            return i + 1
        i += 1
    return i


def classify_sql_client(key: str, args, seg: Segment) -> str:
    """SQL from options, heredocs, and here-strings is read; SQL from a file, a pipe, or a prompt is not visible."""
    texts = option_values(args, catalog()[0][key]["sql_options"]) + seg.heredocs + seg.herestrings
    if key in ("sqlite3", "duckdb"):
        texts += split_flags(args)[1][1:]
    if any(a in ("-l", "--list", "--version", "-V", "--help") for a in args) and not texts:
        return "read"
    if not texts or seg.inputs or option_values(args, ["-f", "--file"]):
        return "destroy"  # statements the guard cannot see
    return worst(classify_sql(t) for t in texts)


def exec_tails(key, args):
    tails, i = [], 0
    while i < len(args):
        a = args[i]
        if key == "find" and a in ("-exec", "-execdir", "-ok", "-okdir"):
            j = i + 1
            while j < len(args) and args[j] not in (";", "+"):
                j += 1
            tails.append(args[i + 1:j])
            i = j + 1
            continue
        if key != "find" and a in ("-x", "--exec", "-X", "--exec-batch"):
            tails.append(args[i + 1:])
            break
        i += 1
    return [t for t in tails if t]


def classify_shell(args, seg, depth):
    for i, a in enumerate(args):
        if a == "-c" or (a.startswith("-") and not a.startswith("--") and a[1:].isalpha() and "c" in a[1:]):
            rest = [x for x in args[i + 1:] if x != "--"]
            return classify_bash(rest[0], depth + 1) if rest else "unknown"
    if seg.heredocs or seg.herestrings:
        return worst(classify_bash(body, depth + 1) for body in seg.heredocs + seg.herestrings)
    positional = [a for a in args if not a.startswith("-")]
    if seg.piped or seg.inputs or (positional and PSUBST in positional[0]):
        return "destroy"  # commands from a pipe, a redirect, or a process substitution: not visible
    return "unknown"  # an interactive shell or a script file: its content is not visible


def classify_ssh(args, depth):
    i = 0
    while i < len(args):
        a = args[i]
        if a in SSH_VALUE_OPTS:
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        break
    remote = args[i + 1:]
    inner = classify_bash(" ".join(remote), depth + 1) if remote else "change"
    return worst(["change", inner])


# ---------------------------------------------------------------- other tools

def split_words(name: str):
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    return [w for w in re.split(r"[_\-\s]+", spaced) if w]


def string_values(value, depth=0):
    """(key, text) pairs for every string inside an MCP tool input."""
    if depth > 6:
        return
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, str):
                yield str(k).lower(), v
            else:
                yield from string_values(v, depth + 1)
    elif isinstance(value, list):
        for v in value:
            yield from string_values(v, depth + 1)


def classify_mcp(tool_name: str, tool_input=None) -> str:
    parts = tool_name.split("__", 2)
    if len(parts) < 3 or not parts[2]:
        return "change"
    server, words = parts[1], split_words(parts[2])
    if len(words) > 1 and words[0].lower() == "browser":
        words = words[1:]
    verb = words[0].lower() if words else ""
    cls = "read" if verb in MCP_READ else "destroy" if verb in MCP_DESTROY else "change"
    if cls == "read" and SECRET_SERVER.search(server):
        cls = "secret"
    if any(w.lower() in MCP_SECRET_WORDS for w in words):
        cls = worst([cls, "secret"])
    for key, text in string_values(tool_input or {}):
        if any(h in key for h in MCP_SQL_HINTS):
            cls = worst([cls, classify_sql(text)])
        elif key in MCP_COMMAND_KEYS:
            cls = worst([cls, classify_bash(text, 1)])
        if (any(h in key for h in MCP_PATH_HINTS) or text.startswith(("/", "~", "./", "../"))) and is_secret_path(text):
            cls = worst([cls, "secret"])
    return cls


def normalized(path) -> str:
    text = str(path or "").replace("\\", "/")
    if not text:
        return ""
    if not text.startswith("/"):
        text = "/" + text
    return posixpath.normpath(text).casefold()


def edit_class(path) -> str:
    """Edits to the mode, the guard's own folder, or settings files."""
    norm = normalized(path)
    if not norm:
        return "unknown"
    parts = norm.split("/")
    name, parent = parts[-1], parts[-2] if len(parts) > 1 else ""
    grandparent = parts[-3] if len(parts) > 2 else ""
    if name == "claude-crew.local.json" or "/.claude/claude-crew/" in norm + "/":
        return "secret"
    if parent == "claude-crew" and (name in RUNTIME_FILES or grandparent == ".claude"
                                    or os.path.exists(os.path.join(os.path.dirname(str(path)), "crew_guard.py"))):
        return "secret"
    if name == "managed-settings.json":
        return "change"
    if name in ("settings.json", "settings.local.json"):
        config = _ENV.get("CLAUDE_CONFIG_DIR")
        real_parent = os.path.realpath(os.path.dirname(os.path.expanduser(str(path)))).replace("\\", "/").casefold()
        if parent in (".claude", "claude") or real_parent.endswith("/.claude") or (
                config and real_parent == os.path.realpath(os.path.expanduser(config)).casefold()):
            return "change"
    return "unknown"


def classify(tool_name, tool_input) -> str:
    if not isinstance(tool_input, dict):
        tool_input = {}
    if tool_name == "Bash":
        return classify_bash(tool_input.get("command", ""))
    if tool_name in ("Read", "NotebookRead"):
        path = tool_input.get("file_path") or tool_input.get("notebook_path")
        return "secret" if is_secret_path(path) else "unknown"
    if tool_name == "Grep":
        return "secret" if is_secret_path(tool_input.get("path")) or is_secret_path(tool_input.get("glob")) else "unknown"
    if tool_name in EDIT_TOOLS:
        return edit_class(tool_input.get("file_path") or tool_input.get("notebook_path"))
    if isinstance(tool_name, str) and tool_name.startswith("mcp__"):
        return classify_mcp(tool_name, tool_input)
    return "unknown"


def decide(mode: str, cls: str, permission_mode=None):
    """The decision for a class. In strict and ask, a command the guard cannot classify is asked about when Claude
    Code's own permission mode would run it without a prompt (bypassPermissions, acceptEdits, auto, dontAsk)."""
    table = DECISIONS.get(mode, DECISIONS[DEFAULT_MODE])
    decision = table.get(cls, table["destroy"])
    if decision is None and cls == "unknown" and mode in ("strict", "ask") and permission_mode in NON_PROMPTING_MODES:
        return "ask"
    return decision


# ---------------------------------------------------------------- mode

def read_mode_file(path: Path):
    """(mode, warning). An unreadable or invalid file gives strict and a warning, never a looser mode."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return DEFAULT_MODE, f"crew-guard: {path} is unreadable ({exc.__class__.__name__}); using strict. Fix it with `ccrew mode`."
    mode = data.get("mode") if isinstance(data, dict) else None
    if mode not in MODES:
        return DEFAULT_MODE, f"crew-guard: {path} has no valid mode (strict, ask, or yolo); using strict. Fix it with `ccrew mode`."
    return mode, None


def find_local(env: dict, cwd: str):
    """The nearest .claude/claude-crew.local.json from the project directory (or cwd) upward."""
    start = env.get("CLAUDE_PROJECT_DIR") or cwd
    if not start:
        return None
    here = Path(start)
    for folder in [here] + list(here.parents):
        candidate = folder / LOCAL_MODE_FILE
        if os.path.lexists(candidate):
            return candidate
    return None


def config_dir(env: dict) -> Path:
    if env.get("CLAUDE_CONFIG_DIR"):
        return Path(env["CLAUDE_CONFIG_DIR"])
    home = env.get("HOME") or os.path.expanduser("~")
    return Path(home) / ".claude"


def resolve_mode(env: dict, cwd: str):
    local = find_local(env, cwd)
    if local is not None:
        mode, warning = read_mode_file(local)
        return mode, "local", warning
    global_file = config_dir(env) / GLOBAL_MODE_FILE
    if os.path.lexists(global_file):
        mode, warning = read_mode_file(global_file)
        return mode, "global", warning
    return DEFAULT_MODE, "default", None


# ---------------------------------------------------------------- hook entry point

def reason_for(mode: str, source: str, cls: str, decision: str) -> str:
    where = {"local": "this project", "global": "global", "default": "default"}[source]
    if decision == "deny":
        return (f"crew-guard: {mode} mode ({where}) blocks this {cls} operation. Do not work around it; "
                f"only the user can change the mode, with `ccrew mode <strict|ask|yolo> --local|--global`. "
                f"If a variable hides part of the command, write the value literally.")
    if decision == "ask":
        return f"crew-guard: {mode} mode ({where}) asks before this {cls} operation."
    return f"crew-guard: {mode} mode ({where}) allows this {cls} operation."


def output(decision, reason, context=None) -> str:
    body = {"hookEventName": "PreToolUse"}
    if decision:
        body["permissionDecision"] = decision
        body["permissionDecisionReason"] = reason
    if context:
        body["additionalContext"] = context
    return json.dumps({"hookSpecificOutput": body})


def run(stdin_text: str, env: dict):
    try:
        data = json.loads(stdin_text)
        if not isinstance(data, dict):
            raise ValueError("not an object")
    except ValueError:
        return output("deny", "crew-guard: the hook input is not valid JSON, so the call is blocked."), 0
    global _CURRENT_MODE, _CWD
    try:
        cwd = data.get("cwd") if isinstance(data.get("cwd"), str) else env.get("PWD", "")
        mode, source, warning = resolve_mode(env, cwd)
        _CURRENT_MODE = mode
        _ENV.clear()
        _ENV.update(env)
        _CWD = cwd if isinstance(cwd, str) else ""
        cls = classify(data.get("tool_name"), data.get("tool_input"))
        decision = decide(mode, cls, data.get("permission_mode"))
        if decision is None and not warning:
            return "", 0
        return output(decision, reason_for(mode, source, cls, decision) if decision else None, warning), 0
    except Exception as exc:  # fail closed: a guard bug must not let a call through
        return output("deny", f"crew-guard internal error ({exc.__class__.__name__}); the call is blocked. "
                              "Report it, or bypass hooks for one session with "
                              "`claude --settings '{\"disableAllHooks\": true}'`."), 0


def main() -> int:
    text, code = run(sys.stdin.read(), dict(os.environ))
    if text:
        sys.stdout.write(text + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
