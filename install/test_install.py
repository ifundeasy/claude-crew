"""Tests for install.py. Run: python3 -m unittest discover -s install -p 'test_*.py'

Every test works in a fresh folder under the repository's .cache/ with a fake home,
so the real ~/.claude is never touched. The machine measurement is mocked
(8 cores, 16 GB) so results do not depend on the test machine. The source is a copy
of the catalog taken once per run, without SHA256SUMS, so the tests depend neither on
the release state nor on edits made to the catalog while they run.
"""
from __future__ import annotations

import codecs
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import stat
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import install

REPO = Path(__file__).resolve().parent.parent
SCRATCH = REPO / ".cache" / "test-install"
POSIX = os.name == "posix"
IS_ROOT = POSIX and os.geteuid() == 0
PLACEHOLDERS = ("{{MEASURED_AT}}", "{{CPU_CORES}}", "{{RAM_GB}}", "{{MAX_AGENTS}}", "{{MAX_HEAVY_JOBS}}")
REAL_MEASURE = install.measure_machine  # captured before any test patches it
SOURCE = SCRATCH / f"source-{os.getpid()}"
CATALOG_PARTS = ("agents", "skills", "templates", "install", ".claude-plugin")
PLUS7 = datetime.datetime(2026, 11, 28, 2, 30, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=7)))     # UTC 2026-11-27
MINUS5 = datetime.datetime(2026, 11, 27, 21, 15, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=-5)))  # UTC 2026-11-28


def setUpModule():
    shutil.rmtree(str(SOURCE), ignore_errors=True)
    for rel in CATALOG_PARTS:
        shutil.copytree(str(REPO / rel), str(SOURCE / rel), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def tearDownModule():
    shutil.rmtree(str(SOURCE), ignore_errors=True)


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), REPO / "scripts" / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_sums(src: Path, extra: str = "") -> None:
    """A complete SHA256SUMS for a source copy, plus `extra` lines."""
    lines = [f"{install.sha256((src / rel).read_bytes())}  {rel}\n" for rel in install.checksum_files(src)]
    (src / "SHA256SUMS").write_text("".join(lines) + extra)


def snapshot(root: Path, skip=("trash",)) -> dict:
    out = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if rel.parts and rel.parts[0] in skip:
            continue
        if p.is_file():
            out[rel.as_posix()] = p.read_bytes()
    return out


def backup_copy(backup, rel: str, archive: str = "backup.zip") -> bytes:
    with zipfile.ZipFile(str(Path(backup) / archive)) as zf:
        return zf.read(rel)


def archive_names(backup, archive: str) -> set:
    with zipfile.ZipFile(str(Path(backup) / archive)) as zf:
        return set(zf.namelist())


def backup_record(backup) -> dict:
    return json.loads((Path(backup) / "MANIFEST.json").read_text(encoding="utf-8"))


def chmod_if_present(path: Path, mode: int) -> None:
    if path.exists():
        os.chmod(str(path), mode)


def mode_of(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


def default_mode() -> int:
    mask = os.umask(0)
    os.umask(mask)
    return 0o666 & ~mask


@contextlib.contextmanager
def failing_replace(suffix: str, error=None):
    """Make os.replace fail for one destination, as a full disk, a permission error, or Ctrl-C would."""
    real = os.replace

    def fake(src, dst, *args, **kwargs):
        if str(dst).endswith(suffix):
            raise error if error is not None else PermissionError(13, "Permission denied (test)", str(dst))
        return real(src, dst, *args, **kwargs)

    with mock.patch.object(install.os, "replace", side_effect=fake):
        yield


class Base(unittest.TestCase):
    def setUp(self) -> None:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(dir=SCRATCH))
        self.home = self.tmp / "home"
        self.proj = self.tmp / "proj"
        self.home.mkdir()
        self.proj.mkdir()
        patcher = mock.patch.object(install, "measure_machine", return_value=(8, 16))
        self.measure = patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def argv(self, args, source: Path, scope: str, json_out: bool = True) -> list:
        argv = ["--source", str(source), "--home", str(self.home)] + (["--json"] if json_out else [])
        if scope:
            argv += ["--scope", scope]
        if scope == "project":
            argv += ["--target", str(self.proj)]
        return argv + list(args)

    def run_cli(self, *args, source: Path = SOURCE, scope: str = "project"):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = install.main(self.argv(args, source, scope))
        return code, json.loads(buf.getvalue())

    def run_human(self, *args, source: Path = SOURCE, scope: str = "project"):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = install.main(self.argv(args, source, scope, json_out=False))
        return code, out.getvalue(), err.getvalue()

    def restore_cli(self, backup, *extra):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = install.main(["--restore", str(backup), "--json"] + list(extra))
        return code, json.loads(buf.getvalue())

    def write(self, rel: str, text: str, root: Path = None) -> Path:
        path = (root or self.proj) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_bytes(self, rel: str, data: bytes, root: Path = None) -> Path:
        path = (root or self.proj) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def new_project(self, name: str) -> Path:
        self.proj = self.tmp / name
        self.proj.mkdir()
        return self.proj

    def make_source(self) -> Path:
        src = self.tmp / "src"
        for rel in CATALOG_PARTS:
            shutil.copytree(str(SOURCE / rel), str(src / rel))
        return src

    def tmp_files(self, root: Path) -> list:
        return [p for p in root.rglob("*") if p.name.endswith(".claude-crew.tmp")]


class FreshInstall(Base):
    def test_minimal_creates_the_bare_minimum(self):
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual(out["mode"], "fresh")
        for rel in ("CLAUDE.md", "CLAUDE.local.md", ".claude/settings.json", ".claude/settings.local.json", ".gitignore"):
            self.assertTrue((self.proj / rel).is_file(), rel)
        for rel in (".cache", "trash"):
            self.assertTrue((self.proj / rel).is_dir(), rel)
        self.assertFalse((self.proj / ".claude/agents").exists())
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertIn(install.BEGIN_MD, md)
        self.assertIn("## Project context", md)
        gi = (self.proj / ".gitignore").read_text()
        for entry in (".cache/", "trash/", "CLAUDE.local.md", ".claude/settings.local.json", ".playwright-mcp/", "playwright-report/", "test-results/"):
            self.assertIn(entry + "\n", gi)
        json.loads((self.proj / ".claude/settings.json").read_text())
        manifest = json.loads((self.proj / ".claude/.claude-crew.json").read_text())
        self.assertEqual(manifest["profile"], "minimal")

    def test_full_installs_selected_agents_with_their_skill_closure(self):
        code, out = self.run_cli("--profile", "full", "--categories", "engineering")
        self.assertEqual(code, 0)
        agents = sorted(p.stem for p in (self.proj / ".claude/agents").glob("*.md"))
        self.assertEqual(agents, sorted(["backend-engineer", "frontend-engineer", "database-engineer", "qa-engineer", "ai-llm-engineer"]))
        skills = {p.name for p in (self.proj / ".claude/skills").iterdir()}
        src = install.Source(SOURCE)
        table = set().union(*(src.skillset(agent) for agent in agents))
        self.assertTrue(table)
        self.assertTrue(table | {"operating-principles", "orchestration"} <= skills)
        self.assertEqual(len(skills), out["skills"])
        # B1: no installed file names the plugin prefix: agents, skills, settings, root CLAUDE.md and CLAUDE.local.md
        checked = []
        for path in sorted(self.proj.rglob("*")):
            if path.is_file() and path.relative_to(self.proj).parts[0] != "trash":
                self.assertNotIn(b"agent-crew:", path.read_bytes(), path)
                checked.append(path.relative_to(self.proj).as_posix())
        self.assertTrue({"CLAUDE.md", "CLAUDE.local.md", ".gitignore", ".claude/settings.json"} <= set(checked))
        self.assertTrue((self.proj / "CLAUDE.md").read_text().startswith("<!-- claude-crew:begin"))
        routing = (self.proj / ".claude/skills/orchestration/routing.md").read_text()
        self.assertIn("| backend-engineer |", routing)
        self.assertNotIn("| threat-hunter |", routing)
        self.assertNotIn("fully qualified", (self.proj / ".claude/agents/backend-engineer.md").read_text())

    def test_rerun_changes_nothing(self):
        self.run_cli("--profile", "full", "--categories", "product")
        before = snapshot(self.proj, skip=())
        code, out = self.run_cli()  # auto mode, profile and categories from the manifest
        self.assertEqual(code, 0)
        self.assertEqual(out["mode"], "combine")
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertIsNone(out["backup"])
        self.assertEqual(snapshot(self.proj, skip=()), before)

    def test_dry_run_writes_nothing(self):
        code, out = self.run_cli("--profile", "full", "--categories", "all", "--dry-run")
        self.assertEqual(code, 0)
        self.assertGreater(out["counts"]["create"], 100)
        self.assertEqual(list(self.proj.iterdir()), [])


class Detection(Base):
    def test_empty_folder_is_fresh(self):  # true negative: nothing to protect
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual((code, out["mode"]), (0, "fresh"))

    def test_existing_claude_folder_needs_a_decision(self):  # true positive
        self.write(".claude/settings.local.json", "{}")
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, install.EXIT_DECISION)

    def test_claude_md_alone_counts_as_existing(self):  # false-negative trap: no .claude folder
        self.write("CLAUDE.md", "# Our rules\n")
        code, _ = self.run_cli("--profile", "minimal")
        self.assertEqual(code, install.EXIT_DECISION)

    def test_empty_claude_folder_is_fresh(self):  # false-positive trap: folder exists but holds nothing
        (self.proj / ".claude").mkdir()
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual((code, out["mode"]), (0, "fresh"))

    def test_explicit_fresh_over_existing_is_refused(self):
        self.write("CLAUDE.md", "x\n")
        code, _ = self.run_cli("--mode", "fresh", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_DECISION)


class Combine(Base):
    def test_keeps_user_content_and_values(self):
        self.write("CLAUDE.md", "# Team rules\nUse pnpm.\n")
        self.write(".claude/settings.json", json.dumps({
            "$schema": "https://example.test/schema.json",
            "model": "opus",
            "permissions": {"allow": ["Bash(pnpm test)"], "deny": ["Read(./.env)"]},
        }))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertTrue(md.startswith(install.BEGIN_MD))
        self.assertIn("# Team rules\nUse pnpm.\n", md)
        settings = json.loads((self.proj / ".claude/settings.json").read_text())
        self.assertEqual(settings["model"], "opus")
        self.assertEqual(settings["$schema"], "https://example.test/schema.json")
        self.assertEqual(settings["permissions"]["allow"], ["Bash(pnpm test)"])
        self.assertEqual(settings["permissions"]["deny"], ["Read(./.env)"])  # the user's own rule; no earlier claude-crew install
        self.assertNotIn("ask", settings["permissions"])
        self.assertEqual(len(guard_entries(settings)), 1)
        self.assertTrue(any("$schema" in n for n in out["notes"]))

    def test_gitignore_without_trailing_newline_is_extended_once(self):
        self.write(".gitignore", "node_modules")
        self.write("CLAUDE.md", "x\n")
        self.run_cli("--mode", "combine", "--profile", "minimal")
        gi = (self.proj / ".gitignore").read_text()
        self.assertTrue(gi.startswith("node_modules\n"))
        self.assertEqual(gi.count(install.BEGIN_GI), 1)
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})

    def test_custom_agent_with_same_name_is_kept_by_default(self):
        custom = "---\nname: tech-lead\ndescription: ours\n---\nCustom.\n"
        self.write(".claude/agents/tech-lead.md", custom)
        code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertEqual(code, 0)
        self.assertEqual((self.proj / ".claude/agents/tech-lead.md").read_text(), custom)
        self.assertEqual(out["counts"]["conflict"], 1)
        code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "leadership", "--on-conflict", "replace")
        self.assertNotEqual((self.proj / ".claude/agents/tech-lead.md").read_text(), custom)
        self.assertEqual(backup_copy(out["backup"], ".claude/agents/tech-lead.md").decode(), custom)

    def test_invalid_settings_json_aborts_without_changes(self):
        self.write(".claude/settings.json", "{ not json")
        before = snapshot(self.proj, skip=())
        code, _ = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_INVALID)
        self.assertEqual(snapshot(self.proj, skip=()), before)


class Replace(Base):
    def test_keeps_memory_personal_files_and_custom_agents(self):
        keep = {
            ".claude/agent-memory/tech-lead/MEMORY.md": "- fact\n",
            ".claude/agent-memory-local/qa-engineer/MEMORY.md": "- local fact\n",
            ".claude/settings.local.json": '{"permissions": {"allow": ["Bash(make)"]}}\n',
            ".claude/agents/my-agent.md": "---\nname: my-agent\ndescription: mine\n---\nMine.\n",
        }
        for rel, text in keep.items():
            self.write(rel, text)
        self.write("CLAUDE.local.md", "My sandbox URL is in 1Password.\n")
        self.write("CLAUDE.md", "# Old rules\n")
        code, out = self.run_cli("--mode", "replace", "--profile", "full", "--categories", "governance")
        self.assertEqual(code, 0)
        for rel, text in keep.items():
            self.assertEqual((self.proj / rel).read_text(), text, rel)
        local = (self.proj / "CLAUDE.local.md").read_text()
        self.assertTrue(local.startswith("My sandbox URL is in 1Password.\n"))
        self.assertIn("overrides the response-language rule", local)
        self.assertNotIn("# Old rules", (self.proj / "CLAUDE.md").read_text())
        self.assertEqual(backup_copy(out["backup"], "CLAUDE.md").decode(), "# Old rules\n")
        self.assertTrue(any("Project context" in n for n in out["notes"]))

    def test_template_scalar_wins_but_lists_merge(self):
        self.write(".claude/settings.json", json.dumps({"$schema": "x", "permissions": {"allow": ["Bash(ls)"]}}))
        self.run_cli("--mode", "replace", "--profile", "minimal")
        settings = json.loads((self.proj / ".claude/settings.json").read_text())
        self.assertEqual(settings["$schema"], "https://json.schemastore.org/claude-code-settings.json")
        self.assertEqual(settings["permissions"]["allow"], ["Bash(ls)"])

    def test_narrower_reinstall_removes_only_unmodified_installed_files(self):
        self.run_cli("--profile", "full", "--categories", "product,agent-platform")
        edited = self.proj / ".claude/agents/product-designer.md"
        edited.write_text(edited.read_text() + "\nLocal note.\n")
        code, out = self.run_cli("--mode", "replace", "--profile", "full", "--categories", "agent-platform")
        self.assertEqual(code, 0)
        self.assertFalse((self.proj / ".claude/agents/product-manager.md").exists())
        self.assertTrue(edited.exists())
        self.assertIn(".claude/agents/product-manager.md", archive_names(out["backup"], "backup.zip"))


