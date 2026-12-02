# EDA workflow

The EDA notebook (`notebooks/05_exploratory_analysis.ipynb`) calls reusable functions in `src/analysis/`. Two scripts regenerate the files that used to be written from inside the notebook.

## Where things live

| Part | File | What it does |
|---|---|---|
| Data loading and preparation | `src/analysis/eda_prep.py` | Reads the processed reviews, reconciled annotations and MVP sample. Adds dates, satisfaction groups, experience groups and rating flags. |
| Summary tables | `src/analysis/eda_tables.py` | Monthly trends, satisfaction by app, version analysis, category frequencies, chi-square test, rating summaries, rating mismatches. |
| Existing summaries | `src/analysis/eda.py` | Per-app summaries used by `tests/test_eda.py`. The notebook reuses `compute_monthly_review_volumes`. |
| Charts | `src/analysis/eda_plots.py` | One function per chart, with the project styling. |
| Term analysis | `src/analysis/term_analysis.py` | TF-IDF scores, top terms and word clouds. |
| Tableau exports | `src/analysis/tableau_exports.py` | Builds, validates and saves the six export tables. |
| Export script | `scripts/export_tableau.py` | Command line wrapper for the Tableau exports. |
| Word-cloud script | `scripts/generate_wordclouds.py` | Command line wrapper for the word-cloud images. |

Every function takes data in and returns a result. Only `save_exports` and the word-cloud script write files, and only when asked.

## Commands

Run both from the project root.

```
python -m scripts.export_tableau
python -m scripts.generate_wordclouds
```

Both accept `--output-dir` to write somewhere else, which leaves existing files untouched. For example:

```
python -m scripts.export_tableau --output-dir /tmp/tableau_check
```

By default the Tableau script writes the six `eda_q*` CSV files to `data/processed/` and the word-cloud script writes PNG files to `presentation/`. `--only apps ratings complaints` limits which word clouds are drawn.

## What the notebook reads and writes

It reads `data/processed/kenyan_banking_reviews_processed.csv`, `data/labelled/kenyan_banking_reviews_annotation_reconciled.xlsx` and, if present, `data/labelled/mvp_data_annotated_sample_60.csv` (the MVP section is skipped when that file is missing). It writes nothing. Findings, business implications, conclusions and recommendations are kept in the notebook's markdown.

## Tests

```
python -m pytest tests/test_eda.py tests/test_eda_modules.py
```

## Notes on the refactor

- The notebook went from 100 cells to 48.
- The summary tables, the chi-square result and the 61 rating mismatches (15 positive reviews with low ratings, 46 problems with high ratings) match the original notebook.
- The Tableau script rounds the Q3 category summary to 2 decimal places, as the script did before. The old notebook export did not round, so regenerating that one file changes its number formatting.
