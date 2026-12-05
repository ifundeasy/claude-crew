"""Tests for crew-guard's rule on kill: `kill -0` is a read, and a stop signal sent to the session's own processes
is a read; every other kill stays a change.

Run: python3 -m unittest discover -s install -p 'test_own_processes.py'

The process table is always a fake (a dict pid -> (ppid, pgid, command)) except in the two tests that read this
machine's real table. Every row runs as its own subTest. Python 3.8+, standard library only.
"""
import json
import os
import subprocess
import unittest
import unittest.mock

import test_guard as base

guard = base.guard

CONFIG = "/home/u/.claude"
SHELL = f"/usr/bin/zsh -c source {CONFIG}/shell-snapshots/snapshot-zsh-1.sh && eval 'sleep 100'"
BASH_SHELL = f"/bin/bash -c source {CONFIG}/shell-snapshots/snapshot-bash-2.sh && eval 'x'"
HOME_ENV = {"HOME": "/home/u"}
RUNNER, HOOK = 200, 210


def table(config=CONFIG):
    """init, a user's terminal shell, the runner (Claude Code) with the hook below it, three Bash-tool shells with
    their commands, MCP servers, an interactive shell, another session, and an orphan. `config` is the Claude config
    folder the shells source their snapshots from."""
    return {pid: (ppid, pgid, command.replace(CONFIG, config)) for pid, (ppid, pgid, command) in _TABLE.items()}


_TABLE = {
        1: (0, 1, "/sbin/init"),
        100: (1, 100, "zsh"),
        200: (100, 200, "claude bg-spare"),
        205: (200, 200, '/bin/sh -c "/usr/bin/python3" -I "/h/crew_guard.py"'),
        210: (205, 200, "/usr/bin/python3 -I /h/crew_guard.py"),
        300: (200, 300, SHELL), 311: (300, 300, "sleep 100"), 312: (311, 300, "sleep 1"),
        320: (200, 320, BASH_SHELL), 321: (320, 777, "node dev.js"),
        700: (200, 700, SHELL), 701: (700, 777, "sleep 3"), 702: (700, 888, "sleep 4"),
        400: (200, 400, "npm exec @playwright/mcp@latest"), 410: (400, 888, "node mcp.js"),
        420: (200, 420, "/bin/sh -c node server.js"), 430: (200, 430, "/bin/bash"),
        500: (100, 500, "claude"), 510: (500, 510, SHELL), 511: (510, 510, "sleep 5"),
        600: (1, 600, "sleep 100"),
}


