# Brand guard

Read when installing or changing the brand guard of a fork (`fork-and-rebrand`). The guard fails when an old brand token appears in a tracked text file or file name without a `keep <reason>` marker on the same line.

## Rules
- Tokens come from the rebrand map in the fork record: every separator variant (none, hyphen, underscore, space) of each old name, prefix, and domain. Matching ignores case, so case variants are not listed separately.
- A kept occurrence carries `keep <reason>` on the same line, for example a licence or provenance line, a compatibility value read from old data, or a migration that already ran. The reason is at least one word.
- A file name cannot carry a marker: a kept file name goes into `KEEP_NAMES` with its reason, and each entry is reviewed like a marker.
- An empty token list or a failed `git` call fails the guard; it never passes by finding nothing.
- The guard runs in pre-commit and in CI; the release check requires zero unmarked tokens.
- Text search cannot see images: logos, favicons, and screenshots are checked by an asset list (file name and SHA-256 of each old asset) that must match nothing in the tree.
- Never add a token to an allowlist to make the guard pass; mark the line with a reason or change it.

## Example (Python standard library, run from the repository root)
```python
#!/usr/bin/env python3
"""Fail when an old brand token appears without a `keep <reason>` marker on the same line."""
import re
import subprocess
import sys

TOKENS = ["oldbrand", "old-brand", "old_brand", "old brand"]  # from the rebrand map; case is ignored
EXEMPT_PATHS = {"FORK.md", "LICENSE", "NOTICE"}  # files that must name the upstream
KEEP_NAMES = {}  # kept file names: {"path/oldbrand-compat.json": "read by old clients"}
MARKER = re.compile(r"keep [A-Za-z]")


def git(*args: str, ok=(0,)) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    if result.returncode not in ok:
        sys.exit(f"brand guard: git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout


def content_hits() -> list:
    args = ["grep", "-n", "-I", "-i", "-F"]
    for token in TOKENS:
        args += ["-e", token]
    hits = []
    for line in git(*args, ok=(0, 1)).splitlines():  # path:line:text; exit 1 = no match
        path, _, rest = line.partition(":")
        if path not in EXEMPT_PATHS and not MARKER.search(rest):
            hits.append(line)
    return hits


def name_hits() -> list:
    lowered = [t.lower() for t in TOKENS]
    return [p for p in git("ls-files").splitlines()
            if p not in KEEP_NAMES and any(t in p.lower() for t in lowered)]


if not TOKENS or any(not reason.strip() for reason in KEEP_NAMES.values()):
    sys.exit("brand guard: TOKENS is empty or a KEEP_NAMES entry has no reason")
hits = content_hits() + [f"{p}: file name" for p in name_hits()]
print("\n".join(hits))
print(f"brand tokens without a keep marker: {len(hits)}")
sys.exit(1 if hits else 0)
```

Complexity: O(B) time for B bytes of tracked text (one `git grep` pass) plus O(F × T) for F file names and T tokens; O(H) memory for H hits.

## Tests for the guard
| Case | Expected |
|---|---|
| Old token in code, no marker | Fails, line listed |
| Old token with `keep compat value` | Passes |
| Old token in `LICENSE` | Passes |
| Old token in a file name | Fails |
| Old token in a file name listed in `KEEP_NAMES` with a reason | Passes |
| `KEEP_NAMES` entry with an empty reason | Fails before scanning |
| Token in a different case | Fails (matching ignores case) |
| Token with a separator not in `TOKENS` | Not seen; list every separator variant |
| Empty `TOKENS` | Fails before scanning |
| Run outside a git repository | Fails with the git error |
| Binary file containing the token | Not seen by text search; covered by the asset list |
| No tokens anywhere | Passes, count 0 |
