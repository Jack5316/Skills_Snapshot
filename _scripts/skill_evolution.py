"""Skill Evolution Engine — observe, score, and improve the PAI skill ecosystem.

Implements the full EvoMap + BotLearn self-evolution loop:

  EvoMap (Genome Evolution Protocol):
    - GDI scoring: fitness = usage(35%) + recency(30%) + content quality(20%) + trigger clarity(15%)
    - Genes: content-addressable improvement strategies stored in _logs/gene_pool.json
    - Capsules: validated fixes with confidence scores (successes/applications)
    - Gene inheritance: proven strategies are tried first before burning AI tokens
    - Gene types: repair | optimize | innovate

  BotLearn (compounding skill cycles):
    - Every successful improvement extracts a reusable gene
    - Gene confidence grows with each successful application
    - The pool compounds: system gets faster and cheaper to evolve over time

  Data flow:
    skill_tracker_hook.py → skill_usage.json → GDI scoring → evolve (tries gene pool first)
    → on success: extract gene → gene_pool.json → next cycle reuses proven strategies

Modes:
    fitness     Print GDI scores for all skills (deterministic, no AI)
    evolve      Improve underperforming SKILL.md files (gene pool first, then AI fallback)
    gene        Manage the gene pool (list, apply, stats)
    synthesize  Detect patterns that warrant new skill creation
    report      Weekly fitness report → Sources/Skill Fitness Report - YYYY-MM-DD.md

Usage:
    python3 _scripts/skill_evolution.py fitness [--priority high|medium|low|healthy]
    python3 _scripts/skill_evolution.py evolve --skill <name>
    python3 _scripts/skill_evolution.py evolve --all --priority high --confirm
    python3 _scripts/skill_evolution.py gene list [--type repair|optimize|innovate]
    python3 _scripts/skill_evolution.py gene stats
    python3 _scripts/skill_evolution.py gene apply --id <id> --skill <name>
    python3 _scripts/skill_evolution.py synthesize
    python3 _scripts/skill_evolution.py report [--no-save]
"""

import argparse
import hashlib
import json
import math
import re
import shutil
import sys
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Set

sys.path.insert(0, str(Path(__file__).parent))
from config import summarize, save_note, VAULT_PATH, track

# ── Paths ─────────────────────────────────────────────────────────────────────
SKILLS_DIR = VAULT_PATH / ".claude" / "skills"
SKILLS_JSON_PATH = VAULT_PATH / ".claude" / "skills.json"
USAGE_LOG = VAULT_PATH / "_logs" / "skill_usage.json"
BACKUPS_DIR = VAULT_PATH / "_logs" / "skill_backups"
APPLIED_LOG = VAULT_PATH / "_logs" / "skill_evolution_applied.json"
GENE_POOL_PATH = VAULT_PATH / "_logs" / "gene_pool.json"

# ── AI Prompts ─────────────────────────────────────────────────────────────────
SKILL_IMPROVE_SYSTEM = """\
You are improving a Claude Code SKILL.md file to make it more discoverable and useful.

A SKILL.md has two parts:
1. YAML frontmatter with `name` and `description` fields (between --- delimiters)
2. Body with usage instructions

The `description` frontmatter field is the PRIMARY TRIGGER MECHANISM — Claude reads it
to decide when to invoke this skill automatically. It must be precise.

Rules for your rewrite:
1. `description`: under 35 words, MUST contain "Use when..." phrasing, list 2-3 specific
   user phrases or /commands that trigger this skill.
2. Body must have a ## Usage section with at least one ```bash code block.
3. Body must have a ## Output section showing example output path (e.g. Sources/...).
4. Do NOT invent features not in the original SKILL.md.
5. Keep total length under 50 lines.
6. Output ONLY the new SKILL.md content, starting with ---
   No commentary, no explanation before or after."""

GOODHART_PROMPT = """\
You are reviewing skill fitness data for a personal AI knowledge management system (PAI vault).
Each skill is a reusable workflow unit. High GDI = frequently used + recently used + well-written.

Fitness data (top skills by GDI):
{fitness_data}

Answer in 2-3 concise sentences:
1. Which specific skills might have inflated GDI that doesn't reflect genuine user value?
   (e.g. skills called by automated org scripts rather than direct user intent)
2. Are there any surprising capability gaps — task types that should have a skill but don't?

Be specific, name actual skill names."""


# ── Data Structures ────────────────────────────────────────────────────────────
@dataclass
class FitnessScore:
    skill_name: str
    gdi: float
    usage_frequency: float
    recency_score: float
    content_quality: float
    trigger_clarity: float
    use_count_30d: int
    days_since_use: int
    priority: str  # high / medium / low / healthy


