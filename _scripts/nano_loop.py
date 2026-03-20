#!/usr/bin/env python3
"""
nano_loop.py — Persistent condition-based agent daemon for the PAI vault.

Inspired by Nanobot's radical simplicity (~200 lines for a full daemon).
Watches the vault for conditions and fires skills autonomously —
complementing the time-based scheduler with event-driven execution.

Usage:
    python3 _scripts/nano_loop.py start    # start daemon in background
    python3 _scripts/nano_loop.py stop     # stop daemon (SIGTERM)
    python3 _scripts/nano_loop.py status   # alive + last 5 dispatches
    python3 _scripts/nano_loop.py once     # dry-run one evaluation pass
"""

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# ── paths ──────────────────────────────────────────────────────────────────────
VAULT_PATH = Path(__file__).resolve().parent.parent
GOALS_PATH = VAULT_PATH / "_config" / "agent_goals.json"
STATE_PATH = VAULT_PATH / "_logs" / "execution_state.json"
PID_PATH   = VAULT_PATH / "_logs" / "nano_loop.pid"

LOOP_INTERVAL = 60   # seconds between evaluations
MAX_DISPATCHES = 20  # cap on recent_dispatches to prevent unbounded growth


# ── state ──────────────────────────────────────────────────────────────────────
class State:
    """Atomic read/write of execution_state.json."""

    @staticmethod
    def load() -> dict:
        if not STATE_PATH.exists():
            return {"daemon": {}, "goals": {}, "recent_dispatches": []}
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {"daemon": {}, "goals": {}, "recent_dispatches": []}

    @staticmethod
    def save(state: dict) -> None:
        STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE_PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, STATE_PATH)

    @staticmethod
    def record_dispatch(state: dict, goal_id: str, script: str,
                        success: bool, duration: float, output: str,
                        permission_warning: bool = False) -> None:
        entry = {
            "ts": _now(),
            "goal_id": goal_id,
            "script": script,
            "success": success,
            "duration_s": round(duration, 2),
            "output_snippet": output[:300],
        }
        if permission_warning:
            entry["permission_warning"] = True

        dispatches = state.setdefault("recent_dispatches", [])
        dispatches.append(entry)
        state["recent_dispatches"] = dispatches[-MAX_DISPATCHES:]

        goal_state = state.setdefault("goals", {}).setdefault(goal_id, {})
        goal_state["last_run"] = _now()
        goal_state["last_success"] = success
        goal_state["run_count"] = goal_state.get("run_count", 0) + 1


# ── evaluator ──────────────────────────────────────────────────────────────────
class GoalEvaluator:
    """Check whether a goal's trigger condition is met."""

    @staticmethod
    def should_fire(goal: dict, state: dict) -> bool:
        if not goal.get("enabled", True):
            return False
        if GoalEvaluator._is_cooling_down(goal, state):
            return False
        trigger_type = goal["trigger"]["type"]
        if trigger_type == "file_count":
            return GoalEvaluator._eval_file_count(goal, state)
        if trigger_type == "hourly":
            return GoalEvaluator._eval_hourly(goal, state)
        if trigger_type == "on_start":
            return GoalEvaluator._eval_on_start(goal, state)
        return False

    @staticmethod
    def _is_cooling_down(goal: dict, state: dict) -> bool:
        cooldown = goal.get("cooldown_minutes", 0)
        last_run = state.get("goals", {}).get(goal["id"], {}).get("last_run")
        if not last_run or cooldown == 0:
            return False
        elapsed = (datetime.now(timezone.utc) - _parse(last_run)).total_seconds() / 60
        return elapsed < cooldown

    @staticmethod
    def _eval_file_count(goal: dict, state: dict) -> bool:
        t = goal["trigger"]
        folder = VAULT_PATH / t.get("path", "Sources")
        pattern = t.get("pattern", "*.md")
        min_new = t.get("min_new_files", 3)

        last_run_str = state.get("goals", {}).get(goal["id"], {}).get("last_run")
        last_run = _parse(last_run_str) if last_run_str else None

        new_count = 0
        for f in folder.glob(pattern):
            if f.is_file():
                mtime = datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc)
                if last_run is None or mtime > last_run:
                    new_count += 1

        # Store trigger count for observability
        state.setdefault("goals", {}).setdefault(goal["id"], {})["last_trigger_count"] = new_count
        return new_count >= min_new

    @staticmethod
    def _eval_hourly(goal: dict, state: dict) -> bool:
        interval_h = goal["trigger"].get("interval_hours", 1)
        last_run = state.get("goals", {}).get(goal["id"], {}).get("last_run")
        if not last_run:
            return True
        elapsed = (datetime.now(timezone.utc) - _parse(last_run)).total_seconds() / 3600
        return elapsed >= interval_h

    @staticmethod
    def _eval_on_start(goal: dict, state: dict) -> bool:
        return goal["id"] not in state.get("goals", {})