class Restore(Base):
    def test_restore_returns_the_project_to_its_previous_state(self):
        self.write("CLAUDE.md", "# Team rules\n")
        self.write(".gitignore", "dist/\n")
        self.write(".claude/settings.json", '{"model": "sonnet"}\n')
        before = snapshot(self.proj)
        code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "security")
        self.assertEqual(code, 0)
        self.assertNotEqual(snapshot(self.proj), before)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(install.main(["--restore", out["backup"], "--json"]), 0)
        self.assertEqual(snapshot(self.proj), before)
        self.assertFalse((self.proj / ".cache").exists())
        self.assertFalse((self.proj / ".claude/agents").exists())


class GlobalScope(Base):
    def test_global_writes_only_global_files(self):
        claude = self.home / ".claude"
        self.write("projects/-x/memory/MEMORY.md", "- remembered\n", root=claude)
        self.write(".credentials.json", '{"token": "fake"}\n', root=claude)
        code, out = self.run_cli("--profile", "full", "--categories", "agent-platform", scope="global")
        self.assertEqual(code, 0)
        self.assertEqual(out["mode"], "fresh")
        self.assertTrue((claude / "CLAUDE.md").is_file())
        self.assertNotIn("## Project context", (claude / "CLAUDE.md").read_text())
        self.assertTrue((claude / "agents/agent-platform-engineer.md").is_file())
        for absent in ("CLAUDE.local.md", "settings.local.json", ".gitignore", ".cache", "trash"):
            self.assertFalse((claude / absent).exists(), absent)
        self.assertFalse((self.home / ".gitignore").exists())
        self.assertEqual((claude / "projects/-x/memory/MEMORY.md").read_text(), "- remembered\n")
        self.assertEqual((claude / ".credentials.json").read_text(), '{"token": "fake"}\n')

    def test_global_replace_backs_up_into_claude_backups(self):
        claude = self.home / ".claude"
        self.write("CLAUDE.md", "# Personal\n", root=claude)
        self.write("projects/-x/memory/MEMORY.md", "- remembered\n", root=claude)
        code, out = self.run_cli("--mode", "replace", "--profile", "minimal", scope="global")
        self.assertEqual(code, 0)
        self.assertTrue(out["backup"].startswith(str(claude / "backups" / "claude-crew-")))
        self.assertEqual((claude / "projects/-x/memory/MEMORY.md").read_text(), "- remembered\n")

    def test_project_scope_on_home_is_refused(self):
        code, out = self.run_cli("--profile", "minimal", "--target", str(self.home))
        self.assertEqual(code, install.EXIT_USAGE)

    # m7: global CLAUDE.md has a personal section outside the block
    def test_global_claude_md_has_personal_rules_outside_the_block(self):
        code, out = self.run_cli("--profile", "minimal", scope="global")
        self.assertEqual(code, 0)
        md = (self.home / ".claude/CLAUDE.md").read_text()
        after_block = md.split(install.END_MD, 1)[1]
        self.assertIn("## Personal rules\n<!--", after_block)
        self.assertNotIn("## Personal rules", md.split(install.END_MD, 1)[0])
        self.assertEqual(md, md.split(install.END_MD)[0] + install.END_MD + "\n" + (SOURCE / "templates/global-personal.md").read_text())

    def test_global_replace_note_points_to_personal_rules(self):
        self.write("CLAUDE.md", "# Personal\nAlways answer briefly.\n", root=self.home / ".claude")
        code, out = self.run_cli("--mode", "replace", "--profile", "minimal", scope="global")
        self.assertEqual(code, 0)
        notes = " ".join(out["notes"])
        self.assertIn("'Personal rules'", notes)
        self.assertNotIn("Project context", notes)
        self.assertIn("## Personal rules", (self.home / ".claude/CLAUDE.md").read_text())


class Arguments(Base):
    def test_full_without_categories_is_refused(self):
        self.assertEqual(self.run_cli("--profile", "full")[0], install.EXIT_USAGE)

    def test_minimal_with_categories_is_refused(self):
        self.assertEqual(self.run_cli("--profile", "minimal", "--categories", "security")[0], install.EXIT_USAGE)

    def test_unknown_category_is_refused(self):
        self.assertEqual(self.run_cli("--profile", "full", "--categories", "finops")[0], install.EXIT_USAGE)

    def test_missing_scope_is_refused(self):
        self.assertEqual(self.run_cli("--profile", "minimal", scope="")[0], install.EXIT_USAGE)

    def test_agent_teams_only_when_asked(self):
        self.run_cli("--profile", "minimal")
        env = json.loads((self.proj / ".claude/settings.json").read_text()).get("env", {})
        self.assertNotIn("CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS", env)
        self.run_cli("--profile", "minimal", "--agent-teams")
        env = json.loads((self.proj / ".claude/settings.json").read_text())["env"]
        self.assertEqual(env["CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"], "1")

    def test_missing_target_folder_is_refused(self):
        self.proj = self.tmp / "does-not-exist"
        self.assertEqual(self.run_cli("--profile", "minimal")[0], install.EXIT_USAGE)
        self.assertFalse(self.proj.exists())


class Integrity(Base):
    def test_tampered_file_is_rejected(self):
        src = self.make_source()
        target = src / "templates/CLAUDE.md"
        write_sums(src)
        self.assertEqual(self.run_cli("--profile", "minimal", "--dry-run", source=src)[0], 0)
        target.write_text(target.read_text() + "tampered\n")
        self.assertEqual(self.run_cli("--profile", "minimal", "--dry-run", source=src)[0], install.EXIT_INTEGRITY)

    def test_listed_but_missing_file_is_rejected(self):
        src = self.make_source()
        write_sums(src, "0" * 64 + "  templates/missing.md\n")
        self.assertEqual(self.run_cli("--profile", "minimal", "--dry-run", source=src)[0], install.EXIT_INTEGRITY)

    # M7: a CRLF checkout of an LF file still verifies; a real change does not
    def test_crlf_checkout_of_a_text_file_passes(self):
        src = self.make_source()
        target = src / "templates/CLAUDE.md"
        lf = target.read_bytes()
        write_sums(src)
        target.write_bytes(lf.replace(b"\n", b"\r\n"))
        code, out = self.run_cli("--profile", "minimal", source=src)
        self.assertEqual(code, 0)
        self.assertNotIn(b"\r\n", (self.proj / "CLAUDE.md").read_bytes())  # source text is installed with LF

    def test_crlf_checkout_with_another_change_is_rejected(self):
        src = self.make_source()
        target = src / "templates/CLAUDE.md"
        lf = target.read_bytes()
        write_sums(src)
        target.write_bytes((lf + b"tampered\n").replace(b"\n", b"\r\n"))
        self.assertEqual(self.run_cli("--profile", "minimal", "--dry-run", source=src)[0], install.EXIT_INTEGRITY)

    def test_binary_file_is_not_normalised(self):
        src = self.make_source()
        blob = src / "templates/logo.bin"
        lf = b"\x00\x01line\nmore\n"
        blob.write_bytes(lf)
        write_sums(src)
        blob.write_bytes(lf.replace(b"\n", b"\r\n"))
        self.assertEqual(self.run_cli("--profile", "minimal", "--dry-run", source=src)[0], install.EXIT_INTEGRITY)

    def test_malformed_checksum_line_is_rejected(self):
        src = self.make_source()
        (src / "SHA256SUMS").write_text("not-a-digest\n")
        self.assertEqual(self.run_cli("--profile", "minimal", "--dry-run", source=src)[0], install.EXIT_INTEGRITY)

    # Item 5: every file under the checksum folders must be listed
    def test_complete_sums_pass(self):  # true negative
        src = self.make_source()
        write_sums(src)
        code, out = self.run_cli("--profile", "minimal", "--dry-run", source=src)
        self.assertEqual(code, 0)
        self.assertEqual(out["integrity_checked_files"], len(install.checksum_files(src)))

    def test_file_missing_from_sums_is_rejected(self):
        src = self.make_source()
        write_sums(src)
        self.write("skills/operating-principles/extra.md", "added after the release\n", root=src)
        code, out = self.run_cli("--profile", "minimal", "--dry-run", source=src)
        self.assertEqual(code, install.EXIT_INTEGRITY)
        self.assertIn("not listed in SHA256SUMS: skills/operating-principles/extra.md", out["error"])

    def test_pycache_and_pyc_files_need_no_checksum(self):  # false-positive trap
        src = self.make_source()
        write_sums(src)
        self.write_bytes("install/__pycache__/install.cpython-38.pyc", b"\x00compiled", root=src)
        self.write_bytes("skills/orchestration/stray.pyc", b"\x00compiled", root=src)
        self.assertEqual(self.run_cli("--profile", "minimal", "--dry-run", source=src)[0], 0)

    def test_list_categories_runs_after_the_integrity_check(self):
        src = self.make_source()
        write_sums(src)
        self.write("skills/orchestration/extra.md", "unlisted\n", root=src)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = install.main(["--source", str(src), "--list-categories", "--json"])
        self.assertEqual(code, install.EXIT_INTEGRITY)

    def test_release_script_covers_what_the_installer_checks(self):
        release = load_script("release.py")
        self.assertEqual(release.INCLUDE, install.CHECKSUM_FOLDERS)
        self.assertEqual(release.files(SOURCE), install.checksum_files(SOURCE))
        self.assertFalse(any("__pycache__" in rel or rel.endswith(".pyc") for rel in release.files(REPO)))

    def test_gitattributes_forces_lf_and_marks_binaries(self):
        text = (REPO / ".gitattributes").read_text()
        self.assertIn("* text=auto eol=lf\n", text)
        for ext in ("*.png binary", "*.pdf binary", "*.zip binary"):
            self.assertIn(ext, text)

    # n4: a non-UTF-8 source file is a damaged checkout (exit 4), not an invalid target (exit 5)
    def test_non_utf8_source_markdown_is_an_integrity_error(self):
        for rel, args in (("agents/agent-platform-engineer.md", ("--profile", "full", "--categories", "agent-platform")),
                          ("skills/operating-principles/SKILL.md", ("--profile", "full", "--categories", "agent-platform")),
                          ("templates/CLAUDE.md", ("--profile", "minimal"))):
            with self.subTest(rel=rel):
                src = self.make_source()
                path = src / rel
                path.write_bytes(path.read_bytes() + b"\nCaf\xe9\n")
                code, out = self.run_cli(*args, "--dry-run", source=src)
                self.assertEqual(code, install.EXIT_INTEGRITY)
                self.assertIn("not UTF-8", out["error"])
                shutil.rmtree(str(src))

    def test_non_utf8_target_is_still_invalid_input(self):
        self.write_bytes("CLAUDE.md", b"Caf\xe9\n")
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_INVALID)


class BackupFormat(Base):
    def test_backup_folder_holds_only_archives_and_the_manifest(self):
        self.write("CLAUDE.md", "# Team\n")
        self.write(".claude/skills/mine/SKILL.md", "---\nname: mine\n---\nMine.\n")
        self.write(".claude/settings.json", '{"model": "opus"}\n')
        code, out = self.run_cli("--mode", "replace", "--profile", "full", "--categories", "agent-platform")
        self.assertEqual(code, 0)
        backup = Path(out["backup"])
        self.assertEqual(sorted(p.name for p in backup.iterdir()), ["MANIFEST.json", "backup.zip"])
        self.assertEqual(archive_names(backup, "backup.zip"), {"CLAUDE.md", ".claude/settings.json"})
        self.restore_cli(backup)
        names = {p.name for p in backup.rglob("*")}
        self.assertTrue(names <= {"MANIFEST.json", "backup.zip", "parked-1.zip", "pre-restore-1.zip"}, names)
        self.assertFalse(any(n in ("CLAUDE.md", ".claude", "skills", "SKILL.md") for n in names))

    def test_manifest_records_hashes_as_written_and_modes(self):
        p = self.write("CLAUDE.md", "# Team\n")
        os.chmod(str(p), 0o640)
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        record = backup_record(out["backup"])
        self.assertEqual(record["format"], install.BACKUP_FORMAT)
        entries = {e["path"]: e for e in record["files"]}
        self.assertEqual(entries["CLAUDE.md"]["action"], "update")
        self.assertEqual(entries["CLAUDE.md"]["before"]["sha256"], install.sha256(b"# Team\n"))
        if POSIX:
            self.assertEqual(entries["CLAUDE.md"]["before"]["mode"], 0o640)
        for rel, entry in entries.items():
            if entry["action"] in ("create", "update"):
                self.assertEqual(entry["written"], install.sha256((self.proj / rel).read_bytes()), rel)
        self.assertIn(".cache", record["created_dirs"])