@dataclass
class Gene:
    """EvoMap-inspired reusable improvement strategy (content-addressable capsule).

    A Gene is extracted from every successful SKILL.md improvement.
    It captures the pattern: what was broken (trigger) + how it was fixed (strategy).
    Confidence compounds with each successful application — BotLearn's compounding loop.
    """
    gene_id: str        # SHA256(trigger|strategy)[:12] — content-addressable
    gene_type: str      # repair | optimize | innovate
    trigger: str        # condition that activates this gene (diagnosis excerpt)
    strategy: str       # what the improvement did (diff summary)
    validation: str     # grep/check to confirm it worked
    confidence: float   # successes / max(applications, 1) — grows with reuse
    applications: int   # total times attempted
    successes: int      # times validated as successful
    created: str        # YYYY-MM-DD
    last_applied: str   # YYYY-MM-DD


# ── Gene Pool (EvoMap GEP) ─────────────────────────────────────────────────────
def _gene_id(trigger: str, strategy: str) -> str:
    return hashlib.sha256(f"{trigger}|{strategy}".encode()).hexdigest()[:12]


def load_gene_pool() -> List[Gene]:
    if not GENE_POOL_PATH.exists():
        return []
    try:
        raw = json.loads(GENE_POOL_PATH.read_text())
        return [Gene(**g) for g in raw]
    except Exception:
        return []


def save_gene_pool(genes: List[Gene]) -> None:
    GENE_POOL_PATH.parent.mkdir(parents=True, exist_ok=True)
    GENE_POOL_PATH.write_text(
        json.dumps([asdict(g) for g in genes], indent=2, ensure_ascii=False)
    )


def extract_gene_from_improvement(
    diagnosis: str, old_content: str, new_content: str
) -> Optional[Gene]:
    """After a successful skill improvement, crystallize the pattern as a Gene.

    The trigger is derived from the diagnosis issues.
    The strategy is a compact diff summary (what structural elements were added).
    """
    today = datetime.now().strftime("%Y-%m-%d")

    # Determine gene type from diagnosis
    diag_lower = diagnosis.lower()
    if "missing" in diag_lower or "short" in diag_lower:
        gene_type = "repair"
    elif "trigger" in diag_lower or "clarity" in diag_lower:
        gene_type = "optimize"
    else:
        gene_type = "innovate"

    # Derive strategy by comparing what structural elements changed
    added = []
    if "## Output" not in old_content and "## Output" in new_content:
        added.append("added ## Output section")
    if "## Usage" not in old_content and "## Usage" in new_content:
        added.append("added ## Usage section with bash examples")
    if "use when" not in old_content.lower() and "use when" in new_content.lower():
        added.append('added "Use when" trigger phrasing to description')
    if "```" not in old_content and "```" in new_content:
        added.append("added code block examples")
    # Check description length change
    old_desc = re.search(r"^description:\s*(.+)", old_content, re.MULTILINE)
    new_desc = re.search(r"^description:\s*(.+)", new_content, re.MULTILINE)
    if old_desc and new_desc:
        old_words = len(old_desc.group(1).split())
        new_words = len(new_desc.group(1).split())
        if new_words > old_words + 3:
            added.append(f"expanded description from {old_words} to {new_words} words")
        elif old_words > 35 and new_words <= 35:
            added.append(f"shortened description from {old_words} to {new_words} words")

    if not added:
        added.append("rewrote SKILL.md for clarity and trigger precision")

    strategy = "; ".join(added)
    trigger = diagnosis[:120]  # key condition that triggered this gene
    validation = "SKILL.md score improves after rewrite"

    gid = _gene_id(trigger, strategy)
    return Gene(
        gene_id=gid,
        gene_type=gene_type,
        trigger=trigger,
        strategy=strategy,
        validation=validation,
        confidence=1.0,
        applications=1,
        successes=1,
        created=today,
        last_applied=today,
    )


def add_gene_to_pool(gene: Gene) -> None:
    """Merge a new gene into the pool. If gene_id already exists, increment confidence."""
    pool = load_gene_pool()
    for existing in pool:
        if existing.gene_id == gene.gene_id:
            existing.applications += 1
            existing.successes += 1
            existing.confidence = existing.successes / existing.applications
            existing.last_applied = gene.last_applied
            save_gene_pool(pool)
            return
    pool.append(gene)
    save_gene_pool(pool)


def find_matching_genes(diagnosis: str, min_confidence: float = 0.6) -> List[Gene]:
    """Find genes from the pool whose trigger overlaps with the current diagnosis.

    Returns genes sorted by confidence desc — highest-confidence proven strategies first.
    This is EvoMap's inheritance mechanism: one agent's proven fix becomes available to all.
    """
    pool = load_gene_pool()
    if not pool:
        return []

    diag_words = set(diagnosis.lower().split())
    scored = []
    for g in pool:
        if g.confidence < min_confidence:
            continue
        trigger_words = set(g.trigger.lower().split())
        overlap = len(trigger_words & diag_words)
        if overlap >= 3:  # at least 3 meaningful words in common
            scored.append((overlap, g))

    scored.sort(key=lambda x: (x[0], x[1].confidence), reverse=True)
    return [g for _, g in scored]


