"""Checks that the pipeline definition is consistent with the project files."""
import subprocess
import sys
from pathlib import Path

import main_pipeline as rp

ROOT = Path(__file__).resolve().parents[1]


def test_step_ids_are_unique():
    ids = [s.id for s in rp.build_steps()]
    assert len(ids) == len(set(ids))


def test_every_script_and_notebook_exists():
    for s in rp.build_steps():
        if s.kind == "notebook":
            assert (rp.NOTEBOOKS / s.target).exists(), s.target
        elif s.kind == "module":
            assert (ROOT / (s.target.replace(".", "/") + ".py")).exists(), s.target


def test_dry_run_lists_steps():
    out = subprocess.run([sys.executable, "main_pipeline.py", "--list"],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0