class RestoreSafety(Base):
    def install_over(self, text="# Team rules\n"):
        self.write("CLAUDE.md", text)
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        return Path(out["backup"])

    # B1: backed-up files
    def test_backed_up_file_changed_after_install_is_saved_then_restored(self):
        backup = self.install_over()
        md = self.proj / "CLAUDE.md"
        late = md.read_text() + "Late edit.\n"
        md.write_text(late)
        code, res = self.restore_cli(backup)
        self.assertEqual(code, 0)
        self.assertEqual(md.read_text(), "# Team rules\n")
        self.assertEqual(res["saved"], ["CLAUDE.md"])
        self.assertIn("CLAUDE.md", res["restored"])
        self.assertEqual(backup_copy(backup, "CLAUDE.md", "pre-restore-1.zip").decode(), late)

    def test_backed_up_file_unchanged_since_install_is_restored_without_saving(self):
        backup = self.install_over()
        code, res = self.restore_cli(backup)
        self.assertEqual(code, 0)
        self.assertEqual((self.proj / "CLAUDE.md").read_text(), "# Team rules\n")
        self.assertEqual(res["saved"], [])
        self.assertIsNone(res["saved_in"])
        self.assertFalse((backup / "pre-restore-1.zip").exists())

    def test_backed_up_file_already_original_is_not_counted(self):
        backup = self.install_over()
        (self.proj / "CLAUDE.md").write_text("# Team rules\n")  # the user already put it back
        code, res = self.restore_cli(backup)
        self.assertIn("CLAUDE.md", res["unchanged"])
        self.assertNotIn("CLAUDE.md", res["restored"])
        self.assertEqual(res["counts"]["restored"], len(res["restored"]))

    # B1: created files
    def test_created_file_unchanged_is_parked(self):
        code, out = self.run_cli("--profile", "minimal")
        installed = (self.proj / "CLAUDE.md").read_bytes()
        code, res = self.restore_cli(out["backup"])
        self.assertEqual(code, 0)
        self.assertFalse((self.proj / "CLAUDE.md").exists())
        self.assertIn("CLAUDE.md", res["parked"])
        self.assertEqual(backup_copy(out["backup"], "CLAUDE.md", "parked-1.zip"), installed)
        self.assertFalse((self.proj / ".claude").exists())

    def test_created_file_changed_after_install_is_kept_in_place(self):
        code, out = self.run_cli("--profile", "minimal")
        local = self.proj / ".claude/settings.local.json"
        local.write_text('{"permissions": {"allow": ["Bash(make)"]}}\n')
        code, res = self.restore_cli(out["backup"])
        self.assertEqual(code, 0)
        self.assertEqual(local.read_text(), '{"permissions": {"allow": ["Bash(make)"]}}\n')
        self.assertIn(".claude/settings.local.json", res["kept"])
        self.assertNotIn(".claude/settings.local.json", res["parked"])
        self.assertNotIn(".claude/settings.local.json", archive_names(out["backup"], "parked-1.zip"))

    def test_counts_are_actual_moves(self):
        code, out = self.run_cli("--profile", "minimal")
        (self.proj / "CLAUDE.local.md").unlink()  # gone before the restore: nothing to move
        code, res = self.restore_cli(out["backup"])
        self.assertNotIn("CLAUDE.local.md", res["parked"])
        self.assertIn("CLAUDE.local.md", res["unchanged"])
        self.assertEqual(res["counts"]["parked"], len(archive_names(out["backup"], "parked-1.zip")))
        self.assertEqual(res["counts"]["parked"], len(res["parked"]))

    def test_dry_run_restore_changes_nothing(self):
        backup = self.install_over()
        (self.proj / "CLAUDE.md").write_text("edited\n")
        before = snapshot(self.proj, skip=())
        code, res = self.restore_cli(backup, "--dry-run")
        self.assertEqual(code, 0)
        self.assertTrue(res["dry_run"])
        self.assertEqual(snapshot(self.proj, skip=()), before)
        self.assertIn("CLAUDE.md", res["restored"])
        self.assertIn("CLAUDE.md", res["saved"])
        self.assertIn("CLAUDE.local.md", res["parked"])

    def test_second_restore_keeps_earlier_parked_and_saved_files(self):
        code, out = self.run_cli("--profile", "minimal")
        first = Path(out["backup"])
        self.restore_cli(first)
        parked_1 = (first / "parked-1.zip").read_bytes()
        code, _ = self.run_cli("--profile", "minimal")  # install again over the restored (empty) project
        self.assertEqual(code, 0)
        code, res = self.restore_cli(first)
        self.assertEqual(code, 0)
        self.assertEqual((first / "parked-1.zip").read_bytes(), parked_1)
        self.assertIn("CLAUDE.md", archive_names(first, "parked-2.zip"))
        self.assertEqual([r["n"] for r in backup_record(first)["restores"]], [1, 2])

    def test_unsafe_manifest_paths_are_refused(self):
        for i, (field, bad) in enumerate((("path", "../outside.txt"), ("path", "/etc/hostname"),
                                          ("path", "C:\\Windows\\x.txt"), ("path", "a/../../b"),
                                          ("created_dirs", "../.."))):
            with self.subTest(bad=bad):
                self.new_project(f"p{i}")
                backup = self.install_over()
                record = backup_record(backup)
                if field == "path":
                    record["files"][0]["path"] = bad
                else:
                    record["created_dirs"].append(bad)
                (backup / "MANIFEST.json").write_text(json.dumps(record))
                before = snapshot(self.proj, skip=())
                code, res = self.restore_cli(backup)
                self.assertEqual(code, install.EXIT_INVALID)
                self.assertEqual(snapshot(self.proj, skip=()), before)

    def test_damaged_backup_copy_is_refused(self):
        backup = self.install_over()
        (backup / "backup.zip").unlink()
        install.write_zip(backup / "backup.zip", [("CLAUDE.md", b"not what was backed up\n", 0o644)])
        before = snapshot(self.proj, skip=())
        code, res = self.restore_cli(backup)
        self.assertEqual(code, install.EXIT_INTEGRITY)
        self.assertEqual(snapshot(self.proj, skip=()), before)

    def test_older_backup_format_is_refused(self):
        old = self.proj / "trash/old-backup"
        self.write("trash/old-backup/MANIFEST.json", json.dumps({"base": str(self.proj), "created": [], "backed_up": ["CLAUDE.md"]}))
        self.write("trash/old-backup/CLAUDE.md", "# Old\n")
        code, res = self.restore_cli(old)
        self.assertEqual(code, install.EXIT_INVALID)
        self.assertFalse((self.proj / "CLAUDE.md").exists())

    @unittest.skipUnless(POSIX, "POSIX file modes")
    def test_restore_reapplies_the_recorded_mode(self):
        p = self.write("CLAUDE.md", "# Team\n")
        os.chmod(str(p), 0o640)
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        os.chmod(str(p), 0o644)
        self.restore_cli(out["backup"])
        self.assertEqual(mode_of(p), 0o640)

    @unittest.skipUnless(POSIX, "symlinks")
    def test_regular_file_replaced_by_a_symlink_is_saved_and_restored_as_a_file(self):
        backup = self.install_over()
        other = self.write("OTHER.md", "other\n")
        md = self.proj / "CLAUDE.md"
        md.unlink()
        os.symlink("OTHER.md", str(md))
        code, res = self.restore_cli(backup)
        self.assertEqual(code, 0)
        self.assertFalse(md.is_symlink())
        self.assertEqual(md.read_text(), "# Team rules\n")
        self.assertEqual(other.read_text(), "other\n")
        self.assertEqual(backup_copy(backup, "CLAUDE.md", "pre-restore-1.zip"), b"other\n")

    def test_human_restore_output_lists_every_file_per_group(self):
        code, out = self.run_cli("--profile", "minimal")
        (self.proj / ".claude/settings.local.json").write_text("{}\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(install.main(["--restore", out["backup"]]), 0)
        text = buf.getvalue()
        self.assertIn("Parked installed files, unchanged since install, in", text)
        self.assertIn("Kept, changed after install (1):\n  .claude/settings.local.json", text)
        for rel in ("CLAUDE.md", "CLAUDE.local.md", ".gitignore", ".claude/settings.json"):
            self.assertIn(f"\n  {rel}\n", text + "\n")


@unittest.skipUnless(POSIX, "symlinks")
class Symlinks(Base):
    def test_link_inside_the_base_is_written_through(self):
        agents = self.write("AGENTS.md", "# Shared agent rules\n")
        link = self.proj / "CLAUDE.md"
        os.symlink("AGENTS.md", str(link))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(str(link)), "AGENTS.md")
        text = agents.read_text()
        self.assertTrue(text.startswith(install.BEGIN_MD))
        self.assertIn("# Shared agent rules\n", text)
        self.assertIn("wrote through symlink CLAUDE.md -> AGENTS.md", out["notes"])
        entry = next(e for e in backup_record(out["backup"])["files"] if e["path"] == "CLAUDE.md")
        self.assertEqual(entry["link"]["target"], "AGENTS.md")
        self.assertEqual(backup_copy(out["backup"], "CLAUDE.md"), b"# Shared agent rules\n")
        code, res = self.restore_cli(out["backup"])
        self.assertEqual(code, 0)
        self.assertEqual(agents.read_text(), "# Shared agent rules\n")
        self.assertTrue(link.is_symlink())

    def test_links_outside_the_base_are_written_through(self):
        dot = self.write("dotfiles/claude/settings.json", '{"model": "opus"}\n', root=self.home)
        work = self.write("work/CLAUDE.md", "# Mine\n", root=self.home)
        claude = self.home / ".claude"
        claude.mkdir()
        os.symlink(str(dot), str(claude / "settings.json"))
        os.symlink(str(work), str(claude / "CLAUDE.md"))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal", scope="global")
        self.assertEqual(code, 0)
        self.assertTrue((claude / "settings.json").is_symlink())
        self.assertTrue((claude / "CLAUDE.md").is_symlink())
        data = json.loads(dot.read_text())
        self.assertEqual(data["model"], "opus")
        self.assertIn("hooks", data)  # written through the link: the guard hook landed in the linked file
        self.assertIn(install.BEGIN_MD, work.read_text())
        self.assertIn(f"wrote through symlink settings.json -> {dot.resolve()}", out["notes"])
        self.assertIn(f"wrote through symlink CLAUDE.md -> {work.resolve()}", out["notes"])
        self.restore_cli(out["backup"])
        self.assertEqual(dot.read_text(), '{"model": "opus"}\n')
        self.assertEqual(work.read_text(), "# Mine\n")
        self.assertTrue((claude / "settings.json").is_symlink())

    def test_dangling_symlink_is_refused(self):
        os.symlink("missing.md", str(self.proj / "CLAUDE.md"))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_INVALID)
        self.assertIn("dangling symlink", out["error"])
        self.assertEqual(sorted(p.name for p in self.proj.iterdir()), ["CLAUDE.md"])

    def test_symlink_to_a_folder_is_refused(self):
        (self.proj / "docs").mkdir()
        os.symlink("docs", str(self.proj / "CLAUDE.md"))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_INVALID)

    def test_regular_file_gets_no_symlink_note(self):  # false-positive trap
        self.write("CLAUDE.md", "# Team\n")
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertFalse(any("symlink" in n for n in out["notes"]))
        self.assertNotIn("link", next(e for e in backup_record(out["backup"])["files"] if e["path"] == "CLAUDE.md"))

    def test_restore_keeps_a_link_that_now_points_elsewhere(self):
        agents = self.write("AGENTS.md", "# Shared\n")
        other = self.write("OTHER.md", "other\n")
        link = self.proj / "CLAUDE.md"
        os.symlink("AGENTS.md", str(link))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        installed = agents.read_text()
        link.unlink()
        os.symlink("OTHER.md", str(link))
        code, res = self.restore_cli(out["backup"])
        self.assertEqual(code, 0)
        self.assertIn("CLAUDE.md", res["kept"])
        self.assertEqual(agents.read_text(), installed)
        self.assertEqual(other.read_text(), "other\n")

    def test_restore_recreates_a_deleted_link(self):
        agents = self.write("AGENTS.md", "# Shared\n")
        link = self.proj / "CLAUDE.md"
        os.symlink("AGENTS.md", str(link))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        link.unlink()
        code, res = self.restore_cli(out["backup"])
        self.assertEqual(code, 0)
        self.assertTrue(link.is_symlink())
        self.assertEqual(agents.read_text(), "# Shared\n")


