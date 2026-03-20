"""Skill Hub - Search, browse, and install Claude Code skills.

Searches skills.sh (REST API) and clawhub.ai (best-effort scrape),
then fetches SKILL.md from GitHub and registers skills locally.

Subcommands:
  browse                    Top 30 trending from skills.sh
  search <query>            Search skills.sh + clawhub.ai attempt
  trending [--source hot]   Trending/hot leaderboard
  install <source/skill>    Fetch SKILL.md from GitHub, register locally
  convert <github-url>      Convert any GitHub URL to local skill
"""

import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parent))
from config import summarize, save_note, VAULT_PATH, track

# ── Constants ────────────────────────────────────────────────────────────────

SKILLS_SH_API    = "https://skills.sh/api"
CLAWHUB_BASE     = "https://clawhub.ai"
GITHUB_RAW       = "https://raw.githubusercontent.com"
SKILLS_DIR       = VAULT_PATH / ".claude" / "skills"
SKILLS_JSON_PATH = VAULT_PATH / ".claude" / "skills.json"

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# ── AI Prompts ────────────────────────────────────────────────────────────────

GENERATE_SKILL_MD_PROMPT = """\
You are generating a SKILL.md file for a Claude Code skill registry.
Given sparse metadata about a skill (ID, source repo, install count), produce a \
valid SKILL.md with this exact structure:

---
name: {skill_id}
description: One sentence. Include "Use when..." phrasing. Max 25 words.
---

# {Name} (/{skill_id})

One-line explanation of what this skill does.

## Quick Start

```bash
npx skills add {source}/{skill_id}
```

## Notes

Brief note on what it does or any known usage patterns.

Rules:
- Frontmatter must be valid YAML between --- delimiters
- Do NOT invent features — only use what the metadata confirms
- Keep under 25 lines total
- Output ONLY the SKILL.md content, nothing else"""

SEARCH_CURATE_PROMPT = """\
Given a list of skills.sh search results, curate the 5-8 most relevant ones \
for a developer working with: Python, AI/LLM workflows, Obsidian knowledge management, \
and Claude Code.

For each pick, give:
- Skill name and source
- One sentence on why it's useful
- Install command: python3 _scripts/skill_hub.py install {source}/{skillId}

Use [[wikilinks]] for key concepts. No YAML frontmatter. Output in markdown."""


# ── skills.sh API ─────────────────────────────────────────────────────────────

def fetch_trending(source: str = "trending", limit: int = 30) -> list[dict]:
    """
    Fetch popular skills from skills.sh.
    skills.sh only exposes /api/search — trending/hot use curated seed queries.
    """
    # skills.sh only has /api/search; use broad queries to surface popular skills
    seed_queries = ["ai", "claude"] if source == "hot" else ["skill", "agent"]
    seen: dict[str, dict] = {}
    for q in seed_queries:
        results = search_skills_sh(q, limit=limit)
        for s in results:
            key = s.get("skillId") or s.get("name") or ""
            if key and key not in seen:
                seen[key] = s
        if len(seen) >= limit:
            break
    # Sort by installs descending
    ranked = sorted(seen.values(), key=lambda s: s.get("installs", 0), reverse=True)
    return ranked[:limit]