def apply_gene_to_skill(
    gene: Gene, skill_name: str, current_content: str
) -> Optional[str]:
    """Attempt to apply a gene's strategy directly without AI, using templates.

    Returns improved content if gene could be applied deterministically,
    else None (caller should fall back to AI generation).
    """
    content = current_content
    changed = False

    if "added ## Output section" in gene.strategy and "## Output" not in content:
        content += "\n\n## Output\n\nSaves to `Sources/{Name} - YYYY-MM-DD.md`\n"
        changed = True

    if "added ## Usage section" in gene.strategy and "## Usage" not in content:
        content += "\n\n## Usage\n\n```bash\n# Run the skill\n```\n"
        changed = True

    if 'added "Use when" trigger phrasing' in gene.strategy:
        # Update description line if it lacks "Use when"
        desc_match = re.search(r"^(description:\s*)(.+)", content, re.MULTILINE)
        if desc_match and "use when" not in desc_match.group(2).lower():
            old_desc = desc_match.group(2)
            new_desc = f"Use when user asks for {old_desc.rstrip('.')}. {old_desc}"[:80]
            content = content.replace(
                desc_match.group(0),
                f"{desc_match.group(1)}{new_desc}"
            )
            changed = True

    return content if changed else None


# ── Data Loaders ───────────────────────────────────────────────────────────────
def load_usage_log() -> List[dict]:
    if not USAGE_LOG.exists():
        return []
    try:
        data = json.loads(USAGE_LOG.read_text())
        return data if isinstance(data, list) else []
    except Exception:
        return []


def get_all_skill_names() -> List[str]:
    """Collect skill names from both skills.json and the skills directory."""
    names: Set[str] = set()
    if SKILLS_JSON_PATH.exists():
        try:
            data = json.loads(SKILLS_JSON_PATH.read_text())
            names.update(data.get("skills", {}).keys())
        except Exception:
            pass
    if SKILLS_DIR.exists():
        for d in SKILLS_DIR.iterdir():
            if d.is_dir() and (d / "SKILL.md").exists():
                names.add(d.name)
    return sorted(names)


# ── Scoring ────────────────────────────────────────────────────────────────────
def score_skill(skill_name: str, usage_events: List[dict]) -> FitnessScore:
    now = datetime.now()
    cutoff_30d = now - timedelta(days=30)

    # Parse timestamps for this skill
    skill_ts: list[datetime] = []
    for e in usage_events:
        if e.get("skill") == skill_name:
            try:
                skill_ts.append(datetime.fromisoformat(e["ts"]))
            except Exception:
                pass

    # 1. Usage frequency (last 30 days) — log-normalized
    recent_count = sum(1 for ts in skill_ts if ts > cutoff_30d)
    usage_frequency = min(1.0, math.log1p(recent_count) / math.log1p(20))

    # 2. Recency — exponential decay over 30-day half-life
    if skill_ts:
        last_use = max(skill_ts)
        days_since = (now - last_use).days
    else:
        days_since = 365
    recency_score = math.exp(-days_since / 30)

    # 3. Content quality — static SKILL.md analysis (no AI)
    content_quality = 0.0
    trigger_clarity = 0.0
    skill_md_path = SKILLS_DIR / skill_name / "SKILL.md"

    if skill_md_path.exists():
        content = skill_md_path.read_text()

        # Content quality: structural completeness
        cq = 0.0
        if re.search(r"^description:\s*.{15,}", content, re.MULTILINE):
            cq += 0.25  # has a meaningful description
        if "## Usage" in content and "```" in content:
            cq += 0.25  # has Usage section with code
        if "use when" in content.lower() or "when user" in content.lower():
            cq += 0.25  # has trigger phrasing
        if "## Output" in content:
            cq += 0.15  # has Output section
        desc_m = re.search(r"^description:\s*(.+)", content, re.MULTILINE)
        if desc_m and 0 < len(desc_m.group(1).split()) <= 35:
            cq += 0.10  # concise description
        content_quality = min(1.0, cq)

        # Trigger clarity: how precisely does it specify when to invoke
        tc = 0.0
        desc_lower = content.lower()
        trigger_hits = len(re.findall(r"use when|when user|when the user|/[\w-]", desc_lower))
        tc += min(0.4, trigger_hits * 0.1)
        if re.search(r"```(?:bash|sh)\n", content):
            tc += 0.3  # has bash examples
        if any(w in desc_lower for w in ["use when", "invoke", "trigger", "run when"]):
            tc += 0.3  # explicit trigger language
        trigger_clarity = min(1.0, tc)

    # Composite GDI
    gdi = (
        usage_frequency * 0.35
        + recency_score * 0.30
        + content_quality * 0.20
        + trigger_clarity * 0.15
    )

    if gdi < 0.3:
        priority = "high"
    elif gdi < 0.5:
        priority = "medium"
    elif gdi < 0.65:
        priority = "low"
    else:
        priority = "healthy"

    return FitnessScore(
        skill_name=skill_name,
        gdi=round(gdi, 3),
        usage_frequency=round(usage_frequency, 3),
        recency_score=round(recency_score, 3),
        content_quality=round(content_quality, 3),
        trigger_clarity=round(trigger_clarity, 3),
        use_count_30d=recent_count,
        days_since_use=days_since,
        priority=priority,
    )


