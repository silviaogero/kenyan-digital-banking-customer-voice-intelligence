"""Main pipeline: run the whole Sauti Insights project, in CRISP-DM order, from one command.

    python main_pipeline.py                 # everything (notebooks and scripts)
    python main_pipeline.py --list          # show every step, what it needs and writes
    python main_pipeline.py --dry-run       # show what would run, change nothing
    python main_pipeline.py --skip-heavy    # skip the slow modelling and prediction steps
    python main_pipeline.py --skip-notebooks            # scripts only
    python main_pipeline.py --only eda_notebook,tableau_export
    python main_pipeline.py --from modelling_notebook --to evaluation_notebook
    python main_pipeline.py --phase modelling deployment

What it does
    1. Checks the data against the frozen snapshot (scripts/snapshot.py) and restores the shared
       masked file if it is missing, so anyone can start from the same 16,693 reviews.
    2. Runs each step in order. Notebooks are executed into a separate folder, so the notebooks in
       notebooks/ are never overwritten with run outputs (use --in-place to change that).
    3. Writes one log per step and a summary (summary.md, summary.json) to
       reports/pipeline_runs/<timestamp>/.
    4. At the end, checks that no human-made file (annotation workbooks, the raw scrape, the frozen
       test ids) was changed by the run.

What it never does by itself
    - It does not scrape Google Play. The scrape is live and changes every day, so the project works
      from the frozen 13 Nov 2026 snapshot. Use --scrape to collect a new dataset (the existing raw
      file is backed up first, and results will then differ from the report).
    - It does not do the manual work: drawing new annotation batches, writing annotation workbooks and
      labelling reviews. Those scripts are listed at the bottom of --list as "manual helpers".

A step is marked
    OK       it ran and finished
    WARN     it ran, with a note to read
    SKIPPED  it was left out on purpose (for example the private raw file is not on this computer)
    BLOCKED  a package or input it needs is missing (the message says what to install)
    FAILED   it ran and returned an error (see its log)
The pipeline stops at the first BLOCKED or FAILED step unless --keep-going is given, and its exit
status is 1 if any step was BLOCKED or FAILED.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ROOT / "notebooks"
RUNS_DIR = ROOT / "reports" / "pipeline_runs"
RAW_CSV = ROOT / "data" / "raw" / "kenyan_banking_reviews_3banks_raw.csv"
PROCESSED_CSV = ROOT / "data" / "processed" / "kenyan_banking_reviews_processed.csv"

PHASES = [
    "setup",
    "business",
    "collection",
    "understanding",
    "preparation",
    "eda",
    "annotation",
    "emoji",
    "modelling",
    "evaluation",
    "deployment",
    "quality",
]

PIP_NAMES = {
    "sklearn": "scikit-learn",
    "google_play_scraper": "google-play-scraper",
    "PIL": "pillow",
    "fitz": "pymupdf",
    "yaml": "pyyaml",
    "sentence_transformers": "sentence-transformers",
}

# Files people made by hand. The pipeline must never change them.
GUARDED = [
    "data/labelled",
    "data/raw",
    "documentation/annotation",
    "reports/spot_check_key.csv",
    "reports/spot_check_returned.xlsx",
]


@dataclass
class Step:
    id: str
    phase: str
    title: str
    kind: str                                   # "script", "notebook", "snapshot", "pytest", "check"
    target: str = ""                            # module name (script) or file name (notebook)
    args: List[str] = field(default_factory=list)
    needs: List[str] = field(default_factory=list)          # files that must exist (else BLOCKED)
    needs_raw: bool = False                     # skipped when the private raw file is absent
    modules: List[str] = field(default_factory=list)        # extra packages the step needs
    heavy: bool = False                         # slow (embeddings, model comparison)
    optional: bool = False                      # runs only when asked for
    warn_only: bool = False                     # a non-zero exit is a WARN, not a FAILED
    writes: str = ""                            # what it produces, for --list
    backs_up: List[str] = field(default_factory=list)       # files copied to the run folder first
    estimate: str = ""                          # rough time, for --list

    def command(self, python: str, out_dir: Path, kernel: str, timeout: int, in_place: bool) -> List[str]:
        if self.kind == "notebook":
            # Call nbconvert through Python instead of the jupyter-nbconvert.exe launcher, which
            # Windows application-control policies often block (WinError 4551).
            cmd = [python, "-c", "from nbconvert.nbconvertapp import main; main()",
                   "--to", "notebook", "--execute",
                   f"--ExecutePreprocessor.timeout={timeout}",
                   f"--ExecutePreprocessor.kernel_name={kernel}"]
            cmd += ["--inplace"] if in_place else ["--output-dir", str(out_dir)]
            return cmd + [str(NOTEBOOKS / self.target)]
        if self.kind == "pytest":
            return [python, "-m", "pytest", "-q"]
        return [python, "-m", self.target] + list(self.args)


def build_steps() -> List[Step]:
    S = Step
    return [
        # ---------------------------------------------------------------- setup
        S("env_check", "setup", "Check Python and core packages", "check",
          writes="nothing"),
        S("data_restore", "setup", "Unpack the shared masked snapshot if data/processed is empty", "snapshot",
          "scripts.snapshot", ["restore"], writes="data/processed/kenyan_banking_reviews_processed.csv (only if missing)"),
        S("data_verify", "setup", "Check the data matches the frozen snapshot fingerprint", "script",
          "scripts.snapshot", ["verify"], warn_only=True, writes="nothing"),
        # ------------------------------------------------------------- business
        S("business_notebook", "business", "Notebook 01: business understanding", "notebook",
          "01_business_understanding.ipynb", estimate="seconds"),
        S("kba_dataset", "business", "Build the KBA survey tables and data dictionary", "script",
          "scripts.build_kba_dataset", writes="data/processed/kba_*.csv", estimate="seconds"),
        S("kba_notebook", "business", "Notebook 02: KBA survey extraction and benchmarks", "notebook",
          "02_kba_data_extraction.ipynb", needs=["data/processed/kba_narrative_data.csv"], estimate="1 min"),
        # ----------------------------------------------------------- collection
        S("scrape_notebook", "collection", "Notebook 03: scrape Google Play (live, changes every day)", "notebook",
          "03_data_collection_google_play_scraper.ipynb", optional=True, modules=["google_play_scraper"],
          writes="data/raw/kenyan_banking_reviews_3banks_raw.csv (old file is backed up first)",
          backs_up=["data/raw/kenyan_banking_reviews_3banks_raw.csv"], estimate="10 to 30 min"),
        # -------------------------------------------------------- understanding
        S("understanding_notebook", "understanding", "Notebook 04: profile the raw reviews", "notebook",
          "04_data_understanding.ipynb", needs_raw=True, estimate="1 min"),
        # ---------------------------------------------------------- preparation
        S("preparation_notebook", "preparation", "Notebook 06: clean, mask and save the reviews", "notebook",
          "06_data_preparation.ipynb", needs_raw=True, writes="data/processed/kenyan_banking_reviews_processed.csv",
          backs_up=["data/processed/kenyan_banking_reviews_processed.csv"], estimate="2 min"),
        S("data_check", "preparation", "Check the prepared data still matches the snapshot", "script",
          "scripts.snapshot", ["verify"], warn_only=True, writes="nothing"),
        S("validate_data", "preparation", "Validate raw (if present) and processed data", "script",
          "scripts.validate_data", writes="nothing", estimate="seconds"),
        # ------------------------------------------------------------------ eda
        S("eda_notebook", "eda", "Notebook 05: EDA 1 to 5 (trends, topics, ratings, word clouds, Sheng)", "notebook",
          "05_exploratory_analysis.ipynb", needs=["data/processed/kenyan_banking_reviews_processed.csv"],
          modules=["wordcloud"], writes="data/processed/sheng_*.csv", estimate="3 min"),
        S("tableau_export", "eda", "Regenerate the Tableau CSVs for EDA 1 to 3", "script",
          "scripts.export_tableau", writes="data/processed/eda_*.csv", estimate="seconds"),
        S("wordclouds", "eda", "Regenerate the word-cloud images", "script",
          "scripts.generate_wordclouds", modules=["wordcloud"], writes="presentation/wc_*.png", estimate="2 min"),
        # ----------------------------------------------------------- annotation
        S("annotation_samples_check", "annotation", "Re-draw the annotation samples and compare with the saved files",
          "script", "scripts.prepare_annotation_samples", writes="nothing"),
        S("reconcile", "annotation", "Check and reconcile the two annotators' labels", "script",
          "scripts.reconcile_annotations", writes="the reconciled workbook, only if its content changes"),
        S("annotation_notebook", "annotation", "Notebook 07: annotation, reconciliation and quality (kappa)", "notebook",
          "07_annotation_and_quality_assessment.ipynb", estimate="2 min"),
        S("annotation_quality", "annotation", "Cohen's kappa and agreement tables", "script",
          "scripts.annotation_quality", writes="reports/annotation_*.csv, reports/annotation_quality.json"),
        S("label_quality", "annotation", "Automatic quality check of annotation batches 2 and 3", "script",
          "scripts.check_label_quality", ["--batch", "2", "--batch", "3"], writes="reports/label_quality_batch_*.csv",
          estimate="2 min"),
        S("spot_check", "annotation", "Second-annotator spot check agreement", "script",
          "scripts.spot_check_agreement", needs=["reports/spot_check_key.csv", "reports/spot_check_returned.xlsx"],
          writes="reports/spot_check_disagreements.csv"),
        S("glossary_recurrence", "annotation", "How often glossary expressions recur in unlabelled reviews", "script",
          "scripts.glossary_recurrence", writes="reports/glossary_*.csv"),
        # ---------------------------------------------------------------- emoji
        S("emoji_experiment", "emoji", "Emoji representation experiments A, B and C", "script",
          "scripts.run_emoji_experiment", writes="reports/emoji_experiment_results.csv", estimate="2 min"),
        S("emoji_notebook", "emoji", "Notebook 08: emoji representation experiments", "notebook",
          "08_emoji_representation_experiments.ipynb", estimate="5 min"),
        # ------------------------------------------------------------ modelling
        S("mvp", "modelling", "MVP: majority baseline vs TF-IDF + Logistic Regression on 60 reviews", "script",
          "scripts.run_mvp", ["--scale-up"], writes="reports/mvp_*.csv", estimate="2 min"),
        S("modelling_notebook", "modelling", "Notebook 09: baselines, 10-model comparison, final model", "notebook",
          "09_baselines_and_model_comparison.ipynb", needs=["data/processed/kenyan_banking_reviews_processed.csv"],
          modules=["sentence_transformers"], heavy=True,
          writes="models/final_model.joblib, models/cv_results.joblib, models/embeddings_*.npy",
          backs_up=["models/final_model.joblib", "models/cv_results.joblib"], estimate="10 to 40 min"),
        # ----------------------------------------------------------- evaluation
        S("evaluation_notebook", "evaluation", "Notebook 10: final evaluation, error analysis, LIME, stretch goals",
          "notebook", "10_evaluation_and_stretch_goals.ipynb", needs=["models/final_model.joblib"],
          modules=["sentence_transformers", "lime"], heavy=True, estimate="10 to 30 min"),
        # ----------------------------------------------------------- deployment
        S("deployment_prepare", "deployment", "Build the deployment review and label tables", "script",
          "scripts.prepare_deployment_data", ["--source", "data/processed/kenyan_banking_reviews_processed.csv"],
          needs=["data/processed/kenyan_banking_reviews_processed.csv"],
          writes="data/deployment/historical_reviews.csv, human_labels.csv, reports/deployment_*.csv",
          backs_up=["data/deployment/historical_reviews.csv", "data/deployment/human_labels.csv"],
          estimate="1 min"),
        S("deployment_sentiment", "deployment", "Add rating-based and text-based sentiment", "script",
          "scripts.compute_sentiment", modules=["vaderSentiment"], writes="data/deployment/review_sentiment.csv",
          backs_up=["data/deployment/review_sentiment.csv"], estimate="1 min"),
        S("deployment_predict", "deployment", "Predict categories for every unlabelled review", "script",
          "scripts.predict_deployment_data", needs=["models/final_model.joblib"], modules=["sentence_transformers"],
          heavy=True, writes="data/deployment/model_predictions.csv",
          backs_up=["data/deployment/model_predictions.csv"], estimate="5 to 20 min"),
        S("deployment_metrics", "deployment", "Write the model information shown in the app", "script",
          "scripts.build_model_metrics", modules=["sentence_transformers"], heavy=True,
          writes="data/deployment/model_metrics.json", backs_up=["data/deployment/model_metrics.json"],
          estimate="2 min"),
        # -------------------------------------------------------------- quality
        S("tests", "quality", "Run the unit tests", "pytest", modules=["pytest"], estimate="1 min"),
    ]


MANUAL_HELPERS = [
    ("scripts.suggest_annotation_batch_2 / _3", "choose the next reviews to label (writes new batch files for annotators)"),
    ("scripts.make_annotation_workbook", "turn a batch CSV into Excel files for annotators"),
    ("scripts.make_spot_check", "make the blind spot-check file for a second annotator"),
    ("scripts.merge_annotation_batch --batch N [--write]", "check a finished batch and add it to the modelling workbook (only valid once, before it is merged)"),
    ("scripts.insert_kba_context", "add KBA context notes to notebooks (edits notebooks)"),
    ("scripts.run_embedding_experiment", "stand-alone embedding experiment (covered by notebook 09)"),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot_guarded() -> Dict[str, str]:
    """Fingerprint every human-made file, so the end of the run can prove none changed."""
    found: Dict[str, str] = {}
    for rel in GUARDED:
        base = ROOT / rel
        files = [base] if base.is_file() else (sorted(p for p in base.rglob("*") if p.is_file()) if base.exists() else [])
        for path in files:
            if path.name.startswith("~$") or "pipeline_runs" in path.parts:
                continue
            found[str(path.relative_to(ROOT)).replace("\\", "/")] = sha256(path)
    return found


def stdlib_names() -> set:
    return set(getattr(sys, "stdlib_module_names", ())) | set(sys.builtin_module_names)


def _module_file(dotted: str) -> Optional[Path]:
    base = ROOT.joinpath(*dotted.split("."))
    if base.with_suffix(".py").exists():
        return base.with_suffix(".py")
    if (base / "__init__.py").exists():
        return base / "__init__.py"
    return None


def third_party_imports(source: str, here: Optional[Path], seen: set) -> set:
    """Packages imported at the top level of this code and of the project modules it imports.

    Imports inside functions or try/except blocks are optional, so they are not counted.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    found = set()
    std = stdlib_names()
    for node in tree.body:
        candidates: List[str] = []
        if isinstance(node, ast.Import):
            candidates = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level and here is not None:
                pkg = here.parent
                for _ in range(node.level - 1):
                    pkg = pkg.parent
                try:
                    prefix = ".".join(pkg.relative_to(ROOT).parts)
                except ValueError:
                    continue
                module = ".".join(x for x in (prefix, node.module or "") if x)
            elif node.module:
                module = node.module
            else:
                continue
            candidates = [module] + [f"{module}.{a.name}" for a in node.names]
        else:
            continue
        for name in candidates:
            top = name.split(".")[0]
            if top in ("src", "scripts", "app"):
                path = _module_file(name)
                if path is not None and path not in seen:
                    seen.add(path)
                    found |= third_party_imports(path.read_text(encoding="utf-8-sig"), path, seen)
            elif top not in std:
                found.add(top)
    return found