class ManagedBlocks(Base):
    def test_local_md_holds_the_rule_in_the_block_and_personal_notes_outside(self):
        self.assertNotIn("## Personal overrides", (SOURCE / "templates/CLAUDE.local.md").read_text())
        self.run_cli("--profile", "minimal")
        text = (self.proj / "CLAUDE.local.md").read_text()
        expected = install.block(install.BEGIN_MD, (SOURCE / "templates/CLAUDE.local.md").read_text(), install.END_MD) + install.PERSONAL_NOTES
        self.assertEqual(text, expected)
        self.assertNotIn("## Personal overrides", text)
        self.assertIn("Response language", text.split(install.END_MD)[0])
        self.assertIn("## Personal notes", text.split(install.END_MD)[1])

    def test_manifest_records_each_block_hash(self):
        self.run_cli("--profile", "minimal")
        blocks = json.loads((self.proj / ".claude/.claude-crew.json").read_text())["blocks"]
        self.assertEqual(set(blocks), {"CLAUDE.md", "CLAUDE.local.md", ".gitignore"})
        for rel, (begin, end) in (("CLAUDE.md", (install.BEGIN_MD, install.END_MD)),
                                  ("CLAUDE.local.md", (install.BEGIN_MD, install.END_MD)),
                                  (".gitignore", (install.BEGIN_GI, install.END_GI))):
            text = (self.proj / rel).read_text()
            on_disk = text[text.index(begin):text.index(end) + len(end)]
            self.assertEqual(blocks[rel], install.block_hash(on_disk), rel)

    def test_edit_inside_a_block_is_a_conflict_kept_unless_replace(self):
        for rel, end in (("CLAUDE.md", install.END_MD), ("CLAUDE.local.md", install.END_MD), (".gitignore", install.END_GI)):
            with self.subTest(rel=rel):
                self.new_project("p" + rel.replace(".", "_"))
                self.run_cli("--profile", "minimal")
                path = self.proj / rel
                edited = path.read_text().replace(end, "my line inside\n" + end)
                path.write_text(edited)
                code, out = self.run_cli()
                self.assertEqual(code, 0)
                self.assertEqual(path.read_text(), edited)
                self.assertIn({"kind": "conflict", "path": rel, "note": "edited inside the claude-crew block; kept"}, out["actions"])
                self.assertTrue(any(n.startswith(rel + ": you edited inside") for n in out["notes"]))
                code, out = self.run_cli("--on-conflict", "replace")
                self.assertEqual(code, 0)
                self.assertNotIn("my line inside", path.read_text())
                self.assertEqual(backup_copy(out["backup"], rel).decode(), edited)
                code, out = self.run_cli()
                self.assertEqual(set(out["counts"]), {"unchanged"})

    def test_edit_outside_the_block_is_not_a_conflict(self):  # false-positive trap
        self.run_cli("--profile", "minimal")
        md = self.proj / "CLAUDE.md"
        md.write_text(md.read_text() + "- Build: make\n")
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertFalse(any("edited inside" in n for n in out["notes"]))

    def test_newer_template_updates_an_unedited_block(self):  # true negative for a conflict
        self.run_cli("--profile", "minimal")
        src = self.make_source()
        tpl = src / "templates/CLAUDE.md"
        tpl.write_text(tpl.read_text() + "- A new rule.\n")
        code, out = self.run_cli(source=src)
        self.assertEqual(code, 0)
        self.assertIn({"kind": "update", "path": "CLAUDE.md", "note": ""}, out["actions"])
        self.assertIn("- A new rule.", (self.proj / "CLAUDE.md").read_text())

    def test_crlf_conversion_is_not_an_edit(self):
        self.run_cli("--profile", "minimal")
        md = self.proj / "CLAUDE.md"
        md.write_bytes(md.read_bytes().replace(b"\n", b"\r\n"))
        before = md.read_bytes()
        code, out = self.run_cli()
        self.assertEqual(code, 0)
        self.assertNotIn("conflict", out["counts"])
        self.assertEqual(md.read_bytes(), before)

    def test_unbalanced_or_misordered_markers_are_refused(self):
        b, e = install.BEGIN_MD, install.END_MD
        cases = {
            "begin without end": ("CLAUDE.md", f"# Mine\n{b}\nold\n"),
            "two begins": ("CLAUDE.md", f"{b}\n{b}\nold\n{e}\n"),
            "end before begin": ("CLAUDE.md", f"{e}\n# Mine\n{b}\nold\n"),
            "end without begin": ("CLAUDE.md", f"# Mine\n{e}\n"),
            "two blocks": ("CLAUDE.md", f"{b}\na\n{e}\n# Mine\n{b}\nb\n{e}\n"),
            "local end without begin": ("CLAUDE.local.md", f"note\n{e}\n"),
            "gitignore begin without end": (".gitignore", f"dist/\n{install.BEGIN_GI}\n.cache/\n"),
        }
        for i, (name, (rel, text)) in enumerate(cases.items()):
            with self.subTest(name):
                self.new_project(f"m{i}")
                self.write("CLAUDE.md", "# Team\n")
                self.write(rel, text)
                before = snapshot(self.proj, skip=())
                code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
                self.assertEqual(code, install.EXIT_INVALID)
                self.assertIn("fix the claude-crew markers in", out["error"])
                self.assertIn(rel, out["error"])
                self.assertEqual(snapshot(self.proj, skip=()), before)
                self.assertFalse((self.proj / ".claude").exists())

    def test_prose_that_mentions_the_markers_is_not_a_marker(self):  # trap: not the exact marker text
        self.write("CLAUDE.md", "We use claude-crew:begin and claude-crew:end markers.\n<!-- claude-crew:begin -->\n")
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual((self.proj / "CLAUDE.md").read_text().count(install.BEGIN_MD), 1)

    def test_crlf_targets_keep_their_line_endings(self):
        self.write_bytes("CLAUDE.md", b"# Team\r\nUse pnpm.\r\n")
        self.write_bytes(".gitignore", b"node_modules\r\n")
        self.write_bytes("CLAUDE.local.md", b"Mine\r\n")
        self.write_bytes(".claude/settings.json", b'{\r\n  "model": "opus"\r\n}\r\n')
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        for rel in ("CLAUDE.md", ".gitignore", "CLAUDE.local.md", ".claude/settings.json"):
            data = (self.proj / rel).read_bytes()
            self.assertNotIn(b"\n", data.replace(b"\r\n", b""), rel)
        self.assertIn(b"# Team\r\nUse pnpm.\r\n", (self.proj / "CLAUDE.md").read_bytes())
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})


class ReplaceUnits(Base):
    # M1: a unit kept because of a conflict keeps all of its files in replace mode
    def test_unit_kept_for_a_conflict_keeps_its_other_files(self):
        self.run_cli("--profile", "full", "--categories", "agent-platform")
        skill = self.proj / ".claude/skills/orchestration"
        others = {p.name: p.read_bytes() for p in skill.iterdir() if p.name != "SKILL.md"}
        self.assertTrue(others)
        (skill / "SKILL.md").write_text((skill / "SKILL.md").read_text() + "\nLocal rule.\n")
        code, out = self.run_cli("--mode", "replace", "--profile", "full", "--categories", "agent-platform")
        self.assertEqual(code, 0)
        for name, data in others.items():
            self.assertEqual((skill / name).read_bytes(), data, name)
        self.assertFalse(any(a["kind"] == "remove" and "orchestration" in a["path"] for a in out["actions"]))
        self.assertIn({"kind": "conflict", "unit": "skill orchestration", "files": 1}, out["units"])
        manifest = json.loads((self.proj / ".claude/.claude-crew.json").read_text())
        for name in others:  # still the installer's files, so a later replace can manage them
            self.assertIn(f".claude/skills/orchestration/{name}", manifest["files"])

    def test_human_preview_summarises_removals_and_conflicts_per_unit(self):
        self.run_cli("--profile", "full", "--categories", "product,agent-platform")
        agent = self.proj / ".claude/agents/agent-platform-engineer.md"
        agent.write_text(agent.read_text() + "\nMine.\n")
        args = ("--mode", "replace", "--profile", "full", "--categories", "agent-platform", "--dry-run")
        code, out = self.run_cli(*args)
        self.assertIn({"kind": "remove", "unit": "agent product-manager", "files": 1}, out["units"])
        code, text, _ = self.run_human(*args)
        self.assertEqual(code, 0)
        self.assertIn("conflict   agent agent-platform-engineer (1 file)", text)
        for unit in out["units"]:
            n = unit["files"]
            self.assertIn(f"{unit['kind']:<10} {unit['unit']} ({n} file{'' if n == 1 else 's'})", text)
        self.assertTrue(any(u["unit"].startswith("skill ") and u["kind"] == "remove" for u in out["units"]))

    # n5: empty unit folders go; agents/ and skills/ stay
    def test_removal_prunes_empty_unit_folders_but_not_agents_or_skills(self):
        self.run_cli("--profile", "full", "--categories", "agent-platform")
        code, out = self.run_cli("--mode", "replace", "--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertTrue((self.proj / ".claude/agents").is_dir())
        self.assertTrue((self.proj / ".claude/skills").is_dir())
        self.assertEqual(list((self.proj / ".claude/agents").iterdir()), [])
        self.assertEqual(list((self.proj / ".claude/skills").iterdir()), [])

    def test_folder_with_a_user_file_is_not_pruned(self):  # trap
        self.run_cli("--profile", "full", "--categories", "agent-platform")
        mine = self.write(".claude/skills/orchestration/my-notes.md", "mine\n")
        code, out = self.run_cli("--mode", "replace", "--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual(mine.read_text(), "mine\n")
        self.assertFalse((self.proj / ".claude/skills/orchestration/SKILL.md").exists())

    @unittest.skipUnless(POSIX, "symlinks")
    def test_installed_file_replaced_by_a_symlink_is_not_removed(self):
        self.run_cli("--profile", "full", "--categories", "product,agent-platform")
        path = self.proj / ".claude/agents/product-manager.md"
        shared = self.write("shared/pm.md", path.read_text())
        path.unlink()
        os.symlink(str(shared), str(path))
        code, out = self.run_cli("--mode", "replace", "--profile", "full", "--categories", "agent-platform")
        self.assertEqual(code, 0)
        self.assertTrue(path.is_symlink())


class CombineNotes(Base):
    # m2
    def test_deselected_units_remain_with_a_note_and_the_manifest_is_rewritten(self):
        self.run_cli("--profile", "full", "--categories", "product,agent-platform")
        code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "agent-platform")
        self.assertEqual(code, 0)
        self.assertTrue((self.proj / ".claude/agents/product-manager.md").exists())
        note = next(n for n in out["notes"] if "from the previous install are no longer selected and remain" in n)
        self.assertTrue(note.startswith("2 agents"), note)
        self.assertIn("use --mode replace to remove them", note)
        manifest = json.loads((self.proj / ".claude/.claude-crew.json").read_text())
        self.assertEqual(manifest["categories"], ["agent-platform"])

    def test_no_deselected_note_when_nothing_was_deselected(self):  # true negative
        self.run_cli("--profile", "full", "--categories", "agent-platform")
        code, out = self.run_cli()
        self.assertFalse(any("deselected" in n for n in out["notes"]))

    def test_manifest_is_rewritten_when_only_agent_teams_changes(self):
        self.run_cli("--profile", "minimal")
        settings = self.proj / ".claude/settings.json"
        data = json.loads(settings.read_text())
        data["env"]["CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"] = "1"  # the user turned it on by hand
        settings.write_text(json.dumps(data, indent=2) + "\n")
        code, out = self.run_cli("--agent-teams")
        self.assertEqual(code, 0)
        self.assertEqual([a["path"] for a in out["actions"]], [".claude/.claude-crew.json"])
        self.assertTrue(json.loads((self.proj / ".claude/.claude-crew.json").read_text())["agent_teams"])

    # Item 3: --no-agent-teams
    def test_no_agent_teams_removes_the_installers_value(self):
        self.run_cli("--profile", "minimal", "--agent-teams")
        code, out = self.run_cli("--no-agent-teams")
        self.assertEqual(code, 0)
        env = json.loads((self.proj / ".claude/settings.json").read_text())["env"]
        self.assertNotIn("CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS", env)
        self.assertEqual(env["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "20")  # other env keys stay
        self.assertFalse(json.loads((self.proj / ".claude/.claude-crew.json").read_text())["agent_teams"])
        self.assertTrue(any("agent teams (experimental) off; removed CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS" in n for n in out["notes"]))
        code, out = self.run_cli()  # stays off on a rerun without flags
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertFalse(out["agent_teams"])

    def test_no_agent_teams_keeps_a_value_the_installer_did_not_write(self):
        self.run_cli("--profile", "minimal")
        settings = self.proj / ".claude/settings.json"
        data = json.loads(settings.read_text())
        data["env"]["CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"] = "true"
        settings.write_text(json.dumps(data, indent=2) + "\n")
        code, out = self.run_cli("--no-agent-teams")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(settings.read_text())["env"]["CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"], "true")
        self.assertTrue(any("holds your own value, so it was kept" in n for n in out["notes"]))
        self.assertFalse(json.loads((self.proj / ".claude/.claude-crew.json").read_text())["agent_teams"])

    def test_no_agent_teams_on_a_fresh_install_notes_it(self):
        code, out = self.run_cli("--profile", "minimal", "--no-agent-teams")
        self.assertEqual(code, 0)
        self.assertNotIn("CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS", json.loads((self.proj / ".claude/settings.json").read_text())["env"])
        self.assertIn("Agent teams (experimental) off.", out["notes"])

    def test_both_agent_teams_flags_are_refused(self):
        code, out = self.run_cli("--profile", "minimal", "--agent-teams", "--no-agent-teams")
        self.assertEqual(code, install.EXIT_USAGE)
        self.assertEqual(list(self.proj.iterdir()), [])

    def test_agent_teams_is_kept_on_a_rerun_without_the_flag(self):
        self.run_cli("--profile", "minimal", "--agent-teams")
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertTrue(out["agent_teams"])

    # m3: skip_allowed still guards any template deny or ask entry the user allows (v0.3 templates ship none)
    def test_template_deny_and_ask_entries_the_user_allows_are_skipped(self):
        existing = {"permissions": {"allow": ["Read(./.env)", "Bash(git push *)"]}}
        merged = {"permissions": {"allow": ["Read(./.env)", "Bash(git push *)"], "deny": ["Read(./.env)", "Read(./.env.*)"],
                                  "ask": ["Bash(rm -rf *)", "Bash(git push *)"]}}
        skipped = []
        out = install.skip_allowed(merged, existing, skipped)["permissions"]
        self.assertEqual(out["deny"], ["Read(./.env.*)"])
        self.assertEqual(out["ask"], ["Bash(rm -rf *)"])
        self.assertEqual(skipped, [("deny", "Read(./.env)"), ("ask", "Bash(git push *)")])

    def test_unrelated_allow_entries_skip_nothing(self):  # false-positive trap
        existing = {"permissions": {"allow": ["Bash(ls)"], "deny": []}}
        merged = {"permissions": {"allow": ["Bash(ls)"], "deny": ["Read(./.env)"]}}
        skipped = []
        self.assertEqual(install.skip_allowed(merged, existing, skipped)["permissions"]["deny"], ["Read(./.env)"])
        self.assertEqual(skipped, [])

    def test_v03_template_has_no_permission_rules(self):  # the guard decides; settings rules cannot be lifted per project
        template = json.loads((SOURCE / "templates/settings.json").read_text())
        self.assertNotIn("permissions", template)


def guard_entries(settings: dict) -> list:
    return [h for e in settings.get("hooks", {}).get("PreToolUse", []) for h in e.get("hooks", [])
            if "crew_guard.py" in h.get("command", "")]


class Guard(Base):
    """E1: the crew-guard hook, its runtime files, the mode file, and the v0.2 rule migration."""

    def settings(self, root=None) -> dict:
        return json.loads(((root or self.proj) / ".claude/settings.json").read_text())

    def test_project_install_registers_the_guard_once_with_fail_closed(self):
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, 0)
        entries = self.settings()["hooks"]["PreToolUse"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["matcher"], "*")
        hook = entries[0]["hooks"][0]
        self.assertEqual(hook, {"type": "command", "command": 'python3 -I "$CLAUDE_PROJECT_DIR/.claude/claude-crew/crew_guard.py"',
                                "timeout": 10, "onFailure": "block"})
        for name in install.GUARD_FILES:
            self.assertEqual((self.proj / ".claude/claude-crew" / name).read_bytes(), (SOURCE / "install/guard" / name).read_bytes())
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertEqual(len(guard_entries(self.settings())), 1)

    def test_global_install_uses_an_absolute_path(self):
        code, out = self.run_cli("--profile", "minimal", scope="global")
        self.assertEqual(code, 0)
        settings = json.loads((self.home / ".claude/settings.json").read_text())
        [hook] = guard_entries(settings)
        self.assertEqual(hook["command"], f'"{install.hook_python()}" -I "{(self.home / ".claude/claude-crew/crew_guard.py").resolve()}"')
        self.assertTrue(Path(install.hook_python()).is_absolute())  # never `python3` from PATH, which a write could shadow
        self.assertTrue((self.home / ".claude/claude-crew/ccrew.py").is_file())

    def test_user_hooks_are_kept_and_an_old_guard_entry_is_replaced(self):
        mine = {"type": "command", "command": "my-linter.sh"}
        old_guard = {"type": "command", "command": 'python3 "/old/place/crew_guard.py"'}
        self.write(".claude/settings.json", json.dumps({"hooks": {"PreToolUse": [
            {"matcher": "Bash", "hooks": [mine, old_guard]}, {"matcher": "Edit", "hooks": [old_guard]}],
            "PostToolUse": [{"matcher": "*", "hooks": [mine]}]}}))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        hooks = self.settings()["hooks"]
        self.assertEqual(hooks["PreToolUse"][0], {"matcher": "Bash", "hooks": [mine]})
        self.assertEqual(len(hooks["PreToolUse"]), 2)  # the empty Edit group is gone, the new guard is added once
        self.assertEqual(len(guard_entries(self.settings())), 1)
        self.assertEqual(hooks["PostToolUse"][0], {"matcher": "*", "hooks": [mine]})  # the user's hook first, then
        self.assertEqual([e["matcher"] for e in hooks["PostToolUse"]], ["*", "Agent|Task"])  # the agent watchdog

    def test_permissions_flag_writes_the_mode_file_and_keeps_an_unchanged_one(self):
        code, out = self.run_cli("--profile", "minimal", "--permissions", "ask")
        self.assertEqual(code, 0)
        path = self.proj / ".claude/claude-crew.local.json"
        data = json.loads(path.read_text())
        self.assertEqual((data["mode"], data["set_by"]), ("ask", "installer"))
        self.assertEqual(out["permissions"]["mode"], "ask")
        self.assertEqual(json.loads((self.proj / ".claude/.claude-crew.json").read_text())["permissions"], "ask")
        before = path.read_bytes()
        code, out = self.run_cli("--permissions", "ask")
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(out["previous"]["permissions"], "ask")
        code, out = self.run_cli("--permissions", "yolo")
        self.assertEqual(json.loads(path.read_text())["mode"], "yolo")

    def test_global_permissions_flag(self):
        self.run_cli("--profile", "minimal", "--permissions", "strict", scope="global")
        self.assertEqual(json.loads((self.home / ".claude/claude-crew/mode.json").read_text())["mode"], "strict")

    def test_no_flag_writes_no_mode_file(self):  # true negative: no file means strict, or the global mode in a project
        code, out = self.run_cli("--profile", "minimal")
        self.assertFalse((self.proj / ".claude/claude-crew.local.json").exists())
        self.assertEqual(out["permissions"]["mode"], "strict")
        self.assertEqual(out["permissions"]["source"], "inherits the global mode, else strict")

    def test_invalid_permissions_value_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ctx:
            install.parse_args(["--permissions", "permissive"])
        self.assertEqual(ctx.exception.code, 2)

    def test_v02_rules_are_removed_after_an_earlier_install(self):
        self.run_cli("--profile", "minimal")
        settings = self.settings()
        settings["permissions"] = {"deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)"],
                                   "ask": ["Bash(rm -rf *)", "Bash(git push *)"], "allow": ["Bash(make)"]}
        (self.proj / ".claude/settings.json").write_text(json.dumps(settings))
        code, out = self.run_cli()
        self.assertEqual(code, 0)
        perms = self.settings()["permissions"]
        self.assertEqual(perms, {"deny": ["Read(./secrets/**)"], "allow": ["Bash(make)"]})
        self.assertTrue(any("removed the v0.2 rules" in n for n in out["notes"]))

    def test_same_rules_without_an_earlier_install_are_the_users(self):  # true negative
        self.write(".claude/settings.json", json.dumps({"permissions": {"ask": ["Bash(git push *)"]}}))
        self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(self.settings()["permissions"], {"ask": ["Bash(git push *)"]})

    def test_gitignore_keeps_the_personal_mode_file_out(self):
        self.run_cli("--profile", "minimal")
        self.assertIn(".claude/claude-crew.local.json\n", (self.proj / ".gitignore").read_text())

    def test_report_shows_the_mode_and_detected_clis(self):
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        for name in ("kubectl", "op", "notacli"):
            tool = bin_dir / name
            tool.write_text("#!/bin/sh\n")
            tool.chmod(0o755)
        with mock.patch.dict(os.environ, {"PATH": str(bin_dir)}):
            code, text, _ = self.run_human("--profile", "minimal", "--permissions", "ask", "--dry-run")
            code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertIn("Permissions: ask (set now;", text)
        self.assertIn("CLIs found: kubectl, op", text)
        self.assertEqual(out["detected_clis"], ["kubectl", "op"])
        with mock.patch.dict(os.environ, {"PATH": str(self.tmp / "empty")}):
            code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual(out["detected_clis"], [])

    def test_restore_removes_the_guard_again(self):
        self.write(".claude/settings.json", '{"model": "opus"}\n')
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal", "--permissions", "strict")
        code, result = self.restore_cli(out["backup"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.proj / ".claude/settings.json").read_text()), {"model": "opus"})
        self.assertFalse((self.proj / ".claude/claude-crew.local.json").exists())


