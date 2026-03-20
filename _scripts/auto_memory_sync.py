#!/usr/bin/env python3
"""
auto_memory_sync.py — Lightweight PostToolUse hook for automatic memory sync.

Runs after every Write/Edit/Bash tool use in Claude Code. Must complete in
<3s and always exit(0) — same contract as skill_tracker_hook.py.

What it does:
  1. Copies ~/.hermes/memories/{MEMORY,USER}.md → AI_Memory/ if changed
  2. Writes AI_Memory/session_state.json with current timestamp
     (shared state channel: Claude Code → NanoLoop/Hermes)

Usage:
    python3 _scripts/auto_memory_sync.py [--quiet]
"""

import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

VAULT_ROOT = Path(__file__).parent.parent
HERMES_MEMORIES = Path.home() / ".hermes" / "memories"
AI_MEMORY = VAULT_ROOT / "AI_Memory"
SESSION_STATE = AI_MEMORY / "session_state.json"

SYNC_MAP = {
    HERMES_MEMORIES / "MEMORY.md": AI_MEMORY / "hermes-memory.md",
    HERMES_MEMORIES / "USER.md":   AI_MEMORY / "hermes-user.md",
}

QUIET = "--quiet" in sys.argv


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sync_hermes_quiet() -> bool:
    """Copy Hermes memory files to vault if changed. No git commit."""
    changed = False
    for src, dst in SYNC_MAP.items():
        if not src.exists():
            continue
        before = dst.read_text(encoding="utf-8") if dst.exists() else ""
        after = src.read_text(encoding="utf-8")
        if before == after:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        changed = True
        if not QUIET:
            print(f"synced: {src.name} → {dst.relative_to(VAULT_ROOT)}")
    return changed


def write_session_state() -> None:
    """Atomic write of session_state.json. Merges with existing data."""
    existing = {}
    if SESSION_STATE.exists():
        try:
            existing = json.loads(SESSION_STATE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            existing = {}

    existing["last_tool_use"] = _now()

    AI_MEMORY.mkdir(parents=True, exist_ok=True)
    tmp = SESSION_STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SESSION_STATE)


def main():
    # Read stdin JSON (Claude Code hook protocol) — ignore content, just drain it
    try:
        sys.stdin.read()
    except Exception:
        pass

    try:
        sync_hermes_quiet()
        write_session_state()
    except Exception:
        pass  # Never block the user's tool use

    sys.exit(0)


if __name__ == "__main__":
    main()