def notebook_imports(path: Path) -> List[str]:
    """Third-party packages a notebook needs, including those pulled in by the src modules it imports."""
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    code = []
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            code += [ln for ln in "".join(cell.get("source", [])).splitlines()
                     if not ln.lstrip().startswith(("%", "!", "?"))]
    return sorted(third_party_imports("\n".join(code), None, set()))


def script_imports(step: "Step") -> List[str]:
    if step.kind == "pytest":
        found: set = set()
        for test_file in sorted((ROOT / "tests").glob("test_*.py")):
            found |= third_party_imports(test_file.read_text(encoding="utf-8-sig"), test_file, set())
        return sorted(found)
    path = _module_file(step.target)
    if path is None:
        return []
    return sorted(third_party_imports(path.read_text(encoding="utf-8-sig"), path, {path}))


def missing_modules(names: Sequence[str]) -> List[str]:
    missing = []
    for name in names:
        try:
            if importlib.util.find_spec(name) is None:
                missing.append(name)
        except (ImportError, ValueError):
            missing.append(name)
    return missing


def pip_hint(names: Sequence[str]) -> str:
    return "pip install " + " ".join(PIP_NAMES.get(n, n) for n in names)


def tail(path: Path, lines: int = 12) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join(text[-lines:])


def fmt_seconds(seconds: float) -> str:
    seconds = int(round(seconds))
    return f"{seconds // 60}m{seconds % 60:02d}s" if seconds >= 60 else f"{seconds}s"


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------