def score_all_skills(usage_events: Optional[List[dict]] = None) -> List[FitnessScore]:
    if usage_events is None:
        usage_events = load_usage_log()
    names = get_all_skill_names()
    return [score_skill(name, usage_events) for name in names]


# ── Display ────────────────────────────────────────────────────────────────────
PRIORITY_COLORS = {"high": "🔴", "medium": "🟡", "low": "🟠", "healthy": "🟢"}


def print_fitness_table(scores: List[FitnessScore], priority_filter: Optional[str] = None) -> None:
    if priority_filter:
        scores = [s for s in scores if s.priority == priority_filter]

    scores = sorted(scores, key=lambda s: s.gdi)

    total = len(scores)
    if total == 0:
        print(f"No skills found with priority={priority_filter}")
        return

    healthy = sum(1 for s in scores if s.priority == "healthy")
    high = sum(1 for s in scores if s.priority == "high")

    print(f"\nSkill Fitness Report — {datetime.now().strftime('%Y-%m-%d')}")
    print(f"Total: {total}  |  🟢 Healthy: {healthy}  |  🔴 High priority: {high}\n")

    header = f"{'P':2}  {'Skill':<28}  {'GDI':>5}  {'Use/30d':>7}  {'Days':>5}  {'CQ':>4}  {'TC':>4}"
    print(header)
    print("-" * len(header))

    for s in scores:
        icon = PRIORITY_COLORS.get(s.priority, "·")
        days_str = "never" if s.days_since_use >= 365 else str(s.days_since_use)
        print(
            f"{icon}  {s.skill_name:<28}  {s.gdi:>5.3f}  {s.use_count_30d:>7}  "
            f"{days_str:>5}  {s.content_quality:>4.2f}  {s.trigger_clarity:>4.2f}"
        )

    print(f"\nLegend: GDI=composite score, CQ=content quality, TC=trigger clarity")


# ── Evolution ──────────────────────────────────────────────────────────────────
def build_diagnosis(score: FitnessScore) -> str:
    """Build a human-readable diagnosis of what is weak about the skill."""
    parts = []  # type: List[str]

    skill_md_path = SKILLS_DIR / score.skill_name / "SKILL.md"
    if score.content_quality < 0.5 and skill_md_path.exists():
        content = skill_md_path.read_text()
        issues = []  # type: List[str]
        if not re.search(r"^description:\s*.{15,}", content, re.MULTILINE):
            issues.append("description too short or missing")
        if "use when" not in content.lower() and "when user" not in content.lower():
            issues.append('missing "Use when" trigger phrasing')
        if "## Usage" not in content or "```" not in content:
            issues.append("missing Usage section with code examples")
        if "## Output" not in content:
            issues.append("missing Output section")
        label = ", ".join(issues) if issues else "poor structure"
        parts.append(f"Content quality LOW ({score.content_quality:.2f}/1.0): {label}.")

    if score.trigger_clarity < 0.3:
        parts.append(
            f"Trigger clarity LOW ({score.trigger_clarity:.2f}/1.0): "
            "description lacks specific trigger conditions or examples."
        )

    if score.days_since_use >= 365:
        parts.append("Never invoked (recency: 0.0). Consider whether this skill is still needed.")
    elif score.days_since_use > 30:
        parts.append(f"Not used in {score.days_since_use} days (recency: {score.recency_score:.2f}).")

    if not parts:
        parts.append(f"GDI is {score.gdi:.3f} — moderate performance across all dimensions.")

    return " ".join(parts)


def backup_skill(skill_name: str) -> Path:
    """Create a timestamped backup in _logs/skill_backups/{name}/{ts}/SKILL.md."""
    source = SKILLS_DIR / skill_name / "SKILL.md"
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUPS_DIR / skill_name / ts / "SKILL.md"
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, backup_path)
    return backup_path


