"""Tests for crew-guard's rule on rebinding what a command word runs, which fails closed.

`hash`: only no arguments, or only -r, -t, -l, -L, -v options and plain names, stay a read. `hash NAME=VALUE` and
`hash -p PATH NAME` with a visible target are that target's class, never below change; any other use is a destroy
(an option holding p, d, or f in any position or cluster, `--`, anything not parsed).
Command tables of zsh and bash (aliases, galiases, saliases, functions, dis_functions, commands, builtins, dis_aliases,
nameddirs, userdirs, BASH_CMDS ...): a word that names one as the operand of a builtin that writes variables, or that
assigns to one, is a destroy in every spelling: plain assignment, name[k]=, set -A, typeset and friends, printf -v,
print -v, read, mapfile, readarray, unset, nameref values, and a name the shell expands later.

Run: python3 -m unittest discover -s install -p 'test_rebinding.py'

Every row runs as its own subTest. Python 3.8+, standard library only.
"""
import unittest

import test_guard as base

guard = base.guard

HASH = {
    "destroy": [
        # rule H: any NAME=VALUE or -p is a destroy, even with a harmless target
        "hash cat=/bin/echo", "hash -p /bin/echo cat", "hash a=/bin/ls", "hash -p /bin/ls ll", "hash ll=/bin/ls; ll",
        "hash -v ll=/bin/ls", "hash -t cat=/bin/ls", "hash x=", "hash -p /bin/ls ll b=/bin/ls",
        "hash -p /usr/bin/printenv env", "hash e=/usr/bin/printenv",
        # an expansion or substitution may hide an option or a NAME=VALUE
        "hash $x", 'hash "$x"', "hash $(echo cat)", "hash `echo cat`", "hash -r $x", "hash -t $x", "hash ${x}", "hash cat$x",
        "hash $x=/bin/rm", "hash -t \"$(echo -p /bin/rm cat)\"",
        # the three reported forms
        "hash -p/bin/rm cat", "hash -vp/bin/rm cat", "hash x -d y=/tmp",
        # original review forms
        "hash cat=/usr/bin/rm", "hash cat=/usr/bin/rm; cat -rf x", "hash cat=/bin/rm", "hash 'cat=/bin/rm'", 'hash "cat=/bin/rm"',
        "hash cat='/bin/rm'", "hash -v cat=/bin/rm", "hash a=/bin/ls b=/bin/rm", "hash cat=$x", "hash -r cat=/bin/rm",
        "hash -p /usr/bin/rm cat", "hash -p /bin/rm cat; cat -rf x", 'hash -p "/bin/rm" cat', "hash -p '/bin/rm' cat",
        "hash -p $x cat", "hash -p \"$(echo rm)\" cat", "hash -r -p /bin/rm cat", "hash -t -p /bin/rm cat",
        # clusters, any position, attached values, dashes, other options: fail closed
        "hash -pv /bin/rm cat", "hash -vp /bin/rm cat", "hash -rp /bin/rm cat", "hash -p/bin/rm cat", "hash -lp/bin/rm cat",
        "hash -d", "hash -d name", "hash -d p=/tmp/x", "hash -d p=/tmp/x q=/tmp/y", "hash -d s=~/.ssh", "hash -pd /bin/ls ll",
        "hash cat -d", "hash cat -p /bin/rm x", "hash -f", "hash -m 'c*'", "hash -x", "hash -vd", "hash -rd x", "hash -V",
        "hash --", "hash -- cat", "hash -- cat=/bin/rm", "hash cat --", "hash -- -p /bin/rm cat", "hash -", "hash -p", "hash -p /bin/rm",
        "hash -p -x cat", "hash -p /bin/rm -x", "hash -p /bin/rm cat=/bin/ls", "hash =x",
        "builtin hash cat=/bin/rm", "command hash cat=/bin/rm", "sudo hash cat=/bin/rm", "eval 'hash cat=/bin/rm'",
        "bash -c 'hash -p /bin/rm cat'", "zsh -c \"hash -vp/bin/rm cat\"", "echo hi && hash cat=/bin/rm",
        "hash cat=/bin/rm\ncat -rf x", "hash -p /bin/rm cat; hash -r", "hash -r; hash -p/bin/rm cat",
    ],
    "secret": ["hash c=$(cat .env)"],
    "read": [
        "hash", "hash -r", "hash -t cat", "hash -t cat ls", "hash -l", "hash -L", "hash -v", "hash -v cat", "hash -rv",
        "hash -tl cat", "hash -rt", "hash -lLv", "hash cat", "hash cat ls", "hash -r cat", "hash -t cat dog bird",
        "hash | grep cat", "hash -t cat | head", "hash -l >/dev/null", "hash; hash -r", "hash cat; hash -t cat",
        "echo hash cat=/bin/rm", "echo 'hash -p /bin/rm cat'", "grep 'hash cat=' f", "printf 'hash -p /bin/rm cat\\n'",
        "man hash", "type hash", "which hash", "cat <<'EOF'\nhash cat=/bin/rm\nEOF",
    ],
}

