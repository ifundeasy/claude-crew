#!/usr/bin/env python3
"""sessions: move Claude Code sessions between project folders, or delete them, with a backup and a restore.

    sessions.py list    --dir DIR [--json]
    sessions.py move    ID [ID ...] | --all  --from DIR --to DIR [--dry-run] [--json]
    sessions.py delete  ID [ID ...]          --from DIR           [--dry-run] [--json]
    sessions.py restore BACKUP.tar.gz [--dry-run] [--json]

Claude Code keeps sessions per project folder (<config>/projects/<encoded folder>/), so a session started in
folder A is not listed when you resume in folder B. `move` relocates sessions and rewrites the project path
inside them; `delete` moves every artifact of a session to <config>/trash/<stamp>/ (nothing is removed).
<config> is $CLAUDE_CONFIG_DIR or ~/.claude. The current session ($CLAUDE_CODE_SESSION_ID) and any live session
(<config>/sessions/<pid>.json with a running pid) are never touched; for the current one use the built-in /cd.

Before any change a tar.gz of every file the operation touches is written to
<config>/backups/sessions-<YYYYMMDD-HHMMSS+HHMM>.tar.gz and the restore command is printed. If a step fails, the
operation is rolled back from that backup. Writes are atomic (temp file + os.replace). --dry-run prints the exact
plan and writes nothing. Re-running a finished move or delete is a no-op.

Exit codes: 0 ok, 2 usage, 3 refused (live, current, or already present in the target), 4 not found, 5 I/O error.

Complexity: time O(B) and space O(L + S), where B is the total bytes of the files a command touches (each is
streamed line by line, at most twice: once to preview, once to rewrite; the backup is one more pass), L the longest
single line of a transcript, and S the number of sessions in the folder. Listing reads each transcript once and
parses only the lines that can hold a title or the first prompt.

Standard library only; Python 3.8+.
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import re
import shlex
import shutil
import sys
import tarfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Set, Tuple

EXIT_OK, EXIT_USAGE, EXIT_REFUSED, EXIT_NOT_FOUND, EXIT_IO = 0, 2, 3, 4, 5

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,127}$")  # ids end up in paths: no separators, no dots
JOB_PREFIX_LEN = 8
PROMPT_WIDTH = 60
COPY_CHUNK = 1 << 20
MANIFEST_NAME = "MANIFEST.json"
ARC_PREFIX = "files/"
MANIFEST_VERSION = 1

MOVE, TRASH, REWRITE = "move", "trash", "rewrite"
DROP = object()  # a line transformer returns DROP to remove the line

# Fields of a transcript line that hold the project path. STR: rewrite the value; KEYS: rewrite the dict's keys.
STR, KEYS = "str", "keys"
_SNAPSHOT_RULES = {"workingDirectory": STR, "trackedFileBackups": KEYS}
TRANSCRIPT_RULES: Dict[str, Any] = {
    "cwd": STR,
    "trackingPath": STR,
    "snapshot": _SNAPSHOT_RULES,
    "attachment": {"snapshot": _SNAPSHOT_RULES},
    "serverClassifierContext": {"context": {"live_cwd": STR, "git_state": {"cwd": STR}}},
}


class SessionsError(Exception):
    """A failure that maps to a documented exit code."""

    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


# --------------------------------------------------------------------------------------------- paths and time

def config_dir() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(os.path.abspath(os.path.expanduser(env))) if env else Path.home() / ".claude"


def encode_folder(path: str) -> str:
    """Claude Code's project folder name: every UTF-16 code unit outside [A-Za-z0-9] becomes '-'.

    Not reversible; never decode it. Characters outside the BMP count as two units (JavaScript semantics)
    [UNVERIFIED: no such folder exists on the measured machine; BMP characters are verified].
    """
    out = []
    for ch in path:
        if ch.isascii() and ch.isalnum():
            out.append(ch)
        else:
            out.append("-" * (len(ch.encode("utf-16-le", "surrogatepass")) // 2))
    return "".join(out)


def rewrite_prefix(value: str, old: str, new: str) -> Optional[str]:
    """`value` with the leading path `old` replaced by `new`, or None when `old` is not a path prefix of it.

    Boundary aware: '/a/b' matches '/a/b' and '/a/b/c' but never '/a/bc'. `old` has no trailing separator.
    """
    if value == old:
        return new
    if value.startswith(old + os.sep):
        return new + value[len(old):]
    return None


def local_time(timestamp: float) -> str:
    """Local time with the UTC offset, for example '2026-11-29 14:05 +07:00'."""
    moment = datetime.datetime.fromtimestamp(timestamp).astimezone()
    minutes = int((moment.utcoffset() or datetime.timedelta(0)).total_seconds() // 60)
    sign = "+" if minutes >= 0 else "-"
    hours, rest = divmod(abs(minutes), 60)
    return f"{moment:%Y-%m-%d %H:%M} {sign}{hours:02d}:{rest:02d}"


def file_stamp() -> str:
    """Local time for file names, for example '20261129-140500+0700'."""
    return datetime.datetime.now().astimezone().strftime("%Y%m%d-%H%M%S%z")


def human_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB"):
        if value < 1024:
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GiB"


# ------------------------------------------------------------------------------- streaming line transformation

@dataclass
class Stats:
    lines: int = 0
    changed: int = 0
    dropped: int = 0


Transformer = Callable[[bytes], Any]  # raw line -> None (keep), DROP, or the replacement line (bytes)


def _encode_line(obj: Any, original: bytes) -> bytes:
    """Serialise a parsed line like Claude Code does (compact), keeping the original line ending."""
    body = original.rstrip(b"\r\n")
    ending = original[len(body):]
    try:
        text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        return text.encode("utf-8", "surrogateescape") + ending
    except UnicodeEncodeError:  # a lone surrogate that utf-8 cannot hold
        return json.dumps(obj, ensure_ascii=True, separators=(",", ":")).encode("ascii") + ending


class JsonLines:
    """Line transformer: a cheap byte prefilter, then parse, then `edit(obj)` (True = changed, DROP = remove).

    Lines that do not contain a needle, or do not parse, are kept byte-identical.
    """

    def __init__(self, needles: Iterable[str], edit: Callable[[Any], Any]):
        self.needles = [n.encode("utf-8", "surrogateescape") for n in needles]
        self.edit = edit

    def __call__(self, raw: bytes) -> Any:
        if not any(needle in raw for needle in self.needles):
            return None
        try:
            obj = json.loads(raw.decode("utf-8", "surrogateescape"))
        except ValueError:
            return None
        result = self.edit(obj)
        if result is DROP:
            return DROP
        return _encode_line(obj, raw) if result else None


def _temp_path(path: Path) -> Path:
    return path.with_name(f".{path.name}.sessions-{os.getpid()}.tmp")


def _copy_prefix(path: Path, out: Any, length: int) -> None:
    with open(path, "rb") as src:
        while length > 0:
            chunk = src.read(min(COPY_CHUNK, length))
            if not chunk:
                break
            out.write(chunk)
            length -= len(chunk)


def transform_file(path: Path, fn: Transformer, write: bool, park: Optional[Callable[[Path], None]]) -> Stats:
    """Stream `path` line by line through `fn`. With write=True a changed file is replaced atomically.

    The temp file is created only at the first changed line (the unchanged prefix is copied), so an unchanged
    file is never rewritten and keeps its mtime. On failure the temp file is handed to `park`.
    O(file bytes) time, O(longest line) space.
    """
    stats = Stats()
    tmp: Optional[Path] = None
    out = None
    offset = 0
    try:
        with open(path, "rb") as src:
            for raw in src:
                stats.lines += 1
                res = fn(raw)
                if res is not None:
                    if res is DROP:
                        stats.dropped += 1
                    else:
                        stats.changed += 1
                    if write and out is None:
                        tmp = _temp_path(path)
                        out = open(tmp, "xb")
                        _copy_prefix(path, out, offset)
                    if out is not None and res is not DROP:
                        out.write(res)
                elif out is not None:
                    out.write(raw)
                offset += len(raw)
        if out is not None and tmp is not None:
            out.close()
            shutil.copystat(path, tmp)
            os.replace(tmp, path)
    except BaseException:
        if out is not None:
            out.close()
        if tmp is not None and tmp.exists() and park is not None:
            park(tmp)
        raise
    return stats


def rewrite_json_file(path: Path, edit: Callable[[Any], Any], write: bool,
                      park: Optional[Callable[[Path], None]]) -> Stats:
    """Edit one small JSON document (for example jobs/<id>/state.json) and replace it atomically."""
    text = path.read_bytes().decode("utf-8", "surrogateescape")
    try:
        obj = json.loads(text)
    except ValueError:
        return Stats(lines=1)
    if not edit(obj):
        return Stats(lines=1)
    if write:
        indent = 2 if "\n" in text.strip() else None
        body = json.dumps(obj, ensure_ascii=False, indent=indent, separators=None if indent else (",", ":"))
        if text.endswith("\n"):
            body += "\n"
        tmp = _temp_path(path)
        try:
            with open(tmp, "xb") as out:
                out.write(body.encode("utf-8", "surrogateescape"))
            shutil.copystat(path, tmp)
            os.replace(tmp, path)
        except BaseException:
            if tmp.exists() and park is not None:
                park(tmp)
            raise
    return Stats(lines=1, changed=1)


# ------------------------------------------------------------------------------------- transcript path rewriting

def _apply_rules(node: Any, rules: Dict[str, Any], fn: Callable[[str], Optional[str]]) -> bool:
    """Rewrite the path fields named by `rules` inside `node`; True when anything changed."""
    if not isinstance(node, dict):
        return False
    changed = False
    for key, rule in rules.items():
        value = node.get(key)
        if isinstance(rule, dict):
            changed = _apply_rules(value, rule, fn) or changed
        elif rule == STR and isinstance(value, str):
            replaced = fn(value)
            if replaced is not None:
                node[key] = replaced
                changed = True
        elif rule == KEYS and isinstance(value, dict):
            renamed = {}
            for name, item in value.items():
                replaced = fn(name)
                changed = changed or replaced is not None
                renamed[name if replaced is None else replaced] = item
            node[key] = renamed
    return changed


def transcript_rewriter(old: str, new: str) -> JsonLines:
    """Transformer that moves the project path `old` to `new` in the known path fields of a transcript line."""
    needles = {old, json.dumps(old)[1:-1], json.dumps(old, ensure_ascii=False)[1:-1]}

    def replace(value: str) -> Optional[str]:
        return rewrite_prefix(value, old, new)

    return JsonLines(needles, lambda obj: _apply_rules(obj, TRANSCRIPT_RULES, replace))


def history_mover(ids: Set[str], old: str, new: str) -> JsonLines:
    def edit(obj: Any) -> bool:
        if not isinstance(obj, dict) or obj.get("sessionId") not in ids or not isinstance(obj.get("project"), str):
            return False
        replaced = rewrite_prefix(obj["project"], old, new)
        if replaced is None:
            return False
        obj["project"] = replaced
        return True

    return JsonLines(ids, edit)


def history_dropper(ids: Set[str]) -> JsonLines:
    return JsonLines(ids, lambda obj: DROP if isinstance(obj, dict) and obj.get("sessionId") in ids else False)


def queue_mover(pairs: Dict[str, str]) -> Transformer:
    """Rewrite transcript paths in memory/.pending-context-update; `pairs` maps old path -> new path."""
    needles = [old.encode("utf-8", "surrogateescape") for old in pairs]

    def fn(raw: bytes) -> Any:
        if not any(n in raw for n in needles):
            return None
        text = raw.decode("utf-8", "surrogateescape")
        for old, new in pairs.items():
            text = text.replace(old, new)
        return text.encode("utf-8", "surrogateescape")

    return fn


def queue_dropper(ids: Set[str]) -> Transformer:
    needles = [f"/{sid}.jsonl".encode() for sid in ids]
    return lambda raw: DROP if any(n in raw for n in needles) else None


def job_state_editor(sid: str, old: str, new: str, old_proj: str, new_proj: str) -> Callable[[Any], bool]:
    """Edit for jobs/<id[:8]>/state.json: `cwd` follows the folder, `linkScanPath` follows the project dir."""
    def edit(obj: Any) -> bool:
        if not isinstance(obj, dict) or obj.get("sessionId") != sid:
            return False
        changed = False
        for key, (src, dst) in (("cwd", (old, new)), ("linkScanPath", (old_proj, new_proj))):
            value = obj.get(key)
            replaced = rewrite_prefix(value, src, dst) if isinstance(value, str) else None
            if replaced is not None:
                obj[key] = replaced
                changed = True
        return changed

    return edit


# ------------------------------------------------------------------------------------------------ the store

@dataclass
class SessionInfo:
    id: str
    title: str
    prompt: str
    mtime: float
    size: int
    status: str  # "", "current" or "live"

    def as_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "title": self.title, "first_prompt": self.prompt,
                "last_activity": local_time(self.mtime), "size_bytes": self.size, "status": self.status}


def _pid_running(pid: int) -> bool:
    if os.name == "nt":  # os.kill(pid, 0) would terminate the process on Windows: refuse everything instead
        return True
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def _prompt_text(obj: Dict[str, Any]) -> str:
    """First human-typed text of a user line; '' for tool results, meta lines and <command...> wrappers."""
    message = obj.get("message")
    if obj.get("isMeta") or not isinstance(message, dict):
        return ""
    content = message.get("content")
    if isinstance(content, str):
        blocks = [content]
    elif isinstance(content, list):
        blocks = [b.get("text") for b in content if isinstance(b, dict) and b.get("type") == "text"]
    else:
        blocks = []
    for text in blocks:
        if isinstance(text, str) and text.strip() and not text.lstrip().startswith("<"):
            flat = " ".join(text.split())
            return flat if len(flat) <= PROMPT_WIDTH else flat[:PROMPT_WIDTH - 3] + "..."
    return ""


def read_titles(transcript: Path) -> Tuple[str, str]:
    """(title, first prompt) of a transcript. A /rename title wins over the generated one. O(file bytes)."""
    custom = auto = prompt = ""
    with open(transcript, "rb") as fh:
        for raw in fh:
            titled = b'"customTitle"' in raw or b'"aiTitle"' in raw or b'"summary"' in raw
            if not (titled or (not prompt and b'"type":"user"' in raw)):
                continue
            try:
                obj = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(obj, dict):
                continue
            kind = obj.get("type")
            if kind == "custom-title" and obj.get("customTitle"):
                custom = str(obj["customTitle"])
            elif kind in ("ai-title", "summary"):
                auto = str(obj.get("aiTitle") or obj.get("title") or obj.get("summary") or auto)
            elif kind == "user" and not prompt:
                prompt = _prompt_text(obj)
    return custom or auto, prompt


def _tree_size(path: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


class Store:
    """Read access to one Claude Code config directory."""

    def __init__(self, config: Path):
        self.config = config
        self.projects = config / "projects"

    def locate(self, raw: str) -> Tuple[str, Path]:
        """(absolute folder, its project dir). Prefers whichever of realpath/abspath already has stored sessions."""
        if not raw.strip():
            raise SessionsError("folder must not be empty", EXIT_USAGE)
        expanded = os.path.expanduser(raw)
        candidates: List[str] = []
        for path in (os.path.realpath(expanded), os.path.abspath(expanded)):
            path = path.rstrip(os.sep) or os.sep
            if path not in candidates:
                candidates.append(path)
        if candidates[0] == os.sep:
            raise SessionsError("refusing the filesystem root as a project folder", EXIT_USAGE)
        for path in candidates:
            if (self.projects / encode_folder(path)).is_dir():
                return path, self.projects / encode_folder(path)
        return candidates[0], self.projects / encode_folder(candidates[0])

    @staticmethod
    def session_files(project: Path) -> Dict[str, Path]:
        if not project.is_dir():
            return {}
        return {p.stem: p for p in project.iterdir() if p.suffix == ".jsonl" and ID_RE.match(p.stem) and p.is_file()}

    @staticmethod
    def present(project: Path, sid: str) -> bool:
        return (project / f"{sid}.jsonl").exists() or (project / sid).exists()

    def live_ids(self) -> Dict[str, int]:
        """Session id -> pid for every sessions/<pid>.json whose pid is running."""
        live: Dict[str, int] = {}
        folder = self.config / "sessions"
        if not folder.is_dir():
            return live
        for entry in folder.glob("*.json"):
            try:
                data = json.loads(entry.read_text(encoding="utf-8"))
                pid = int(data.get("pid", entry.stem))
                sid = data["sessionId"]
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                continue
            if isinstance(sid, str) and _pid_running(pid):
                live[sid] = pid
        return live

    def status_of(self, sid: str, live: Dict[str, int]) -> str:
        if sid == os.environ.get("CLAUDE_CODE_SESSION_ID"):
            return "current"
        return "live" if sid in live else ""

    def describe(self, project: Path, sid: str, transcript: Path, live: Dict[str, int]) -> SessionInfo:
        title, prompt = read_titles(transcript)
        custom = project / sid / "custom-title.json"
        try:
            title = str(json.loads(custom.read_text(encoding="utf-8")).get("customTitle") or title)
        except (OSError, ValueError, AttributeError):
            pass
        stat = transcript.stat()
        size = stat.st_size + (_tree_size(project / sid) if (project / sid).is_dir() else 0)
        return SessionInfo(sid, title, prompt, stat.st_mtime, size, self.status_of(sid, live))

    def in_trash(self, project: Path, sid: str) -> bool:
        """True when a trash batch already holds this session's transcript (a finished delete)."""
        trash = self.config / "trash"
        return trash.is_dir() and any(
            (batch / "projects" / project.name / f"{sid}.jsonl").exists() for batch in trash.iterdir())


