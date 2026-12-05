"""Tests for read programs whose flags start another program: ripgrep's --pre runs a command on every file it
searches, so it is a destroy; every other ripgrep use stays a read.

Run: python3 -m unittest discover -s install -p 'test_exec_flags.py'

Every row runs as its own subTest. Python 3.8+, standard library only.
"""
import unittest

import test_guard as base

guard = base.guard

ROWS = {
    "destroy": ["rg --pre sh x f", "rg --pre=sh x f", "rg --pre-glob '*.gz' --pre zcat x", "rg -n --pre ./conv x .",
                "rg -e --pre x",
                "rg --hostname-bin=sh x", "rg --hostname-bin sh x", "rg --pr? x", "rg --hostname-b* x",
                "rg --pr*=sh x", "rg --hostname-b*=sh x",
                "rg --pre?sh x", "rg --pr[=]sh x", "rg --pre*sh x", "rg --pre=* x", "rg *=sh x"],  # the last one searches for "--pre"; refused on purpose (fail closed)
    "read": ["rg foo", "rg -n foo .", "rg -- foo", "rg -l x src", "rg --no-pre x", "rg foo | head", "rg -uu x .", "rg --pre-glob '*.gz' x", "rg -z x", "rg --hyperlink-format default x", "rg --pret* x", "rg 'foo*' src", "rg -g '*.yml' foo", "rg -e '-[0-9]+' x"],
}


# RIPGREP_CONFIG_PATH loads flags (including --pre) from a file: a risky assignment, never a read
CONFIG_PATH = ["RIPGREP_CONFIG_PATH=./x rg foo", "env RIPGREP_CONFIG_PATH=./x rg foo"]


class ExecFlagTests(unittest.TestCase):
    def test_ripgrep_config_path_is_not_a_read(self):
        for command in CONFIG_PATH:
            with self.subTest(command=command):
                self.assertNotEqual(guard.classify_bash(command), "read")

    def test_ripgrep_pre_runs_a_program(self):
        for expected, commands in ROWS.items():
            for command in commands:
                with self.subTest(command=command, expected=expected):
                    self.assertEqual(guard.classify_bash(command), expected)


if __name__ == "__main__":
    unittest.main()
