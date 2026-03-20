#!/usr/bin/env python3
"""
sync_hermes_memory.py — Sync Hermes memory files to vault archive.

Hermes uses os.replace() for atomic writes, which breaks symlinks.
So MEMORY.md and USER.md remain real files managed by Hermes.
This script copies them to the vault after sessions for version control.

Usage:
    python3 _scripts/sync_hermes_memory.py           # sync only
    python3 _scripts/sync_hermes_memory.py --commit  # sync + git commit
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERMES_MEMORIES = Path.home() / ".hermes" / "memories"
VAULT_ROOT = Path(__file__).parent.parent

SYNC_MAP = {
    HERMES_MEMORIES / "MEMORY.md": VAULT_ROOT / "AI_Memory" / "hermes-memory.md",
    HERMES_MEMORIES / "USER.md":   VAULT_ROOT / "AI_Memory" / "hermes-user.md",
}


def read_file(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def sync(commit: bool = False):
    changed = []

    for src, dst in SYNC_MAP.items():
        if not src.exists():
            print(f"  SKIP {src.name} (not found at {src})")
            continue

        before = read_file(dst)
        after = src.read_text(encoding="utf-8")

        if before == after:
            print(f"  OK   {src.name} — no changes")
            continue

        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

        before_lines = set(before.splitlines())
        after_lines = set(after.splitlines())
        added = after_lines - before_lines
        removed = before_lines - after_lines

        print(f"  SYNC {src.name} → {dst.relative_to(VAULT_ROOT)}")
        for line in sorted(added):
            if line.strip():
                print(f"    + {line[:80]}")
        for line in sorted(removed):
            if line.strip():
                print(f"    - {line[:80]}")

        changed.append(dst)

    if not changed:
        print("Nothing to sync.")
        return

    print(f"\nSynced {len(changed)} file(s) to vault.")

    if commit:
        result = subprocess.run(
            ["git", "add"] + [str(f) for f in changed],
            cwd=VAULT_ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"git add failed: {result.stderr}", file=sys.stderr)
            return

        msg = "sync: hermes memory → vault archive"
        result = subprocess.run(
            ["git", "commit", "-m", msg],
            cwd=VAULT_ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print(f"Committed: {msg}")
        else:
            print(f"git commit failed: {result.stderr}", file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync Hermes memory files to vault")
    parser.add_argument("--commit", action="store_true", help="Git commit the synced files")
    args = parser.parse_args()

    print(f"Syncing Hermes memory → vault...")
    sync(commit=args.commit)
