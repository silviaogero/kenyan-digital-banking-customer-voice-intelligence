# KBA Customer Satisfaction Survey 2024: extraction, analysis and comparison

Notebook: `notebooks/02_kba_data_extraction.ipynb` (Business Understanding). Code: `src/kba/`.

## Files

| File | What it does |
|---|---|
| `src/kba/extracted_values.py` | The values taken from the report (charts read by eye, narrative copied), each with its page number |
| `src/kba/extract.py` | Builds the five tables from those values and saves them |
| `src/kba/analysis.py` | Quality checks and one function per analysis topic |
| `src/kba/plots.py` | The charts used in the notebook |
| `src/kba/comparison.py` | Survey versus Google Play review comparison, with the comparability table |
| `src/kba/pdf_tools.py` | Read-only inspection of the PDF (text, tables, images, rendered pages) |
| `src/kba/dictionary.py` | Builds the data dictionary |
| `scripts/build_kba_dataset.py` | Rebuilds the CSVs without Jupyter |
| `scripts/insert_kba_context.py` | Adds the build-up notes to the other notebooks |
| `tests/test_kba.py` | Tests for the above |
| `documentation/kba_comparative_insights.md` | The comparative insights report: survey vs reviews, what it means for Sauti Insights, limitations |

```
python -m scripts.build_kba_dataset
python -m scripts.insert_kba_context --dry-run
python -m scripts.insert_kba_context
python -m pytest tests/test_kba.py
```

## Output tables (`data/processed/`)

`kba_chart_data.csv` (93 rows), `kba_narrative_data.csv` (53), `kba_geographical_data.csv` (10), `kba_bank_rankings.csv` (10), `kba_indicators.csv` (156, tidy across the other sources, with a theme per row) and `kba_data_dictionary.csv` (every column described). `data/processed` is gitignored, so add these with `git add -f`.

## Traceability

Every row has a `page_number`. Chart values are marked `manual_visual` (read from the rendered page). Narrative rows keep the copied sentence in `source_text`. The PDF in `data/raw/` is opened read only and never modified.

## Known inconsistencies in the report (kept, not corrected)

Nine narrative figures differ from their chart. See section 2.1 of the notebook for the list: switching factors (pages 24 and 25), 2023 complaint resolution, the Payment Processing / Loan Applications label, and the 2023 unable-to-use-independently base. Where sources disagree the analysis reports a range.

## Comparison with Google Play reviews

The survey covers banking customers in general (37,471 responses, online); the reviews cover users of three apps who chose to write. The two are set side by side, never merged and never treated as equivalent. The mapping from KBA switching reasons to review categories is an analyst judgement, labelled with how close each match is.

## Limitations

- Chart values were read by eye.
- No results by bank or app; banks are named only in a top-three ranking. Lower-tier rankings were not extracted.
- Online survey shared by banks; people outside that reach are unlikely to be included.
- Survey year 2024, reviews 1 November 2024 to 12 November 2026.
- The labelled review sample is 1,200 of 16,693 reviews.
- `pdf_tools.py` needs PyMuPDF (`fitz`) and pdfplumber and was not run against the PDF when written.

## Notes added to other notebooks

`05_exploratory_analysis` (before EDA 1 and EDA 2), `07_annotation_and_quality_assessment` (how categories relate to customer concerns), `09_baselines_and_model_comparison` (why small categories matter). Notebook 03 (data collection) is skipped by default because it is a live notebook; pass `--skip` with no names to include it. Each note is appended to an existing markdown cell, so no notebook gains a cell (the project limit is 50 per notebook). Each note has a `kba-context` marker, so re-running the script does not duplicate it.