# ------------------------------------------------------------------------------------------------ the plan

@dataclass
class Step:
    kind: str
    path: Path
    dest: Optional[Path] = None
    scan_path: Optional[Path] = None  # where a REWRITE can be previewed before the earlier steps ran
    edit: Optional[Callable[[Any], Any]] = None
    json_file: bool = False
    backup: bool = False  # back up `path` before the operation
    stats: Stats = field(default_factory=Stats)


@dataclass
class Plan:
    op: str
    config: Path
    ids: List[str]
    steps: List[Step] = field(default_factory=list)
    noop: List[str] = field(default_factory=list)
    skipped: Dict[str, str] = field(default_factory=dict)
    source: str = ""
    target: str = ""
    infos: Dict[str, SessionInfo] = field(default_factory=dict)


def _rewrite(step: Step, write: bool, park: Optional[Callable[[Path], None]]) -> Stats:
    path = step.path if write else (step.scan_path or step.path)
    if step.json_file:
        return rewrite_json_file(path, step.edit, write, park)  # type: ignore[arg-type]
    return transform_file(path, step.edit, write, park)  # type: ignore[arg-type]


def _add_independent_rewrite(plan: Plan, path: Path, edit: Callable[[Any], Any], json_file: bool = False) -> None:
    """A rewrite of a shared file (history, queue, job state): planned only when it changes something."""
    if not path.is_file():
        return
    step = Step(REWRITE, path, edit=edit, json_file=json_file, backup=True)
    step.stats = _rewrite(step, False, None)
    if step.stats.changed or step.stats.dropped:
        plan.steps.append(step)


