#!/usr/bin/env python3
"""Write SHA256SUMS for every file the installer reads.

Run after each change and before tagging a release; scripts/check-catalog.py reports a stale file.
The checksums catch a corrupted or partial download. They do not prove authenticity, because they
travel in the same repository as the files they cover. What they cover (CHECKSUM_FOLDERS, without
__pycache__ or .pyc) is defined once, in install/install.py, which also refuses a source whose files
are missing from SHA256SUMS.

Usage: python3 scripts/release.py [--check]
"""
import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _installer():
    spec = importlib.util.spec_from_file_location("claude_crew_installer", ROOT / "install" / "install.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


INSTALLER = _installer()
INCLUDE = INSTALLER.CHECKSUM_FOLDERS


def files(root: Path = ROOT) -> list:
    return INSTALLER.checksum_files(root)


def render(root: Path = ROOT) -> str:
    return "".join(f"{hashlib.sha256((root / rel).read_bytes()).hexdigest()}  {rel}\n" for rel in files(root))


def git_ignored(rels: list) -> list:
    """Checksummed files that git would leave out of a commit (empty outside a git work tree)."""
    import subprocess
    if not (ROOT / ".git").exists():
        return []
    result = subprocess.run(["git", "-C", str(ROOT), "check-ignore", "--no-index", "--stdin"],
                            input="\n".join(rels), capture_output=True, text=True)
    return [line for line in result.stdout.splitlines() if line]


def main(argv) -> int:
    text = render()
    path = ROOT / "SHA256SUMS"
    if "--check" in argv:
        fresh = path.is_file() and path.read_text(encoding="utf-8") == text
        print("SHA256SUMS up to date" if fresh else "SHA256SUMS stale: run python3 scripts/release.py")
        ignored = git_ignored(files())
        for rel in ignored:
            print(f"git ignores {rel}, which SHA256SUMS lists: a clone would fail the integrity check")
        return 0 if fresh and not ignored else 1
    path.write_text(text, encoding="utf-8")
    print(f"wrote SHA256SUMS: {len(files())} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