class AgentWatchHook(Base):
    """The PostToolUse hook that reminds the orchestrator to watch its background agents."""

    def posts(self, root=None) -> list:
        settings = json.loads(((root or self.proj) / ".claude/settings.json").read_text())
        return settings.get("hooks", {}).get("PostToolUse", [])

    def test_registered_once_never_blocking_and_shipped(self):
        code, _ = self.run_cli("--profile", "minimal")
        self.assertEqual(code, 0)
        [entry] = [e for e in self.posts() if any("agent_watch.py" in h["command"] for h in e["hooks"])]
        self.assertEqual(entry["matcher"], "Agent|Task")
        self.assertEqual(entry["hooks"], [{"type": "command", "timeout": 10, "command":
                                           'python3 -I "$CLAUDE_PROJECT_DIR/.claude/claude-crew/agent_watch.py" hook'}])
        self.assertTrue((self.proj / ".claude/claude-crew/agent_watch.py").is_file())
        self.run_cli()
        self.assertEqual(len([e for e in self.posts() if any("agent_watch.py" in h["command"] for h in e["hooks"])]), 1)

    def test_the_users_own_post_tool_use_hooks_stay(self):
        mine = {"matcher": "Edit", "hooks": [{"type": "command", "command": "fmt.sh"}]}
        self.write(".claude/settings.json", json.dumps({"hooks": {"PostToolUse": [mine]}}))
        self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(self.posts()[0], mine)
        self.assertEqual(len(self.posts()), 2)

    def test_global_hook_uses_an_absolute_interpreter(self):
        self.run_cli("--profile", "minimal", scope="global")
        [entry] = self.posts(self.home)
        self.assertTrue(entry["hooks"][0]["command"].startswith(f'"{install.hook_python()}" -I "'))
        self.assertTrue(entry["hooks"][0]["command"].endswith('agent_watch.py" hook'))


class CliDetection(unittest.TestCase):
    """The "CLIs found" line lists only tools that manage resources, never local text or file tools."""

    @unittest.skipUnless(POSIX, "executable bits")
    def test_only_resource_clis_are_listed(self):
        with tempfile.TemporaryDirectory() as bin_dir:
            for name in ("kubectl", "gcloud", "vault", "sort", "uniq", "tree", "service", "yq", "curl", "rm",
                         "sessions.py", "update.py", "ccrew"):
                exe = Path(bin_dir) / name
                exe.write_text("#!/bin/sh\n")
                exe.chmod(0o755)
            with mock.patch.dict(os.environ, {"PATH": bin_dir}):
                self.assertEqual(install.detect_clis(REPO), ["gcloud", "kubectl", "vault"])

    def test_every_excluded_group_exists_in_the_catalog(self):
        groups = json.loads((REPO / "install/guard/permissions.json").read_text(encoding="utf-8"))["clis"]
        self.assertEqual(install.NOT_RESOURCE_CLIS - set(groups), set())


class AutoUpdate(Base):
    """E3: the update policy file and the SessionStart hook."""

    def settings(self) -> dict:
        return json.loads((self.proj / ".claude/settings.json").read_text())

    def starts(self):
        return [h for e in self.settings().get("hooks", {}).get("SessionStart", []) for h in e.get("hooks", [])]

    def state(self) -> dict:
        return json.loads((self.proj / ".claude/claude-crew/update.json").read_text())

    def test_auto_writes_the_policy_and_registers_the_hook_once(self):
        code, out = self.run_cli("--profile", "minimal", "--auto-update", "auto", "--update-repo", "https://example.test/x.git")
        self.assertEqual(code, 0)
        self.assertEqual((self.state()["policy"], self.state()["repo"]), ("auto", "https://example.test/x.git"))
        [hook] = [h for h in self.starts() if "update.py" in h["command"]]
        self.assertEqual(hook["command"], 'python3 -I "$CLAUDE_PROJECT_DIR/.claude/claude-crew/update.py" --hook')
        self.assertNotIn("onFailure", hook)  # an update check never blocks a session
        self.assertEqual(out["auto_update"], "auto")
        self.assertTrue((self.proj / ".claude/claude-crew/update.py").is_file())
        manifest = json.loads((self.proj / ".claude/.claude-crew.json").read_text())
        self.assertIn(".claude/claude-crew/update.py", manifest["files"])
        self.assertNotIn(".claude/claude-crew/update.json", manifest["files"])  # user state, never a conflict
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertEqual(len([h for h in self.starts() if "update.py" in h["command"]]), 1)

    def test_off_removes_only_the_updater_hook(self):
        mine = {"type": "command", "command": "my-start.sh"}
        self.write(".claude/settings.json", json.dumps({"hooks": {"SessionStart": [{"matcher": "startup", "hooks": [mine]}]}}))
        self.run_cli("--mode", "combine", "--profile", "minimal", "--auto-update", "notify")
        self.assertEqual(len(self.starts()), 2)
        self.run_cli("--auto-update", "off")
        self.assertEqual(self.starts(), [mine])
        self.assertEqual(self.state()["policy"], "off")

    def test_rerun_without_the_flag_keeps_the_policy_and_the_last_result(self):
        self.run_cli("--profile", "minimal", "--auto-update", "auto")
        path = self.proj / ".claude/claude-crew/update.json"
        state = self.state()
        state.update(last_check="2026-11-29T10:00:00+07:00", last_result={"ok": True, "message": "updated"})
        path.write_text(json.dumps(state))
        code, out = self.run_cli()
        self.assertEqual(out["auto_update"], "auto")
        self.assertEqual(self.state()["last_result"], {"ok": True, "message": "updated"})
        self.run_cli("--auto-update", "notify")
        self.assertEqual(self.state()["last_check"], "2026-11-29T10:00:00+07:00")

    def test_no_choice_means_off_and_no_file(self):  # an installer run by hand never opts into updates
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(out["auto_update"], "off")
        self.assertFalse((self.proj / ".claude/claude-crew/update.json").exists())
        self.assertEqual([h for h in self.starts() if "update.py" in h["command"]], [])

    def test_no_credential_is_stored(self):
        self.run_cli("--profile", "minimal", "--auto-update", "auto", "--update-repo", "https://user:secret@example.test/x.git")
        self.assertEqual(self.state()["repo"], "https://example.test/x.git")
        code, _ = self.run_cli("--auto-update", "auto", "--update-repo=--upload-pack=evil")  # an option smuggled as a URL
        self.assertEqual(code, install.EXIT_USAGE)

    def test_global_hook_uses_an_absolute_interpreter(self):
        self.run_cli("--profile", "minimal", "--auto-update", "auto", scope="global")
        settings = json.loads((self.home / ".claude/settings.json").read_text())
        [hook] = [h for e in settings["hooks"]["SessionStart"] for h in e["hooks"]]
        self.assertTrue(hook["command"].startswith(f'"{install.hook_python()}" -I "'))

    def test_gitignore_keeps_the_per_user_state_out(self):
        self.run_cli("--profile", "minimal")
        gi = (self.proj / ".gitignore").read_text()
        for name in ("update.json", "update.lock", "update.log"):
            self.assertIn(f".claude/claude-crew/{name}\n", gi)
        self.assertNotIn("update.py", gi)