def log_applied_improvement(skill_name: str, old_content: str, new_content: str, score: FitnessScore) -> None:
    APPLIED_LOG.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict] = []
    if APPLIED_LOG.exists():
        try:
            existing = json.loads(APPLIED_LOG.read_text())
        except Exception:
            pass
    existing.append({
        "ts": datetime.now().isoformat(),
        "skill": skill_name,
        "gdi_before": score.gdi,
        "old_preview": old_content[:300],
        "new_preview": new_content[:300],
    })
    APPLIED_LOG.write_text(json.dumps(existing, indent=2, ensure_ascii=False))


def evolve_skill(score: FitnessScore, dry_run: bool = False, confirm: bool = False) -> bool:
    """AI-rewrite one skill's SKILL.md. Returns True on success."""
    name = score.skill_name
    skill_md_path = SKILLS_DIR / name / "SKILL.md"

    if not skill_md_path.exists():
        print(f"  [skip] {name}: no SKILL.md in skills directory")
        return False

    # If low score is purely from non-usage (text is fine), don't rewrite
    if score.content_quality >= 0.65 and score.trigger_clarity >= 0.45:
        print(
            f"  [flag] {name}: low GDI is from non-usage, not content quality. "
            "Possibly orphaned — consider retiring."
        )
        return False

    diagnosis = build_diagnosis(score)
    current_content = skill_md_path.read_text()

    print(f"\n  Skill: {name} (GDI={score.gdi:.3f})")
    print(f"  Diagnosis: {diagnosis}")

    if confirm:
        resp = input(f"  Apply AI improvement to {name}? [y/N] ").strip().lower()
        if resp != "y":
            print("  Skipped.")
            return False

    # ── Gene pool first (EvoMap inheritance) ──────────────────────────────────
    # Try proven strategies from the pool before burning AI tokens.
    improved = None
    gene_used = None
    matching_genes = find_matching_genes(diagnosis)

    if matching_genes:
        best_gene = matching_genes[0]
        print(f"  🧬 Gene pool hit: '{best_gene.gene_id}' "
              f"(conf={best_gene.confidence:.2f}, type={best_gene.gene_type})")
        print(f"     Strategy: {best_gene.strategy}")
        candidate = apply_gene_to_skill(best_gene, name, current_content)
        if candidate and candidate != current_content:
            improved = candidate
            gene_used = best_gene
            print("  ✓ Applied gene deterministically (no AI call needed)")

    # ── AI fallback ────────────────────────────────────────────────────────────
    if improved is None:
        print("  Generating improved SKILL.md via AI...")
        user_msg = f"""Skill to improve: {name}

Diagnosis of weaknesses:
{diagnosis}

Current SKILL.md:
{current_content}

Rewrite this SKILL.md to fix the identified weaknesses."""
        try:
            improved = summarize(user_msg, SKILL_IMPROVE_SYSTEM)
        except Exception as e:
            print(f"  [error] AI generation failed: {e}")
            return False

        if not improved.strip().startswith("---"):
            print("  [error] Generated content doesn't start with ---; skipping.")
            return False

    if dry_run:
        print(f"  [dry-run] Preview:\n{improved[:400]}\n...")
        return True

    # Backup then apply
    backup_path = backup_skill(name)
    print(f"  Backed up original to: {backup_path}")

    skill_md_path.write_text(improved)
    print(f"  Applied: {skill_md_path}")

    log_applied_improvement(name, current_content, improved, score)

    # ── Extract gene from this improvement (BotLearn compounding) ──────────────
    if gene_used:
        # Existing gene was confirmed — increment its confidence
        gene_used.applications += 1
        gene_used.successes += 1
        gene_used.confidence = gene_used.successes / gene_used.applications
        gene_used.last_applied = datetime.now().strftime("%Y-%m-%d")
        add_gene_to_pool(gene_used)
        print(f"  🧬 Gene '{gene_used.gene_id}' confidence updated: {gene_used.confidence:.2f}")
    else:
        # New improvement — extract a gene for future reuse
        new_gene = extract_gene_from_improvement(diagnosis, current_content, improved)
        if new_gene:
            add_gene_to_pool(new_gene)
            print(f"  🧬 New gene extracted: '{new_gene.gene_id}' "
                  f"({new_gene.gene_type}) → added to pool")

    track("skill_evolution", "evolve", "success", skill=name, gdi_before=score.gdi)
    return True