# ── dispatcher ─────────────────────────────────────────────────────────────────
class Dispatcher:
    """Run a script as a subprocess with permission checking."""

    KNOWN_PERMISSIONS = {"vault.read", "vault.write", "network.read", "exec", "notify"}

    @staticmethod
    def check_permissions(goal: dict) -> bool:
        """v1: log warning if undeclared permissions; always proceed."""
        declared = set(goal["action"].get("permissions", []))
        unknown = declared - Dispatcher.KNOWN_PERMISSIONS
        if unknown:
            print(f"  [nano_loop] WARNING: unknown permissions {unknown} in goal '{goal['id']}'")
            return True  # permissive in v1
        return True

    @staticmethod
    def dispatch(goal: dict) -> dict:
        script = goal["action"]["script"]
        args = goal["action"].get("args", [])
        cmd = [sys.executable, str(VAULT_PATH / script)] + [str(a) for a in args]

        t0 = time.monotonic()
        try:
            result = subprocess.run(
                cmd,
                cwd=str(VAULT_PATH),
                capture_output=True,
                text=True,
                timeout=300,
            )
            duration = time.monotonic() - t0
            success = result.returncode == 0
            output = (result.stdout + result.stderr).strip()
            return {"success": success, "duration": duration, "output": output}
        except subprocess.TimeoutExpired:
            return {"success": False, "duration": time.monotonic() - t0, "output": "TIMEOUT after 300s"}
        except Exception as e:
            return {"success": False, "duration": time.monotonic() - t0, "output": str(e)}


# ── main loop ──────────────────────────────────────────────────────────────────
def run_loop(once: bool = False):
    loop_count = 0
    while True:
        loop_count += 1
        state = State.load()
        state.setdefault("daemon", {}).update({
            "pid": os.getpid(),
            "loop_count": loop_count,
            "last_loop_at": _now(),
        })

        try:
            goals = json.loads(GOALS_PATH.read_text(encoding="utf-8")).get("goals", [])
        except Exception as e:
            print(f"[nano_loop] Failed to load goals: {e}")
            goals = []

        for goal in goals:
            if GoalEvaluator.should_fire(goal, state):
                gid = goal["id"]
                script = goal["action"]["script"]
                print(f"[nano_loop] Firing '{gid}' → {script}")
                perm_ok = Dispatcher.check_permissions(goal)
                result = Dispatcher.dispatch(goal)
                State.record_dispatch(
                    state, gid, script,
                    result["success"], result["duration"], result["output"],
                    permission_warning=not perm_ok,
                )
                status = "✓" if result["success"] else "✗"
                print(f"[nano_loop] {status} '{gid}' done in {result['duration']:.1f}s")
            elif once:
                # In once mode, report why goals did NOT fire
                g_state = state.get("goals", {}).get(goal["id"], {})
                cooldown_ok = not GoalEvaluator._is_cooling_down(goal, state)
                print(f"[nano_loop] SKIP '{goal['id']}': cooling_down={not cooldown_ok}")

        State.save(state)

        if once:
            print(f"[nano_loop] once mode: evaluated {len(goals)} goal(s). Done.")
            return

        time.sleep(LOOP_INTERVAL)


# ── daemon management ──────────────────────────────────────────────────────────
def _read_pid():
    if not PID_PATH.exists():
        return None
    try:
        return int(PID_PATH.read_text().strip())
    except (ValueError, OSError):
        return None


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def cmd_start():
    pid = _read_pid()
    if pid and _pid_alive(pid):
        print(f"[nano_loop] Already running (PID {pid}). Use 'stop' first.")
        return

    # Fork into background
    child = os.fork()
    if child > 0:
        PID_PATH.parent.mkdir(parents=True, exist_ok=True)
        PID_PATH.write_text(str(child))
        print(f"[nano_loop] Started (PID {child}). Checking every {LOOP_INTERVAL}s.")
        print(f"[nano_loop] Goals: {GOALS_PATH}")
        print(f"[nano_loop] State: {STATE_PATH}")
        return

    # Child: detach from terminal
    os.setsid()
    sys.stdin  = open(os.devnull, "r")
    sys.stdout = open(VAULT_PATH / "_logs" / "nano_loop.log", "a")
    sys.stderr = sys.stdout

    def _handle_term(signum, frame):
        print(f"[nano_loop] SIGTERM received. Exiting.")
        PID_PATH.unlink(missing_ok=True)
        sys.exit(0)

    signal.signal(signal.SIGTERM, _handle_term)
    run_loop()


def cmd_stop():
    pid = _read_pid()
    if not pid:
        print("[nano_loop] Not running (no PID file).")
        return
    if not _pid_alive(pid):
        PID_PATH.unlink(missing_ok=True)
        print(f"[nano_loop] Process {pid} was dead. Cleaned up PID file.")
        return
    os.kill(pid, signal.SIGTERM)
    PID_PATH.unlink(missing_ok=True)
    print(f"[nano_loop] Stopped (PID {pid}).")


def cmd_status():
    pid = _read_pid()
    if pid and _pid_alive(pid):
        print(f"[nano_loop] RUNNING (PID {pid})")
    else:
        print("[nano_loop] STOPPED")

    state = State.load()
    daemon = state.get("daemon", {})
    if daemon:
        print(f"  loop #{daemon.get('loop_count', '?')}, "
              f"last at {daemon.get('last_loop_at', '?')}")

    dispatches = state.get("recent_dispatches", [])[-5:]
    if dispatches:
        print("\nRecent dispatches:")
        for d in reversed(dispatches):
            status = "✓" if d["success"] else "✗"
            print(f"  {status} [{d['ts'][:19]}] {d['goal_id']} ({d['duration_s']}s)")
    else:
        print("  No dispatches yet.")


# ── helpers ────────────────────────────────────────────────────────────────────
def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


# ── entry point ────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="NanoLoop — persistent condition-based agent daemon"
    )
    parser.add_argument(
        "command",
        choices=["start", "stop", "status", "once"],
        help="start|stop|status|once (once = single evaluation pass, no sleep)"
    )
    args = parser.parse_args()

    if args.command == "start":
        cmd_start()
    elif args.command == "stop":
        cmd_stop()
    elif args.command == "status":
        cmd_status()
    elif args.command == "once":
        run_loop(once=True)


if __name__ == "__main__":
    main()
