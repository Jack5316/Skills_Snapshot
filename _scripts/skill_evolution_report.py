"""Thin wrapper to run skill_evolution.py report as part of the weekly org cycle.

Invoked by org_skill.py via run_script("skill_evolution_report.py").
"""
import subprocess
import sys
from pathlib import Path

subprocess.run(
    [sys.executable, str(Path(__file__).parent / "skill_evolution.py"), "report"],
    check=False,
)