# ── Synthesizer ────────────────────────────────────────────────────────────────
def find_skill_candidates() -> List[dict]:
    """Detect patterns suggesting new skills should be created."""
    usage_events = load_usage_log()
    known_skills = set(get_all_skill_names())
    candidates = []  # type: List[dict]

    # 1. Scripts in _scripts/ with no skill wrapper
    # Strip common suffixes when deriving candidate skill name
    SKIP_SCRIPTS = {
        "config.py", "skill_tracker_hook.py", "skill_evolution.py",
        "skill_evolution_report.py", "org_skill.py",
    }
    STRIP_SUFFIXES = ["-digest", "-summary", "-skill", "-notes", "-query",
                      "-capture", "-track", "-publish", "-cleaner", "-manager",
                      "-analysis", "-synthesis", "-newsletter"]

    scripts_dir = VAULT_PATH / "_scripts"
    if scripts_dir.exists():
        for script in scripts_dir.glob("*.py"):
            if script.name.startswith("_") or script.name in SKIP_SCRIPTS:
                continue
            candidate_name = script.stem.replace("_", "-")

            # Try stripping known suffixes to find aliased skills
            normalized = candidate_name
            for suffix in STRIP_SUFFIXES:
                if normalized.endswith(suffix):
                    normalized = normalized[: -len(suffix)]
                    break

            # Skip if exact or normalized name already has a skill
            if candidate_name in known_skills or normalized in known_skills:
                continue

            candidates.append({
                "type": "unwrapped_script",
                "candidate_skill": candidate_name,
                "script": script.name,
                "frequency": 0,
            })

    # 2. Near-miss queries: /skill X where X is unknown
    near_miss = {}  # type: Dict[str, int]
    for event in usage_events:
        query = event.get("query", "")
        detected_skill = event.get("skill")
        if not detected_skill:
            m = re.search(r"/skill\s+([\w-]+)", query, re.IGNORECASE)
            if m:
                name = m.group(1)
                if name not in known_skills:
                    near_miss[name] = near_miss.get(name, 0) + 1

    for name, count in near_miss.items():
        if count >= 2:
            candidates.append({
                "type": "near_miss",
                "candidate_skill": name,
                "script": None,
                "frequency": count,
            })

    return candidates


# ── Report ─────────────────────────────────────────────────────────────────────
def generate_report(scores: List[FitnessScore]) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    total = len(scores)
    by_priority = {p: [s for s in scores if s.priority == p] for p in ("high", "medium", "low", "healthy")}  # type: Dict[str, List[FitnessScore]]
    never_used = sum(1 for s in scores if s.days_since_use >= 365)

    top_used = sorted(scores, key=lambda s: s.use_count_30d, reverse=True)[:10]
    high_list = sorted(by_priority["high"], key=lambda s: s.gdi)[:20]
    candidates = find_skill_candidates()

    # Goodhart check via AI
    fitness_summary = "\n".join(
        f"{s.skill_name}: GDI={s.gdi:.3f}, uses_30d={s.use_count_30d}, "
        f"content={s.content_quality:.2f}, trigger={s.trigger_clarity:.2f}"
        for s in sorted(scores, key=lambda s: s.gdi, reverse=True)[:40]
    )
    try:
        goodhart_text = summarize(
            fitness_summary,
            GOODHART_PROMPT.format(fitness_data=fitness_summary),
        )
    except Exception as e:
        goodhart_text = f"(AI analysis unavailable: {e})"

    lines = [
        f"# Skill Fitness Report — {today}",
        "",
        "## Summary",
        f"- Total skills tracked: {total}",
        f"- 🟢 Healthy (GDI ≥ 0.65): {len(by_priority['healthy'])}",
        f"- 🟠 Low priority (0.5–0.65): {len(by_priority['low'])}",
        f"- 🟡 Medium priority (0.3–0.5): {len(by_priority['medium'])}",
        f"- 🔴 High priority (< 0.3): {len(by_priority['high'])}",
        f"- Never invoked (30d window): {never_used}",
        f"- New skill candidates detected: {len(candidates)}",
        "",
        "## Top 10 Most Used Skills (Last 30 Days)",
        "| Skill | Uses | GDI | Priority |",
        "|-------|------|-----|----------|",
    ]
    for s in top_used:
        lines.append(f"| {s.skill_name} | {s.use_count_30d} | {s.gdi:.3f} | {s.priority} |")

    lines.extend([
        "",
        "## 🔴 High Priority — Needs Improvement",
    ])
    if high_list:
        lines.extend([
            "| Skill | GDI | Content Quality | Trigger Clarity | Days Since Use |",
            "|-------|-----|----------------|----------------|----------------|",
        ])
        for s in high_list:
            days_str = "never" if s.days_since_use >= 365 else str(s.days_since_use)
            lines.append(
                f"| {s.skill_name} | {s.gdi:.3f} | {s.content_quality:.2f} "
                f"| {s.trigger_clarity:.2f} | {days_str} |"
            )
        lines.extend([
            "",
            "To improve high-priority skills:",
            "```bash",
            "python3 _scripts/skill_evolution.py evolve --all --priority high --confirm",
            "```",
        ])
    else:
        lines.append("No high priority skills — ecosystem is healthy!")

    if candidates:
        lines.extend(["", "## New Skill Candidates"])
        for c in candidates:
            if c["type"] == "near_miss":
                lines.append(f"- `{c['candidate_skill']}`: requested {c['frequency']}x, no matching skill exists")
            elif c["type"] == "unwrapped_script":
                lines.append(f"- `{c['candidate_skill']}`: script `{c['script']}` has no SKILL.md wrapper")

    lines.extend([
        "",
        "## Goodhart Resistance Check",
        "",
        goodhart_text,
        "",
        "---",
        f"*Generated by `skill_evolution.py report` on {today}*",
        "",
        "To act on this report:",
        "```bash",
        "python3 _scripts/skill_evolution.py fitness --priority high   # detailed view",
        "python3 _scripts/skill_evolution.py evolve --skill <name>      # improve one skill",
        "python3 _scripts/skill_evolution.py synthesize                 # review new skill candidates",
        "```",
    ])

    return "\n".join(lines)