class PartialFailure(Base):
    def existing_project(self):
        self.write("CLAUDE.md", "# Team rules\n")
        self.write(".claude/settings.json", '{"model": "sonnet"}\n')
        return snapshot(self.proj)

    # M5
    def test_failed_write_rolls_back_and_reports(self):
        before = self.existing_project()
        with failing_replace("agents/tech-lead.md"):
            code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertEqual(code, install.EXIT_IO)
        self.assertIn("agents/tech-lead.md", out["error"])
        self.assertTrue(out["rolled_back"])
        self.assertTrue(Path(out["backup"]).is_dir())
        self.assertEqual(shlex.split(out["restore"])[-2:], ["--restore", out["backup"]])
        self.assertEqual(snapshot(self.proj), before)
        self.assertEqual(self.tmp_files(self.proj), [])
        self.assertFalse((self.proj / ".claude" / install.LOCK).exists())
        self.assertFalse((self.proj / ".cache").exists())

    def test_failed_write_human_output(self):
        self.existing_project()
        with failing_replace("agents/tech-lead.md"):
            code, text, err = self.run_human("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertEqual(code, install.EXIT_IO)
        self.assertIn("Rolled back: every file this run changed is as it was before.", err)
        self.assertIn("Backup: ", err)
        self.assertIn("Restore: ", err)
        self.assertNotIn("Traceback", err)

    def test_failed_rollback_prints_the_manual_restore_command(self):
        self.existing_project()
        with failing_replace("agents/tech-lead.md"), mock.patch.object(install, "restore", side_effect=OSError("disk gone")):
            code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertEqual(code, install.EXIT_IO)
        self.assertFalse(out["rolled_back"])
        self.assertIn("disk gone", out["rollback_error"])
        self.assertIn("--restore", out["restore"])
        self.new_project("human")
        self.existing_project()
        with failing_replace("agents/tech-lead.md"), mock.patch.object(install, "restore", side_effect=OSError("disk gone")):
            code, text, err = self.run_human("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertIn("Rollback failed: disk gone", err)
        self.assertIn("Restore manually: ", err)

    # Item 4: Ctrl-C during apply rolls back the same way, then exits 130
    def test_interrupt_during_apply_rolls_back_and_exits_130(self):
        before = self.existing_project()
        with failing_replace("agents/tech-lead.md", KeyboardInterrupt()):
            code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertEqual(code, install.EXIT_INTERRUPTED)
        self.assertEqual(code, 130)
        self.assertEqual(out["exit_code"], 130)
        self.assertIn("interrupted while writing .claude/agents/tech-lead.md", out["error"])
        self.assertTrue(out["rolled_back"])
        self.assertIsNone(out["rollback_error"])
        self.assertTrue(Path(out["backup"]).is_dir())
        self.assertIn("--restore", out["restore"])
        self.assertEqual(snapshot(self.proj), before)
        self.assertEqual(self.tmp_files(self.proj), [])
        self.assertFalse((self.proj / ".claude" / install.LOCK).exists())

    def test_interrupt_during_apply_human_output(self):
        self.existing_project()
        with failing_replace("agents/tech-lead.md", KeyboardInterrupt()):
            code, text, err = self.run_human("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertEqual(code, 130)
        self.assertIn("error: interrupted while writing", err)
        self.assertIn("Rolled back: every file this run changed is as it was before.", err)
        self.assertIn("Restore: ", err)

    def test_interrupt_during_the_rollback_still_reports(self):
        self.existing_project()
        with failing_replace("agents/tech-lead.md", KeyboardInterrupt()), \
                mock.patch.object(install, "restore", side_effect=KeyboardInterrupt()):
            code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "leadership")
        self.assertEqual(code, 130)
        self.assertFalse(out["rolled_back"])
        self.assertEqual(out["rollback_error"], "KeyboardInterrupt")
        self.assertIn("--restore", out["restore"])

    def test_interrupt_before_any_write_changes_nothing(self):
        before = self.existing_project()
        with mock.patch.object(install.Planner, "plan_manifest", side_effect=KeyboardInterrupt()):
            code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 130)
        self.assertIn("nothing was changed", out["error"])
        self.assertEqual(snapshot(self.proj), before)
        self.assertFalse((self.proj / ".claude" / install.LOCK).exists())

    def test_backup_failure_changes_nothing(self):
        before = self.existing_project()
        with mock.patch.object(install, "write_zip", side_effect=OSError("no space left")):
            code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_IO)
        self.assertIn("nothing was changed", out["error"])
        self.assertEqual(snapshot(self.proj), before)

    @unittest.skipIf(IS_ROOT or not POSIX, "needs POSIX permissions as a non-root user")
    def test_unreadable_file_is_an_error_not_a_traceback(self):
        self.existing_project()
        md = self.proj / "CLAUDE.md"
        os.chmod(str(md), 0)
        self.addCleanup(chmod_if_present, md, 0o644)
        code, text, err = self.run_human("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_IO)
        self.assertIn("nothing was changed", err)
        self.assertNotIn("Traceback", err)
        self.assertFalse((self.proj / ".claude" / install.LOCK).exists())

    @unittest.skipIf(IS_ROOT or not POSIX, "needs POSIX permissions as a non-root user")
    def test_read_only_folder_rolls_back(self):
        before = self.existing_project()
        skills = self.proj / ".claude/skills"
        skills.mkdir()
        os.chmod(str(skills), 0o555)
        self.addCleanup(chmod_if_present, skills, 0o755)
        code, out = self.run_cli("--mode", "combine", "--profile", "full", "--categories", "agent-platform")
        self.assertEqual(code, install.EXIT_IO)
        self.assertTrue(out["rolled_back"])
        self.assertEqual(snapshot(self.proj), before)
        self.assertEqual(list(skills.iterdir()), [])


class Locking(Base):
    # m1
    def test_existing_lock_refuses_and_names_its_path(self):
        lock = self.write(".claude/" + install.LOCK, "{}\n")
        self.write("CLAUDE.md", "# Team\n")
        before = snapshot(self.proj, skip=())
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, install.EXIT_DECISION)
        self.assertIn(str(lock), out["error"])
        self.assertEqual(out["lock"], str(lock))
        self.assertTrue(lock.exists())  # someone else's lock is never removed
        self.assertEqual(snapshot(self.proj, skip=()), before)

    def test_dry_run_with_a_lock_is_refused_and_writes_nothing(self):
        lock = self.write(".claude/" + install.LOCK, "{}\n")
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual(code, install.EXIT_DECISION)
        self.assertEqual(out["lock"], str(lock))

    def test_lock_is_held_during_apply_and_removed_after(self):
        real_apply = install.apply
        seen = []

        def spy(lay, *args, **kwargs):
            seen.append((lay.config / install.LOCK).exists())
            return real_apply(lay, *args, **kwargs)

        with mock.patch.object(install, "apply", side_effect=spy):
            code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual(seen, [True])
        self.assertFalse((self.proj / ".claude" / install.LOCK).exists())

    def test_lock_and_its_folder_are_removed_after_a_refusal(self):  # no lock present: normal path
        self.write("CLAUDE.md", "# Team\n")
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, install.EXIT_DECISION)
        self.assertNotIn("lock", out)
        self.assertFalse((self.proj / ".claude").exists())

    def test_lock_file_does_not_count_as_an_existing_setup(self):
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual((code, out["mode"]), (0, "fresh"))

    def test_temporary_files_are_unique_and_cleaned_up(self):
        user_file = self.write("CLAUDE.md.claude-crew.tmp", "a user's file with the old fixed name\n")
        seen_dirs = []
        real = tempfile.mkstemp

        def spy(*args, **kwargs):
            seen_dirs.append(Path(kwargs["dir"]))
            return real(*args, **kwargs)

        with mock.patch.object(install.tempfile, "mkstemp", side_effect=spy):
            code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual(user_file.read_text(), "a user's file with the old fixed name\n")
        self.assertEqual(self.tmp_files(self.proj), [user_file])
        self.assertIn(self.proj.resolve(), seen_dirs)
        self.assertIn((self.proj / ".claude").resolve(), seen_dirs)


@unittest.skipUnless(POSIX, "POSIX file modes")
class Modes(Base):
    # M6
    def test_updated_file_keeps_its_mode(self):
        md = self.write("CLAUDE.md", "# Team\n")
        os.chmod(str(md), 0o640)
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertIn(install.BEGIN_MD, md.read_text())
        self.assertEqual(mode_of(md), 0o640)

    def test_created_file_gets_the_default_mode_not_the_temp_file_mode(self):
        self.run_cli("--profile", "minimal")
        self.assertEqual(mode_of(self.proj / "CLAUDE.md"), default_mode())


class Paths(Base):
    # m8
    @unittest.skipUnless(POSIX, "symlinks")
    def test_project_whose_claude_folder_is_the_global_one_is_refused(self):
        (self.home / ".claude").mkdir()
        os.symlink(str(self.home / ".claude"), str(self.proj / ".claude"))
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual(code, install.EXIT_USAGE)
        self.assertIn("global Claude Code configuration", out["error"])

    @unittest.skipUnless(POSIX, "symlinks")
    def test_project_claude_folder_linked_elsewhere_is_allowed(self):  # false-positive trap
        other = self.tmp / "shared-config"
        other.mkdir()
        os.symlink(str(other), str(self.proj / ".claude"))
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual(code, 0)

    # n1
    def test_restore_command_is_quoted_and_uses_this_python(self):
        self.new_project("my proj")
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual(shlex.split(out["restore"]),
                         [sys.executable, str(Path(install.__file__).resolve()), "--restore", out["backup"]])


class Encoding(Base):
    # n2
    def test_settings_with_a_bom_is_read_and_keeps_its_bom(self):
        self.write_bytes(".claude/settings.json", codecs.BOM_UTF8 + b'{"model": "opus"}\n')
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        data = (self.proj / ".claude/settings.json").read_bytes()
        self.assertTrue(data.startswith(codecs.BOM_UTF8))
        self.assertEqual(json.loads(data.decode("utf-8-sig"))["model"], "opus")
        self.assertEqual(data.count(codecs.BOM_UTF8), 1)

    def test_settings_without_a_bom_gets_none(self):  # true negative
        self.write(".claude/settings.json", '{"model": "opus"}\n')
        self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertFalse((self.proj / ".claude/settings.json").read_bytes().startswith(codecs.BOM_UTF8))

    def test_manifest_with_a_bom_is_read(self):
        self.run_cli("--profile", "minimal")
        manifest = self.proj / ".claude/.claude-crew.json"
        manifest.write_bytes(codecs.BOM_UTF8 + manifest.read_bytes())
        code, out = self.run_cli()
        self.assertEqual((code, out["mode"]), (0, "combine"))

    def test_claude_md_with_a_bom_keeps_it_at_the_start(self):
        self.write_bytes("CLAUDE.md", codecs.BOM_UTF8 + b"# Team\n")
        self.run_cli("--mode", "combine", "--profile", "minimal")
        data = (self.proj / "CLAUDE.md").read_bytes()
        self.assertTrue(data.startswith(codecs.BOM_UTF8 + install.BEGIN_MD.encode()))
        self.assertEqual(data.count(codecs.BOM_UTF8), 1)


