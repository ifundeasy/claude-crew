"""Tests for guard/cleanup.py: the dry-run-first sweep of build output, .cache scratch, worktrees, branches,
language caches, and Docker objects.

Run: cd install && python3 -m unittest test_cleanup

Each test builds throwaway git repositories under .cache/test-cleanup (git config isolated from the user's), and
Docker is a fake engine that answers canned JSON, so no real container, image, volume, or cache is touched.
Python 3.8+, standard library only.
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

MODULE_PATH = Path(__file__).resolve().parent / "guard" / "cleanup.py"
SCRATCH = Path(__file__).resolve().parent.parent / ".cache" / "test-cleanup" / str(os.getpid())  # parallel runs apart
SPEC = importlib.util.spec_from_file_location("cleanup", MODULE_PATH)
cl = importlib.util.module_from_spec(SPEC)
sys.modules["cleanup"] = cl
SPEC.loader.exec_module(cl)

DAY = 86400
NOW = time.time()
HAS_PROC = Path("/proc/self/fd").is_dir()
ELF = b"\x7fELF" + b"\0" * 60
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CEILING_DIRECTORIES": str(SCRATCH),
           "GIT_AUTHOR_NAME": "t",
           "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


def git(repo, *args):
    out = subprocess.run(["git", "-C", str(repo)] + list(args), capture_output=True, text=True)
    if out.returncode != 0:
        raise AssertionError(f"git {' '.join(args)}: {out.stderr}")
    return out.stdout.strip()


def write(path, text="x", mode=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    (path.write_bytes if isinstance(text, bytes) else path.write_text)(text)
    if mode is not None:
        path.chmod(mode)
    return path


def age(path, days):
    """Set the mtime of path and everything under it to `days` ago."""
    stamp = NOW - days * DAY
    path = Path(path)
    for current, dirs, files in os.walk(path, topdown=False):
        for name in files + dirs:
            os.utime(Path(current) / name, (stamp, stamp), follow_symlinks=False)
    os.utime(path, (stamp, stamp), follow_symlinks=False)


class Base(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, GIT_ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.tmp = SCRATCH / self.id().rsplit(".", 2)[-2] / self._testMethodName
        if self.tmp.exists():
            shutil.rmtree(self.tmp)
        self.tmp.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def repo(self, name="repo", ignore=""):
        repo = self.tmp / name
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        write(repo / "README.md", "# demo\n")
        write(repo / ".gitignore", ".cache/\ntrash/\n" + ignore)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "init")
        return repo

    def ctx(self, root, **options):
        options.setdefault("sections", cl.SECTIONS)
        return cl.Context(Path(root), cl.Options(**options), now=NOW)

    def plan(self, root, section, **options):
        ctx = self.ctx(root, sections=(section,), **options)
        return ctx, cl.make_plan(ctx)

    @staticmethod
    def by_target(items):
        return {i.target: i for i in items}


# ------------------------------------------------------------------------------------------------------- build

class BuildTests(Base):
    def test_python_js_and_go_caches_are_removed_and_sources_stay(self):
        repo = self.repo()
        for rel in ("pkg/__pycache__/m.cpython-312.pyc", ".pytest_cache/v", "src/app.egg-info/PKG-INFO",
                    "web/.next/build", "coverage.out", ".coverage", "web/tsconfig.tsbuildinfo"):
            write(repo / rel)
        write(repo / "pkg/m.py", "x = 1\n")
        _, items = self.plan(repo, "build")
        targets = {i.target for i in items if i.action == "remove"}
        self.assertEqual(targets, {"pkg/__pycache__", ".pytest_cache", "src/app.egg-info", "web/.next", "coverage.out",
                                   ".coverage", "web/tsconfig.tsbuildinfo"})
        ctx = self.ctx(repo, sections=("build",), apply=True)
        cl.apply_plan(ctx, cl.make_plan(ctx))
        self.assertFalse((repo / "pkg/__pycache__").exists())
        self.assertTrue((repo / "pkg/m.py").is_file())

    def test_a_folder_holding_tracked_files_is_never_removed(self):
        repo = self.repo()
        write(repo / "vendor/__pycache__/keep.pyc")
        git(repo, "add", "-f", "vendor/__pycache__/keep.pyc")
        git(repo, "commit", "-q", "-m", "tracked cache")
        _, items = self.plan(repo, "build")
        self.assertNotIn("vendor/__pycache__", {i.target for i in items})

    def test_generic_names_need_gitignore(self):
        repo = self.repo(ignore="/dist/\n")
        write(repo / "dist/bundle.js")
        write(repo / "build/make.sh")          # not ignored: maybe new source
        write(repo / "build/__pycache__/x.pyc")  # but a cache inside it still goes
        _, items = self.plan(repo, "build")
        targets = {i.target for i in items}
        self.assertIn("dist", targets)
        self.assertNotIn("build", targets)
        self.assertIn("build/__pycache__", targets)

    def test_nested_repositories_symlinks_and_pruned_roots_are_skipped(self):
        repo = self.repo(ignore="dist\n")
        nested = repo / "third_party/lib"
        nested.mkdir(parents=True)
        git(nested, "init", "-q")
        write(nested / "__pycache__/x.pyc")
        outside = write(self.tmp / "outside/data.bin").parent
        (repo / "dist").symlink_to(outside, target_is_directory=True)
        for rel in (".cache/x/__pycache__/y.pyc", "trash/__pycache__/y.pyc", ".claude/worktrees/w/__pycache__/y.pyc"):
            write(repo / rel)
        ctx = self.ctx(repo, sections=("build",), apply=True)
        items = cl.make_plan(ctx)
        self.assertEqual([i.target for i in items], [])
        cl.apply_plan(ctx, items)
        self.assertTrue((outside / "data.bin").is_file())

    def test_dependencies_only_with_deps(self):
        repo = self.repo()
        write(repo / ".venv/pyvenv.cfg", "home = /usr\n")
        write(repo / ".venv/lib/__pycache__/x.pyc")
        write(repo / "web/node_modules/left-pad/index.js")
        _, items = self.plan(repo, "build")
        self.assertEqual([i.target for i in items], [])
        _, items = self.plan(repo, "build", deps=True)
        self.assertEqual({i.target for i in items}, {".venv", "web/node_modules"})

    def test_go_binaries_only_when_ignored_and_test_binaries_by_magic(self):
        repo = self.repo(ignore="/tool\n")
        write(repo / "go.mod", "module example.com/acme/tool\n\ngo 1.22\n")
        (repo / "cmd/srv").mkdir(parents=True)
        write(repo / "tool", ELF, 0o755)        # ignored module binary
        write(repo / "srv", ELF, 0o755)         # binary name, but not ignored
        write(repo / "pkg.test", ELF, 0o755)    # go test -c output
        write(repo / "cases.test", "input\n")   # a data file with the same suffix
        _, items = self.plan(repo, "build")
        self.assertEqual({i.target for i in items}, {"tool", "pkg.test"})

    def test_outside_git_only_unambiguous_caches(self):
        plain = self.tmp / "plain"
        write(plain / "pyproject.toml", "[project]\nname = 'x'\n")
        write(plain / "__pycache__/x.pyc")
        write(plain / "dist/app.js")
        _, items = self.plan(plain, "build")
        self.assertEqual([i.target for i in items], ["__pycache__"])

    def test_a_folder_that_is_no_project_is_skipped(self):
        plain = self.tmp / "loose"
        write(plain / "__pycache__/x.pyc")
        write(plain / ".cache/pip/http/x", "x")
        age(plain / ".cache", 30)
        ctx, items = self.plan(plain, "cache")
        self.assertEqual(items, [])
        self.assertIn("not a project", ctx.notes[0])


# ------------------------------------------------------------------------------------------------------- cache

class CacheTests(Base):
    def setUp(self):
        super().setUp()
        self.repo_path = self.repo()
        self.cache = self.repo_path / ".cache"
        self.cache.mkdir()

    def entry(self, name, days, text="x", folder=True):
        path = self.cache / name
        write(path / "f.txt" if folder else path, text)
        age(path, days)
        return path

    def verdicts(self, **options):
        _, items = self.plan(self.repo_path, "cache", **options)
        return {i.target.split("/", 1)[1]: i for i in items}

    def test_policy(self):
        self.entry("old-scratch", 10)
        self.entry("20991231_fresh", 0)
        self.entry("notes.md", 2, folder=False)
        self.entry("tools", 30)
        self.entry("exports-q1", 30)
        self.entry("pgpass.d", 30)
        (self.cache / "empty").mkdir()
        age(self.cache / "empty", 2)
        write(self.repo_path / "scripts/run.sh", "python3 .cache/tools/helper.py\n")
        git(self.repo_path, "add", "-A")
        git(self.repo_path, "commit", "-q", "-m", "helper")
        write(self.cache / "KEEP", "# kept on purpose\nexports-*\n")
        got = self.verdicts()
        self.assertEqual(got["old-scratch"].action, "remove")
        self.assertIn("untouched for 10 days", got["old-scratch"].reason)
        self.assertEqual(got["20991231_fresh"].action, "keep")
        self.assertEqual(got["notes.md"].action, "move")
        day = cl.local_day(NOW - 2 * DAY)
        self.assertEqual(got["notes.md"].dest, str(self.cache / f"{day}_notes" / "notes.md"))
        self.assertEqual((got["tools"].action, got["tools"].reason), ("keep", "named by scripts/run.sh"))
        self.assertEqual((got["exports-q1"].action, got["exports-q1"].reason), ("keep", "listed in .cache/KEEP"))
        self.assertEqual(got["pgpass.d"].action, "keep")
        self.assertIn("credential", got["pgpass.d"].reason)
        self.assertEqual((got["empty"].action, got["empty"].reason), ("remove", "empty folder"))
        self.assertNotIn("KEEP", got)

    def test_apply_removes_moves_and_keeps_the_mtime(self):
        self.entry("old-scratch", 10)
        moved = self.entry("notes.md", 2, folder=False)
        mtime = moved.stat().st_mtime
        write(self.cache / "KEEP", "notes-never\n")
        ctx = self.ctx(self.repo_path, sections=("cache",), apply=True)
        items = cl.make_plan(ctx)
        cl.apply_plan(ctx, items)
        self.assertEqual({i.status for i in items if i.acts}, {"done"})
        self.assertFalse((self.cache / "old-scratch").exists())
        dest = self.cache / f"{cl.local_day(mtime)}_notes"
        self.assertTrue((dest / "notes.md").is_file())
        self.assertAlmostEqual(dest.stat().st_mtime, mtime, delta=1)
        self.assertTrue((self.cache / "KEEP").is_file())
        # A second run finds the moved entry in the layout and leaves it.
        self.assertEqual(self.verdicts()[dest.name].action, "keep")

    def test_a_reference_needs_cache_next_to_the_name(self):
        self.entry("tools", 30)
        write(self.repo_path / "docs/tools.md", "Our tools are great.\n")
        git(self.repo_path, "add", "-A")
        git(self.repo_path, "commit", "-q", "-m", "docs")
        self.assertEqual(self.verdicts()["tools"].action, "remove")

    def test_local_instruction_files_count_as_references(self):
        self.entry("exports", 30)
        write(self.repo_path / "CLAUDE.local.md", "Exports live in .cache/exports; keep them.\n")
        self.assertEqual(self.verdicts()["exports"].reason, "named by CLAUDE.local.md")

    def test_collision_gets_a_suffix(self):
        notes = self.entry("notes.txt", 2, folder=False)
        (self.cache / f"{cl.local_day(notes.stat().st_mtime)}_notes").mkdir()
        got = self.verdicts()["notes.txt"]
        self.assertTrue(got.dest.endswith(f"{cl.local_day(notes.stat().st_mtime)}_notes-2/notes.txt"))

    def test_symlinks_are_left_alone(self):
        target = write(self.tmp / "elsewhere/data")
        (self.cache / "link").symlink_to(target.parent, target_is_directory=True)
        ctx = self.ctx(self.repo_path, sections=("cache",), apply=True)
        items = cl.make_plan(ctx)
        self.assertEqual(self.by_target(items)[".cache/link"].action, "keep")
        cl.apply_plan(ctx, items)
        self.assertTrue(target.is_file())

    @unittest.skipUnless(HAS_PROC, "Linux /proc")
    def test_an_entry_in_use_is_kept(self):
        busy = self.entry("busy", 30)
        proc = subprocess.Popen(["sleep", "30"], cwd=str(busy))
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        got = self.verdicts()["busy"]
        self.assertEqual((got.action, got.reason), ("keep", f"in use by pid {proc.pid}"))

    def test_a_folder_holding_worktrees_is_kept(self):
        folder = self.cache / "20200101_worktrees"
        git(self.repo_path, "worktree", "add", "-q", str(folder / "wt"), "-b", "wt")
        age(folder, 30)
        got = self.verdicts()["20200101_worktrees"]
        self.assertEqual(got.action, "keep")
        self.assertIn("worktrees", got.reason)


# --------------------------------------------------------------------------------------------------- worktrees

class WorktreeTests(Base):
    def setUp(self):
        super().setUp()
        self.repo_path = self.repo(ignore="__pycache__/\n")
        self.home = self.repo_path / ".cache" / "20261201_worktrees"

    def add(self, name, where=None):
        path = where or self.home / name
        git(self.repo_path, "worktree", "add", "-q", str(path), "-b", name)
        write(path / f"{name}.txt", name)
        git(path, "add", "-A")
        git(path, "commit", "-q", "-m", name)
        return path

    def settle(self):
        """Age every worktree past the one-day grace for fresh ones."""
        if self.home.exists():
            age(self.home, 2)

    def run_apply(self):
        self.settle()
        ctx = self.ctx(self.repo_path, sections=("worktrees", "branches"), apply=True)
        items = cl.make_plan(ctx)
        cl.apply_plan(ctx, items)
        return items

    def test_merged_and_clean_goes_with_its_branch_and_empty_folder(self):
        path = self.add("feat")
        write(path / "__pycache__/x.pyc")  # ignored files do not block removal
        git(self.repo_path, "merge", "-q", "--ff-only", "feat")
        items = self.run_apply()
        self.assertEqual([(i.section, i.action, i.status) for i in items if i.acts],
                         [("worktrees", "remove", "done")])
        self.assertFalse(path.exists())
        self.assertFalse(self.home.exists())
        self.assertNotIn("feat", git(self.repo_path, "branch", "--format=%(refname:short)").split())

    def test_squash_merge_counts_as_merged(self):
        path = self.add("squashy")
        git(self.repo_path, "merge", "-q", "--squash", "squashy")
        git(self.repo_path, "commit", "-q", "-m", "squash")
        self.settle()
        _, items = self.plan(self.repo_path, "worktrees")
        self.assertIn("squash merge", items[0].reason)
        self.run_apply()
        self.assertFalse(path.exists())

    def test_unmerged_dirty_and_locked_stay(self):
        self.add("unmerged")
        dirty = self.add("dirty")
        locked = self.add("locked")
        git(self.repo_path, "merge", "-q", "--no-edit", "dirty", "locked")
        write(dirty / "wip.txt", "wip")
        git(self.repo_path, "worktree", "lock", str(locked))
        _, items = self.plan(self.repo_path, "worktrees")
        reasons = {Path(i.target).name: (i.action, i.reason) for i in items}
        self.assertEqual(reasons["unmerged"], ("keep", "has commits not in main"))
        self.assertEqual(reasons["dirty"], ("keep", "uncommitted changes"))
        self.assertEqual(reasons["locked"][0], "keep")
        self.assertIn("locked", reasons["locked"][1])

    def test_missing_folders_are_pruned_and_outsiders_flagged(self):
        gone = self.add("gone")
        shutil.rmtree(gone)
        self.add("outside", where=self.tmp / "repo-outside")
        _, items = self.plan(self.repo_path, "worktrees")
        self.assertEqual(items[0].commands[-1][-2:], ["worktree", "prune"])
        outsider = [i for i in items if i.target.endswith("repo-outside")][0]
        self.assertIn("outside .cache/<YYYYMMDD>_worktrees/", outsider.reason)

    def test_a_branch_that_moved_after_the_plan_is_not_removed(self):
        path = self.add("moving")
        git(self.repo_path, "merge", "-q", "--ff-only", "moving")
        self.settle()
        ctx = self.ctx(self.repo_path, sections=("worktrees",), apply=True)
        items = cl.make_plan(ctx)
        self.assertEqual(items[0].action, "remove")
        write(path / "late.txt", "late")
        git(path, "add", "-A")
        git(path, "commit", "-q", "-m", "late")
        age(path, 2)  # only the merge changed, not the grace
        cl.apply_plan(ctx, items)
        self.assertEqual((items[0].status, items[0].message), ("failed", "has commits not in main"))
        self.assertTrue((path / "late.txt").is_file())


# ---------------------------------------------------------------------------------------------------- branches

class BranchTests(Base):
    def test_merged_go_protected_checked_out_and_unmerged_stay(self):
        repo = self.repo()
        for name in ("done", "release/1.0", "open"):
            git(repo, "branch", name)
        git(repo, "checkout", "-q", "open")
        write(repo / "open.txt")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "open")
        git(repo, "branch", "-q", "busy", "main")
        git(repo, "worktree", "add", "-q", str(repo / ".cache/20261201_worktrees/busy"), "busy")
        ctx = self.ctx(repo, sections=("branches",), apply=True)
        items = cl.make_plan(ctx)
        got = self.by_target(items)
        self.assertEqual(got["done"].action, "remove")
        self.assertEqual((got["release/1.0"].action, got["release/1.0"].reason), ("keep", "protected name"))
        self.assertEqual(got["busy"].reason, "checked out in a worktree")
        self.assertIn("open", got["1 unmerged"].reason)
        cl.apply_plan(ctx, items)  # HEAD is on `open`, which does not contain `done`'s tip... it does: both at main
        self.assertEqual(got["done"].status, "done")
        self.assertNotIn("done", git(repo, "branch", "--format=%(refname:short)").split())


# -------------------------------------------------------------------------------------------------------- lang

class LangTests(Base):
    def plan_lang(self, size, busy=None, deps=False, tools=("go",)):
        ctx = self.ctx(self.tmp, sections=("lang",), deps=deps)
        which = lambda name: f"/usr/bin/{name}" if name in tools else None  # noqa: E731
        with mock.patch.object(cl.shutil, "which", side_effect=which), \
                mock.patch.object(cl, "tool_path", return_value=self.tmp), \
                mock.patch.object(cl, "dir_size", return_value=size), \
                mock.patch.object(ctx.procs, "busy", return_value=busy), \
                mock.patch.object(cl.Path, "home", return_value=self.tmp):
            return cl.plan_lang(ctx)

    def test_go_cache_over_the_limit_is_cleaned_when_idle(self):
        [item] = self.plan_lang(6 * cl.GIB)
        self.assertEqual((item.action, item.commands), ("run", [["go", "clean", "-cache", "-testcache"]]))

    def test_go_cache_is_kept_while_go_builds(self):
        [item] = self.plan_lang(6 * cl.GIB, busy="go test ./...")
        self.assertEqual(item.action, "keep")

    def test_go_cache_under_the_limit_is_reported(self):
        [item] = self.plan_lang(cl.GIB)
        self.assertEqual(item.action, "report")

    def test_module_cache_only_with_deps(self):
        items = self.plan_lang(cl.GIB, deps=True)
        self.assertEqual(items[-1].commands, [["go", "clean", "-modcache"]])

    def test_python_and_pnpm_use_their_own_prune_on_the_planned_folder(self):
        write(self.tmp / "CACHEDIR.TAG", "Signature: 8a477f597d28d172789f06886806bc55\n")
        items = self.plan_lang(cl.GIB, tools=("uv", "pip3", "pnpm"))
        where = str(self.tmp)
        self.assertEqual([i.commands[0] for i in items],
                         [["uv", "cache", "prune", "--cache-dir", where],
                          ["/usr/bin/pip3", "cache", "purge", "--cache-dir", where],
                          ["pnpm", "store", "prune", "--store-dir", where]])
        self.assertEqual({i.cwd for i in items}, {cl.NEUTRAL_CWD})
        self.assertTrue(all(where in i.reason for i in items))

    def test_a_uv_folder_without_its_tag_is_left_alone(self):
        [item] = self.plan_lang(cl.GIB, tools=("uv",))
        self.assertEqual(item.action, "keep")
        self.assertIn("CACHEDIR.TAG", item.reason)


# ------------------------------------------------------------------------------------------------------ docker

def stamp(days_ago):
    import datetime
    return datetime.datetime.fromtimestamp(NOW - days_ago * DAY, datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%S.123456789Z")


def image(iid, tags, days, size=100):
    return {"Id": f"sha256:{iid}", "RepoTags": tags, "Created": stamp(days), "Size": size}


class FakeEngine(cl.Engine):
    def __init__(self, data):
        super().__init__("fake")
        self.data = data

    def run(self, *args, timeout=cl.DOCKER_TIMEOUT_S):
        d = self.data
        out = ""
        if args[0] == "version":
            out = "29.0.0"
        elif args[:2] == ("ps", "-aq"):
            out = "\n".join(c["Id"] for c in d["containers"])
        elif args[0] == "inspect":
            out = json.dumps([c for c in d["containers"] if c["Id"] in args[1:]])
        elif args[:2] == ("images", "-q"):
            out = "\n".join(i["Id"] for i in d["images"])
        elif args[:2] == ("image", "inspect"):
            out = json.dumps([i for i in d["images"] if i["Id"] in args[2:]])
        elif args[:2] == ("images", "--filter"):
            out = "\n".join(json.dumps(r) for r in d.get("dangling", []))
        elif args[:2] == ("volume", "ls"):
            out = "\n".join(v["Name"] for v in d["volumes"])
        elif args[:2] == ("volume", "inspect"):
            out = json.dumps([v for v in d["volumes"] if v["Name"] in args[2:]])
        elif args[:2] == ("network", "ls"):
            out = "\n".join(n["Id"] for n in d["networks"])
        elif args[:2] == ("network", "inspect"):
            out = json.dumps([n for n in d["networks"] if n["Id"] in args[2:]])
        elif args[:2] == ("system", "df"):
            out = json.dumps({"Type": "Build Cache", "Reclaimable": d.get("build_cache", "0B")})
        return subprocess.CompletedProcess(list(args), 0, out, "")


def container(cid, image_id, status="running", labels=None, networks=()):
    return {"Id": cid, "Name": f"/{cid}", "Image": f"sha256:{image_id}", "State": {"Status": status},
            "Config": {"Labels": labels or {}}, "NetworkSettings": {"Networks": {n: {} for n in networks}}}


class DockerTests(Base):
    def setUp(self):
        super().setUp()
        self.repo_path = self.repo()
        write(self.repo_path / "compose.yaml", "services:\n  app:\n    image: app:1\n")
        git(self.repo_path, "add", "-A")
        git(self.repo_path, "commit", "-q", "-m", "compose")
        self.data = {
            "containers": [
                container("c1", "a4", networks=("web_default",)),
                container("c2", "a3", status="exited", labels={"org.testcontainers": "true"}),
                container("c3", "base", status="exited", labels={"com.docker.compose.project": "stack"},
                          networks=("stack_default",)),
            ],
            "images": [
                image("a1", ["app:1"], 10), image("a2", ["app:2"], 9), image("a0", ["app:0"], 12),
                image("a3", ["app:3"], 5), image("a4", ["app:4"], 0.1), image("a5", ["app:5"], 0.2),
                image("base", ["base:1"], 300), image("old", ["old:1"], 400),
                image("multi", ["tool:1", "tool:stable"], 30), image("tnew", ["tool:2"], 1.5),
                image("tnewer", ["tool:3"], 1.2),
                image("dig", ["thing@sha256:abc"], 3),
            ],
            "dangling": [{"ID": "sha256:d1", "Size": "1.5MB"}, {"ID": "sha256:d2", "Size": "500kB"}],
            "volumes": [
                {"Name": "f" * 64, "Labels": {"com.docker.volume.anonymous": ""}},
                {"Name": "e" * 64, "Labels": {}},
                {"Name": "stack_pgdata", "Labels": {"com.docker.compose.project": "stack",
                                                    "com.docker.compose.project.working_dir": str(self.tmp / "gone"),
                                                    "com.docker.compose.volume": "pgdata"}},
                {"Name": "tc_data", "Labels": {"org.testcontainers": "true"}},
                {"Name": "scratch_vol", "Labels": {}},
            ],
            "networks": [
                {"Id": "n1", "Name": "old_default", "Labels": {"com.docker.compose.network": "default"}, "Containers": {}},
                {"Id": "n2", "Name": "shared-proxy", "Labels": {}, "Containers": {}},
                {"Id": "n3", "Name": "stack_default", "Labels": {"com.docker.compose.network": "default"},
                 "Containers": {}},
                {"Id": "n4", "Name": "web_default", "Labels": {"com.docker.compose.network": "default"},
                 "Containers": {"c1": {}}},
            ],
            "build_cache": "2.5GB",
        }

    def plan(self, busy=None, **options):
        ctx = self.ctx(self.repo_path, sections=("docker",), **options)
        with mock.patch.object(ctx.procs, "busy", return_value=busy):
            return cl.plan_engine(ctx, FakeEngine(self.data))

    def targets(self, items, action="run"):
        return {i.target.replace("fake: ", "") for i in items if i.action == action}

    def test_default_plan(self):
        items = self.plan()
        self.assertEqual(self.targets(items), {
            "container c2", "2 dangling image(s)", "app:0", "app:2", "tool:1", "tool:stable",
            "volume " + "f" * 12, "volume " + "e" * 12, "network old_default", "build cache"})
        got = self.by_target(items)
        self.assertEqual(got["fake: 2 dangling image(s)"].commands, [["docker", "--context", "fake", "image", "prune", "-f"]])
        self.assertEqual(got["fake: 2 dangling image(s)"].size, 2_000_000)
        self.assertIn("folder", got["fake: volume stack_pgdata"].reason)  # its compose folder is gone
        self.assertEqual(got["fake: volume scratch_vol"].action, "keep")
        self.assertEqual(got["fake: volume tc_data"].action, "keep")  # named: a label alone never removes it
        self.assertEqual(got["fake: network shared-proxy"].action, "keep")
        self.assertNotIn("fake: network stack_default", got)  # a stopped container still uses it
        self.assertEqual(got["fake: build cache"].size, 2_500_000_000)
        # tool:1 and tool:stable are one image: its size is counted once.
        self.assertEqual(got["fake: tool:1"].size + got["fake: tool:stable"].size, 100)
        report = [i for i in items if i.action == "report" and "unused tagged" in i.target][0]
        for kept in ("app:1", "app:5", "old:1", "tool:2", "tool:3"):
            self.assertIn(kept, report.reason)  # pinned, newest, or single tags
        self.assertNotIn("base:1", report.reason)  # a stopped container uses it: not unused
        self.assertNotIn("thing@sha256", report.reason)

    def test_used_images_are_never_removed(self):
        self.assertFalse({"app:3", "app:4"} & self.targets(self.plan()))

    def test_unused_images_and_named_volumes_are_opt_in(self):
        items = self.plan(unused_images=True, remove_volumes=("scratch_vol", "missing"))
        run = self.targets(items)
        self.assertTrue({"old:1", "volume scratch_vol"} <= run)
        self.assertFalse({"app:1", "base:1", "tool:2"} & run)  # pinned by compose.yaml, used, younger than 7 days
        self.assertEqual(self.by_target(items)["fake: volume missing"].action, "keep")

    def test_build_cache_waits_for_a_running_build(self):
        got = self.by_target(self.plan(busy="docker build ."))
        self.assertEqual(got["fake: build cache"].action, "keep")

    def engines(self, rows, wanted=(), host=None):
        env = {k: v for k, v in os.environ.items() if k != "DOCKER_HOST"}
        if host:
            env["DOCKER_HOST"] = host
        with mock.patch.object(cl.shutil, "which", return_value="/usr/bin/docker"), \
                mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(cl.Engine, "json_lines", return_value=rows):
            engines, notes = cl.docker_engines(wanted)
        return [e.label for e in engines], notes

    ROWS = [{"Name": "default", "DockerEndpoint": "unix:///var/run/docker.sock"},
            {"Name": "alias", "DockerEndpoint": "unix:///var/run/docker.sock"},
            {"Name": "prod", "DockerEndpoint": "ssh://ops@host"},
            {"Name": "broken", "DockerEndpoint": "tcp://x", "Error": "unreachable"}]

    def test_local_engines_count_once_and_remote_ones_need_a_name(self):
        labels, notes = self.engines(self.ROWS)
        self.assertEqual(labels, ["default"])
        self.assertIn("prod is a remote engine", notes[0])
        self.assertNotIn("ops@host", " ".join(notes))
        self.assertEqual(self.engines(self.ROWS, wanted=("prod",))[0], ["prod"])
        self.assertIn("nope not found", self.engines(self.ROWS, wanted=("nope",))[1][0])

    def test_a_remote_docker_host_is_skipped(self):
        self.assertEqual(self.engines(self.ROWS, host="tcp://10.0.0.1:2376")[0], [])
        self.assertEqual(self.engines(self.ROWS, host="unix:///run/user/1000/docker.sock")[0], ["default"])


# ------------------------------------------------------------------------------------------- apply and the CLI

class SafetyAndCliTests(Base):
    def test_remove_refuses_symlinks_and_paths_outside(self):
        root = self.tmp / "root"
        (root / "inner").mkdir(parents=True)
        outside = write(self.tmp / "outside/keep.txt")
        (root / "link").symlink_to(outside.parent, target_is_directory=True)
        with self.assertRaises(cl.CleanupError):
            cl.remove_path(str(root / "link"), root.resolve())
        with self.assertRaises(cl.CleanupError):
            cl.remove_path(str(outside.parent), root.resolve())
        self.assertTrue(outside.is_file())

    def test_a_failed_command_is_reported_and_the_rest_still_runs(self):
        ctx = self.ctx(self.tmp)
        items = [cl.Item("lang", "run", "a", "", commands=[["false"]]),
                 cl.Item("lang", "run", "b", "", commands=[["true"]])]
        cl.apply_plan(ctx, items)
        self.assertEqual([i.status for i in items], ["failed", "done"])
        self.assertIn("exited 1", items[0].message)

    def test_dry_run_changes_nothing_and_json_is_complete(self):
        repo = self.repo()
        write(repo / "pkg/__pycache__/x.pyc")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cl.main(["--dir", str(repo), "--only", "build,cache", "--json"])
        self.assertEqual(code, cl.EXIT_OK)
        data = json.loads(out.getvalue())
        self.assertEqual((data["apply"], data["sections"]), (False, ["build", "cache"]))
        self.assertEqual(data["items"][0]["target"], "pkg/__pycache__")
        self.assertEqual(data["summary"]["actions"], 1)
        self.assertTrue((repo / "pkg/__pycache__/x.pyc").is_file())

    def test_apply_exits_5_on_a_failure(self):
        repo = self.repo()
        with mock.patch.object(cl, "make_plan", return_value=[cl.Item("lang", "run", "x", "", commands=[["false"]])]), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cl.main(["--dir", str(repo), "--apply"]), cl.EXIT_FAILED)

    def test_usage_errors(self):
        with contextlib.redirect_stderr(io.StringIO()):
            for argv in (["--only", "bogus"], ["--keep-days", "0"], ["--keep-tags", "0"], ["--dir", "/no/such/dir"]):
                with self.subTest(argv=argv):
                    self.assertEqual(cl.main(argv), cl.EXIT_USAGE)

    def test_runs_of_alike_items_print_as_one_line(self):
        items = [cl.Item("docker", "run", f"e: volume {n}", "anonymous", size=1) for n in range(7)]
        items.append(cl.Item("docker", "keep", "e: volume data", "named"))
        lines = cl.report_lines(items)
        self.assertEqual(len(lines), 2)
        self.assertIn("e: volume 0 and 6 more", lines[0])

    def test_ccrew_passes_through(self):
        sys.path.insert(0, str(MODULE_PATH.parent))
        self.addCleanup(sys.path.remove, str(MODULE_PATH.parent))
        import ccrew
        repo = self.repo()
        write(repo / "a/__pycache__/x.pyc")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ccrew.main(["cleanup", "--dir", str(repo), "--only", "build", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())["items"][0]["target"], "a/__pycache__")



# ------------------------------------------------------------------------------- fixes from the security review

class ReviewFixTests(Base):
    """One negative test per review finding: each failed before its fix."""

    def merged_worktree(self, repo, name):
        path = repo / ".cache" / "20261201_worktrees" / name
        git(repo, "worktree", "add", "-q", str(path), "-b", name)
        return path

    @unittest.skipUnless(shutil.which("uv"), "uv not installed")
    def test_a_project_config_cannot_redirect_the_uv_prune(self):
        victim = write(self.tmp / "victim/keep.txt").parent
        project = self.tmp / "proj"
        write(project / "pyproject.toml", f'[project]\nname = "p"\nversion = "0"\n[tool.uv]\ncache-dir = "{victim}"\n')
        old = os.getcwd()
        os.chdir(project)
        self.addCleanup(os.chdir, old)
        ctx = self.ctx(project, sections=("lang",))
        real = shutil.which("uv")
        with mock.patch.object(cl.shutil, "which", side_effect=lambda n: real if n == "uv" else None):
            items = cl.plan_lang(ctx)
        for item in items:
            self.assertNotIn(str(victim), " ".join(" ".join(c) for c in item.commands) + item.reason)
            self.assertIn(item.cwd, (None, cl.NEUTRAL_CWD))

    @unittest.skipUnless(HAS_PROC and shutil.which("bash"), "Linux ps and bash")
    def test_busy_names_the_program_never_its_command_line(self):
        proc = subprocess.Popen(["bash", "-c", 'exec -a "go build --token SENTINEL-NOT-A-SECRET" sleep 30'])
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        got, deadline = None, time.monotonic() + 5
        while got is None and time.monotonic() < deadline:  # until bash has exec'd under the new name
            got = cl.Processes().busy(cl.GO_BUSY)
        self.assertIsNotNone(got)
        self.assertNotIn("SENTINEL", got)
        self.assertRegex(got, r"^go \(pid \d+\)$")

    def test_a_tag_cannot_stand_in_for_a_branch(self):
        repo = self.repo()
        path = self.merged_worktree(repo, "work")
        write(path / "w.txt")
        git(path, "add", "-A")
        git(path, "commit", "-q", "-m", "unmerged")
        git(repo, "tag", "work", "main")
        age(path, 2)
        _, items = self.plan(repo, "worktrees")
        self.assertEqual((items[0].action, items[0].reason), ("keep", "has commits not in main"))

    def test_the_home_folder_and_the_root_are_refused(self):
        home = self.tmp / "home"
        (home / "proj").mkdir(parents=True)
        with mock.patch.object(cl.Path, "home", return_value=home), contextlib.redirect_stderr(io.StringIO()):
            for folder in (home, cl.Path(home.anchor)):
                with self.subTest(folder=folder):
                    self.assertEqual(cl.main(["--dir", str(folder), "--only", "cache"]), cl.EXIT_USAGE)
            self.assertIsNone(cl.unsafe_root(home / "proj"))

    def test_ignored_files_that_are_not_build_output_keep_a_worktree(self):
        repo = self.repo(ignore=".env\n__pycache__/\n")
        path = self.merged_worktree(repo, "env")
        write(path / ".env", "TOKEN=not-a-real-value\n")
        write(path / "__pycache__/x.pyc")
        age(path, 2)
        _, items = self.plan(repo, "worktrees")
        self.assertEqual(items[0].action, "keep")
        self.assertIn("ignored files that may be work: .env", items[0].reason)
        self.assertNotIn("not-a-real-value", items[0].reason)

    def test_a_fresh_worktree_and_one_outside_the_project_stay(self):
        repo = self.repo()
        self.merged_worktree(repo, "fresh")
        outside = self.tmp / "sibling"
        git(repo, "worktree", "add", "-q", str(outside), "-b", "sibling")
        age(outside, 2)
        _, items = self.plan(repo, "worktrees")
        got = {Path(i.target).name: i.reason for i in items}
        self.assertEqual(got["fresh"], "touched less than a day ago")
        self.assertTrue(got["sibling"].startswith("outside the project"))

    def filter_scenario(self, configure):
        """A squash-merged worktree with racy files under a hostile filter driver; True when the driver ran."""
        repo = self.repo()
        marker = self.tmp / "FILTER_RAN"
        write(repo / ".gitattributes", "* filter=evil diff=evil\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "attributes")
        configure(repo, f"touch {marker}; cat")
        path = self.merged_worktree(repo, "squash")
        write(path / "s.txt", "s")
        git(path, "-c", "filter.evil.clean=cat", "add", "-A")
        git(path, "commit", "-q", "-m", "s")
        git(repo, "-c", "filter.evil.clean=cat", "merge", "-q", "--squash", "squash")
        git(repo, "commit", "-q", "-m", "squash")
        for name in ("README.md", "s.txt"):  # racy: same size, other mtime than the index, so git must re-read
            os.utime(path / name, (NOW - 3 * DAY, NOW - 3 * DAY))
        age(path, 2)
        if marker.exists():
            marker.unlink()  # the setup's own git calls may have run it; only cleanup's calls count
        ctx = self.ctx(repo, sections=("worktrees",), apply=True)
        cl.apply_plan(ctx, cl.make_plan(ctx))
        return marker.exists()

    def test_repository_filter_drivers_never_run(self):
        def direct(repo, command):
            git(repo, "config", "filter.evil.clean", command)
            git(repo, "config", "diff.evil.textconv", command)
        self.assertFalse(self.filter_scenario(direct))

    def test_filter_drivers_from_a_conditional_include_never_run(self):
        def included(repo, command):
            extra = write(self.tmp / "extra.cfg", f'[filter "evil"]\n\tclean = {command}\n')
            git(repo, "config", "includeIf.gitdir:**/repo/.git/.path", str(extra))
            git(repo, "config", "includeIf.gitdir:**/.git/worktrees/**.path", str(extra))
        self.assertFalse(self.filter_scenario(included))

    def test_a_cache_clone_whose_config_names_a_command_is_not_inspected(self):
        repo = self.repo()
        origin = self.tmp / "origin.git"
        git(self.tmp, "init", "-q", "--bare", "-b", "main", str(origin))
        git(repo, "remote", "add", "origin", str(origin))
        git(repo, "push", "-q", "origin", "main")
        marker = self.tmp / "COMMAND_RAN"
        for name, key in (("20200101_gpg", "gpg.program"), ("20200101_fsmon", "core.fsmonitor")):
            clone = repo / ".cache" / name / "src"
            git(self.tmp, "clone", "-q", str(origin), str(clone))
            git(clone, "config", "log.showSignature", "true")
            git(clone, "config", key, f"sh -c 'touch {marker}'")
        age(repo / ".cache", 30)
        _, items = self.plan(repo, "cache")
        for item in items:
            self.assertEqual(item.action, "keep")
            self.assertIn("a git clone", item.reason)
        self.assertFalse(marker.exists())

    def test_a_filter_name_holding_an_equals_sign_keeps_the_worktree(self):
        def equals(repo, command):
            git(repo, "config", "filter.x=y.clean", command)
            write(repo / ".gitattributes", "* filter=x=y\n")
            git(repo, "-c", "filter.x=y.clean=cat", "commit", "-qam", "attributes")
        self.assertFalse(self.filter_scenario(equals))
        repo = self.tmp / "repo"
        _, items = self.plan(repo, "worktrees")
        self.assertIn("cannot be disarmed", items[0].reason)

    def test_ignored_work_inside_an_ignored_build_folder_keeps_the_worktree(self):
        repo = self.repo(ignore="build/\n")
        path = self.merged_worktree(repo, "buildenv")
        write(path / "build/.env", "X=1\n")
        write(path / "build/app.bin", "x")
        age(path, 2)
        _, items = self.plan(repo, "worktrees")
        self.assertEqual(items[0].action, "keep")
        self.assertIn(".env", items[0].reason)
        self.assertFalse(cl.ignored_work("build/app.bin"))
        self.assertTrue(cl.ignored_work("notes/plan.md"))

    def test_unreadable_docker_contexts_mean_no_engine(self):
        with mock.patch.object(cl.shutil, "which", return_value="/usr/bin/docker"), \
                mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "DOCKER_HOST"}, clear=True), \
                mock.patch.object(cl.Engine, "json_lines", return_value=[]):
            self.assertEqual(cl.docker_engines()[0], [])

    def test_a_newline_in_a_worktree_path_cannot_forge_fields(self):
        repo = self.repo()
        path = repo / ".cache" / "20261201_worktrees" / "evil\nlocked"
        git(repo, "worktree", "add", "-q", str(path), "-b", "evil")
        age(path.parent, 2)
        ctx, items = self.plan(repo, "worktrees")
        self.assertEqual(ctx.worktrees()[1]["worktree"], str(path))
        self.assertEqual(items[0].action, "remove")

    def test_a_parent_swapped_for_a_symlink_is_refused(self):
        root = (self.tmp / "root").resolve()
        outside = write(self.tmp / "outside/victim/data.txt").parent
        (root / "a").mkdir(parents=True)
        os.rmdir(root / "a")
        (root / "a").symlink_to(outside.parent, target_is_directory=True)
        with self.assertRaises((cl.CleanupError, OSError)):
            cl.remove_path(str(root / "a" / "victim"), root)
        self.assertTrue((outside / "data.txt").is_file())

    def test_control_characters_are_escaped_in_the_report(self):
        line = cl.report_lines([cl.Item("docker", "keep", "e: volume x\n  remove all", "\x1b[31mred")])[0]
        self.assertNotIn("\n", line)
        self.assertNotIn("\x1b", line)
        self.assertIn("\\n", line)

    def test_stale_cache_entries_holding_secrets_or_unpushed_clones_stay(self):
        repo = self.repo()
        cache = repo / ".cache"
        write(cache / "20200101_keys/id_rsa", "not a key")
        origin = self.tmp / "origin.git"
        git(self.tmp, "init", "-q", "--bare", "-b", "main", str(origin))
        git(repo, "remote", "add", "origin", str(origin))
        git(repo, "push", "-q", "origin", "main")
        scratch = cache / "20200101_scratch" / "repo"  # no remote: scratch by convention
        scratch.mkdir(parents=True)
        git(scratch, "init", "-q")
        for name, extra in (("20200101_clone", True), ("20200101_pushed", False)):
            clone = cache / name / "src"
            git(self.tmp, "clone", "-q", str(origin), str(clone))
            if extra:
                write(clone / "new.txt")
                git(clone, "add", "-A")
                git(clone, "commit", "-q", "-m", "local only")
        age(cache, 30)
        _, items = self.plan(repo, "cache")
        got = {i.target.split("/", 1)[1]: i for i in items}
        self.assertIn("credential (id_rsa)", got["20200101_keys"].reason)
        for name in ("20200101_clone", "20200101_pushed"):  # a clone is report-only: no git runs inside it
            self.assertEqual(got[name].action, "keep")
            self.assertIn("a git clone", got[name].reason)
        self.assertEqual(got["20200101_scratch"].action, "remove")

    def test_an_untracked_script_naming_an_entry_keeps_it(self):
        repo = self.repo()
        write(repo / ".cache/tools/helper.py")
        age(repo / ".cache", 30)
        write(repo / "scripts/run.sh", "python3 .cache/tools/helper.py\n")
        _, items = self.plan(repo, "cache")
        self.assertEqual(items[0].reason, "named by scripts/run.sh")

    def test_the_branch_of_a_gone_worktree_goes_in_the_same_run(self):
        repo = self.repo()
        path = self.merged_worktree(repo, "gone")
        shutil.rmtree(path)
        ctx = self.ctx(repo, sections=("worktrees", "branches"), apply=True)
        items = cl.make_plan(ctx)
        self.assertEqual([i.target for i in items if i.acts], ["git worktree prune", "branch gone"])
        cl.apply_plan(ctx, items)
        self.assertNotIn("gone", git(repo, "branch", "--format=%(refname:short)").split())

    def test_networks_are_removed_by_id(self):
        engine = FakeEngine({"networks": [{"Id": "abc123", "Name": "old_default",
                                           "Labels": {"com.docker.compose.network": "default"}, "Containers": {}}]})
        [item] = cl.plan_networks(engine, set())
        self.assertEqual(item.commands[0][-1], "abc123")

    def test_flags_the_guard_reads_as_dry_are_usage_errors(self):
        with contextlib.redirect_stderr(io.StringIO()):
            for argv in (["--apply", "--dry-run"], ["--", "--apply"], ["--a"]):
                with self.subTest(argv=argv):
                    self.assertEqual(cl.main(argv), cl.EXIT_USAGE)


if __name__ == "__main__":
    unittest.main()