# ── CLI ────────────────────────────────────────────────────────────────────────
def cmd_fitness(args) -> None:
    print("Loading skill data...")
    usage = load_usage_log()
    scores = score_all_skills(usage)
    print_fitness_table(scores, priority_filter=args.priority)
    track("skill_evolution", "fitness", "success", total_skills=len(scores))


def cmd_evolve(args) -> None:
    usage = load_usage_log()
    scores = score_all_skills(usage)

    if args.skill:
        targets = [s for s in scores if s.skill_name == args.skill]
        if not targets:
            print(f"Skill '{args.skill}' not found.")
            return
    elif args.all:
        pf = args.priority or "high"
        targets = [s for s in scores if s.priority == pf]
        if not targets:
            print(f"No skills with priority={pf}")
            return
        print(f"Found {len(targets)} skill(s) with priority={pf}")
    else:
        print("Specify --skill <name> or --all [--priority high|medium|low]")
        return

    success_count = 0
    for score in targets:
        ok = evolve_skill(score, dry_run=args.dry_run, confirm=args.confirm)
        if ok:
            success_count += 1

    print(f"\nDone: {success_count}/{len(targets)} skills improved.")
    track("skill_evolution", "evolve_batch", "success", improved=success_count, total=len(targets))


def cmd_gene(args) -> None:
    """Manage the gene pool — the compounding library of proven improvement strategies."""
    pool = load_gene_pool()

    if args.gene_cmd == "list" or args.gene_cmd is None:
        if not pool:
            print("Gene pool is empty. Run 'evolve' on some skills to start building it.")
            return
        filtered = pool
        if args.type:
            filtered = [g for g in pool if g.gene_type == args.type]
        filtered = sorted(filtered, key=lambda g: g.confidence, reverse=True)

        print(f"\n🧬 Gene Pool ({len(filtered)}/{len(pool)} genes)\n")
        header = f"{'ID':>12}  {'Type':>10}  {'Conf':>5}  {'Apps':>4}  {'Last':>10}  Trigger"
        print(header)
        print("-" * 85)
        for g in filtered:
            trigger_short = g.trigger[:45].replace("\n", " ")
            print(
                f"{g.gene_id:>12}  {g.gene_type:>10}  {g.confidence:>5.2f}  "
                f"{g.applications:>4}  {g.last_applied:>10}  {trigger_short}"
            )
        print(f"\nLegend: Conf=confidence (successes/applications), Apps=total applications")

    elif args.gene_cmd == "stats":
        if not pool:
            print("Gene pool is empty.")
            return
        total = len(pool)
        by_type = {}
        for g in pool:
            by_type.setdefault(g.gene_type, []).append(g)
        avg_conf = sum(g.confidence for g in pool) / total
        top_gene = max(pool, key=lambda g: g.confidence * g.applications)

        print(f"\n🧬 Gene Pool Statistics")
        print(f"  Total genes:       {total}")
        print(f"  Average confidence:{avg_conf:.2f}")
        print(f"  By type:           " + ", ".join(
            f"{t}={len(gs)}" for t, gs in sorted(by_type.items())
        ))
        print(f"  Most proven gene:  {top_gene.gene_id} "
              f"(conf={top_gene.confidence:.2f}, applied {top_gene.applications}x)")
        print(f"  Strategy: {top_gene.strategy}")
        print(f"\nPool location: {GENE_POOL_PATH}")
        print("The pool compounds: every successful improvement adds proven strategies.")

    elif args.gene_cmd == "apply":
        if not args.id or not args.skill:
            print("Usage: gene apply --id <gene_id> --skill <skill_name>")
            return
        gene = next((g for g in pool if g.gene_id == args.id), None)
        if not gene:
            print(f"Gene '{args.id}' not found in pool.")
            return
        skill_md_path = SKILLS_DIR / args.skill / "SKILL.md"
        if not skill_md_path.exists():
            print(f"Skill '{args.skill}' has no SKILL.md.")
            return
        current = skill_md_path.read_text()
        result = apply_gene_to_skill(gene, args.skill, current)
        if not result or result == current:
            print(f"Gene '{args.id}' made no deterministic changes to '{args.skill}'.")
            print("Try: python3 _scripts/skill_evolution.py evolve --skill {args.skill}")
            return
        backup_path = backup_skill(args.skill)
        print(f"Backed up to: {backup_path}")
        skill_md_path.write_text(result)
        print(f"Applied gene '{gene.gene_id}' ({gene.gene_type}) to {args.skill}")
        print(f"Strategy used: {gene.strategy}")
        gene.applications += 1
        gene.successes += 1
        gene.confidence = gene.successes / gene.applications
        gene.last_applied = datetime.now().strftime("%Y-%m-%d")
        add_gene_to_pool(gene)
        track("skill_evolution", "gene_apply", "success", gene_id=gene.gene_id, skill=args.skill)