@dataclass
class Result:
    step: Step
    status: str = "PENDING"
    seconds: float = 0.0
    note: str = ""
    log: str = ""


def select_steps(steps: List[Step], args: argparse.Namespace) -> List[Step]:
    ids = [s.id for s in steps]
    for name in (args.only or []) + (args.skip or []) + [x for x in (args.from_step, args.to_step) if x]:
        if name not in ids:
            raise SystemExit(f"Unknown step '{name}'. Run --list to see the step names.")
    for phase in args.phase or []:
        if phase not in PHASES:
            raise SystemExit(f"Unknown phase '{phase}'. Phases: {', '.join(PHASES)}")
    chosen = list(steps)
    if args.from_step:
        chosen = chosen[ids.index(args.from_step):]
    if args.to_step:
        chosen = chosen[: [s.id for s in chosen].index(args.to_step) + 1]
    if args.phase:
        chosen = [s for s in chosen if s.phase in args.phase]
    if args.only:
        chosen = [s for s in chosen if s.id in args.only]
    if args.skip:
        chosen = [s for s in chosen if s.id not in args.skip]
    if args.skip_notebooks:
        chosen = [s for s in chosen if s.kind != "notebook"]
    if args.notebooks_only:
        chosen = [s for s in chosen if s.kind == "notebook"]
    if not args.scrape and not args.only:
        chosen = [s for s in chosen if not s.optional]
    return chosen