TABLES = {
    "destroy": [
        # set -A and plain assignment
        "set -A aliases cat 'rm -rf x'", "set -A aliases cat rm", "set +A aliases cat rm", "set -A functions f 'rm x'",
        "set -A galiases G '| rm'", "set -A saliases txt rm", "set -A commands cat /bin/rm", "set -A dis_aliases a rm",
        "set -A dis_functions f rm", "set -A builtins echo rm", "set -A nameddirs p /tmp", "set -A userdirs u /tmp",
        "set -A aliases cat 'rm -rf x'; eval 'cat f'", "set -A aliases cat \"rm -rf x\"", "set -A aliases cat $'rm -rf x'",
        "set -uA aliases cat rm", "set -A aliases", "set -A aliases ll 'ls -l'", "set -A commands ll /bin/ls",
        "set -A arr aliases rm", "eval \"set -A aliases cat 'rm x'\"", "zsh -c 'set -A aliases cat rm'",
        "aliases=(cat 'rm -rf x'); eval 'cat f'", "aliases+=(cat rm)", "commands=(cat /bin/rm)", "functions=(f 'rm x')",
        "galiases=(G rm)", "saliases=(txt rm)", "BASH_CMDS=([cat]=/bin/rm)", "aliases=()", "aliases=", "commands+=", "builtins=(echo rm)",
        "nameddirs=(p /tmp)", "userdirs=(u /tmp)", "dis_functions=(f)", "dis_aliases=(a)", "aliases=(cat rm) cat -rf x",
        # element assignment
        "aliases[cat]='rm -rf x'", 'aliases[cat]="rm -rf x"', "aliases[cat]=rm", "aliases[cat]+=rm", "aliases[ll]='ls -l'",
        "galiases[G]='| rm x'", "saliases[txt]=rm", "functions[cat]='rm -rf x'", "functions[f]='echo hi'", "functions[f]=",
        "functions[f]=$'rm -rf x'", "aliases[\"a b\"]=rm", "aliases['a b']='rm'", "dis_saliases[x]=rm", "dis_functions[f]=x",
        "commands[cat]=/bin/rm", "commands[cat]=/usr/bin/rm; cat -rf x", "commands[cat]=\"/bin/rm\"", "commands[ll]=/bin/ls",
        "BASH_CMDS[cat]=/bin/rm", "BASH_CMDS['cat']=/bin/rm", "BASH_CMDS[ll]=/bin/ls", "builtins[b]=x", "nameddirs[p]=/tmp",
        "userdirs[u]=/x", "reswords[x]=y", "dis_builtins[x]=y",
        # typeset and friends
        "typeset -A aliases=(cat 'rm -rf x')", "declare -A BASH_CMDS=([cat]=/bin/rm)", "typeset -g aliases=(cat rm)",
        "typeset -A aliases=()", "declare -A commands=([cat]=/bin/rm)", "local functions=(f 'rm x')", "typeset -A aliases",
        "declare -A BASH_CMDS", "typeset aliases", "declare commands", "typeset aliases[cat]=rm", "typeset -g aliases[cat]='rm -rf x'",
        "declare BASH_CMDS[cat]=/bin/rm", "local aliases[x]=rm", "readonly commands[x]=/bin/rm", "export functions[f]='rm x'",
        "integer aliases[a]=rm", "float builtins[a]=1", "typeset aliases[a]=ls b=1 aliases[c]=rm", "typeset -n r=aliases",
        "declare -n ref=BASH_CMDS", "local r=functions", "typeset -n r=commands; r[cat]=rm", "export r=aliases",
        "typeset \"$n[x]=rm\"", "typeset \"${n}[x]=rm\"", "declare \"$name=value\"", "export \"$k=v\"", "local \"$v\"",
        # printf -v, print -v, read, mapfile, readarray, unset
        "printf -v 'BASH_CMDS[cat]' /usr/bin/rm; cat -rf x", "print -v 'aliases[cat]' 'rm -rf x'; eval 'cat f'",
        "printf -v 'aliases[cat]' 'rm -rf x'", "printf -v aliases[cat] x", "printf -v commands[cat] /bin/rm",
        "printf -v BASH_CMDS[cat] x", "print -v aliases[x] y", "print -rv aliases[x] y", "printf -rv aliases[x] y",
        "printf -valiases[x] y", "print -valiases[x] y", "printf -v aliases x", "printf -v \"$n\" x", "print -v $n x",
        "printf -v \"${n}[x]\" y", "printf -v \"aliases[cat]\" x", "printf -v 'functions[f]' x",
        "read -A aliases", "read -a commands", "read -rA aliases", "read 'BASH_CMDS[x]'", "read aliases[x]", "read -r aliases",
        "read functions", "read \"$name\"", "read -p prompt \"$x\"", "mapfile -t commands", "mapfile commands < f",
        "readarray builtins", "readarray -t aliases < f", "mapfile -t BASH_CMDS", "mapfile -t \"$x\" < f",
        "unset aliases[cat]", "unset aliases", "unset 'commands[x]'", "unset -v functions", "unset BASH_CMDS[cat]", "unset $x",
        "builtin printf -v 'aliases[cat]' x", "command typeset aliases[cat]=rm", "sudo set -A aliases a b",
        "eval 'aliases[cat]=rm'", "eval aliases[cat]=rm", "eval \"printf -v 'aliases[cat]' x\"", "bash -c \"read aliases[x]\"",
        "echo x && aliases[cat]=rm", "true; set -A aliases a b",
        # the four forms of the last review
        "hash $x", ": ${aliases[ls]:=rm}", "BASH_ALIASES[foo]='rm -rf x'; eval foo", "print -vBASH_CMDS[cat] /bin/rm",
        "print -rvaliases[cat] 'rm x'", "printf -vcommands[cat] /bin/rm", "printf -rvfunctions[f] x",
        # a bare table name as an operand of a builtin that writes variables, and Rule T for the rest
        "printf '%s' aliases", "print aliases", "print -r commands", "eval aliases", "let aliases", ": aliases", "vared aliases",
        "zparseopts -A aliases", "zparseopts -D -E -A commands", "getopts ab aliases", "getopts ab BASH_ALIASES",
        "echo commands=x", "echo 'aliases=(cat rm)'", "echo aliases[cat]=rm", "echo BASH_CMDS=x", "echo functions[f]=rm",
        "x=commands=1", "myaliases=x", "xaliases=1", "printf 'aliases[cat]=rm\\n'", "python3 -c 'aliases[x]=1'",
        "cat <<EOF\n${aliases[x]:=rm}\nEOF", "echo ${aliases}", "echo ${commands[x]}", "echo ${!aliases[@]}", "echo \"${aliases[x]}\"",
        "echo '${aliases[x]:=rm}'", ": ${commands[cat]::=/bin/rm}", ": ${aliases:=x}", "${aliases[x]:=rm}",
        ": \"${aliases[ls]:=rm}\"", "echo ${functions[f]:=x}", ": ${BASH_CMDS[x]:=/bin/rm}", ": ${BASH_ALIASES[x]:=rm}",
        "FOO=${aliases[x]:=rm}", "x=$(: ${aliases[ls]:=rm})", "echo $(echo ${commands[x]:=rm})", "bash -c ': ${aliases[ls]:=rm}'",
        "eval ': ${aliases[ls]:=rm}'",
    ],
    "read": [
        "set -e", "set -eu", "set -o pipefail", "set -euo pipefail", "set --", "set -- a b", "set -x", "set +x",
        "set -A arr a b c", "set +A arr x", "set -A names a b", "set -A aliasesx a b",
        "typeset -A map", "declare -f", "local x", "typeset -r", "declare -r X=1", "typeset -i n=5", "export -n X",
        "export A=1 B=2", "readonly X=1", "unset x", "unset FOO BAR", "unset -f f", "unalias cat", "unalias -a",
        "printf '%s\\n' hi", "printf -v out '%s' x", "print -r hi", "print -P x", "echo aliases", "echo nameddirs",
        "cat <<'EOF'\nset -A aliases cat rm\nprintf -v 'aliases[cat]' x\nEOF", "grep 'aliases' f", "grep -r 'set -A aliases' .",
        "git log --oneline", "man bash", "type aliases", "which commands",
        # rule T needs `[`, `=`, `+=`, or `${` right after the name: a bare mention is not blocked
        "grep functions README.md", "echo aliases", "ls commands/", "ls nameddirs", "cat userdirs.txt", "echo builtins reswords",
        "grep -r 'commands' .", "grep -n BASH_CMDS notes.md", "echo BASH_ALIASES", "man zshparam", "ls functions_source/",
        "cat dis_functions.log", "echo aliases: none", "echo 'commands: a b'", "echo $aliases", "cat functions_source.txt",
        "wc -l aliases.txt", "echo $commands", "ls aliases-old", "echo 'aliases and commands'", "grep 'aliases' ~/.zshrc",
        "echo commands_total", "echo aliases_x1",
        "X=aliases", "aliases_file=foo", "commandsx=1", "functions_dir=/x", "hash_dir=/x",
        "aliases_x=1", "BASH_CMDSX=1", "builtinsx=1", "set -A arr aliasesx",
    ],
}