def cmd_synthesize(args) -> None:
    candidates = find_skill_candidates()
    if not candidates:
        print("No new skill candidates detected.")
        return

    print(f"\nFound {len(candidates)} new skill candidates:\n")
    for c in candidates:
        if c["type"] == "near_miss":
            print(f"  📍 near-miss  | {c['candidate_skill']:<30} | requested {c['frequency']}x")
        elif c["type"] == "unwrapped_script":
            print(f"  🔧 unwrapped  | {c['candidate_skill']:<30} | script: {c['script']}")

    print("\nTo create a skill from a candidate, run:")
    print("  python3 _scripts/skill_hub.py convert <script_path>")
    track("skill_evolution", "synthesize", "success", candidates=len(candidates))


def cmd_report(args) -> None:
    print("Computing skill fitness scores...")
    usage = load_usage_log()
    scores = score_all_skills(usage)

    print("Generating report (includes one AI call for Goodhart check)...")
    report_content = generate_report(scores)

    today = datetime.now().strftime("%Y-%m-%d")
    output_path = f"Sources/Skill Fitness Report - {today}.md"

    if not args.no_save:
        saved = save_note(output_path, report_content)
        print(f"\nReport saved to: {saved}")
    else:
        print(report_content)

    track("skill_evolution", "report", "success", skills_scored=len(scores))


def main():
    parser = argparse.ArgumentParser(
        description="Skill Evolution Engine — score and improve Claude Code skills"
    )
    sub = parser.add_subparsers(dest="command")

    # fitness
    p_fit = sub.add_parser("fitness", help="Print GDI fitness scores")
    p_fit.add_argument("--priority", choices=["high", "medium", "low", "healthy"],
                       help="Filter by priority level")

    # evolve
    p_evo = sub.add_parser("evolve", help="AI-improve underperforming skills")
    p_evo.add_argument("--skill", help="Specific skill name to improve")
    p_evo.add_argument("--all", action="store_true", help="Improve all skills at given priority")
    p_evo.add_argument("--priority", choices=["high", "medium", "low"], default="high",
                       help="Priority level to target with --all (default: high)")
    p_evo.add_argument("--confirm", action="store_true", help="Ask confirmation for each skill")
    p_evo.add_argument("--dry-run", action="store_true", help="Preview changes without writing")

    # gene
    p_gene = sub.add_parser("gene", help="Manage the gene pool (EvoMap GEP)")
    gene_sub = p_gene.add_subparsers(dest="gene_cmd")
    p_gene_list = gene_sub.add_parser("list", help="List all genes in the pool")
    p_gene_list.add_argument("--type", choices=["repair", "optimize", "innovate"],
                             help="Filter by gene type")
    gene_sub.add_parser("stats", help="Show gene pool statistics")
    p_gene_apply = gene_sub.add_parser("apply", help="Apply a specific gene to a skill")
    p_gene_apply.add_argument("--id", help="Gene ID (from 'gene list')")
    p_gene_apply.add_argument("--skill", help="Target skill name")
    # Also allow: gene list/stats/apply directly on p_gene
    p_gene.add_argument("--type", choices=["repair", "optimize", "innovate"],
                        help="Filter by gene type (for list)")
    p_gene.add_argument("--id", help="Gene ID (for apply)")
    p_gene.add_argument("--skill", help="Target skill name (for apply)")

    # synthesize
    sub.add_parser("synthesize", help="Detect patterns for new skill creation")

    # report
    p_rep = sub.add_parser("report", help="Generate weekly fitness report")
    p_rep.add_argument("--no-save", action="store_true", help="Print to stdout instead of saving")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return

    dispatch = {
        "fitness": cmd_fitness,
        "evolve": cmd_evolve,
        "gene": cmd_gene,
        "synthesize": cmd_synthesize,
        "report": cmd_report,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