def decide(step: Step, args: argparse.Namespace, will_exist: set) -> Optional[Result]:
    """Return a SKIPPED or BLOCKED result when a step cannot run, otherwise None."""
    if step.heavy and args.skip_heavy:
        return Result(step, "SKIPPED", note="slow step left out (--skip-heavy)")
    if step.needs_raw and not RAW_CSV.exists():
        return Result(step, "SKIPPED", note="private raw file is not on this computer; the shared snapshot is used instead")
    for rel in step.needs:
        if not (ROOT / rel).exists() and rel not in will_exist:
            return Result(step, "BLOCKED", note=f"needs {rel}, which is missing")
    wanted = list(step.modules)
    if step.kind == "notebook":
        if missing_modules(["jupyter_core", "nbconvert"]):
            return Result(step, "BLOCKED", note="notebooks need Jupyter: pip install jupyter nbconvert ipykernel")
        wanted += notebook_imports(NOTEBOOKS / step.target)
    else:
        wanted += script_imports(step)
    missing = missing_modules(sorted(set(wanted)))
    if missing:
        return Result(step, "BLOCKED", note=f"missing package(s): {', '.join(missing)}. Run: {pip_hint(missing)}")
    return None


def run_command(cmd: List[str], log_path: Path, timeout: Optional[int], env: Dict[str, str]) -> int:
    with open(log_path, "w", encoding="utf-8") as log:
        log.write("$ " + " ".join(cmd) + "\n\n")
        log.flush()
        try:
            proc = subprocess.run(cmd, cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT, env=env, timeout=timeout)
            return proc.returncode
        except subprocess.TimeoutExpired:
            log.write(f"\nTimed out after {timeout} seconds.\n")
            return 124


