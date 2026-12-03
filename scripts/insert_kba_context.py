"""Add short "context from the KBA survey" notes to the other project notebooks.

Run from the project root:
    python -m scripts.insert_kba_context --dry-run     (shows what would change, writes nothing)
    python -m scripts.insert_kba_context               (adds the notes)

Safe to repeat: each note carries a marker, and a notebook that already has its note is skipped.
No cells are added, because every notebook is limited to 50 cells. Each note is appended to the end
of the markdown cell whose first line starts with the anchor text. Code cells, outputs and metadata
are not touched. If the anchor is not found the notebook is left alone and the problem is reported.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.config import PROJECT_ROOT

NOTEBOOK_DIR = PROJECT_ROOT / "notebooks"
MARKER = "<!-- kba-context:{key} -->"
DEFAULT_SKIP = ["03_data_collection_google_play_scraper.ipynb"]  # live notebook, not edited

# (notebook file, anchor = start of the first line of the markdown cell the note goes before, key, text)
NOTES = [
    ("03_data_collection_google_play_scraper.ipynb", "## 1. Install and import", "why-apps", """
#### Context from the KBA survey: why mobile banking apps

The Kenya Bankers Association (KBA) Customer Satisfaction Survey 2024 (analysed in `02_kba_data_extraction.ipynb`) is the industry background for this collection step.

- Mobile banking/USSD/app has the top channel ranking score in the survey (6.04), only just ahead of bank branches (6.01).
- Mobile banking is the service respondents most often say needs better accessibility (55.47%).
- Inconvenient mobile or digital banking is one of the main reasons respondents give for switching banks (between 32.8% and 42.5%, depending on whether the report's text or chart is used).

This supports collecting app reviews as a source of customer feedback. The survey does not report results for individual apps or banks, so it cannot tell us how Equity Mobile, KCB Mobile or MCo-opCash perform. Google Play reviews fill that gap, with the caveat that reviewers choose to write and are not a random sample of customers."""),

    ("05_exploratory_analysis.ipynb", "### EDA 1.", "satisfaction-context", """
#### Context from the KBA survey: satisfaction

In the KBA survey, 93.3% of respondents rated their bank Good or better in 2024 (98.1% in 2023), and the Net Promoter Score was 44.0 (37.7 in 2023). Those are industry-level answers about banking as a whole.

The review ratings below are for three specific apps and come from people who chose to review them, so they are not directly comparable with the survey. What we can say is how the shape differs: the survey shows high satisfaction overall, while the reviews show large differences between apps. See section 10 of `02_kba_data_extraction.ipynb`."""),

    ("05_exploratory_analysis.ipynb", "### EDA 2", "issue-context", """
#### Context from the KBA survey: why these issue types matter

The KBA survey asked why customers would switch banks. The most common reasons were poor customer service (47.3%) and high fees and charges (46.0%), followed by inconvenient mobile or digital banking (between 32.8% and 42.5%), limited access, security concerns, poor issue resolution, lack of transparency and long waiting times (all about 29% to 42%).

Several of our issue categories have a counterpart there: customer support, app performance and login problems (digital convenience and security), and service limitations (access). This gives a reason to examine them, but the survey is about all of banking, not only apps, so the counts below are not expected to match its percentages. The side-by-side table is in section 10.2 of `02_kba_data_extraction.ipynb`."""),

    ("07_annotation_and_quality_assessment.ipynb", "## 2. The 1,200-review annotation sample", "category-context", """
#### Context from the KBA survey: how the categories relate to customer concerns

The categories annotators used can be read next to the reasons the KBA survey gives for switching banks. Closest matches:

| KBA switching reason | Closest annotation category | Match |
|---|---|---|
| Poor customer service, poor issue resolution | CUSTOMER_SUPPORT | close to partial |
| Inconvenient mobile or digital banking | APP_PERFORMANCE, LOGIN_AUTHENTICATION | partial |
| Security concerns | LOGIN_AUTHENTICATION | weak |
| Limited access | SERVICE_LIMITATIONS | partial |
| High fees and charges | none kept (too few labelled reviews) | not modelled |

This is an analyst's mapping, not a result from either dataset. The survey shows that these topics matter across the industry, which supports keeping them as categories. Annotation decisions were still made from the review text alone."""),

    ("09_baselines_and_model_comparison.ipynb", "## 9. Per-class results", "small-class-context", """
#### Context from the KBA survey: why small categories still matter

Some categories are small in the labelled data. CUSTOMER_SUPPORT, for example, is 4.71% of the problems in the 1,200 labelled reviews, yet poor customer service is the top reason respondents give for switching banks in the KBA survey (47.3%). The two numbers measure different things and are not equal, but the survey is a reason not to treat a weak result on a small category as unimportant when reading the per-class results below."""),
]


def _source_text(cell: dict) -> str:
    source = cell.get("source", "")
    return source if isinstance(source, str) else "".join(source)


def _to_source(text: str) -> list:
    lines = text.strip("\n").split("\n")
    return [line + "\n" for line in lines[:-1]] + [lines[-1]]


def insert_note(notebook: dict, anchor: str, key: str, text: str) -> str:
    """Add one note to the end of the anchor markdown cell, so the notebook gains no cells.

    Returns 'inserted', 'present' or 'anchor not found'.
    """
    marker = MARKER.format(key=key)
    if any(marker in _source_text(c) for c in notebook["cells"]):
        return "present"
    for cell in notebook["cells"]:
        body = _source_text(cell).strip()
        first_line = body.split("\n")[0] if body else ""
        if cell["cell_type"] == "markdown" and first_line.startswith(anchor):
            cell["source"] = _to_source(body + "\n\n---\n\n" + marker + "\n\n" + text.strip("\n"))
            return "inserted"
    return "anchor not found"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="report what would change without writing")
    parser.add_argument("--notebook-dir", type=Path, default=NOTEBOOK_DIR)
    parser.add_argument("--skip", nargs="*", default=list(DEFAULT_SKIP), metavar="NOTEBOOK",
                        help="notebook files to leave alone (default: %s)" % ", ".join(DEFAULT_SKIP))
    args = parser.parse_args(argv)

    failed = False
    by_file = {}
    for name, anchor, key, text in NOTES:
        by_file.setdefault(name, []).append((anchor, key, text))
    for name, notes in by_file.items():
        if name in args.skip:
            print(f"{name}: skipped")
            continue
        path = args.notebook_dir / name
        if not path.exists():
            print(f"MISSING: {name}")
            failed = True
            continue
        raw = path.read_bytes().decode("utf-8")  # bytes, so Windows line endings are seen
        newline = "\r\n" if "\r\n" in raw else "\n"
        raw = raw.replace("\r\n", "\n")
        trailing_newline = raw.endswith("\n")  # keep the file's own ending so the git diff stays small
        notebook = json.loads(raw)
        changed = False
        for anchor, key, text in notes:
            result = insert_note(notebook, anchor, key, text)
            print(f"{name}: {key}: {result}")
            changed |= result == "inserted"
            failed |= result == "anchor not found"
        if changed and not args.dry_run:
            text = json.dumps(notebook, indent=1, ensure_ascii=False) + ("\n" if trailing_newline else "")
            path.write_bytes(text.replace("\n", newline).encode("utf-8"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
