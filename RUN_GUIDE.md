# Running the whole project

From the repo root:

    pip install -r requirements-dev.txt

    python main_pipeline.py --list        # see every step
    python main_pipeline.py --dry-run     # check what would run and what is missing
    python main_pipeline.py               # run everything, in CRISP-DM order
    python main_pipeline.py --skip-notebooks --skip-heavy   # quick scripts-only check

Useful options: --keep-going (continue after a failure), --only <step ids>, --from <step id>,
--inplace (let notebooks overwrite themselves; default writes executed copies to reports/pipeline_runs/).

Notes
- Data: if data/processed is missing, the frozen 13 Nov 2026 snapshot is restored (scripts/snapshot.py) and verified.
  The live Google Play scrape (notebook 03) is optional and off by default because it is not reproducible.
- Annotation files, raw data and test ids are fingerprinted before and after; the run reports if any changed.
- Each step writes a log and a summary.md in reports/pipeline_runs/<timestamp>/.
- Run order differs from notebook numbers because the EDA notebook needs the processed data.