class ProcessTableCase(unittest.TestCase):
    def setUp(self):
        self.addCleanup(guard._PROCESS_CACHE.clear)
        guard._PROCESS_CACHE.clear()
        patcher = unittest.mock.patch.dict(guard._ENV, HOME_ENV, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def use(self, procs=None, hook=HOOK):
        for patcher in (unittest.mock.patch.object(guard, "read_process_table", return_value=procs or table()),
                        unittest.mock.patch.object(guard, "hook_pid", return_value=hook)):
            patcher.start()
            self.addCleanup(patcher.stop)
        guard._PROCESS_CACHE.clear()

    def classes(self, commands, expected):
        for command in commands:
            with self.subTest(command=command[:90], expected=expected):
                self.assertEqual(guard.classify_bash(command), expected)


# Own processes: a Bash-tool shell that is a direct child of the runner, and everything below it.
STOPPED = [
    "kill 311", "kill 300", "kill 312", "kill 320", "kill 321", "kill 701", "kill -TERM 300 311 312", "kill 311 312 321",
    "kill -15 311", "kill -9 311", "kill -1 311", "kill -2 311", "kill -KILL 311", "kill -INT 311", "kill -HUP 311",
    "kill -SIGTERM 311", "kill -term 311", "kill -SigKill 311", "kill -s TERM 311", "kill -s 9 311", "kill -n 15 311",
    "kill -s SIGINT 311", "kill --signal=INT 311", "kill --signal HUP 311", "kill --signal=15 311",
    "kill -- -300", "kill -TERM -- -300", "kill -9 -- -300 311", "kill -- -777",
    "kill 311 && echo stopped", "kill 311 || true", "kill 311; kill 312", "kill 311 2>/dev/null", "echo a\nkill 311",
    "X=1 kill 311", "bash -c 'kill 311'", "echo $(kill 311)",
    "kill 311 | cat", "(kill 311)", "{ kill 311; }", "if kill 311; then echo ok; fi", "kill 311 312 311 312",
]
# Not the session's own, or not a plain stop: every one stays a change.
NOT_STOPPED = [
    "kill 1", "kill 0", "kill 100", "kill 200", "kill 205", "kill 210", "kill 400", "kill 410", "kill 420",
    "kill 430", "kill 500", "kill 510", "kill 511", "kill 600", "kill 99999", "kill 99999999999999999999",
    "kill 311 400", "kill 400 311", "kill 311 1", "kill -TERM 311 600", "kill 311 312 410", "kill 321 510",
    "kill -- -200", "kill -- -888", "kill -- -1", "kill -- -0", "kill -- -99999", "kill -9 -- 311 -200",
    "kill -- -300 -888", "kill -- -100", "kill -- -400",
    "kill -TERM $pid", "kill $!", "kill -9 $!", 'kill "$pid"', "kill ${pid}", "pid=$(pgrep -x sleep); kill $pid",
    # the shell can pass something other than what the guard resolves: variables are never read for kill
    "pid=311; kill $pid", "pid=311; kill -TERM $pid", "pid=311; kill ${pid}", "pid=311; kill \"$pid\"", "pid=311 && kill $pid",
    "pid=1 && pid=311; kill $pid", "pid=311 || true; kill $pid", "(pid=1); kill $pid", "(pid=311; kill $pid)",
    "pid=311 | cat; kill $pid", "echo x | { pid=1; }; kill $pid", "pid=311; pid=1; kill $pid", "pid=300 kill $pid",
    "kill ${pid:=1}", "kill ${pid:-311}", "kill ${pid=311}", "kill ${pid:=311} ${other:=1}", "pid=311; kill ${pid:=1}",
    "kill $PPID", "kill $$", "kill $RANDOM", "kill $BASHPID", "kill $SECONDS", "kill $LINENO", "kill $UID",
    "kill $((300+11))", "kill $((311))", "kill 3$((5-4))11", "kill $[311]", "kill $(echo 311)", "kill `echo 311`",
    "kill \"311\"", "kill '311'", "kill 3'1'1", 'kill 3"1"1', "kill \\311", "kill 31\\1", "kill $'311'", "kill $'\\x33'11",
    "kill 31{1,2}", "kill {311,312}", "kill {311..312}", "kill 3*", "kill 31?", "kill [3]11", "kill ~", "kill ~+",
    "kill 0311", "kill 00311", "kill 0x137", "kill +311", "kill -+311", "kill 311 -- 312",
    "kill -$sig 311", "kill -s $sig 311", "kill --signal=$sig 311", "s=TERM; kill -$s 311", "kill -${s:=STOP} 311",
    "kill -\"TERM\" 311", "kill -'TERM' 311", "kill -T\"ERM\" 311", "kill -T\\ERM 311", "kill -$((15)) 311",
    "kill -- $((311))", "kill -- -$((300))", "kill -- \"-300\"", "kill -- -3$((0))0",
    "kill -- $pid", "kill -s TERM -- $pid", "kill $(echo -9) 311", "kill \"$a\" 311",
    "kill $(pgrep -x sleep)", "kill `pgrep -x sleep`", "for p in 311; do kill $p; done", "export pid=311; kill $pid",
    "pid=400; kill $pid", "pid=311; pid+=1; kill $pid", "pid=311; kill $pid $other", "kill %1", "kill %%",
    "kill -STOP 311", "kill -CONT 311", "kill -USR1 311", "kill -USR2 311", "kill -QUIT 311", "kill -ABRT 311",
    "kill -s STOP 311", "kill --signal=CONT 311", "kill -n 19 311", "kill -3 311", "kill -6 311", "kill -0x9 311",
    "kill -HUP -USR1 311", "kill -9 -9 311", "kill 311 -9", "kill -TERM -s KILL 311", "kill -s TERM -s KILL 311",
    "kill -TERM", "kill", "kill -s", "kill -s TERM", "kill --signal=", "kill --", "kill -- ",
    "kill 31x", "kill 3 11", "kill 311.0", "kill +311", "kill 0x137", "kill 311,312", "kill 311a", "kill ٣١١", "kill １２３",
    "kill -- 311 abc", "kill -- 311 -", "kill -TERM -300", "kill -TERM -300 311",
    "pkill sleep", "pkill -f sleep", "pkill -TERM sleep", "pkill 311", "pkill -P 300", "killall sleep", "killall -9 node",
    "killall 311", "xkill", "pkill -0 sleep",
    "sudo kill 311", "doas kill 311", "xargs kill", "echo 311 | xargs kill", "echo 311 | xargs -n1 kill -TERM",
    "kill 311; kill 400", "kill 400; kill 311", "kill 311 && kill 1", "kill -0 311; kill 400",
    "env kill 400", "command kill 400", "bash -c 'kill 400'",
]
SIGNAL_ZERO = [
    "kill -0 311", "kill -0 1", "kill -0 0", "kill -0 99999", "kill -0 400 410", "kill -0 311 400", "kill -0 0311",
    "kill -s 0 400", "kill -n 0 400", "kill --signal 0 400", "kill --signal=0 400", "kill -0 -- -1", "kill -0 -- -200",
    "kill -0 -- 400", "kill -s 0 -- 1", "kill -0 311 2>/dev/null", "kill -0 311 2>&1", "kill -0 311 && echo up",
    "kill -0 311 || echo gone", "if kill -0 311; then echo up; fi", "! kill -0 311", "while kill -0 311; do sleep 1; done",
    "until ! kill -0 311; do sleep 1; done", "timeout 600 bash -c 'while kill -0 311; do sleep 1; done'",
    "kill -l", "kill -L", "kill -l 9",
]
NOT_SIGNAL_ZERO = [
    "kill -0", "kill -0 -1", "kill -0 311 -9", "kill -0 -9 311", "kill -s 0", "kill -00 400", "kill -0x0 400",
    "sudo kill -0 311",
    # a target the shell can expand may become an option: `kill -0 $(echo -9 311)` runs `kill -0 -9 311`
    'kill -0 "$pid"', "kill -0 $pid", "kill -0 $!", "kill -0 ${pid}", "kill -0 $(cat pidfile)", "kill -0 `cat pidfile`",
    "kill -0 %1", "kill -0 $(echo -9 311)", 'kill -0 "$a" 311', "kill -0 $a 311", "kill -0 ${a:=-9} 311", "kill -0 $((9))",
    "kill -0 '311'", 'kill -0 "311"', "kill -0 3'1'1", "kill -0 31{1,2}", "kill -0 3*", "kill -$s 1", "s=0; kill -$s 1",
    "s=0; kill -${s:=9} 1", "kill -\"0\" 1", "kill -'0' 1", "kill -0$x 1", "kill -s $s 1", "kill --signal=$s 1",
    "while kill -0 $pid; do sleep 1; done", 'while kill -0 "$pid" 2>/dev/null; do sleep 1; done',
]


class OwnProcessClassTests(ProcessTableCase):
    def test_a_stop_signal_to_the_sessions_own_processes_is_a_read(self):
        self.use()
        self.classes(STOPPED, "read")

    def test_anything_else_stays_a_change(self):
        self.use()
        for command in NOT_STOPPED:
            with self.subTest(command=command[:90]):
                got = guard.classify_bash(command)
                self.assertGreaterEqual(base.SEVERITY.index(got), base.SEVERITY.index("change"), f"{got} is not a change")

    def test_the_change_class_is_exactly_change_for_plain_kill_forms(self):
        self.use()
        self.classes(["kill 400", "kill 311 400", "kill -STOP 311", "kill -TERM $pid", "kill 99999", "kill 1",
                      "pkill sleep", "killall node", "kill -- -200", "pid=400; kill $pid"], "change")

    def test_sudo_and_xargs_keep_their_own_floors(self):
        self.use()
        self.classes(["sudo kill 311", "doas kill 311"], "change")
        self.classes(["xargs kill", "echo 311 | xargs kill"], "change")

    def test_signal_zero_is_a_read_whatever_the_target(self):
        self.use()
        self.classes(SIGNAL_ZERO, "read")

    def test_signal_zero_needs_a_plain_form_and_a_target(self):
        self.use()
        for command in NOT_SIGNAL_ZERO:
            with self.subTest(command=command):
                self.assertNotEqual(guard.classify_bash(command), "read")

    def test_signal_zero_does_not_read_the_process_table(self):
        with unittest.mock.patch.object(guard, "read_process_table", side_effect=AssertionError("table read")):
            guard._PROCESS_CACHE.clear()
            self.classes(["kill -0 311", "kill -s 0 1"], "read")

    def test_a_command_the_lexer_cannot_read_is_still_destroy(self):
        self.use()
        self.classes(["kill 311 'oops", "kill -0 311 \"oops", "kill $(", "kill 311 `oops"], "destroy")

    def test_the_rest_of_the_command_still_counts(self):
        self.use()
        self.classes(["kill 311 && rm -rf x", "kill -0 311; terraform destroy"], "destroy")
        self.assertEqual(guard.classify_bash("kill 311 && git push"), "change")
        self.assertEqual(guard.classify_bash("kill 311 && cat .env"), "secret")


class RunnerAndTreeTests(ProcessTableCase):
    def test_the_hook_directly_under_the_runner(self):
        procs = table()
        procs[210] = (200, 200, "/usr/bin/python3 -I /h/crew_guard.py")
        self.use(procs)
        self.assertEqual(guard.runner_pid(guard.process_snapshot()), 200)
        self.classes(["kill 311"], "read")

    def test_the_hook_below_several_sh_wrappers(self):
        procs = table()
        procs[206] = (205, 200, "/bin/dash -c exec sh -c python3")
        procs[210] = (206, 200, "/usr/bin/python3 -I /h/crew_guard.py")
        self.use(procs)
        self.assertEqual(guard.runner_pid(guard.process_snapshot()), 200)
        self.classes(["kill 311", "kill 700"], "read")

    def test_a_runner_that_is_not_the_parent_of_the_shells_owns_nothing(self):
        procs = table()
        procs[205] = (200, 200, "node hook-runner.js")  # not an sh -c wrapper: it becomes the runner
        self.use(procs)
        self.assertEqual(guard.runner_pid(guard.process_snapshot()), 205)
        self.classes(["kill 311", "kill 300"], "change")

    def test_an_unreadable_chain_owns_nothing(self):
        broken = table()
        del broken[205]
        cases = {"hook missing": (table(), 999), "parent missing": (broken, HOOK),
                 "init is the parent": ({1: (0, 1, "init"), 210: (1, 210, "python"), 311: (1, 300, "sleep")}, HOOK),
                 "empty table": ({}, HOOK)}
        for name, (procs, hook) in cases.items():
            with self.subTest(case=name):
                guard._PROCESS_CACHE.clear()
                with unittest.mock.patch.object(guard, "read_process_table", return_value=procs), \
                        unittest.mock.patch.object(guard, "hook_pid", return_value=hook):
                    self.assertIsNone(guard.runner_pid(guard.process_snapshot()))
                    self.assertEqual(guard.classify_bash("kill 311"), "change")

    def test_a_loop_in_the_ppid_chain_ends(self):
        procs = table()
        procs[311] = (312, 300, "sleep 100")
        procs[312] = (311, 300, "sleep 1")
        self.use(procs)
        self.classes(["kill 311", "kill 312"], "change")
        wrappers = table()
        wrappers[205] = (210, 200, "/bin/sh -c python3")
        wrappers[210] = (205, 200, "/bin/sh -c python3")
        guard._PROCESS_CACHE.clear()
        with unittest.mock.patch.object(guard, "read_process_table", return_value=wrappers), \
                unittest.mock.patch.object(guard, "hook_pid", return_value=HOOK):
            self.assertIsNone(guard.runner_pid(guard.process_snapshot()))

    def test_depth_limit_is_a_boundary(self):
        procs = table()
        parent = 300
        for index in range(guard.MAX_ANCESTORS + 6):
            pid = 5000 + index
            procs[pid] = (parent, 300, "sleep 1")
            parent = pid
        self.use(procs)
        within = 5000 + guard.MAX_ANCESTORS - 2  # MAX_ANCESTORS - 2 levels below the session shell
        beyond = 5000 + guard.MAX_ANCESTORS + 5
        self.assertEqual(guard.classify_bash(f"kill {within}"), "read")
        self.assertEqual(guard.classify_bash(f"kill {beyond}"), "change")

    def test_what_makes_a_session_shell(self):
        rows = [
            (SHELL, True), (BASH_SHELL, True), (f"/bin/sh -c source {CONFIG}/shell-snapshots/snapshot-sh-1.sh", True),
            (f"/bin/zsh -l -c source {CONFIG}/shell-snapshots/snapshot-zsh-9.sh 2>/dev/null || true", True),
            (f"/bin/bash -lc source {CONFIG}/shell-snapshots/snapshot-bash-9.sh", True),
            # the old test took any `sh -c` line with eval: a user hook or an MCP launcher counts for nothing now
            ("/bin/sh -c eval 'x'", False), ('/bin/sh -c eval "$(direnv export bash)"; python3 hook.py', False),
            ("bash -c eval exec npx some-mcp", False), ("/bin/sh -c eval exec node server.js", False),
            (f"/bin/sh -c eval x; source {CONFIG}/shell-snapshots/snapshot-x.sh", False),
            (f"/bin/sh -c echo source {CONFIG}/shell-snapshots/snapshot-x.sh", False),
            ("/bin/sh -c source /h/.claude/shell-snapshots/snapshot-sh-1.sh", False),  # another config folder
            (f"/bin/sh -c source /tmp/shell-snapshots/snapshot-sh-1.sh", False),
            (f"/bin/sh -c source {CONFIG}/shell-snapshots/../evil.sh", False),
            (f"/bin/sh -c source {CONFIG}/shell-snapshots/evil.sh", False),
            (f"/bin/sh -c source {CONFIG}/other/snapshot-x.sh", False),
            (f"/bin/sh source {CONFIG}/shell-snapshots/snapshot-x.sh", False),  # no -c
            (f"/bin/sh -x source {CONFIG}/shell-snapshots/snapshot-x.sh", False),
            (f"python3 -c source {CONFIG}/shell-snapshots/snapshot-x.sh", False),  # not a shell
            (f"node {CONFIG}/shell-snapshots/snapshot-x.js", False),
            ("/bin/sh -c node server.js", False), ("/bin/bash", False), ("/bin/bash --login", False), ("zsh", False),
            ("npm exec x", False), ("", False), ("python3 -c eval", False),
        ]
        for command, expected in rows:
            with self.subTest(command=command):
                procs = table()
                procs[800] = (200, 800, command)
                guard._PROCESS_CACHE.clear()
                with unittest.mock.patch.object(guard, "read_process_table", return_value=procs), \
                        unittest.mock.patch.object(guard, "hook_pid", return_value=HOOK):
                    self.assertEqual(guard.classify_bash("kill 800") == "read", expected)

    def test_the_config_folder_comes_from_the_hooks_environment(self):
        procs = table("/data/cc")
        guard._PROCESS_CACHE.clear()
        with unittest.mock.patch.object(guard, "read_process_table", return_value=procs), \
                unittest.mock.patch.object(guard, "hook_pid", return_value=HOOK):
            with unittest.mock.patch.dict(guard._ENV, {"CLAUDE_CONFIG_DIR": "/data/cc"}, clear=True):
                self.assertEqual(guard.classify_bash("kill 311"), "read")
            with unittest.mock.patch.dict(guard._ENV, {"CLAUDE_CONFIG_DIR": "/data/other"}, clear=True):
                self.assertEqual(guard.classify_bash("kill 311"), "change")
            with unittest.mock.patch.dict(guard._ENV, HOME_ENV, clear=True):
                self.assertEqual(guard.classify_bash("kill 311"), "change")  # snapshots live under /data/cc

    def test_a_group_target_of_minus_one_is_never_own(self):
        procs = table()
        procs[1] = (0, 0, "/sbin/init")
        procs[311] = (300, 1, "sleep 100")  # group 1 holds only an own process
        self.use(procs)
        self.classes(["kill -- -1", "kill -TERM -- -1", "kill -9 -- -1 311"], "change")
        procs[311] = (300, 2, "sleep 100")
        procs[312] = (311, 2, "sleep 1")
        guard._PROCESS_CACHE.clear()
        self.classes(["kill -- -2"], "read")  # any other group of own processes still works

    def test_more_targets_than_the_limit_is_a_change(self):
        self.use()
        self.assertEqual(guard.classify_bash("kill " + " ".join(["311"] * guard.MAX_KILL_TARGETS)), "read")
        self.assertEqual(guard.classify_bash("kill " + " ".join(["311"] * (guard.MAX_KILL_TARGETS + 1))), "change")

    def test_a_huge_target_list_is_answered_at_once(self):
        self.use()
        self.assertEqual(guard.classify_bash("kill 311 " + "1 " * 50_000), "change")
        self.assertEqual(guard.classify_bash("kill -- " + "-300 " * 30_000), "change")

    def test_a_process_group_must_have_members_and_all_be_own(self):
        self.use()
        self.classes(["kill -- -300", "kill -- -777", "kill -- -300 -777"], "read")
        self.classes(["kill -- -888", "kill -- -200", "kill -- -300 -888", "kill -- -12345", "kill -- -1"], "change")


class SnapshotTests(ProcessTableCase):
    def test_one_scan_serves_a_whole_command_and_expires(self):
        with unittest.mock.patch.object(guard, "read_process_table", return_value=table()) as reader, \
                unittest.mock.patch.object(guard, "hook_pid", return_value=HOOK):
            guard._PROCESS_CACHE.clear()
            guard.classify_bash("kill 311; kill 312; kill 300; kill 700")
            self.assertEqual(reader.call_count, 1)
            with unittest.mock.patch.object(guard.time, "monotonic", return_value=guard._PROCESS_CACHE["at"] + 10):
                guard.classify_bash("kill 311")
            self.assertEqual(reader.call_count, 2)

    def test_parse_proc_stat(self):
        rows = [("123 (bash) S 45 67 89 0 -1", (45, 67)), ("1 (a b) c) S 2 3 4", (2, 3)), ("9 () R 8 7 6", (8, 7)),
                ("5 (日本) S 4 3 2", (4, 3))]
        for text, expected in rows:
            with self.subTest(text=text):
                self.assertEqual(guard.parse_proc_stat(text), expected)
        for text in ("", "garbage", "1 (x)", "1 (x) S"):
            with self.subTest(text=text), self.assertRaises((ValueError, IndexError)):
                guard.parse_proc_stat(text)

    def test_parse_ps_table(self):
        text = ("  PID  PPID  PGID COMMAND\n  1     0     1 /sbin/init\n  42   1  42 /usr/bin/zsh -c 'a b' c\n\n"
                "garbage line\n  7 1 7\n  x 1 2 cmd\n 99 42 99 sleep 5\n")
        self.assertEqual(guard.parse_ps_table(text), {1: (0, 1, "/sbin/init"), 42: (1, 42, "/usr/bin/zsh -c 'a b' c"),
                                                      7: (1, 7, ""), 99: (42, 99, "sleep 5")})
        self.assertEqual(guard.parse_ps_table(""), {})

    def test_ps_is_used_where_there_is_no_proc(self):
        done = subprocess.CompletedProcess(["ps"], 0, stdout="  1 0 1 init\n 5 1 5 sleep 1\n", stderr="")
        with unittest.mock.patch.object(guard.os.path, "isdir", return_value=False), \
                unittest.mock.patch.object(guard.subprocess, "run", return_value=done) as run:
            self.assertEqual(guard.read_process_table(), {1: (0, 1, "init"), 5: (1, 5, "sleep 1")})
        self.assertEqual(run.call_args[0][0], ["/bin/ps", "-axo", "pid=,ppid=,pgid=,command="])
        self.assertFalse(run.call_args[1].get("shell"))

    def test_an_unreadable_table_is_empty(self):
        for name, error in (("no ps", FileNotFoundError()), ("slow ps", subprocess.TimeoutExpired("ps", 5)),
                            ("failing ps", subprocess.CalledProcessError(1, "ps")), ("denied", PermissionError())):
            with self.subTest(case=name), unittest.mock.patch.object(guard.os.path, "isdir", return_value=False), \
                    unittest.mock.patch.object(guard.subprocess, "run", side_effect=error):
                self.assertEqual(guard.read_process_table(), {})
        with unittest.mock.patch.object(guard.os.path, "isdir", return_value=True), \
                unittest.mock.patch.object(guard.os, "listdir", side_effect=OSError("no /proc")):
            self.assertEqual(guard.read_process_table(), {})

    @unittest.skipUnless(os.path.isdir("/proc/self"), "needs /proc")
    def test_the_real_proc_table_has_this_process(self):
        procs = guard.read_proc_table()
        ppid, pgid, command = procs[os.getpid()]
        self.assertEqual(ppid, os.getppid())
        self.assertEqual(pgid, os.getpgrp())
        self.assertIn("python", command.lower())

    @unittest.skipUnless(os.path.isdir("/proc/self"), "needs /proc")
    def test_the_real_table_never_makes_init_or_a_group_of_everything_stoppable(self):
        guard._PROCESS_CACHE.clear()
        self.addCleanup(guard._PROCESS_CACHE.clear)
        for command in ("kill 1", "kill 0", "kill -- -1", "kill -- -0", "kill -TERM 1 2"):
            with self.subTest(command=command):
                self.assertEqual(guard.classify_bash(command), "change")


# K-3: a kill that runs under a program that passes arguments through (xargs appends the targets it reads from stdin, find
# -exec appends file names, a wrapper changes who runs it) is never the fast path: the guard cannot see the final argv.
PASSED_THROUGH = [
    "echo -- -1 | xargs kill -TERM 311", "xargs kill 311", "echo -- -1 | xargs kill -0 311", "echo 9 | xargs kill -TERM 311",
    "echo -- -1 | xargs -n1 kill -TERM 311", "xargs -r kill -TERM 311", "printf '%s\\n' -1 | xargs -0 kill 311",
    "find . -exec kill 311 \\;", "find . -execdir kill 311 \\;", "find . -exec kill -TERM 311 {} +", "find /proc -maxdepth 1 -exec kill 311 {} \\;",
    "parallel kill ::: 311", "parallel kill -TERM ::: 311", "echo -1 | parallel kill 311", "parallel -j1 kill -0 ::: 311",
    "env kill 311", "env -i kill -TERM 311", "nice kill 311", "nice -n 5 kill 311", "timeout 5 kill 311", "timeout -k 1 5 kill -TERM 311",
    "nohup kill 311", "nohup kill -0 311", "stdbuf -o0 kill 311", "command kill 311", "builtin kill 311", "exec kill 311",
    "sudo kill 311", "setsid kill 311", "time kill 311", "ionice kill 311", "taskset -c 0 kill 311", "unbuffer kill 311",
    "nice env timeout 5 kill 311", "xargs nice kill 311", "xargs env kill 311", "xargs sudo kill 311", "xargs timeout 5 kill 311",
    "echo x | xargs kill", "echo 311 | xargs kill", "echo 311 | xargs kill -TERM",
]
DIRECT = ["kill -TERM 311", "kill 311", "kill -0 123", "kill -0 311", "kill -9 311 312", "X=1 kill 311", "if kill 311; then echo ok; fi",
          "! kill -0 311", "while kill -0 311; do sleep 1; done", "true && kill 311", "kill 311 | cat", "(kill 311)", "{ kill 311; }",
          "bash -c 'kill 311'", "echo $(kill 311)", "kill 311; kill 312", "kill -0 311 2>/dev/null", "echo hi\nkill 311"]


class PassedThroughTests(ProcessTableCase):
    def test_a_kill_under_xargs_find_parallel_or_a_wrapper_is_not_a_read(self):
        self.use()
        for command in PASSED_THROUGH:
            with self.subTest(command=command):
                got = guard.classify_bash(command)
                self.assertGreaterEqual(base.SEVERITY.index(got), base.SEVERITY.index("change"), f"{got} is below the catalog class")

    def test_the_reported_forms_are_a_change_or_worse_in_strict_and_ask(self):
        self.use()
        for command in ("echo -- -1 | xargs kill -TERM 311", "xargs kill 311", "find . -exec kill 311 \\;", "parallel kill ::: 311"):
            with self.subTest(command=command):
                got = guard.classify_bash(command)
                self.assertIn(got, ("change", "destroy", "secret"))
                self.assertIsNotNone(guard.decide("strict", got) if got != "unknown" else "deny")

    def test_a_kill_that_is_its_own_program_word_stays_a_read(self):
        self.use()
        self.classes(DIRECT, "read")

    def test_without_the_fast_path_the_catalog_class_applies(self):
        self.use()
        for command in ("xargs kill 311", "nohup kill 311", "env kill 311"):
            with self.subTest(command=command):
                self.assertGreaterEqual(base.SEVERITY.index(guard.classify_bash(command)), base.SEVERITY.index("change"))
        for command in ("kill -l", "kill -L", "kill --list"):  # the list rule is a catalog rule, not the fast path
            with self.subTest(command=command):
                self.assertEqual(guard.classify_bash(command), "read")

    def test_the_helper_lists_the_words_a_segment_starts_from(self):
        rows = [("X=1 kill 311", ["kill", "311"]), ("if kill 311", ["kill", "311"]), ("! kill -0 311", ["kill", "-0", "311"]),
                ("nohup kill 311", ["nohup", "kill", "311"]), ("xargs kill 311", ["xargs", "kill", "311"]), ("", [])]
        for command, expected in rows:
            with self.subTest(command=command):
                segments = guard.Lexer(command).run()[0]
                self.assertEqual(guard.segment_command_words(segments[0]) if segments else [], expected)


class KillListTests(unittest.TestCase):
    """The -l/-L/--list rule matches those exact tokens, not a letter inside a signal name such as -KILL."""

    def test_signal_names_are_not_the_list_flag(self):
        for prog in ("kill", "pkill", "killall"):
            for token in ("-KILL", "-SIGKILL", "-ALRM", "-ILL", "-SIGALRM", "-CHLD", "-STKFLT", "-VTALRM", "-kill",
                          "-lL", "-ll", "-Kill", "-9L"):
                with self.subTest(command=f"{prog} {token} x"):
                    self.assertEqual(guard.classify_bash(f"{prog} {token} x"), "change")
        for command in ("kill -KILL 200", "kill -KILL -- -1", "kill -SIGKILL", "kill -ALRM", "pkill -KILL x",
                        "killall -KILL x", "kill -KILL 1", "kill -s KILL 1", "kill --signal=KILL 1"):
            with self.subTest(command=command):
                self.assertEqual(guard.classify_bash(command), "change")

    def test_the_list_forms_stay_a_read(self):
        for command in ("kill -l", "kill -L", "kill --list", "kill -l 9", "kill -l TERM", "kill -L 1", "pkill -l",
                        "killall -l", "kill -l; kill -L", "kill -l | cat"):
            with self.subTest(command=command):
                self.assertEqual(guard.classify_bash(command), "read")

    def test_the_list_flag_after_double_dash_is_not_a_flag(self):
        self.assertEqual(guard.classify_bash("kill -- -l"), "change")

    def test_an_exact_flag_is_not_matched_by_a_glob_of_it(self):
        # the shell may or may not turn an unquoted glob into -l: the worst case counts
        self.assertEqual(guard.classify_bash("kill -[l] 9"), "change")
        self.assertEqual(guard.classify_bash("kill -[K]ILL 9"), "change")


class PlainWordTests(unittest.TestCase):
    """The lexer marks each word that was written as bare letters, digits, "+", "=", "-" only."""

    def test_plain_flags_per_word(self):
        T, F = True, False
        rows = [
            ("kill 311", [T, T]), ("kill -TERM 311", [T, T, T]), ("kill --signal=INT 311", [T, T, T]), ("kill -- -300", [T, T, T]),
            ("kill $pid", [T, F]), ("kill ${pid}", [T, F]), ("kill $((311))", [T, F]), ("kill $(echo 311)", [T, F]),
            ("kill `echo 311`", [T, F]), ('kill "311"', [T, F]), ("kill '311'", [T, F]), ("kill 3'1'1", [T, F]),
            ("kill \\311", [T, F]), ("kill 31{1,2}", [T, F, F]), ("kill 3*", [T, F]), ("kill ~", [T, F]), ("kill %1", [T, F]),
            ("kill 311 2>/dev/null", [T, T]), ("kill 311 && kill $x", [T, T]), ("kill -s TERM 311", [T, T, T, T]),
            ('kill ""', [T, F]), ("kill $'311'", [T, F]), ("kill 3\\\n11", [T, T]),
        ]
        for command, expected in rows:
            with self.subTest(command=command):
                segment = guard.Lexer(command).run()[0][0]
                self.assertEqual(len(segment.plain), len(segment.words))
                self.assertEqual(segment.plain, expected)

    def test_resolution_never_makes_a_word_plain(self):
        procs = table()
        with unittest.mock.patch.dict(guard._ENV, HOME_ENV, clear=True), \
                unittest.mock.patch.object(guard, "read_process_table", return_value=procs), \
                unittest.mock.patch.object(guard, "hook_pid", return_value=HOOK):
            guard._PROCESS_CACHE.clear()
            self.addCleanup(guard._PROCESS_CACHE.clear)
            self.assertEqual(guard.classify_bash("pid=311; kill $pid"), "change")
            self.assertEqual(guard.classify_bash("kill 311"), "read")


class HookDecisionTests(base.ModeFixture):
    def setUp(self):
        super().setUp()
        self.addCleanup(guard._PROCESS_CACHE.clear)
        guard._PROCESS_CACHE.clear()
        for patcher in (unittest.mock.patch.object(guard, "read_process_table", return_value=table(str(self.config))),
                        unittest.mock.patch.object(guard, "hook_pid", return_value=HOOK)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def decision(self, command):
        guard._PROCESS_CACHE.clear()
        text, code = guard.run(json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Bash",
                                           "tool_input": {"command": command}, "cwd": str(self.project)}), self.env())
        self.assertEqual(code, 0)
        return json.loads(text)["hookSpecificOutput"].get("permissionDecision") if text else None

    def test_decisions_by_mode(self):
        rows = {
            "strict": {"kill -0 311": None, "kill -0 $pid": "deny", "kill $pid": "deny", "kill 311": None, "kill 400": "deny", "kill -STOP 311": "deny", "pkill sleep": "deny"},
            "ask": {"kill -0 311": None, "kill -0 $pid": "ask", "kill 311": None, "kill 400": "ask", "kill $!": "ask", "killall node": "ask"},
            "yolo": {"kill -0 311": "allow", "kill -0 $pid": "allow", "kill 311": "allow", "kill 400": "allow"},
        }
        for mode, commands in rows.items():
            self.set_global({"mode": mode})
            for command, expected in commands.items():
                with self.subTest(mode=mode, command=command):
                    self.assertEqual(self.decision(command), expected)

    def test_the_poll_the_runaway_message_recommends_is_not_blocked(self):
        self.set_global({"mode": "strict"})
        self.assertIsNone(self.decision("while kill -0 311; do sleep 1; done"))
        self.assertEqual(self.decision("until grep -q x f; do sleep 1; done"), "deny")  # still a runaway


if __name__ == "__main__":
    unittest.main()