def search_skills_sh(query: str, limit: int = 30) -> list[dict]:
    """Search skills.sh API by query string. Returns list of skill dicts."""
    url = f"{SKILLS_SH_API}/search"
    try:
        resp = requests.get(url, params={"q": query, "limit": limit}, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        # API returns: {"query":..., "searchType":..., "skills":[...], "count":..., "duration_ms":...}
        if isinstance(data, dict) and "skills" in data:
            return data["skills"][:limit]
        if isinstance(data, list):
            return data[:limit]
        return []
    except Exception as e:
        print(f"⚠️  skills.sh search failed: {e}")
        return []


# ── clawhub.ai scraper ────────────────────────────────────────────────────────

def scrape_clawhub(query: str = "") -> tuple[list[dict], str]:
    """
    Attempt to scrape clawhub.ai for skills.
    Returns (results, note) — never raises.
    note is empty string on success, explanation on failure.
    """
    try:
        url = CLAWHUB_BASE if not query else f"{CLAWHUB_BASE}/search?q={query}"
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code in (403, 404, 500):
            return [], f"clawhub.ai returned HTTP {resp.status_code}; skipped"

        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(strip=True)

        # SPA detection heuristics
        if len(text) < 300:
            return [], "clawhub.ai requires JavaScript to render; skipped"
        if "enable JavaScript" in text or "enable javascript" in text.lower():
            return [], "clawhub.ai requires JavaScript; skipped"

        # Try to find skill links — look for GitHub hrefs in anchor tags
        results = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "github.com" in href:
                name = a.get_text(strip=True) or href.split("/")[-1]
                results.append({"name": name, "source": href, "installs": 0})

        if not results:
            return [], "clawhub.ai: no skill links parsed (SPA likely not rendered); skipped"

        return results, ""
    except requests.exceptions.ConnectionError:
        return [], "clawhub.ai unreachable; skipped"
    except requests.exceptions.Timeout:
        return [], "clawhub.ai timed out; skipped"
    except Exception as e:
        return [], f"clawhub.ai error: {e}; skipped"


# ── GitHub resolution ─────────────────────────────────────────────────────────

def _github_headers() -> dict:
    """Build GitHub request headers, with optional auth token."""
    h = dict(HEADERS)
    if GITHUB_TOKEN:
        h["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return h


def resolve_github_urls(source: str, skill_id: str) -> list[str]:
    """Return ordered list of raw GitHub URLs to try for SKILL.md."""
    base = f"{GITHUB_RAW}/{source}"
    candidates = []
    for branch in ("main", "master"):
        # Monorepo: skill lives in a named subdirectory
        candidates.append(f"{base}/{branch}/{skill_id}/SKILL.md")
        # Common alternative: skills/ subdirectory in monorepo
        candidates.append(f"{base}/{branch}/skills/{skill_id}/SKILL.md")
    for branch in ("main", "master"):
        # Single-repo: SKILL.md at root
        candidates.append(f"{base}/{branch}/SKILL.md")
    return candidates


def fetch_skill_md(urls: list[str]) -> tuple[Optional[str], Optional[str]]:
    """
    Try each URL in order. Return (content, used_url) on first 200,
    or (None, None) if all fail.
    """
    gh_headers = _github_headers()
    for url in urls:
        try:
            resp = requests.get(url, headers=gh_headers, timeout=15)
            if resp.status_code == 200 and resp.text.strip():
                return resp.text, url
            if resp.status_code in (403, 429):
                remaining = resp.headers.get("X-RateLimit-Remaining", "?")
                if remaining == "0" or resp.status_code == 429:
                    print(
                        "⚠️  GitHub rate limit hit. "
                        "Set GITHUB_TOKEN in .env to avoid limits."
                    )
                    return None, None
        except requests.exceptions.Timeout:
            continue
        except requests.exceptions.ConnectionError:
            continue
        except Exception:
            continue
    return None, None


# ── Parsing ───────────────────────────────────────────────────────────────────

def parse_frontmatter(content: str) -> dict:
    """Extract name and description from SKILL.md YAML frontmatter using regex."""
    result = {"name": "", "description": ""}
    # Match the opening --- block
    fm_match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not fm_match:
        return result
    block = fm_match.group(1)

    name_m = re.search(r"^name:\s*(.+)$", block, re.MULTILINE)
    if name_m:
        result["name"] = name_m.group(1).strip().strip("'\"")

    desc_m = re.search(r"^description:\s*(.+)$", block, re.MULTILINE)
    if desc_m:
        result["description"] = desc_m.group(1).strip().strip("'\"")

    return result


def extract_commands(content: str) -> list[str]:
    """Extract runnable commands from ```bash blocks in SKILL.md."""
    bash_blocks = re.findall(r"```(?:bash|sh)\n(.*?)```", content, re.DOTALL)
    commands = []
    seen = set()
    for block in bash_blocks:
        for line in block.splitlines():
            line = line.strip()
            # Prefer python3 script lines
            if line.startswith("python3 _scripts/") and line not in seen:
                commands.append(line)
                seen.add(line)
    # Fallback: npx skills add lines
    if not commands:
        for block in bash_blocks:
            for line in block.splitlines():
                line = line.strip()
                if line.startswith("npx skills") and line not in seen:
                    commands.append(line)
                    seen.add(line)
    return commands


def parse_install_arg(arg: str) -> tuple[str, str]:
    """
    Parse install spec into (source, skill_id).
    'anthropics/skills/claude-api' -> ('anthropics/skills', 'claude-api')
    'anthropics/claude-api'        -> ('anthropics', 'claude-api')
    """
    parts = arg.strip("/").split("/")
    if len(parts) < 2:
        raise ValueError(
            f"Invalid skill spec {arg!r}. Expected: owner/skill or owner/repo/skill-id"
        )
    skill_id = parts[-1]
    source = "/".join(parts[:-1])
    return source, skill_id


def convert_github_url(url: str) -> Optional[tuple[str, str]]:
    """
    Parse a GitHub URL into (source, skill_id).
    Handles:
      https://github.com/owner/repo
      https://github.com/owner/repo/tree/main/skill-id
    Returns None on unrecognized format.
    """
    parsed = urlparse(url)
    if "github.com" not in parsed.netloc:
        return None

    path_parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(path_parts) < 2:
        return None

    owner, repo = path_parts[0], path_parts[1]

    # Pattern: /owner/repo/tree/branch/skill-id
    if len(path_parts) >= 5 and path_parts[2] == "tree":
        skill_id = "/".join(path_parts[4:])  # everything after branch
        source = f"{owner}/{repo}"
        return source, skill_id.split("/")[-1]

    # Pattern: /owner/repo  (treat repo itself as single skill)
    return f"{owner}", repo


# ── AI fallback ───────────────────────────────────────────────────────────────

def generate_skill_md(
    skill_id: str,
    name: str,
    description: str,
    source: str,
    installs: int = 0,
) -> str:
    """Use AI to generate a SKILL.md when no remote one is found."""
    input_text = (
        f"Skill ID: {skill_id}\n"
        f"Display name: {name or skill_id}\n"
        f"Source repo: {source}\n"
        f"Known description: {description or 'N/A'}\n"
        f"Install count: {installs}\n"
    )
    prompt = GENERATE_SKILL_MD_PROMPT.replace("{skill_id}", skill_id).replace(
        "{source}", source
    ).replace("{Name}", (name or skill_id).replace("-", " ").title())
    return summarize(input_text, prompt)


# ── Registry management ───────────────────────────────────────────────────────

def load_skills_json() -> dict:
    """Load skills.json, returning empty structure on error."""
    try:
        return json.loads(SKILLS_JSON_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"skills": {}}


def save_skills_json(data: dict) -> None:
    """Write skills.json preserving all existing entries."""
    SKILLS_JSON_PATH.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def register_skill(skill_id: str, description: str, commands: list[str]) -> None:
    """Add or update a skill entry in skills.json."""
    data = load_skills_json()
    existing = "skills" in data and skill_id in data["skills"]
    data.setdefault("skills", {})[skill_id] = {
        "description": description,
        "commands": commands,
    }
    save_skills_json(data)
    action = "Updated" if existing else "Registered"
    print(f"  ✓ {action} '{skill_id}' in skills.json")


# ── Core install ──────────────────────────────────────────────────────────────

def install_skill(
    source: str,
    skill_id: str,
    no_ai: bool = False,
    meta: Optional[dict] = None,
) -> bool:
    """
    Fetch SKILL.md from GitHub and install locally.
    Returns True on success, False on failure.
    meta: optional dict with {name, description, installs} from registry search.
    """
    meta = meta or {}
    print(f"\n📦 Installing '{skill_id}' from {source}...")

    urls = resolve_github_urls(source, skill_id)
    content, used_url = fetch_skill_md(urls)

    if content is None:
        if no_ai:
            print(f"  ✗ No SKILL.md found at GitHub and --no-ai set. Skipping.")
            return False
        print(f"  ⚠️  No SKILL.md found. Generating with AI...")
        content = generate_skill_md(
            skill_id=skill_id,
            name=meta.get("name", skill_id),
            description=meta.get("description", ""),
            source=source,
            installs=meta.get("installs", 0),
        )
    else:
        print(f"  ✓ Fetched SKILL.md from {used_url}")

    # Parse frontmatter
    fm = parse_frontmatter(content)
    description = fm.get("description") or meta.get("description", f"Skill: {skill_id}")

    # Extract commands
    commands = extract_commands(content)
    if not commands:
        # Default convention-based command
        script_name = skill_id.replace("-", "_")
        commands = [f"python3 _scripts/{script_name}.py"]

    # Write SKILL.md
    install_path = SKILLS_DIR / skill_id / "SKILL.md"
    install_path.parent.mkdir(parents=True, exist_ok=True)
    install_path.write_text(content, encoding="utf-8")
    print(f"  ✓ Saved SKILL.md → {install_path.relative_to(VAULT_PATH)}")

    # Register in skills.json
    register_skill(skill_id, description, commands)

    print(f"\n✅ Installed '{skill_id}'")
    print(f"   Description: {description[:80]}{'...' if len(description) > 80 else ''}")
    print(f"   Commands:    {commands[0]}")

    track("skill_hub.py", "install", "success", skill_id=skill_id, source=source)
    return True


# ── Display helpers ───────────────────────────────────────────────────────────

def format_skill_table(skills: list[dict], show_install: bool = True) -> str:
    """Format skills as a markdown table."""
    if not skills:
        return "_No skills found._\n"

    if show_install:
        header = "| # | Name | Source | Installs | Install |\n|---|------|--------|----------|---------|"
        rows = []
        for i, s in enumerate(skills, 1):
            name = s.get("name") or s.get("skillId") or "?"
            source = s.get("source") or "?"
            installs = s.get("installs", 0)
            skill_id = s.get("skillId") or name
            install_cmd = f"`install {source}/{skill_id}`"
            rows.append(f"| {i} | **{name}** | `{source}` | {installs:,} | {install_cmd} |")
        return header + "\n" + "\n".join(rows)
    else:
        header = "| # | Name | Source | Installs |\n|---|------|--------|----------|"
        rows = []
        for i, s in enumerate(skills, 1):
            name = s.get("name") or s.get("skillId") or "?"
            source = s.get("source") or "?"
            installs = s.get("installs", 0)
            rows.append(f"| {i} | **{name}** | `{source}` | {installs:,} |")
        return header + "\n" + "\n".join(rows)


def build_browse_note(skills: list[dict], source_label: str) -> str:
    """Build a full Obsidian note for saving to Sources/."""
    today = date.today().strftime("%Y-%m-%d")
    table = format_skill_table(skills)
    return (
        f"# Skill Hub — {source_label}\n\n"
        f"> Fetched: {today} | Source: skills.sh\n\n"
        f"## Skills\n\n"
        f"{table}\n\n"
        f"## Install a Skill\n\n"
        f"```bash\n"
        f"python3 _scripts/skill_hub.py install <source/skill_id>\n"
        f"```\n"
    )


# ── Subcommand handlers ───────────────────────────────────────────────────────

def cmd_browse(args) -> int:
    """Top 30 trending from skills.sh."""
    print("🔍 Fetching trending skills from skills.sh...")
    skills = fetch_trending("trending", limit=30)
    if not skills:
        print("No results. Check your connection.")
        return 1

    print(f"\nTop {len(skills)} Trending Skills (skills.sh)\n")
    print(format_skill_table(skills))

    if args.save:
        note = build_browse_note(skills, "Trending")
        today = date.today().strftime("%Y-%m-%d")
        save_note(f"Sources/Skill Hub Trending - {today}.md", note)

    return 0


def cmd_trending(args) -> int:
    """Trending or hot leaderboard."""
    source = "hot" if args.source == "hot" else "trending"
    label = "Hot" if source == "hot" else "Trending"
    print(f"🔍 Fetching {label} skills from skills.sh...")
    skills = fetch_trending(source, limit=30)
    if not skills:
        print("No results.")
        return 1

    print(f"\n{label} Skills (skills.sh)\n")
    print(format_skill_table(skills))

    if args.save:
        note = build_browse_note(skills, label)
        today = date.today().strftime("%Y-%m-%d")
        save_note(f"Sources/Skill Hub {label} - {today}.md", note)

    return 0


def cmd_search(args) -> int:
    """Search skills.sh + attempt clawhub.ai."""
    print(f"🔍 Searching for '{args.query}'...")

    # Primary: skills.sh
    sh_results = search_skills_sh(args.query, limit=args.limit)
    print(f"  skills.sh: {len(sh_results)} results")

    # Secondary: clawhub.ai (best-effort)
    ch_results, ch_note = scrape_clawhub(args.query)
    if ch_note:
        print(f"  clawhub.ai: {ch_note}")
    else:
        print(f"  clawhub.ai: {len(ch_results)} results")

    # Merge & deduplicate by name
    seen_names = {s.get("name") or s.get("skillId") for s in sh_results}
    merged = list(sh_results)
    for r in ch_results:
        if r.get("name") not in seen_names:
            merged.append(r)
            seen_names.add(r.get("name"))

    if not merged:
        print("No results found.")
        return 1

    if not args.no_ai and len(merged) > 5:
        print("\n🤖 AI curation...")
        raw_list = "\n".join(
            f"- {s.get('name') or s.get('skillId')}: source={s.get('source')}, installs={s.get('installs', 0)}"
            for s in merged
        )
        curated = summarize(raw_list, SEARCH_CURATE_PROMPT)
        print("\n" + curated)
        if args.save:
            today = date.today().strftime("%Y-%m-%d")
            note = f"# Skill Hub Search: {args.query}\n\n> {today}\n\n{curated}\n\n## All Results\n\n{format_skill_table(merged)}"
            save_note(f"Sources/Skill Hub Search - {today}.md", note)
    else:
        print(f"\nSearch Results for '{args.query}' ({len(merged)} total)\n")
        print(format_skill_table(merged))
        if args.save:
            today = date.today().strftime("%Y-%m-%d")
            note = build_browse_note(merged, f"Search: {args.query}")
            save_note(f"Sources/Skill Hub Search - {today}.md", note)

    return 0


def cmd_install(args) -> int:
    """Fetch and install a skill locally."""
    try:
        source, skill_id = parse_install_arg(args.skill)
    except ValueError as e:
        print(f"Error: {e}")
        return 1

    ok = install_skill(source, skill_id, no_ai=args.no_ai)
    return 0 if ok else 1


def cmd_convert(args) -> int:
    """Convert a GitHub URL to local skill."""
    parsed = convert_github_url(args.url)
    if parsed is None:
        print(f"Error: Unrecognized GitHub URL format: {args.url}")
        print("Expected formats:")
        print("  https://github.com/owner/repo")
        print("  https://github.com/owner/repo/tree/main/skill-id")
        return 1

    source, skill_id = parsed
    print(f"Resolved: source={source!r}, skill_id={skill_id!r}")
    ok = install_skill(source, skill_id, no_ai=args.no_ai)
    return 0 if ok else 1


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Search, browse, and install Claude Code skills from skills.sh and clawhub.ai",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Browse top 30 trending skills
  python3 _scripts/skill_hub.py browse

  # Search for skills
  python3 _scripts/skill_hub.py search "obsidian"

  # Get hot skills, save to vault
  python3 _scripts/skill_hub.py trending --source hot --save

  # Install a skill from GitHub (monorepo format)
  python3 _scripts/skill_hub.py install anthropics/skills/claude-api

  # Install from two-part spec
  python3 _scripts/skill_hub.py install owner/my-skill

  # Convert any GitHub URL
  python3 _scripts/skill_hub.py convert https://github.com/anthropics/skills
""",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # browse
    p_browse = sub.add_parser("browse", help="Top 30 trending from skills.sh")
    p_browse.add_argument("--save", "-s", action="store_true", help="Save to Sources/")

    # trending
    p_trending = sub.add_parser("trending", help="Trending or hot leaderboard")
    p_trending.add_argument(
        "--source", choices=["skills-sh", "hot"], default="skills-sh",
        help="skills-sh = trending (default), hot = hot leaderboard"
    )
    p_trending.add_argument("--save", "-s", action="store_true", help="Save to Sources/")

    # search
    p_search = sub.add_parser("search", help="Search skills.sh + clawhub.ai attempt")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("--limit", "-n", type=int, default=30, help="Max results (default 30)")
    p_search.add_argument("--no-ai", action="store_true", help="Skip AI curation")
    p_search.add_argument("--save", "-s", action="store_true", help="Save results to Sources/")

    # install
    p_install = sub.add_parser("install", help="Fetch SKILL.md from GitHub and install locally")
    p_install.add_argument(
        "skill",
        help="Skill spec: owner/repo/skill-id or owner/skill-id (e.g. anthropics/skills/claude-api)"
    )
    p_install.add_argument("--no-ai", action="store_true", help="Skip AI fallback if no SKILL.md found")

    # convert
    p_convert = sub.add_parser("convert", help="Convert a GitHub URL to local skill")
    p_convert.add_argument("url", help="GitHub repo or tree URL")
    p_convert.add_argument("--no-ai", action="store_true", help="Skip AI fallback")

    args = parser.parse_args()

    dispatch = {
        "browse":   cmd_browse,
        "trending": cmd_trending,
        "search":   cmd_search,
        "install":  cmd_install,
        "convert":  cmd_convert,
    }

    try:
        return dispatch[args.command](args)
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 130
    except Exception as e:
        print(f"Error: {e}")
        track("skill_hub.py", getattr(args, "command", "unknown"), "failed", error=str(e))
        return 1


if __name__ == "__main__":
    sys.exit(main())