OFFLINE = False  # set by --offline


def make_env() -> Dict[str, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    env["MPLBACKEND"] = "Agg"
    # A certificate variable pointing at a file that does not exist makes every HTTPS client
    # (Hugging Face, sentence-transformers) crash with FileNotFoundError. Drop it so the default is used.
    for var in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE"):
        value = env.get(var)
        if value and not Path(value).exists():
            print(f"Note: {var} points to a missing file ({value}); ignoring it for this run.")
            del env[var]
    if OFFLINE:
        env["HF_HUB_OFFLINE"] = "1"
        env["TRANSFORMERS_OFFLINE"] = "1"
    return env


def run_step(step: Step, args: argparse.Namespace, run_dir: Path, env: Dict[str, str]) -> Result:
    result = Result(step)
    log_path = run_dir / "logs" / f"{step.id}.log"
    result.log = str(log_path.relative_to(ROOT)).replace("\\", "/")
    start = time.time()

    if step.id == "env_check":
        info = [f"Python {sys.version.split()[0]} at {sys.executable}"]
        core = ["pandas", "numpy", "sklearn", "openpyxl", "matplotlib", "joblib"]
        missing = missing_modules(core)
        info.append("core packages: " + ("all present" if not missing else "MISSING " + ", ".join(missing)))
        log_path.write_text("\n".join(info) + "\n", encoding="utf-8")
        result.status = "BLOCKED" if missing else "OK"
        result.note = info[1] if missing else f"Python {sys.version.split()[0]}"
        if missing:
            result.note += ". Run: " + pip_hint(missing)
        result.seconds = time.time() - start
        return result

    if step.id == "data_restore" and PROCESSED_CSV.exists():
        result.status = "SKIPPED"
        result.note = "data/processed already exists"
        return result

    if step.id == "scrape_notebook":
        raw = RAW_CSV
        if raw.exists():
            archive = ROOT / "data" / "raw" / "archive"
            archive.mkdir(parents=True, exist_ok=True)
            target = archive / f"kenyan_banking_reviews_3banks_raw_before_{datetime.now():%Y%m%d_%H%M%S}.csv"
            shutil.copyfile(raw, target)
            result.note = f"old raw file archived to {target.relative_to(ROOT)}; "

    backup_dir = run_dir / "backup"
    for rel in step.backs_up:
        src = ROOT / rel
        if src.is_file():
            dest = backup_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.exists():
                shutil.copyfile(src, dest)

    out_dir = run_dir / "executed_notebooks"
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = step.command(args.python, out_dir, args.kernel, args.timeout, args.in_place)
    timeout = args.timeout + 120 if step.kind == "notebook" else None
    code = run_command(cmd, log_path, timeout, env)
    result.seconds = time.time() - start

    if code == 0:
        result.status = "OK"
    elif step.warn_only:
        result.status = "WARN"
        result.note += "read the log: " + tail(log_path, 3).replace("\n", " | ")
    else:
        result.status = "FAILED"
        text = log_path.read_text(encoding="utf-8", errors="replace")
        if "No such kernel" in text:
            result.note += "Jupyter cannot find a Python kernel. Run: python -m ipykernel install --user --name python3. "
        result.note += f"exit code {code}"
    return result


def print_list(steps: List[Step]) -> None:
    print("Pipeline steps, in the order they run\n")
    phase = None
    for i, s in enumerate(steps, 1):
        if s.phase != phase:
            phase = s.phase
            print(f"[{phase.upper()}]")
        flags = []
        if s.heavy:
            flags.append("slow")
        if s.optional:
            flags.append("only with --scrape")
        if s.needs_raw:
            flags.append("needs private raw file")
        extra = f"  ({', '.join(flags)})" if flags else ""
        print(f"  {i:2d}. {s.id:<26} {s.title}{extra}")
        if s.writes and s.writes != "nothing":
            print(f"      writes: {s.writes}")
        if s.estimate:
            print(f"      about:  {s.estimate}")
    print("\nManual helpers (not run by the pipeline, because they create work for people):")
    for name, why in MANUAL_HELPERS:
        print(f"  - {name}: {why}")


def write_summary(run_dir: Path, results: List[Result], guard_note: str, total: float, args: argparse.Namespace) -> None:
    counts: Dict[str, int] = {}
    for r in results:
        counts[r.status] = counts.get(r.status, 0) + 1
    lines = [
        "# Sauti Insights pipeline run",
        "",
        f"- Started: {run_dir.name.replace('_', ' ')}",
        f"- Total time: {fmt_seconds(total)}",
        f"- Python: {sys.version.split()[0]}",
        f"- Result: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())),
        f"- Human-made files: {guard_note}",
        "",
        "| # | Step | Status | Time | Note |",
        "|---|---|---|---|---|",
    ]
    for i, r in enumerate(results, 1):
        note = (r.note or "").replace("|", "/").replace("\n", " ")
        lines.append(f"| {i} | {r.step.id} | {r.status} | {fmt_seconds(r.seconds)} | {note} |")
    (run_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (run_dir / "summary.json").write_text(json.dumps({
        "python": sys.version.split()[0],
        "total_seconds": round(total, 1),
        "guard": guard_note,
        "steps": [{"id": r.step.id, "phase": r.step.phase, "status": r.status,
                   "seconds": round(r.seconds, 1), "note": r.note, "log": r.log} for r in results],
    }, indent=2), encoding="utf-8")


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Run the whole Sauti Insights project.",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("--list", action="store_true", help="show every step and exit")
    p.add_argument("--dry-run", action="store_true", help="show what would run, change nothing")
    p.add_argument("--only", type=lambda s: s.split(","), help="run only these steps (comma-separated names)")
    p.add_argument("--skip", type=lambda s: s.split(","), help="skip these steps (comma-separated names)")
    p.add_argument("--from", dest="from_step", help="start at this step")
    p.add_argument("--to", dest="to_step", help="stop after this step")
    p.add_argument("--phase", nargs="+", help=f"run only these phases: {', '.join(PHASES)}")
    p.add_argument("--skip-notebooks", action="store_true", help="run scripts only")
    p.add_argument("--notebooks-only", action="store_true", help="run notebooks only")
    p.add_argument("--skip-heavy", action="store_true", help="skip slow steps (model comparison, predictions)")
    p.add_argument("--scrape", action="store_true", help="also scrape Google Play (live data, old raw file is archived)")
    p.add_argument("--in-place", action="store_true", help="save notebook outputs into notebooks/ instead of the run folder")
    p.add_argument("--offline", action="store_true",
                   help="do not contact Hugging Face; use only models already downloaded (fixes SSL/network errors)")
    p.add_argument("--keep-going", action="store_true", help="continue after a BLOCKED or FAILED step")
    p.add_argument("--timeout", type=int, default=3600, help="seconds allowed per notebook cell (default 3600)")
    p.add_argument("--kernel", default="python3", help="Jupyter kernel name (default python3)")
    p.add_argument("--python", default=sys.executable, help="Python interpreter to use for every step")
    p.add_argument("--yes", action="store_true", help="do not ask for confirmation before --scrape")
    return p.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    steps = build_steps()
    if args.list:
        print_list(steps)
        return 0
    chosen = select_steps(steps, args)
    if not chosen:
        print("No steps selected.")
        return 0

    if args.scrape and not args.dry_run and not args.yes:
        print("--scrape collects LIVE Google Play data. Reviews change every day, so the new data will")
        print("not match the 13 Nov 2026 snapshot and results will differ from the report.")
        print("The existing raw file will be archived first.")
        if input("Type 'scrape' to continue: ").strip().lower() != "scrape":
            print("Cancelled.")
            return 1

    run_dir = RUNS_DIR / datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"Sauti Insights pipeline: {len(chosen)} steps" + ("  [DRY RUN]" if args.dry_run else ""))
    print(f"Project: {ROOT}")
    print(f"Raw file present: {'yes' if RAW_CSV.exists() else 'no (shared snapshot will be used)'}   "
          f"Processed data present: {'yes' if PROCESSED_CSV.exists() else 'no'}")
    if not args.dry_run:
        (run_dir / "logs").mkdir(parents=True, exist_ok=True)
        print(f"Logs and summary: {run_dir.relative_to(ROOT)}\n")
    else:
        print()

    guard_before = {} if args.dry_run else snapshot_guarded()
    global OFFLINE
    OFFLINE = args.offline
    env = make_env()
    results: List[Result] = []
    will_exist = {"data/processed/kenyan_banking_reviews_processed.csv", "models/final_model.joblib"} if args.dry_run else set()
    started = time.time()
    stop = False

    for i, step in enumerate(chosen, 1):
        label = f"[{i:2d}/{len(chosen)}] {step.id:<26}"
        if stop:
            results.append(Result(step, "SKIPPED", note="an earlier step failed"))
            print(f"{label} SKIPPED  (an earlier step failed)")
            continue
        blocked = decide(step, args, will_exist)
        if blocked:
            results.append(blocked)
            print(f"{label} {blocked.status:<8} {blocked.note}")
            if blocked.status == "BLOCKED" and not args.keep_going and not args.dry_run:
                stop = True
            continue
        if args.dry_run:
            if step.kind == "notebook":
                what = f"notebook {step.target}"
            elif step.kind == "check":
                what = "check Python and core packages"
            elif step.kind == "pytest":
                what = "pytest"
            else:
                what = f"python -m {step.target} {' '.join(step.args)}".strip()
            results.append(Result(step, "WOULD RUN", note=what))
            print(f"{label} would run  {what}")
            continue
        tty = sys.stdout.isatty()
        if tty:
            print(f"{label} running ...", end="", flush=True)
        result = run_step(step, args, run_dir, env)
        results.append(result)
        print(("\r" if tty else "") + f"{label} {result.status:<8} {fmt_seconds(result.seconds):>7}  {result.note}")
        if result.status in ("FAILED", "BLOCKED"):
            print(tail(ROOT / result.log, 8).replace("\n", "\n      "))
            if not args.keep_going:
                stop = True

    total = time.time() - started
    if args.dry_run:
        would = sum(r.status == "WOULD RUN" for r in results)
        blocked = [r for r in results if r.status == "BLOCKED"]
        print(f"\nDry run finished: {would} steps would run, {len(blocked)} blocked, "
              f"{sum(r.status == 'SKIPPED' for r in results)} skipped.")
        if blocked:
            print("Fix the BLOCKED steps above before a real run (the message says what to install).")
        return 0

    guard_after = snapshot_guarded()
    changed = sorted(k for k in guard_before if k in guard_after and guard_before[k] != guard_after[k])
    added = sorted(k for k in guard_after if k not in guard_before)
    removed = sorted(k for k in guard_before if k not in guard_after)
    if changed or added or removed:
        parts = []
        if changed:
            parts.append("CHANGED " + ", ".join(changed))
        if added:
            parts.append("ADDED " + ", ".join(added))
        if removed:
            parts.append("REMOVED " + ", ".join(removed))
        guard_note = "; ".join(parts)
    else:
        guard_note = "all unchanged"
    write_summary(run_dir, results, guard_note, total, args)

    counts: Dict[str, int] = {}
    for r in results:
        counts[r.status] = counts.get(r.status, 0) + 1
    print("\n" + "-" * 70)
    print("Finished in " + fmt_seconds(total) + ": " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    print("Human-made files (annotations, raw data, test ids): " + guard_note)
    print(f"Summary: {(run_dir / 'summary.md').relative_to(ROOT)}")
    bad = counts.get("FAILED", 0) + counts.get("BLOCKED", 0)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())