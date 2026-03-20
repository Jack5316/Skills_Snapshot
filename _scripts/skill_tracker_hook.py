#!/usr/bin/env python3
"""UserPromptSubmit hook: detect skill invocations and log them.

Called by Claude Code on every user prompt via the UserPromptSubmit hook.
Detects skill invocations via regex and appends one entry to _logs/skill_usage.json.

Must: exit 0 always, complete within 3 seconds, use no external dependencies.
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Set

VAULT_PATH = Path(__file__).resolve().parent.parent
USAGE_LOG = VAULT_PATH / "_logs" / "skill_usage.json"
SKILLS_JSON = VAULT_PATH / ".claude" / "skills.json"

# Patterns that indicate a skill invocation (in order of specificity)
SKILL_INVOKE_PATTERNS = [
    r"/skill\s+([\w-]+)",       # /skill arxiv
    r"/([\w-]{3,})",            # /arxiv, /weekly (min 3 chars to avoid false positives)
    r"use\s+skill\s+([\w-]+)",  # use skill weekly
    r"run\s+/?([\w-]+)\s+skill",  # run arxiv skill
]


def load_skill_names() -> Set[str]:
    try:
        data = json.loads(SKILLS_JSON.read_text())
        return set(data.get("skills", {}).keys())
    except Exception:
        return set()


def detect_skill(prompt: str, known_skills: Set[str]) -> Optional[str]:
    """Return skill name if a known skill is detected in prompt, else None."""
    for pattern in SKILL_INVOKE_PATTERNS:
        for m in re.finditer(pattern, prompt, re.IGNORECASE):
            candidate = m.group(1).lstrip("/")
            if candidate in known_skills:
                return candidate

    # Fuzzy fallback: check if any known skill name appears as a standalone word
    prompt_lower = prompt.lower()
    for skill in sorted(known_skills):  # sorted for deterministic matching
        # Use word boundary to avoid matching "hn" inside "ohn", etc.
        if re.search(rf"\b{re.escape(skill)}\b", prompt_lower):
            return skill

    return None


def append_usage(skill_name: str, query_snippet: str) -> None:
    """Append one usage event to skill_usage.json."""
    USAGE_LOG.parent.mkdir(parents=True, exist_ok=True)

    existing = []
    if USAGE_LOG.exists():
        try:
            existing = json.loads(USAGE_LOG.read_text())
            if not isinstance(existing, list):
                existing = []
        except Exception:
            existing = []

    entry = {
        "ts": datetime.now().isoformat(),
        "skill": skill_name,
        "query": query_snippet[:120],  # truncate for privacy / storage efficiency
    }
    existing.append(entry)

    try:
        USAGE_LOG.write_text(json.dumps(existing, indent=2, ensure_ascii=False))
    except Exception:
        pass  # Never fail silently on write errors either


def main():
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            sys.exit(0)
        input_data = json.loads(raw)
        prompt = input_data.get("prompt", "") or ""
        if not prompt:
            sys.exit(0)
        known_skills = load_skill_names()
        skill = detect_skill(prompt, known_skills)
        if skill:
            append_usage(skill, prompt)
    except Exception:
        pass  # Never fail — hook must not block Claude Code
    sys.exit(0)


if __name__ == "__main__":
    main()