def _queue_files(store: Store) -> List[Path]:
    return sorted(store.projects.glob("*/memory/.pending-context-update")) if store.projects.is_dir() else []


def _job_state(store: Store, sid: str) -> Optional[Path]:
    """jobs/<id[:8]>/state.json when it belongs to this session (the short id can collide)."""
    state = store.config / "jobs" / sid[:JOB_PREFIX_LEN] / "state.json"
    try:
        data = json.loads(state.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return state if isinstance(data, dict) and data.get("sessionId") == sid else None


def _transcripts_in(folder: Path) -> List[Path]:
    """Relative paths of the *.jsonl files under a session directory (symlinks are not followed)."""
    found = []
    for root, _dirs, files in os.walk(folder):
        for name in sorted(files):
            full = Path(root) / name
            if name.endswith(".jsonl") and not full.is_symlink():
                found.append(full.relative_to(folder))
    return sorted(found)


def _check_ids(ids: List[str]) -> List[str]:
    bad = [i for i in ids if not ID_RE.match(i)]
    if bad:
        raise SessionsError(f"invalid session id: {', '.join(bad)}", EXIT_USAGE)
    return list(dict.fromkeys(ids))


def _valid_ids_hint(missing: List[str], valid: Iterable[str], folder: str) -> str:
    valid = sorted(valid)
    shown = "\n  ".join(valid) if valid else "(none)"
    return f"unknown session id: {', '.join(missing)}\nvalid ids in {folder}:\n  {shown}"


def _refuse_busy(store: Store, ids: List[str], explicit: bool, plan: Plan) -> List[str]:
    """Drop current and live sessions. Explicit ids are refused (exit 3); with --all they are skipped."""
    live = store.live_ids()
    keep, busy = [], {}
    for sid in ids:
        status = store.status_of(sid, live)
        if status == "current":
            busy[sid] = "is the current session (CLAUDE_CODE_SESSION_ID); use the built-in /cd <path> for it"
        elif status == "live":
            busy[sid] = f"is live (pid {live[sid]}); close it first"
        else:
            keep.append(sid)
    if busy and explicit:
        lines = [f"refused: session {sid} {why}" for sid, why in busy.items()]
        raise SessionsError("\n".join(lines), EXIT_REFUSED)
    plan.skipped.update(busy)
    return keep


def plan_move(store: Store, ids: List[str], all_ids: bool, source: str, target: str) -> Plan:
    old, src = store.locate(source)
    new, dst = store.locate(target)
    if not os.path.isdir(new):
        raise SessionsError(f"target folder does not exist: {new}", EXIT_NOT_FOUND)
    if old == new or src == dst:
        raise SessionsError(f"source and target are the same project: {old} and {new}", EXIT_USAGE)
    in_src, in_dst = store.session_files(src), store.session_files(dst)
    wanted = sorted(in_src) if all_ids else _check_ids(ids)
    plan = Plan("move", store.config, [], source=old, target=new)

    missing = [s for s in wanted if s not in in_src and s not in in_dst and not (dst / s).exists()]
    if missing:
        raise SessionsError(_valid_ids_hint(missing, in_src, old), EXIT_NOT_FOUND)
    plan.noop = [s for s in wanted if s not in in_src]
    conflicts = [s for s in wanted if s in in_src and store.present(dst, s)]
    if conflicts:
        raise SessionsError("refused: already present in the target, nothing moved: " + ", ".join(conflicts),
                            EXIT_REFUSED)
    todo = _refuse_busy(store, [s for s in wanted if s in in_src], not all_ids, plan)
    plan.ids = todo
    live = store.live_ids()
    for sid in todo:
        plan.infos[sid] = store.describe(src, sid, in_src[sid], live)
        _plan_move_session(plan, store, sid, src, dst, old, new)
    if todo:
        _plan_move_shared(plan, store, set(todo), old, new)
    return plan


def _plan_move_session(plan: Plan, store: Store, sid: str, src: Path, dst: Path, old: str, new: str) -> None:
    rewriter = transcript_rewriter(old, new)
    plan.steps.append(Step(MOVE, src / f"{sid}.jsonl", dst / f"{sid}.jsonl", backup=True))
    plan.steps.append(Step(REWRITE, dst / f"{sid}.jsonl", scan_path=src / f"{sid}.jsonl", edit=rewriter))
    if (src / sid).is_dir():
        plan.steps.append(Step(MOVE, src / sid, dst / sid, backup=True))
        for rel in _transcripts_in(src / sid):
            plan.steps.append(Step(REWRITE, dst / sid / rel, scan_path=src / sid / rel, edit=rewriter))
    state = _job_state(store, sid)
    if state is not None:
        editor = job_state_editor(sid, old, new, str(src), str(dst))
        _add_independent_rewrite(plan, state, editor, json_file=True)


def _plan_move_shared(plan: Plan, store: Store, ids: Set[str], old: str, new: str) -> None:
    _add_independent_rewrite(plan, store.config / "history.jsonl", history_mover(ids, old, new))
    pairs = {str(s.path): str(s.dest) for s in plan.steps if s.kind == MOVE and s.path.suffix == ".jsonl"}
    for queue in _queue_files(store):
        _add_independent_rewrite(plan, queue, queue_mover(pairs))


def plan_delete(store: Store, ids: List[str], source: str) -> Plan:
    old, src = store.locate(source)
    wanted = _check_ids(ids)
    in_src = store.session_files(src)
    plan = Plan("delete", store.config, [], source=old)
    missing = [s for s in wanted if s not in in_src and not store.in_trash(src, s)]
    if missing:
        raise SessionsError(_valid_ids_hint(missing, in_src, old), EXIT_NOT_FOUND)
    plan.noop = [s for s in wanted if s not in in_src]
    todo = _refuse_busy(store, [s for s in wanted if s in in_src], True, plan)
    plan.ids = todo
    live = store.live_ids()
    for sid in todo:
        plan.infos[sid] = store.describe(src, sid, in_src[sid], live)
        for path in _artifacts(store, src, sid):
            plan.steps.append(Step(TRASH, path, backup=True))
    if todo:
        _add_independent_rewrite(plan, store.config / "history.jsonl", history_dropper(set(todo)))
        for queue in _queue_files(store):
            _add_independent_rewrite(plan, queue, queue_dropper(set(todo)))
    return plan


def _artifacts(store: Store, project: Path, sid: str) -> List[Path]:
    """Every session-keyed path that delete moves to the trash."""
    candidates = [project / f"{sid}.jsonl", project / sid, store.config / "file-history" / sid,
                  store.config / "session-env" / sid, store.config / "tasks" / sid]
    found = [p for p in candidates if os.path.lexists(p)]
    if _job_state(store, sid) is not None:
        found.append(store.config / "jobs" / sid[:JOB_PREFIX_LEN])
    security = store.config / "security"
    if security.is_dir():
        found.extend(sorted(security.glob(f"security_warnings_state_{sid}.*")))
    return found


# --------------------------------------------------------------------------------------- backup and restore

class Workspace:
    """Filesystem effects of one operation: the trash batch, atomic moves, and parking of leftover temp files."""

    def __init__(self, config: Path, stamp: str):
        self.config = config
        self.stamp = stamp
        self._trash: Optional[Path] = None

    @property
    def trash_dir(self) -> Path:
        if self._trash is None:
            base = self.config / "trash"
            base.mkdir(parents=True, exist_ok=True)
            counter = 0
            while True:
                candidate = base / (self.stamp if counter == 0 else f"{self.stamp}-{counter}")
                try:
                    candidate.mkdir()
                    break
                except FileExistsError:
                    counter += 1
            self._trash = candidate
        return self._trash

    def to_trash(self, path: Path) -> Path:
        dest = self.trash_dir / path.relative_to(self.config)
        dest.parent.mkdir(parents=True, exist_ok=True)
        os.replace(path, dest)
        return dest

    def park(self, tmp: Path) -> None:
        dest = self.trash_dir / "_leftover" / tmp.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        os.replace(tmp, dest)

    def used_trash(self) -> Optional[Path]:
        return self._trash

    def move(self, src: Path, dest: Path) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        os.replace(src, dest)


def _rel(config: Path, path: Path) -> str:
    return path.relative_to(config).as_posix()


def _safe_dest(config: Path, rel: str) -> Path:
    """config/rel, refusing absolute paths, '..' and anything that resolves outside the config directory."""
    parts = rel.split("/")
    if not rel or rel.startswith("/") or any(p in ("", ".", "..") for p in parts):
        raise SessionsError(f"unsafe path in backup: {rel!r}", EXIT_USAGE)
    dest = config.joinpath(*parts)
    root = os.path.realpath(config)
    parent = os.path.realpath(dest.parent)
    if parent != root and not parent.startswith(root + os.sep):
        raise SessionsError(f"path in backup escapes the config directory: {rel!r}", EXIT_USAGE)
    return dest


def write_backup(config: Path, op: str, ids: List[str], paths: List[Path], created: List[Path], stamp: str) -> Path:
    """Write <config>/backups/sessions-<stamp>.tar.gz holding `paths` (and a manifest). O(bytes of paths)."""
    folder = config / "backups"
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    final = folder / f"sessions-{stamp}.tar.gz"
    counter = 0
    while final.exists():
        counter += 1
        final = folder / f"sessions-{stamp}-{counter}.tar.gz"
    part = final.with_name(final.name + ".part")
    present = [p for p in paths if os.path.lexists(p)]
    manifest = {
        "version": MANIFEST_VERSION, "tool": "sessions.py", "op": op, "config": str(config),
        "created_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sessions": ids, "files": [_rel(config, p) for p in present], "created": [_rel(config, p) for p in created],
    }
    body = json.dumps(manifest, indent=2).encode("utf-8")
    fd = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as raw, tarfile.open(fileobj=raw, mode="w:gz") as tar:
        info = tarfile.TarInfo(MANIFEST_NAME)
        info.size, info.mtime, info.mode = len(body), int(time.time()), 0o600
        tar.addfile(info, io.BytesIO(body))
        for path in present:
            tar.add(str(path), arcname=ARC_PREFIX + _rel(config, path), recursive=True)
    os.replace(part, final)
    return final


def read_manifest(archive: Path) -> Dict[str, Any]:
    try:
        with tarfile.open(archive, "r:gz") as tar:
            member = tar.next()
            if member is None or member.name != MANIFEST_NAME:
                raise SessionsError(f"not a sessions backup (no {MANIFEST_NAME} first): {archive}", EXIT_USAGE)
            manifest = json.loads(tar.extractfile(member).read().decode("utf-8"))  # type: ignore[union-attr]
    except FileNotFoundError:
        raise SessionsError(f"backup not found: {archive}", EXIT_NOT_FOUND)
    except (tarfile.TarError, ValueError, OSError) as exc:
        raise SessionsError(f"unreadable backup {archive}: {exc}", EXIT_USAGE)
    if manifest.get("version") != MANIFEST_VERSION or not isinstance(manifest.get("files"), list):
        raise SessionsError(f"unsupported backup manifest in {archive}", EXIT_USAGE)
    return manifest


def _extract_member(tar: tarfile.TarFile, member: tarfile.TarInfo, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = _temp_path(dest)
    if member.isdir():
        dest.mkdir(exist_ok=True)
    elif member.isreg():
        with open(tmp, "xb") as out:
            shutil.copyfileobj(tar.extractfile(member), out, COPY_CHUNK)  # type: ignore[arg-type]
        os.chmod(tmp, member.mode & 0o7777)
        os.utime(tmp, (member.mtime, member.mtime))
        os.replace(tmp, dest)
    elif member.issym():
        os.symlink(member.linkname, tmp)
        os.replace(tmp, dest)


def apply_archive(config: Path, archive: Path, workspace: Workspace) -> None:
    """Put an archive's files back and move the paths it lists as `created` to the trash. O(archive bytes)."""
    manifest = read_manifest(archive)
    for rel in manifest.get("created", []):
        path = _safe_dest(config, rel)
        if os.path.lexists(path):
            workspace.to_trash(path)
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar:
            if member.name == MANIFEST_NAME:
                continue
            if not member.name.startswith(ARC_PREFIX):
                raise SessionsError(f"unexpected member in backup: {member.name!r}", EXIT_USAGE)
            _extract_member(tar, member, _safe_dest(config, member.name[len(ARC_PREFIX):]))


def _run_step(step: Step, workspace: Workspace) -> None:
    if step.kind == MOVE:
        workspace.move(step.path, step.dest)  # type: ignore[arg-type]
    elif step.kind == TRASH:
        step.dest = workspace.to_trash(step.path)
    else:
        step.stats = _rewrite(step, True, workspace.park)


def execute(plan: Plan, stamp: str) -> Tuple[Path, Optional[Path]]:
    """Back up, run every step, roll back from the backup on failure. Returns (backup, trash batch or None)."""
    config = plan.config
    created = [s.dest for s in plan.steps if s.kind == MOVE and s.dest is not None]
    backup = write_backup(config, plan.op, plan.ids, [s.path for s in plan.steps if s.backup], created, stamp)
    workspace = Workspace(config, stamp)
    try:
        for step in plan.steps:
            _run_step(step, workspace)
    except BaseException as exc:
        try:
            apply_archive(config, backup, workspace)
        except Exception as rollback_exc:
            raise SessionsError(f"I/O error: {exc}; rollback FAILED: {rollback_exc}; "
                                f"restore by hand from {backup}", EXIT_IO)
        if isinstance(exc, Exception):
            raise SessionsError(f"I/O error: {exc}; rolled back from {backup}", EXIT_IO)
        raise
    return backup, workspace.used_trash()


# ------------------------------------------------------------------------------------------------- output

def _restore_command(backup: Path) -> str:
    return f"python3 {shlex.quote(os.path.abspath(__file__))} restore {shlex.quote(str(backup))}"


def _step_dict(config: Path, step: Step) -> Dict[str, Any]:
    out: Dict[str, Any] = {"action": step.kind, "path": _rel(config, step.path)}
    if step.dest is not None:
        out["dest"] = _rel(config, step.dest)
    if step.kind == REWRITE:
        out.update(lines=step.stats.lines, changed=step.stats.changed, dropped=step.stats.dropped)
    return out


def _step_text(config: Path, step: Step) -> str:
    if step.kind == MOVE:
        return f"  move     {_rel(config, step.path)} -> {_rel(config, step.dest)}"  # type: ignore[arg-type]
    if step.kind == TRASH:
        return f"  trash    {_rel(config, step.path)}"
    st = step.stats
    what = f"{st.dropped} line(s) dropped" if st.dropped else f"{st.changed} of {st.lines} line(s) rewritten"
    return f"  rewrite  {_rel(config, step.path)}: {what}"


def report(plan: Plan, dry_run: bool, as_json: bool, backup: Optional[Path], trash: Optional[Path]) -> None:
    config = plan.config
    if as_json:
        print(json.dumps({
            "op": plan.op, "dry_run": dry_run, "from": plan.source, "to": plan.target or None,
            "sessions": plan.ids, "already_done": plan.noop, "skipped": plan.skipped,
            "steps": [_step_dict(config, s) for s in plan.steps],
            "backup": str(backup) if backup else None,
            "restore_command": _restore_command(backup) if backup else None,
            "trash": str(trash) if trash else None}, indent=2, ensure_ascii=False))
        return
    verb = "move" if plan.op == "move" else "delete"
    head = f"{'Plan (dry run)' if dry_run else 'Done'}: {verb} {len(plan.ids)} session(s) from {plan.source}"
    print(head + (f" to {plan.target}" if plan.target else ""))
    for sid in plan.ids:
        info = plan.infos[sid]
        print(f"  session  {sid}  {info.title or info.prompt or '(no title)'}")
    for sid in plan.noop:
        print(f"  no-op    {sid}: already {'in the target' if plan.op == 'move' else 'deleted (in trash)'}")
    for sid, why in plan.skipped.items():
        print(f"  skipped  {sid}: {why}")
    for step in plan.steps:
        print(_step_text(config, step))
    if dry_run:
        print("Dry run: nothing was written.")
    elif backup:
        print(f"Backup:  {backup}\nRestore: {_restore_command(backup)}")
        if trash:
            print(f"Trash:   {trash}")
    if not plan.ids:
        print("Nothing to do.")


def run_plan(plan: Plan, dry_run: bool, as_json: bool) -> int:
    if dry_run or not plan.ids:
        for step in plan.steps:
            if step.kind == REWRITE and not (step.stats.changed or step.stats.dropped):
                step.stats = _rewrite(step, False, None)
        report(plan, dry_run, as_json, None, None)
        return EXIT_OK
    backup, trash = execute(plan, file_stamp())
    report(plan, False, as_json, backup, trash)
    return EXIT_OK


# ------------------------------------------------------------------------------------------------ commands

def cmd_list(ns: argparse.Namespace) -> int:
    store = Store(config_dir())
    folder, project = store.locate(ns.dir)
    live = store.live_ids()
    rows = sorted((store.describe(project, sid, path, live) for sid, path in store.session_files(project).items()),
                  key=lambda r: (-r.mtime, r.id))
    if ns.json:
        print(json.dumps({"folder": folder, "project": project.name, "sessions": [r.as_dict() for r in rows]},
                         indent=2, ensure_ascii=False))
        return EXIT_OK
    if not rows:
        print(f"No sessions stored for {folder}")
        return EXIT_OK
    for r in rows:
        label = r.title or "(no title)"
        extra = f' | "{r.prompt}"' if r.prompt and r.prompt != r.title else ""
        flag = f"  [{r.status}]" if r.status else ""
        print(f"{r.id}  {local_time(r.mtime)}  {human_size(r.size):>9}{flag}  {label}{extra}")
    return EXIT_OK


def cmd_move(ns: argparse.Namespace) -> int:
    if bool(ns.ids) == bool(ns.all):
        raise SessionsError("give session ids or --all, not both and not neither", EXIT_USAGE)
    plan = plan_move(Store(config_dir()), ns.ids, ns.all, ns.source, ns.target)
    return run_plan(plan, ns.dry_run, ns.json)


def cmd_delete(ns: argparse.Namespace) -> int:
    plan = plan_delete(Store(config_dir()), ns.ids, ns.source)
    return run_plan(plan, ns.dry_run, ns.json)


def cmd_restore(ns: argparse.Namespace) -> int:
    config = config_dir()
    archive = Path(os.path.expanduser(ns.backup)).resolve()
    manifest = read_manifest(archive)
    if manifest.get("config") != str(config):
        raise SessionsError(f"backup was made for config dir {manifest.get('config')}, this one is {config}",
                            EXIT_USAGE)
    store = Store(config)
    live = store.live_ids()
    busy = [s for s in manifest.get("sessions", []) if store.status_of(s, live)]
    if busy:
        raise SessionsError(f"refused: session(s) {', '.join(busy)} are current or live; restore after closing them",
                            EXIT_REFUSED)
    files = [_safe_dest(config, rel) for rel in manifest["files"]]
    created = [_safe_dest(config, rel) for rel in manifest.get("created", [])]
    clobbered = [p for p in created if os.path.lexists(p)]
    overwritten = [p for p in files if os.path.lexists(p)]
    if ns.json:
        print(json.dumps({"op": "restore", "dry_run": ns.dry_run, "archive": str(archive),
                          "restore": [_rel(config, p) for p in files],
                          "trash": [_rel(config, p) for p in clobbered]}, indent=2))
    else:
        print(f"{'Plan (dry run)' if ns.dry_run else 'Restoring'}: {manifest.get('op')} backup of "
              f"{len(manifest.get('sessions', []))} session(s) from {archive}")
        for p in clobbered:
            print(f"  trash    {_rel(config, p)} (created by that operation)")
        for p in files:
            print(f"  restore  {_rel(config, p)}" + (" (overwrites the current file)" if p in overwritten else ""))
    if ns.dry_run:
        if not ns.json:
            print("Dry run: nothing was written.")
        return EXIT_OK
    stamp = file_stamp()
    undo = write_backup(config, "restore", manifest.get("sessions", []), clobbered + overwritten,
                        [p for p in files if p not in overwritten], stamp)
    try:
        apply_archive(config, archive, Workspace(config, stamp))
    except Exception as exc:
        raise SessionsError(f"I/O error during restore: {exc}; undo with {_restore_command(undo)}", EXIT_IO)
    if not ns.json:
        print(f"Restored. Undo this restore: {_restore_command(undo)}")
    return EXIT_OK


def _parser(name: str, description: str) -> argparse.ArgumentParser:
    return argparse.ArgumentParser(prog=f"sessions.py {name}", description=description)


def _flags(parser: argparse.ArgumentParser, dry_run: bool = True) -> None:
    if dry_run:
        parser.add_argument("--dry-run", action="store_true", help="print the exact plan and write nothing")
    parser.add_argument("--json", action="store_true", help="machine-readable output")


def _list_parser() -> argparse.ArgumentParser:
    p = _parser("list", "List the sessions stored for a project folder.")
    p.add_argument("--dir", required=True, help="project folder")
    _flags(p, dry_run=False)
    return p


def _move_parser() -> argparse.ArgumentParser:
    p = _parser("move", "Move sessions to another project folder and rewrite their project path.")
    p.add_argument("ids", nargs="*", help="session ids (see `list`)")
    p.add_argument("--all", action="store_true", help="every session of the source folder except current/live ones")
    p.add_argument("--from", dest="source", required=True, help="source project folder")
    p.add_argument("--to", dest="target", required=True, help="target project folder (must exist)")
    _flags(p)
    return p


def _delete_parser() -> argparse.ArgumentParser:
    p = _parser("delete", "Move sessions and everything keyed by them to the trash.")
    p.add_argument("ids", nargs="+", help="session ids (see `list`)")
    p.add_argument("--from", dest="source", required=True, help="project folder of the sessions")
    _flags(p)
    return p


def _restore_parser() -> argparse.ArgumentParser:
    p = _parser("restore", "Restore the files of a backup written by move or delete.")
    p.add_argument("backup", help="<config>/backups/sessions-<stamp>.tar.gz")
    _flags(p)
    return p


COMMANDS: Dict[str, Tuple[Callable[[], argparse.ArgumentParser], Callable[[argparse.Namespace], int]]] = {
    "list": (_list_parser, cmd_list), "move": (_move_parser, cmd_move),
    "delete": (_delete_parser, cmd_delete), "restore": (_restore_parser, cmd_restore),
}


def main(argv: Optional[List[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return EXIT_OK if args else EXIT_USAGE
    if args[0] not in COMMANDS:
        print(f"error: unknown command {args[0]!r}; use one of: {', '.join(COMMANDS)}", file=sys.stderr)
        return EXIT_USAGE
    build, run = COMMANDS[args[0]]
    try:
        ns = build().parse_intermixed_args(args[1:])
    except SystemExit as exc:
        return int(exc.code or 0)
    try:
        return run(ns)
    except SessionsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exc.code
    except OSError as exc:
        print(f"error: I/O failure: {exc}", file=sys.stderr)
        return EXIT_IO


if __name__ == "__main__":
    sys.exit(main())