class MachineLimits(Base):
    def test_formula(self):
        for (cores, ram), expected in (((2, 4), (20, 1)), ((4, 8), (20, 2)), ((8, 16), (20, 4)),
                                       ((16, 64), (20, 8)), ((1, 1), (20, 1)), ((1, 2), (20, 1)), ((128, 1024), (20, 64))):
            with self.subTest(cores=cores, ram=ram):
                self.assertEqual(install.machine_caps(cores, ram), expected)

    def test_values_reach_claude_md_settings_and_manifest(self):
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.proj / ".claude/settings.json").read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "20")
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertIn("8 CPU cores, 16 GB RAM", md)
        self.assertIn("At most 20 subagents", md)
        self.assertIn("never above 4", md)
        machine = json.loads((self.proj / ".claude/.claude-crew.json").read_text())["machine"]
        self.assertEqual({k: machine[k] for k in ("cores", "ram_gb", "max_agents", "max_heavy_jobs")},
                         {"cores": 8, "ram_gb": 16, "max_agents": 20, "max_heavy_jobs": 4})
        self.assertRegex(machine["measured_at"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIn(f"({machine['measured_at']})", md)

    def test_placeholders_are_fully_replaced(self):
        self.run_cli("--profile", "full", "--categories", "agent-platform")
        for rel in ("CLAUDE.md", ".claude/settings.json"):
            self.assertNotIn("{{", (self.proj / rel).read_text(), rel)
        for path in self.proj.rglob("*"):
            if path.is_file():
                text = path.read_bytes().decode("utf-8", "replace")
                for name in PLACEHOLDERS:
                    self.assertNotIn(name, text, path)

    def test_overrides(self):
        code, out = self.run_cli("--profile", "minimal", "--max-agents", "3", "--max-heavy-jobs", "2")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.proj / ".claude/settings.json").read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "3")
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertIn("At most 3 subagents", md)
        self.assertIn("never above 2", md)
        self.assertEqual((out["machine"]["max_agents"], out["machine"]["max_heavy_jobs"]), (3, 2))

    # Item 2: overrides are saved, reused without the flags, and cleared with 'auto'
    def test_override_is_kept_on_a_rerun_and_auto_returns_to_the_measured_value(self):
        self.run_cli("--profile", "minimal", "--max-agents", "3", "--max-heavy-jobs", "2")
        manifest = self.proj / ".claude/.claude-crew.json"
        self.assertEqual(json.loads(manifest.read_text())["machine"]["overrides"], {"max_agents": 3, "max_heavy_jobs": 2})
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertEqual((out["machine"]["max_agents"], out["machine"]["max_heavy_jobs"]), (3, 2))
        self.assertTrue(any("Kept your saved --max-agents 3" in n for n in out["notes"]))
        code, text, _ = self.run_human("--dry-run")
        self.assertIn("max 3 agents, 2 heavy jobs (set by you: agents, heavy jobs)", text)

        code, out = self.run_cli("--max-agents", "auto")
        self.assertEqual(code, 0)
        self.assertEqual((out["machine"]["max_agents"], out["machine"]["max_heavy_jobs"]), (20, 2))
        self.assertEqual(json.loads(manifest.read_text())["machine"]["overrides"], {"max_heavy_jobs": 2})
        env = json.loads((self.proj / ".claude/settings.json").read_text())["env"]
        self.assertEqual(env["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "20")  # the saved 3 was the installer's value
        self.assertIn("At most 20 subagents", (self.proj / "CLAUDE.md").read_text())
        self.assertFalse(any("CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS" in n for n in out["notes"]))

        code, out = self.run_cli("--max-heavy-jobs", "AUTO")
        self.assertEqual(out["machine"]["overrides"], {})
        self.assertEqual(out["machine"]["max_heavy_jobs"], 4)
        self.assertIn("never above 4", (self.proj / "CLAUDE.md").read_text())

    def test_no_override_means_no_saved_override_note(self):  # true negative
        self.run_cli("--profile", "minimal")
        code, out = self.run_cli()
        self.assertEqual(out["machine"]["overrides"], {})
        self.assertFalse(any("Kept your saved" in n for n in out["notes"]))

    def test_invalid_saved_override_is_ignored(self):
        self.run_cli("--profile", "minimal", "--max-agents", "3")
        manifest = self.proj / ".claude/.claude-crew.json"
        data = json.loads(manifest.read_text())
        data["machine"]["overrides"] = {"max_agents": 0, "max_heavy_jobs": "2", "bogus": 5}
        manifest.write_text(json.dumps(data))
        code, out = self.run_cli("--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual(out["machine"]["overrides"], {})
        self.assertEqual(out["machine"]["max_agents"], 20)

    def test_invalid_overrides_are_refused(self):
        for flag in ("--max-agents", "--max-heavy-jobs"):
            for value in ("0", "-1", "abc", "1.5", ""):
                with self.subTest(flag=flag, value=value):
                    code, out = self.run_cli("--profile", "minimal", "--dry-run", flag, value)
                    self.assertEqual(code, install.EXIT_USAGE)
        self.assertEqual(list(self.proj.iterdir()), [])

    def test_rerun_on_the_same_machine_changes_nothing_even_on_a_later_day(self):
        self.run_cli("--profile", "minimal")
        before = snapshot(self.proj, skip=())
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})
        with mock.patch.object(install, "local_date", return_value="2099-01-01"):
            code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})
        self.assertEqual(snapshot(self.proj, skip=()), before)

    def test_a_changed_machine_refreshes_the_limits_and_the_date(self):
        self.run_cli("--profile", "minimal")
        self.measure.return_value = (16, 64)
        with mock.patch.object(install, "local_date", return_value="2099-01-01"):
            code, out = self.run_cli()
        self.assertEqual(code, 0)
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertIn("(2099-01-01): 16 CPU cores, 64 GB RAM", md)
        env = json.loads((self.proj / ".claude/settings.json").read_text())["env"]
        self.assertEqual(env["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "20")  # the earlier value was the installer's
        self.assertFalse(any("CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS" in n for n in out["notes"]))

    def test_v02_install_with_the_installers_10_upgrades_to_20(self):  # v0.2 wrote min(10, cores, RAM/2)
        self.run_cli("--profile", "minimal")
        manifest = self.proj / ".claude/.claude-crew.json"
        data = json.loads(manifest.read_text())
        data["machine"]["max_agents"] = 10
        manifest.write_text(json.dumps(data))
        settings = self.proj / ".claude/settings.json"
        cfg = json.loads(settings.read_text())
        cfg["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"] = "10"
        settings.write_text(json.dumps(cfg))
        code, out = self.run_cli()
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(settings.read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "20")
        self.assertFalse(any("kept your CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS" in n for n in out["notes"]))
        self.assertIn("At most 20 subagents", (self.proj / "CLAUDE.md").read_text())

    def test_v02_install_with_a_user_value_keeps_it(self):  # true negative of the upgrade: 12 was the user's, not the installer's 10
        self.run_cli("--profile", "minimal")
        manifest = self.proj / ".claude/.claude-crew.json"
        data = json.loads(manifest.read_text())
        data["machine"]["max_agents"] = 10
        manifest.write_text(json.dumps(data))
        settings = self.proj / ".claude/settings.json"
        cfg = json.loads(settings.read_text())
        cfg["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"] = "12"
        settings.write_text(json.dumps(cfg))
        code, out = self.run_cli()
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(settings.read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "12")
        self.assertTrue(any("kept your CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=12" in n for n in out["notes"]))
        self.assertIn("At most 12 subagents", (self.proj / "CLAUDE.md").read_text())

    def test_user_value_wins_in_combine_and_the_note_names_it(self):
        self.write(".claude/settings.json", json.dumps({"env": {"CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "3"}}))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        env = json.loads((self.proj / ".claude/settings.json").read_text())["env"]
        self.assertEqual(env["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "3")
        self.assertTrue(any("kept your CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3" in n for n in out["notes"]))
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertIn("At most 3 subagents", md)  # CLAUDE.md agrees with settings
        self.assertNotIn("At most 20 subagents", md)
        machine = json.loads((self.proj / ".claude/.claude-crew.json").read_text())["machine"]
        self.assertEqual((machine["max_agents"], machine["overrides"]), (3, {"max_agents": 3}))
        code, out = self.run_cli()
        self.assertEqual(set(out["counts"]), {"unchanged"})

    def test_explicit_max_agents_replaces_the_users_settings_value(self):
        self.write(".claude/settings.json", json.dumps({"env": {"CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "3"}}))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal", "--max-agents", "5")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.proj / ".claude/settings.json").read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "5")
        self.assertIn("At most 5 subagents", (self.proj / "CLAUDE.md").read_text())

    def test_user_cap_that_is_not_a_number_is_kept_and_noted(self):
        self.write(".claude/settings.json", json.dumps({"env": {"CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "lots"}}))
        code, out = self.run_cli("--mode", "combine", "--profile", "minimal")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads((self.proj / ".claude/settings.json").read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "lots")
        self.assertTrue(any("is not a positive integer" in n for n in out["notes"]))
        self.assertIn("At most 20 subagents", (self.proj / "CLAUDE.md").read_text())

    def test_replace_mode_takes_the_measured_cap(self):  # the user value wins only in combine
        self.write(".claude/settings.json", json.dumps({"env": {"CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS": "3"}}))
        self.run_cli("--mode", "replace", "--profile", "minimal")
        self.assertEqual(json.loads((self.proj / ".claude/settings.json").read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "20")
        self.assertIn("At most 20 subagents", (self.proj / "CLAUDE.md").read_text())

    def test_unreadable_ram_falls_back_to_8_gb_with_a_note(self):
        self.measure.side_effect = REAL_MEASURE  # the real measurement, with RAM unreadable
        with mock.patch.object(install, "ram_bytes", return_value=None), mock.patch.object(install, "available_cpus", return_value=4), \
                mock.patch.object(install, "cgroup_dirs", return_value=[]):
            code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual((out["machine"]["cores"], out["machine"]["ram_gb"]), (4, 8))
        self.assertEqual((out["machine"]["max_agents"], out["machine"]["max_heavy_jobs"]), (20, 2))
        self.assertTrue(any("assumed 8 GB" in n for n in out["notes"]))

    def test_unreadable_cpu_count_falls_back_to_1_core(self):
        self.measure.return_value = (None, 16)
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual((out["machine"]["cores"], out["machine"]["max_agents"], out["machine"]["max_heavy_jobs"]), (1, 20, 1))
        self.assertTrue(any("assumed 1 core" in n for n in out["notes"]))

    def test_readable_ram_gives_no_fallback_note(self):  # true negative
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertFalse(any("could not be read" in n for n in out["notes"]))

    def test_real_measurement_parses_meminfo_and_rounds_down(self):
        self.assertEqual(install.meminfo_total("MemTotal:       16303428 kB\nMemFree: 1 kB\n"), 16303428 * 1024)
        self.assertIsNone(install.meminfo_total("garbage"))
        with mock.patch.object(install, "cgroup_dirs", return_value=[]):
            with mock.patch.object(install, "ram_bytes", return_value=16303428 * 1024), mock.patch.object(install, "available_cpus", return_value=8):
                self.assertEqual(REAL_MEASURE(), (8, 15))
            with mock.patch.object(install, "ram_bytes", return_value=None), mock.patch.object(install, "available_cpus", return_value=None):
                self.assertEqual(REAL_MEASURE(), (None, None))

    def test_human_output_shows_the_machine_line(self):
        code, text, _ = self.run_human("--profile", "minimal", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("Machine: 8 cores, 16 GB RAM → max 20 agents, 4 heavy jobs", text)


class SkillClosure(Base):
    """Minor 12 and audit N2: one level from the Skillset tables and the always-skills; never a second level."""

    def demo_source(self) -> Path:
        src = self.make_source()
        skill = "---\nname: {n}\ndescription: Demo.\n---\n# {n}\n{body}\n"
        for name, body in (("alpha", "Then use `beta`. See [gamma](../gamma/SKILL.md)."),
                           ("beta", "Then use `delta`."),  # second level: not followed
                           ("gamma", "Plain."), ("delta", "Plain."), ("eta", "Plain."),
                           ("omega", "Then use `epsilon`."),  # an always-skill: followed one level
                           ("epsilon", "Plain."), ("zeta", "Plain.")):
            self.write(f"skills/{name}/SKILL.md", skill.format(n=name, body=body), root=src)
        self.write("skills/alpha/notes.md", "Hand off to agent-crew:eta when needed.\n", root=src)
        self.write("agents/demo.md", "---\nname: demo\ndescription: Demo.\n---\nMentions `zeta` outside the table.\n\n"
                   "## Skillset\n| Task | Skill |\n|---|---|\n| Alpha work | `agent-crew:alpha` |\n"
                   "| Routing | `agent-crew:orchestration` |\n", root=src)
        self.write("install/categories.json", json.dumps({
            "categories": [{"id": "demo", "title": "Demo", "summary": "Demo", "agents": ["demo"]}],
            "always_skills": ["operating-principles", "orchestration", "omega"]}), root=src)
        return src

    def test_depth_one_from_tables_and_always_skills(self):
        src = self.demo_source()
        source = install.Source(src)
        always_refs = set()  # the real always-skills are copied in; their direct references come along
        for name in ("operating-principles", "orchestration"):
            for md in sorted((src / "skills" / name).rglob("*.md")):
                always_refs |= source.skill_refs(source.read_text(md))
        demo = {"alpha", "beta", "epsilon", "eta", "gamma", "omega", "operating-principles", "orchestration"}
        expected = sorted(demo | always_refs)
        self.assertEqual(source.skill_closure(["demo"]), expected)
        code, out = self.run_cli("--profile", "full", "--categories", "demo", source=src)
        self.assertEqual(code, 0)
        self.assertEqual(sorted(p.name for p in (self.proj / ".claude/skills").iterdir()), expected)
        for absent in ("delta", "zeta"):  # second level; outside the table
            self.assertFalse((self.proj / ".claude/skills" / absent).exists(), absent)

    def test_minimal_profile_installs_no_skills(self):
        code, out = self.run_cli("--profile", "minimal", source=self.demo_source())
        self.assertEqual((code, out["skills"]), (0, 0))
        self.assertFalse((self.proj / ".claude/skills").exists())


class Cgroups(Base):
    """Minor 13: CPU affinity, cgroup v2 cpu.max and memory.max."""

    def fake_cgroup(self, files: dict, own: str = "/", v2: bool = True) -> Path:
        root = self.tmp / "cgroup"
        root.mkdir()
        if v2:
            self.write("cgroup.controllers", "cpu memory\n", root=root)
        for rel, text in files.items():
            self.write(rel, text, root=root)
        proc = self.write("proc-self-cgroup", f"0::{own}\n", root=self.tmp)
        for name, value in (("CGROUP_ROOT", root), ("PROC_SELF_CGROUP", proc)):
            patcher = mock.patch.object(install, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        return root

    def measured(self, cpus=16, ram=64 * install.GIB):
        with mock.patch.object(install, "available_cpus", return_value=cpus), mock.patch.object(install, "ram_bytes", return_value=ram):
            return REAL_MEASURE()

    def test_container_limits_cap_cpu_and_ram(self):
        root = self.fake_cgroup({"cpu.max": "max 100000\n", "a/cpu.max": "250000 100000\n", "a/memory.max": "max\n",
                                 "a/b/cpu.max": "max 100000\n", "a/b/memory.max": f"{4 * install.GIB}\n"}, own="/a/b")
        self.assertEqual(install.cgroup_dirs(), [root / "a/b", root / "a", root])
        self.assertEqual(self.measured(), (2, 4))  # 2.5 CPUs rounded down; 4 GB below 64 GB of MemTotal

    def test_quota_below_one_cpu_counts_as_one(self):
        self.fake_cgroup({"cpu.max": "50000 100000\n"})
        self.assertEqual(self.measured()[0], 1)

    def test_unlimited_cgroup_keeps_the_machine_values(self):  # true negative
        self.fake_cgroup({"cpu.max": "max 100000\n", "memory.max": "max\n"})
        self.assertEqual(self.measured(), (16, 64))

    def test_limit_above_the_machine_does_not_raise_it(self):
        self.fake_cgroup({"cpu.max": "3200000 100000\n", "memory.max": f"{128 * install.GIB}\n"})
        self.assertEqual(self.measured(), (16, 64))

    def test_without_cgroup_v2_nothing_is_capped(self):
        self.fake_cgroup({"cpu.max": "100000 100000\n"}, v2=False)
        self.assertEqual(install.cgroup_dirs(), [])
        self.assertEqual(self.measured(), (16, 64))

    def test_garbage_and_path_escapes_are_ignored(self):  # false-positive traps
        root = self.fake_cgroup({"cpu.max": "abc def\n", "memory.max": "lots\n"}, own="/../../etc")
        self.assertEqual(install.cgroup_dirs(), [root])
        self.assertEqual(self.measured(), (16, 64))

    def test_memory_limit_alone_when_meminfo_is_unreadable(self):
        self.fake_cgroup({"memory.max": f"{8 * install.GIB}\n"})
        self.assertEqual(self.measured(ram=None), (16, 8))

    def test_affinity_mask_is_preferred_over_the_cpu_count(self):
        with mock.patch.object(install.os, "sched_getaffinity", create=True, return_value={0, 1, 2}), \
                mock.patch.object(install.os, "cpu_count", return_value=64):
            self.assertEqual(install.available_cpus(), 3)
        with mock.patch.object(install.os, "sched_getaffinity", create=True, side_effect=AttributeError), \
                mock.patch.object(install.os, "cpu_count", return_value=5):
            self.assertEqual(install.available_cpus(), 5)

    def test_caps_use_the_named_constants(self):
        self.assertEqual((install.DEFAULT_MAX_AGENTS, install.OS_RESERVE_GB, install.GB_PER_HEAVY_JOB), (20, 4, 2))
        self.assertFalse(hasattr(install, "MAX_AGENTS_CEILING") or hasattr(install, "GB_PER_AGENT"))
        with mock.patch.object(install, "GB_PER_HEAVY_JOB", 4), mock.patch.object(install, "DEFAULT_MAX_AGENTS", 6):
            self.assertEqual(install.machine_caps(8, 16), (6, 3))

    def test_agent_cap_never_depends_on_the_machine(self):  # the user's complaint: asked for 10, got 2
        for cores, ram in ((1, 1), (2, 4), (4, 8), (64, 512)):
            with self.subTest(cores=cores, ram=ram):
                self.assertEqual(install.machine_caps(cores, ram)[0], 20)
        self.measure.return_value = (2, 4)  # the small laptop that used to get 2 agents
        code, out = self.run_cli("--profile", "minimal")
        self.assertEqual((code, out["machine"]["max_agents"], out["machine"]["max_heavy_jobs"]), (0, 20, 1))
        self.assertEqual(json.loads((self.proj / ".claude/settings.json").read_text())["env"]["CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS"], "20")
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertIn("At most 20 subagents", md)
        self.assertIn("When the user asks for N agents, spawn all N in one message.", md)


class LocalTime(Base):
    """The user's rule: every time shown or written for people is local time with its UTC offset."""

    def freeze(self, moment: datetime.datetime) -> None:
        patcher = mock.patch.object(install, "local_now", return_value=moment)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_positive_offset_project(self):
        self.freeze(PLUS7)  # 02:30 local on 2026-11-28 is 19:30 UTC on 2026-11-27
        code, out = self.run_cli("--profile", "minimal")
        backup = Path(out["backup"])
        self.assertEqual(backup.name, "20261128-023000+0700-claude-backup")
        manifest = json.loads((self.proj / ".claude/.claude-crew.json").read_text())
        self.assertEqual(manifest["installed_at"], "2026-11-28T02:30:00+07:00")
        self.assertEqual(manifest["machine"]["measured_at"], "2026-11-28")
        md = (self.proj / "CLAUDE.md").read_text()
        self.assertIn("(2026-11-28)", md)  # the rendered MEASURED_AT; the template's own examples carry other dates
        self.assertNotIn("(2026-11-27)", md)
        self.assertEqual(backup_record(backup)["created"], "2026-11-28T02:30:00+07:00")
        self.restore_cli(backup)
        self.assertEqual(backup_record(backup)["restores"][0]["at"], "2026-11-28T02:30:00+07:00")
        with zipfile.ZipFile(str(backup / "parked-1.zip")) as zf:
            self.assertEqual(zf.infolist()[0].date_time, (2026, 11, 28, 2, 30, 0))

    def test_negative_offset_global(self):
        self.freeze(MINUS5)  # 21:15 local on 2026-11-27 is 02:15 UTC on 2026-11-28
        code, out = self.run_cli("--profile", "minimal", scope="global")
        self.assertEqual(code, 0)
        self.assertEqual(Path(out["backup"]).name, "claude-crew-20261127-211500-0500")
        manifest = json.loads((self.home / ".claude/.claude-crew.json").read_text())
        self.assertEqual(manifest["installed_at"], "2026-11-27T21:15:00-05:00")
        self.assertEqual(manifest["machine"]["measured_at"], "2026-11-27")

    def test_backup_names_stay_unique_and_sort_by_time(self):
        self.freeze(PLUS7)
        _, first = self.run_cli("--profile", "minimal")
        _, second = self.run_cli("--max-agents", "3")  # same second: a numeric suffix keeps it unique
        self.freeze(PLUS7 + datetime.timedelta(seconds=1))
        _, third = self.run_cli("--max-agents", "4")
        names = [Path(o["backup"]).name for o in (first, second, third)]
        self.assertEqual(names[1], "20261128-023000+0700-claude-backup-2")
        self.assertEqual(len(set(names)), 3)
        self.assertEqual(sorted(names), names)

    def test_real_clock_is_local_and_carries_its_offset(self):
        self.assertIsNotNone(install.local_now().utcoffset())
        self.assertRegex(install.local_stamp(), r"^\d{8}-\d{6}[+-]\d{4}$")
        self.assertRegex(install.local_iso(), r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")


class PreviousChoices(Base):
    """Minor 9: the update flow in SETUP.md reads `previous`."""

    def test_previous_is_null_without_a_manifest_and_filled_with_one(self):
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertIsNone(out["previous"])
        self.run_cli("--profile", "full", "--categories", "agent-platform,product", "--agent-teams")
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        self.assertEqual(out["previous"], {"profile": "full", "categories": ["agent-platform", "product"], "agent_teams": True,
                                           "permissions": None})

    def test_minimal_probe_names_the_previous_full_profile(self):
        self.run_cli("--profile", "full", "--categories", "agent-platform")
        code, out = self.run_cli("--profile", "minimal", "--dry-run")
        note = next(n for n in out["notes"] if "remain; use --mode replace" in n)
        self.assertIn("from the previous full profile (profile minimal installs none)", note)
        self.assertNotIn("no longer selected", note)


class CatalogCheck(unittest.TestCase):
    """scripts/check-catalog.py on a small catalog built for each test."""

    @classmethod
    def setUpClass(cls):
        cls.check = load_script("check-catalog.py")

    def setUp(self) -> None:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(dir=SCRATCH))
        self.addCleanup(shutil.rmtree, str(self.root), True)
        skill = "---\nname: {n}\ndescription: {d}\n---\n# {n}\n{body}\n\n## Quality checklist\n- Checked.\n\n## Pitfalls\n- None.\n"
        self.skill = skill
        self.put("skills/operating-principles/SKILL.md", skill.format(n="operating-principles", d="Principles.", body=""))
        self.put("skills/orchestration/SKILL.md", skill.format(n="orchestration", d="Routing.", body="See [routing](routing.md)."))
        self.put("skills/orchestration/routing.md", "# Routing\n\n| Agent | Use for | Not for |\n|---|---|---|\n| demo-agent | Demos | Production |\n")
        self.put("skills/alpha/SKILL.md", skill.format(n="alpha", d="Does alpha.", body="Hand off to agent-crew:demo-agent or agent-crew:<name>."))
        std = self.check.STD
        self.put("agents/demo-agent.md", "---\nname: demo-agent\ndescription: Demo.\nmodel: sonnet\neffort: high\ntools: Read, Skill\n"
                 "skills:\n  - operating-principles\nmemory: project\n---\nDemo.\n\n## Reasoning\nThink.\n\n## Responsibilities\nDo.\n\n"
                 "## Skillset\n" + std[0] + "\n\n| Task | Skill |\n|---|---|\n| Alpha | `agent-crew:alpha` |\n| Route | `agent-crew:orchestration` |\n\n"
                 "## When invoked\n1. Read.\n2. Plan.\n3. Do.\n" + "\n".join(std[1:]) + "\n\n## Boundaries\nNone.\n\n## Output\nReport.\n\n"
                 "## Memory\nSave what the code does not show.\n")
        self.put("install/categories.json", json.dumps({"categories": [{"id": "demo", "title": "Demo", "summary": "Demo", "agents": ["demo-agent"]}],
                                                         "always_skills": ["operating-principles", "orchestration"]}))
        self.put("templates/CLAUDE.md", "<!-- claude-crew:begin (managed block) -->\nRules.\n<!-- claude-crew:end -->\n")
        self.put("SETUP.md", "# claude-crew: install guide for Claude Code\n")
        self.put("README.md", "| | |\n|---|---|\n| Agents | 1 in 1 category |\n| Skills | 3, including two |\n")

    def put(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_check(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.check.main([str(self.root)])
        return code, buf.getvalue()

    def test_valid_catalog_passes(self):  # also: agent-crew:<name> and a real agent name are allowed
        code, text = self.run_check()
        self.assertIn("ISSUES: 0", text)
        self.assertIn("CONSISTENCY ISSUES: 0", text)
        self.assertEqual(code, 0)

    def test_the_marker_regression_is_caught(self):  # B1
        self.put("templates/CLAUDE.md", "<!-- agent-crew:begin (managed block) -->\nRules.\n<!-- agent-crew:end -->\n")
        code, text = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("agent-crew:begin names no agent or skill", text)
        self.assertIn("agent-crew:end names no agent or skill", text)

    def test_bare_unknown_and_odd_placeholder_prefixes_are_caught(self):
        self.put("skills/alpha/notes.md", "Use agent-crew: here, agent-crew:nope there, and agent-crew:<thing>.\n")
        code, text = self.run_check()
        self.assertEqual(code, 1)
        for bad in ("agent-crew: names", "agent-crew:nope names", "agent-crew:<thing> names"):
            self.assertIn(bad, text)

    def test_description_limit_is_250(self):
        for length, expected in ((250, 0), (251, 1)):
            with self.subTest(length=length):
                self.put("skills/alpha/SKILL.md", self.skill.format(n="alpha", d="x" * length, body=""))
                code, text = self.run_check()
                self.assertEqual(code, expected)
                if expected:
                    self.assertIn("description 251 chars > 250", text)

    def test_every_agent_needs_a_routing_row(self):
        self.put("skills/orchestration/routing.md", "# Routing\n\n| Agent | Use for | Not for |\n|---|---|---|\n")
        code, text = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("no row for agent demo-agent", text)

    def test_readme_counts_must_match(self):
        for readme, message in (("| Agents | 2 in 1 category |\n| Skills | 3, x |\n", "at-a-glance Agents says 2, 1 on disk"),
                                ("| Agents | 1 in 1 category |\n| Skills | 4, x |\n", "at-a-glance Skills says 4, 3 on disk"),
                                ("| Agents | 1 in 1 category |\n", 'no "| Skills | N ..." row')):
            with self.subTest(message=message):
                self.put("README.md", readme)
                code, text = self.run_check()
                self.assertEqual(code, 1)
                self.assertIn(message, text)

    def test_ignored_agent_field_fails(self):
        path = self.root / "agents/demo-agent.md"
        path.write_text(path.read_text().replace("memory: project\n", "memory: project\nhooks: x\n"))
        code, text = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("field hooks: is ignored", text)


class SetupDoc(unittest.TestCase):
    """SETUP.md is the install procedure Claude follows; these lines carry safety rules."""

    @classmethod
    def setUpClass(cls):
        cls.text = (REPO / "SETUP.md").read_text(encoding="utf-8")

    def test_clone_keeps_lf_and_lands_outside_the_project(self):  # M7, m6
        self.assertIn("git clone -c core.autocrlf=false --depth 1 --branch <ref> <repository> <folder>", self.text)
        self.assertIn("~/.cache/claude-crew/<YYYYMMDD>_<ref>", self.text)
        self.assertNotIn("<project root>/.cache/", self.text)

    def test_json_check_prints_nothing(self):  # M8
        self.assertIn("""python3 -c "import json,sys; json.load(open(sys.argv[1], encoding='utf-8-sig'))" <settings.json path>""", self.text)
        self.assertNotIn("json.tool", self.text)

    def test_ref_handling(self):  # m5
        self.assertIn("`refs/heads/` or `refs/tags/`", self.text)
        self.assertIn("git ls-remote", self.text)
        self.assertIn("git init <folder>", self.text)
        self.assertIn("git -C <folder> remote add origin <repository> && git -C <folder> fetch --depth 1 origin <sha> && git -C <folder> checkout FETCH_HEAD", self.text)

    def test_commit_is_confirmed_before_any_downloaded_code_runs(self):  # m6
        self.assertIn("git -C <folder> rev-parse HEAD", self.text)
        self.assertIn("not even the detect dry run", self.text)
        self.assertLess(self.text.index("rev-parse HEAD"), self.text.index("## 4. Detect"))

    def test_step_7_3_is_the_one_approved_edit_for_both_scopes(self):  # m7, m9
        self.assertIn("The one exception is the approved edit in step 7.3.", self.text)
        step = self.text[self.text.index("3. If the notes say"):self.text.index("## 8. Report")]
        self.assertIn("## Project context", step)
        self.assertIn("## Personal rules", step)
        self.assertIn("backup.zip", step)

    def test_title_uses_the_project_name(self):  # B1
        self.assertTrue(self.text.startswith("# claude-crew: install guide for Claude Code\n"))
        self.assertNotIn("agent-crew", self.text)

    def test_local_folder_without_git_is_confirmed_by_path(self):  # minor 8
        self.assertIn("git -C <folder> rev-parse --show-toplevel", self.text)
        self.assertIn("skip `rev-parse HEAD`, show the user the absolute folder path", self.text)
        self.assertIn('"Run the installer from this folder?"', self.text)

    def test_update_flow_and_choices(self):  # minor 9
        self.assertIn("show the user `previous`", self.text)
        self.assertIn("do not show its counts or notes", self.text)
        self.assertIn("Flag: `--no-agent-teams`", self.text)
        self.assertIn("Full needs at least one category: if the user picks none, say so and ask both questions again.", self.text)

    def test_download_date_is_local(self):  # time rule
        self.assertIn("today's date in the device's local time zone", self.text)

    def test_global_install_shapes_the_project_recommendation(self):  # 0.2.1
        scope = self.text[self.text.index("## 2. Scope"):self.text.index("## 3. Download")]
        self.assertIn("For Project, check whether a global install already exists", scope)
        self.assertIn("~/.claude/.claude-crew.json", scope)
        profile = self.text[self.text.index("## 5. Profile"):self.text.index("## 6. Preview")]
        self.assertIn("When the scope is Project and the global install from step 2 has profile `full`, put **Bare minimum** first", profile)
        self.assertIn("a global skill wins over a project skill of the same name", profile)
        self.assertIn("to add categories the global install lacks (recommend only those)", profile)
        self.assertIn("without a global install should get the agents (offer every category as usual)", profile)
        self.assertNotIn("put **Bare minimum** first", self.text[:self.text.index("## 5. Profile")])

    def test_report_asks_to_restart_running_sessions(self):  # 0.2.1
        report = self.text[self.text.index("## 8. Report"):self.text.index("## Rollback")]
        self.assertIn("to restart Claude Code sessions that are already running", report)
        self.assertIn("/add-dir", report)

    def test_permission_mode_question_defaults_to_strict(self):  # E1
        profile = self.text[self.text.index("## 5. Profile"):self.text.index("## 6. Preview")]
        self.assertIn("**Strict (Recommended)**", profile)
        self.assertLess(profile.index("**Strict (Recommended)**"), profile.index("**Ask**"))
        self.assertLess(profile.index("**Ask**"), profile.index("**Yolo**"))
        for flag in ("--permissions strict", "--permissions ask", "--permissions yolo"):
            self.assertIn(flag, profile)
        self.assertIn("never loosen it", profile)
        self.assertIn("ccrew.py doctor` exits 0", self.text)
        self.assertIn("2.1.295 or later", self.text)
        self.assertNotIn("Cooperative", self.text)

    def test_main_resolves_to_the_newest_release(self):  # E3
        self.assertIn("git ls-remote --tags --refs --sort=-v:refname <repository> 'v*'", self.text)
        self.assertIn("Never install the `main` branch itself", self.text)
        for flag in ("--auto-update auto", "--auto-update notify", "--auto-update off"):
            self.assertIn(flag, self.text)
        self.assertIn("put **Off** first and mark it Recommended for question 4", self.text)

    def test_exit_6_and_the_lock_are_explained(self):  # M5, m1
        self.assertIn("Exit code 6", self.text)
        self.assertIn("exit code 130", self.text)
        self.assertIn("with a `lock` field", self.text)
        self.assertIn("--restore <backup folder> --dry-run", self.text)


if __name__ == "__main__":
    unittest.main()
