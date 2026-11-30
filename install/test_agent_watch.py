"""Tests for guard/agent_watch.py: the orchestrator's watchdog for its subagents.

Run: cd install && python3 -m unittest test_agent_watch

Each test builds a fake config directory (CLAUDE_CONFIG_DIR) and state directory (CLAUDE_CREW_CACHE) under
.cache/test-agent-watch; the real ~/.claude is never read. Python 3.8+, standard library only.
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

MODULE_PATH = Path(__file__).resolve().parent / "guard" / "agent_watch.py"
SCRATCH = Path(__file__).resolve().parent.parent / ".cache" / "test-agent-watch"
SPEC = importlib.util.spec_from_file_location("agent_watch", MODULE_PATH)
aw = importlib.util.module_from_spec(SPEC)
sys.modules["agent_watch"] = aw
SPEC.loader.exec_module(aw)

SID = "11111111-2222-4333-8444-555555555555"
HAS_PROC = Path("/proc/self/stat").exists()


def tool_use(uid, name="Bash", **data):
    return {"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": uid, "name": name, "input": data or {"command": "ls"}}]}}


def tool_result(uid, error=False, text="done"):
    return {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": uid, "is_error": error, "content": text}]}}


class Base(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(dir=SCRATCH)).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.config, self.cache = self.tmp / "config", self.tmp / "cache"
        self.subagents = self.config / "projects" / "-work-p" / SID / "subagents"
        self.subagents.mkdir(parents=True)
        env = {"CLAUDE_CONFIG_DIR": str(self.config), "CLAUDE_CREW_CACHE": str(self.cache),
               "CLAUDE_CODE_SESSION_ID": SID}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.now = time.time()

    def agent(self, agent_id, rows=(), idle_min=0.0, description="do a thing", **meta):
        meta = dict({"agentType": "backend-engineer", "description": description}, **meta)
        (self.subagents / f"agent-{agent_id}.meta.json").write_text(json.dumps(meta))
        path = self.subagents / f"agent-{agent_id}.jsonl"
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        stamp = self.now - idle_min * 60
        os.utime(path, (stamp, stamp))
        return path

    def states(self, stall=15):
        return {s.id: s for s in aw.agent_states(self.config, SID, stall, now=self.now)}

    def run_cli(self, *argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(sys, "stdin", io.StringIO(stdin)):
            code = aw.main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()


class Verdicts(Base):
    def test_finished_and_user_stopped_agents_are_never_suspect(self):
        self.agent("a1", idle_min=600, finished=True)
        self.agent("a2", idle_min=600, stoppedByUser=True)
        states = self.states()
        self.assertTrue(states["a1"].finished and states["a2"].finished)
        self.assertEqual(aw.suspects(list(states.values())), [])

    def test_stall_boundary_is_inclusive_at_fifteen_minutes(self):
        self.agent("fresh", [tool_use("u1")], idle_min=14.9)
        self.agent("stale", [tool_use("u1")], idle_min=15.0)
        states = self.states()
        self.assertEqual((states["fresh"].verdict, states["stale"].verdict), ("ok", "stalled"))
        self.assertIn("still waiting on Bash: ls", states["stale"].reasons[0])

    def test_custom_threshold(self):
        self.agent("a", idle_min=6)
        self.assertEqual(self.states(stall=5)["a"].verdict, "stalled")
        self.assertEqual(self.states(stall=7)["a"].verdict, "ok")

    def test_pending_tool_is_the_last_call_without_a_result(self):
        self.agent("a", [tool_use("u1", command="make test"), tool_result("u1"), tool_use("u2", command="sleep 9999")])
        state = self.states()["a"]
        self.assertEqual((state.last_tool, state.pending_tool), ("Bash: sleep 9999", "Bash: sleep 9999"))
        self.agent("b", [tool_use("u1"), tool_result("u1")])
        self.assertEqual(self.states()["b"].pending_tool, "")

    def test_api_error_is_erroring(self):
        self.agent("a", [{"type": "assistant", "isApiErrorMessage": True,
                          "message": {"content": [{"type": "text", "text": "API Error: 529 overloaded"}]}}])
        state = self.states()["a"]
        self.assertEqual(state.verdict, "erroring")
        self.assertIn("529", state.last_error)

    def test_a_later_good_turn_clears_an_api_error(self):
        self.agent("a", [{"type": "assistant", "isApiErrorMessage": True, "message": {"content": []}},
                         tool_use("u1"), tool_result("u1")])
        self.assertEqual(self.states()["a"].verdict, "ok")

    def test_five_failed_tool_results_in_a_row_is_erroring_four_is_not(self):
        rows = []
        for n in range(5):
            rows += [tool_use(f"u{n}", command=f"pytest -k t{n}"), tool_result(f"u{n}", error=True, text=f"fail {n}")]
        self.agent("five", rows)
        self.agent("four", rows[:8] + [tool_use("ok", command="ls"), tool_result("ok")])
        states = self.states()
        self.assertEqual(states["five"].verdict, "erroring")
        self.assertEqual(states["five"].last_error, "fail 4")
        self.assertEqual(states["four"].verdict, "ok")

    def test_four_identical_calls_is_looping_three_or_varied_is_not(self):
        same = []
        for n in range(4):
            same += [tool_use(f"u{n}", command="git status"), tool_result(f"u{n}")]
        self.agent("loop", same)
        self.agent("three", same[:6])
        varied = []
        for n in range(4):
            varied += [tool_use(f"u{n}", command=f"git status {n}"), tool_result(f"u{n}")]
        self.agent("varied", varied)
        states = self.states()
        self.assertEqual([states[k].verdict for k in ("loop", "three", "varied")], ["looping", "ok", "ok"])

    def test_stalled_wins_over_other_reasons_and_lists_them_all(self):
        rows = []
        for n in range(4):
            rows += [tool_use(f"u{n}", command="git status"), tool_result(f"u{n}")]
        self.agent("a", rows, idle_min=30)
        state = self.states()["a"]
        self.assertEqual(state.verdict, "stalled")
        self.assertEqual(len(state.reasons), 2)

    def test_only_the_tail_is_read_and_a_cut_first_line_is_skipped(self):
        filler = [{"type": "user", "message": {"content": "x" * 1000}} for _ in range(400)]
        rows = filler + [tool_use("u1", command="echo ünïcode ✓"), tool_result("u1")]
        self.agent("big", rows)
        with mock.patch.object(aw, "TAIL_BYTES", 4096):
            self.assertEqual(self.states()["big"].last_tool, "Bash: echo ünïcode ✓")

    def test_broken_lines_and_odd_shapes_are_data_not_errors(self):
        path = self.agent("a")
        path.write_bytes(b'{"type":"assistant","message":{"content":"text"}}\nnot json\n[1,2]\n\xff\xfe\n'
                         b'{"type":"user","message":{"content":[{"type":"tool_result"}]}}\n')
        os.utime(path, (self.now, self.now))
        self.assertEqual(self.states()["a"].verdict, "ok")

    def test_long_commands_are_shortened(self):
        self.agent("a", [tool_use("u1", command="echo " + "y" * 500)])
        self.assertEqual(len(self.states()["a"].last_tool), aw.SUMMARY_CHARS)

    def test_missing_transcript_uses_the_meta_file_time(self):
        (self.subagents / "agent-x.meta.json").write_text(json.dumps({"description": "new"}))
        self.assertEqual(self.states()["x"].verdict, "ok")

    def test_no_subagents_folder_means_no_agents(self):
        self.assertEqual(aw.agent_states(self.config, "99999999-0000-4000-8000-000000000000", 15), [])


class Ack(Base):
    def test_ack_hides_a_suspect_until_it_writes_again(self):
        path = self.agent("a", idle_min=20)
        self.assertEqual(self.run_cli("ack", "a")[0], 0)
        self.assertEqual(aw.suspects(list(self.states().values())), [])
        stamp = self.now - 16 * 60  # new output, then silent again
        os.utime(path, (stamp, stamp))
        self.assertEqual([s.id for s in aw.suspects(list(self.states().values()))], ["a"])

    def test_ack_all_and_usage_errors(self):
        self.agent("a", idle_min=20)
        self.agent("b", idle_min=30)
        self.agent("c")
        code, out, _ = self.run_cli("ack", "--all")
        self.assertEqual(code, 0)
        self.assertIn("a, b", out)
        self.assertEqual(aw.suspects(list(self.states().values())), [])
        self.assertEqual(self.run_cli("ack")[0], 2)
        self.assertEqual(self.run_cli("ack", "a", "--all")[0], 2)
        code, _, err = self.run_cli("ack", "nope")
        self.assertEqual(code, 2)
        self.assertIn("nope", err)

    def test_a_corrupt_ack_file_is_ignored(self):
        self.agent("a", idle_min=20)
        self.cache.joinpath("agent-watch").mkdir(parents=True)
        self.cache.joinpath("agent-watch", f"{SID}.acks.json").write_text("{broken")
        self.assertEqual(len(aw.suspects(list(self.states().values()))), 1)


class Commands(Base):
    def test_status_exit_codes_text_and_json(self):
        self.agent("ok1")
        self.assertEqual(self.run_cli("status")[0], 0)
        self.agent("bad", [tool_use("u1", command="sleep 9999")], idle_min=40, description="run the suite")
        code, out, _ = self.run_cli("status")
        self.assertEqual(code, 3)
        self.assertIn('bad [stalled]', out)
        self.assertIn('"run the suite"', out)
        self.assertIn("ack <id>", out)
        code, out, _ = self.run_cli("status", "--json")
        data = json.loads(out)
        self.assertEqual({a["id"]: a["verdict"] for a in data["agents"]}, {"ok1": "ok", "bad": "stalled"})

    def test_invalid_or_missing_session_is_a_usage_error(self):
        self.assertEqual(self.run_cli("status", "--session", "../x")[0], 2)
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": ""}):
            self.assertEqual(self.run_cli("status")[0], 2)

    def test_nonpositive_numbers_are_rejected(self):
        for argv in (("status", "--stall-min", "0"), ("wait", "--poll-s", "-1"), ("wait", "--grace-s", "0")):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                self.run_cli(*argv)

    def test_wait_reports_a_suspect_and_releases_the_lock(self):
        self.agent("bad", idle_min=20)
        code, out, _ = self.run_cli("wait", "--poll-s", "0.01", "--grace-s", "0.01")
        self.assertEqual(code, 3)
        self.assertIn("crew-watch: 1 suspect agent(s)", out)
        self.assertIsNone(aw.watcher_alive(SID))

    def test_wait_exits_quietly_when_nothing_runs_after_the_grace(self):
        self.agent("done", finished=True)
        start = time.monotonic()
        code, out, _ = self.run_cli("wait", "--poll-s", "0.02", "--grace-s", "0.1")
        self.assertEqual(code, 0)
        self.assertGreaterEqual(time.monotonic() - start, 0.1)
        self.assertIn("no running agents", out)

    def test_wait_sees_an_agent_that_goes_silent(self):
        path = self.agent("a")
        calls = {"n": 0}
        real = aw.agent_states

        def aging(config, sid, stall, now=None):
            calls["n"] += 1
            if calls["n"] == 3:
                old = time.time() - 20 * 60
                os.utime(path, (old, old))
            return real(config, sid, stall, now)

        with mock.patch.object(aw, "agent_states", aging):
            code, out, _ = self.run_cli("wait", "--poll-s", "0.01", "--grace-s", "0.01")
        self.assertEqual((code, calls["n"]), (3, 3))

    @unittest.skipUnless(HAS_PROC, "needs /proc")
    def test_one_watcher_per_session_and_a_reused_pid_is_not_a_watcher(self):
        other = subprocess.Popen(["sleep", "30"])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        folder = self.cache / "agent-watch"
        folder.mkdir(parents=True)
        pidfile = folder / f"{SID}.pid"
        pidfile.write_text(json.dumps({"pid": other.pid, "start": aw._start_time(other.pid)}))
        self.agent("bad", idle_min=20)
        code, out, _ = self.run_cli("wait", "--poll-s", "0.01")
        self.assertEqual(code, 0)
        self.assertIn("already watching", out)
        pidfile.write_text(json.dumps({"pid": other.pid, "start": "1"}))  # recorded start differs: reused pid
        self.assertIsNone(aw.watcher_alive(SID))
        self.assertEqual(self.run_cli("wait", "--poll-s", "0.01")[0], 3)


class Hook(Base):
    def event(self, tool="Agent", sid=SID):
        return json.dumps({"session_id": sid, "tool_name": tool, "hook_event_name": "PostToolUse"})

    def test_reminds_once_agents_run_in_the_background_without_a_watcher(self):
        self.agent("a")
        code, out, _ = self.run_cli("hook", stdin=self.event())
        self.assertEqual(code, 0)
        data = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(data["hookEventName"], "PostToolUse")
        self.assertIn(f"agent_watch.py\" wait --session {SID}", data["additionalContext"])
        self.assertIn("run_in_background", data["additionalContext"])
        self.assertEqual(json.loads(self.run_cli("hook", stdin=self.event(tool="Task"))[1])["hookSpecificOutput"]
                         ["hookEventName"], "PostToolUse")

    def test_silent_for_other_tools_finished_agents_a_live_watcher_and_bad_input(self):
        self.agent("done", finished=True)
        self.assertEqual(self.run_cli("hook", stdin=self.event())[1], "")
        self.agent("a")
        self.assertEqual(self.run_cli("hook", stdin=self.event(tool="Bash"))[1], "")
        self.assertEqual(self.run_cli("hook", stdin=self.event(sid="../../x"))[1], "")
        for junk in ("", "not json", "[]", '{"tool_name": 5}'):
            with self.subTest(junk=junk):
                self.assertEqual(self.run_cli("hook", stdin=junk), (0, "", ""))
        self.assertTrue(aw.claim_watcher(SID))
        self.addCleanup(aw.release_watcher, SID)
        self.assertEqual(self.run_cli("hook", stdin=self.event())[1], "")

    def test_the_hook_runs_as_a_real_process(self):
        self.agent("a")
        out = subprocess.run([sys.executable, "-I", str(MODULE_PATH), "hook"], input=self.event(),
                             capture_output=True, text=True, timeout=30, env=dict(os.environ))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("crew-watch", json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