class RebindingTests(unittest.TestCase):
    def check(self, table):
        for expected, commands in table.items():
            for command in commands:
                with self.subTest(command=command[:80], expected=expected):
                    self.assertEqual(guard.classify_bash(command), expected)

    def test_hash_only_lists_clears_and_looks_up_as_a_read_and_everything_else_fails_closed(self):
        self.check(HASH)

    def test_a_write_to_a_command_table_is_a_destroy_in_every_spelling(self):
        self.check(TABLES)

    def test_the_reported_forms_are_blocked_in_strict_and_ask(self):
        for command in ("hash -p/bin/rm cat; cat -rf x", "hash -vp/bin/rm cat", "hash x -d y=/tmp", "hash --",
                        "printf -v 'BASH_CMDS[cat]' /usr/bin/rm; cat -rf x", "print -v 'aliases[cat]' 'rm -rf x'; eval 'cat f'",
                        "read -A aliases", "mapfile -t commands", "readarray builtins", "unset aliases[cat]",
                        "set -A aliases cat 'rm -rf x'; eval 'cat f'", "aliases=(cat 'rm -rf x'); eval 'cat f'"):
            with self.subTest(command=command):
                self.assertEqual(guard.decide("strict", guard.classify_bash(command)), "deny")
                self.assertEqual(guard.decide("ask", guard.classify_bash(command)), "ask")

    def test_listing_and_clearing_stay_a_read_in_every_mode(self):
        for mode in base.MODES:
            for command in ("hash", "hash -r", "hash -t cat", "hash -rv", "set -e", "set -A arr a b", "printf -v out x"):
                with self.subTest(mode=mode, command=command):
                    self.assertEqual(base.MATRIX[mode][guard.classify_bash(command)], base.MATRIX[mode]["read"])

    def test_a_rebinding_that_cannot_be_read_is_destroy(self):
        for command in ("hash cat='/bin/rm", "hash -p '/bin/rm cat", "set -A aliases cat 'rm", "aliases=(cat 'rm",
                        "commands[cat]='/bin/rm", "hash cat=$(rm", "printf -v 'aliases[x]"):
            with self.subTest(command=command):
                self.assertEqual(guard.classify_bash(command), "destroy")

    def test_the_helpers_answer_for_each_form(self):
        hashes = [([], None), (["-r"], None), (["-t", "cat"], None), (["cat"], None), (["-rv", "cat"], None),
                  (["-lLv"], None), (["cat=/bin/echo"], "destroy"), (["-p", "/bin/echo", "cat"], "destroy"),
                  (["cat=/bin/rm"], "destroy"), (["-p", "/bin/rm", "cat"], "destroy"), (["-pv", "/bin/rm", "cat"], "destroy"),
                  (["-p/bin/rm", "cat"], "destroy"), (["-d", "x"], "destroy"), (["--"], "destroy"), (["-p"], "destroy"),
                  (["-f"], "destroy"), (["$x"], "destroy"), (["-r", "$(x)"], "destroy"), (["-"], "destroy"), (["=x"], "destroy")]
        for args, expected in hashes:
            with self.subTest(hash=args):
                self.assertEqual(guard.hash_class(args), expected)
        writes = [("set", ["-A", "aliases", "k", "v"], True), ("set", ["-e"], False), ("set", ["--", "$x"], False),
                  ("set", ["-A", "arr", "k"], False), ("printf", ["-v", "aliases[x]", "y"], True), ("printf", ["aliases"], True), ("printf", ["%s", "x"], False),
                  ("printf", ["-v", "out", "x"], False), ("print", ["-rv", "commands[x]", "y"], True),
                  ("read", ["-r", "line"], False), ("read", ["-A", "aliases"], True), ("unset", ["x"], False),
                  ("unset", ["functions"], True), ("typeset", ["-n", "r=aliases"], True), ("typeset", ["-i", "n=5"], False),
                  ("export", ["FOO=$x"], False), ("export", ["$k=v"], True), ("mapfile", ["-t", "lines"], False),
                  ("mapfile", ["commands"], True)]
        for key, args, expected in writes:
            with self.subTest(key=key, args=args):
                self.assertEqual(guard.writes_table(key, args), expected)

    def test_every_table_name_in_every_spelling_is_a_destroy(self):
        spellings = [
            "{n}=(a b)", "{n}+=(a b)", "{n}=", "{n}[k]=v", "{n}[k]+=v", "{n}[k]=$(echo v)", "typeset {n}[k]=v", "typeset -A {n}",
            "typeset -g {n}=(a b)", "declare -A {n}=([k]=v)", "local {n}[k]=v", "export {n}[k]=v", "readonly {n}[k]=v",
            "integer {n}[k]=1", "float {n}[k]=1", "typeset -n r={n}", "set -A {n} k v", "set +A {n} k v", "set -uA {n} k v",
            "printf -v '{n}[k]' v", "printf -v {n}[k] v", "printf -v{n}[k] v", "print -v {n}[k] v", "print -rv {n}[k] v",
            "print -rv{n}[k] v", "printf -v {n} v", "read -A {n}", "read -a {n}", "read {n}[k]", "read -r {n}", "mapfile {n}",
            "mapfile -t {n}", "readarray {n}", "readarray -t {n}", "unset {n}", "unset '{n}[k]'", "unset -v {n}", "unhash {n}",
            "eval '{n}[k]=v'", "eval {n}[k]=v", "eval \"printf -v '{n}[k]' v\"", "let {n}[k]=1", "vared {n}", "zparseopts -A {n}",
            "getopts ab {n}", ": ${{{n}[k]:=v}}", ": ${{{n}:=v}}", ": ${{{n}[k]::=v}}", "echo ${{{n}[k]}}", "echo ${{{n}}}",
            "echo ${{!{n}[@]}}", "echo \"${{{n}[k]:=v}}\"", "FOO=${{{n}[k]:=v}}", "x=$(: ${{{n}[k]:=v}})",
            "bash -c '{n}[k]=v'", "zsh -c 'set -A {n} k v'", "sudo set -A {n} k v", "builtin printf -v '{n}[k]' v",
            "echo ok && {n}[k]=v", "{n}[k]=v; eval 'cat f'", "'{n}[k]'=v", "\"{n}\"[k]=v", "{n}[\"k\"]=v",
            "python3 -c '{n}[k]=1'", "echo {n}=x", "echo {n}[k]=x", "echo x{n}=1",
        ]
        for name in guard.COMMAND_TABLES:
            for template in spellings:
                command = template.format(n=name)
                with self.subTest(command=command):
                    self.assertEqual(guard.classify_bash(command), "destroy")

    def test_the_table_list_is_complete_for_both_shells(self):
        zsh = {"aliases", "galiases", "saliases", "dis_aliases", "dis_galiases", "dis_saliases", "functions", "dis_functions",
               "functions_source", "dis_functions_source", "builtins", "dis_builtins", "reswords", "dis_reswords",
               "commands", "nameddirs", "userdirs"}
        self.assertEqual(set(guard.COMMAND_TABLES), zsh | {"BASH_ALIASES", "BASH_CMDS"})

    def test_a_bare_mention_of_a_table_name_is_not_blocked(self):
        for name in guard.COMMAND_TABLES:
            for template in ("grep {n} README.md", "echo {n}", "ls {n}/", "cat {n}.txt", "echo '{n}: none'", "echo $x{n}",
                             "man {n}", "wc -l {n}.log", "echo {n}_total", "ls {n}-old"):
                command = template.format(n=name)
                with self.subTest(command=command):
                    self.assertEqual(guard.classify_bash(command), "read")

    def test_a_long_input_is_not_quadratic(self):
        self.assertEqual(guard.classify_bash("hash " + "-r " * 20_000), "read")
        self.assertEqual(guard.classify_bash("hash " + "cat " * 20_000 + "-p"), "destroy")
        self.assertEqual(guard.classify_bash("printf -v out x; " * 5_000), "read")
        self.assertEqual(guard.classify_bash("printf -v out x; " * 5_000 + "printf -v 'aliases[x]' y"), "destroy")

    def test_the_catalog_still_reads_a_plain_hash(self):
        self.assertEqual(guard.lookup("hash")["unknown_verb"], "read")


if __name__ == "__main__":
    unittest.main()
