# EV Charging Analytics

SQL analysis of JPL electric vehicle charging sessions from ACN-Data, organized into a reproducible DuckDB pipeline.

**Data status: incomplete.** The current source is `jpl_sessions_partial.csv`. Results must be treated as preliminary until download coverage and duplicate checks have been verified. No findings or table exports from the actual CSV have been verified in this repository yet.

## Repository layout

```text
ev-charging-analytics/
├── data/
│   ├── raw/                 # Local source CSV; excluded from Git
│   └── processed/           # Local DuckDB database; excluded from Git
├── docs/
│   └── analysis_notes.md    # Metric definitions and analytical limitations
├── reports/
│   └── tables/              # Aggregate CSV exports after a successful run
├── scripts/
│   ├── download/
│   │   └── resume_load_url.py # Download JPL data using a local API token
│   └── run_analysis.py      # Loads a CSV and runs the SQL pipeline
├── sql/
│   ├── 01_clean_data.sql
│   ├── 02_retention.sql
│   ├── 03_funnel.sql
│   └── 04_reconciliation_checks.sql
└── requirements.txt
```

The downloader is adapted from the supplied `resume_load_url.py`. Existing generated tables have not yet been added. `scripts/run_analysis.py` runs the SQL analysis.

## Download or resume JPL data

Obtain your own access token from the [ACN-Data portal](https://ev.caltech.edu/dataset.html). After installing the requirements below, set `ACN_API_TOKEN` in your shell environment without saving it in a tracked file. The script does not load `.env` automatically.

```bash
python scripts/download/resume_load_url.py
```

By default, it merges `data/raw/jpl_sessions_partial.csv` with downloaded records, writes periodic checkpoints, and writes `data/raw/jpl_sessions.csv` only after all next-page links have been followed and available total-count checks pass. For an existing CSV elsewhere:

```bash
python scripts/download/resume_load_url.py \
  --partial /path/to/jpl_sessions_partial.csv \
  --output data/raw/jpl_sessions.csv
```

Each run checks pages from the beginning and deduplicates by `sessionID`. A legacy CSV has no reliable page cursor; row count alone does not establish which pages were retrieved. Rechecking pages takes longer but can fill earlier gaps. Existing ID strings are preserved, and freshly fetched records update matching IDs. HTTP failures retain partial progress and exit with an error; they do not replace a previous completed file. TLS certificate verification stays enabled.

The [official API documentation](https://ev.caltech.edu/dataset.html) describes token authentication and `_links.next` pagination. The dataset can change during a long pull; traversal and count checks do not provide a server-side snapshot. The actual CSV has not yet been independently validated.

## Run locally

Use Python 3.9 or newer. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Place your CSV at `data/raw/jpl_sessions_partial.csv`, then run:

```bash
python scripts/run_analysis.py --csv data/raw/jpl_sessions_partial.csv
```

The runner reads raw columns as text to preserve IDs, creates `data/processed/ev_charging.duckdb`, runs reconciliation checks, and exports aggregate tables into `reports/tables/`. It also writes the check results and a run manifest with the input hash and observed date range. Failed checks stop new exports; existing export files are retained. A successful run replaces generated files with the same names, so use a separate `--output-dir` to keep an earlier run.

```bash
python scripts/run_analysis.py --csv path/to/source.csv \
  --database data/processed/another_run.duckdb \
  --output-dir reports/another_run
```

## Analysis

- Cleaning parses timestamps and normalizes user, site, and cluster IDs.
- The analysis window starts on January 1, 2019.
- Retention counts distinct identified users by first observed cohort and weeks since first observation.
- The funnel summary reports identified sessions, identified users, and repeat users. Its legacy column names are explained in `docs/analysis_notes.md`.
- Reconciliation checks validate row counts, session uniqueness, cleaned ID formats, normalization consistency, cohort sizes, and the expected cohort-week grid.

The table/column name `first_corhot` is retained from the original SQL so existing queries remain compatible. The reconciliation queries correct the original self-comparison in the week-0 check, validate normalized rather than raw ID consistency, and detect missing cohorts, gaps, unexpected weeks, and duplicate cohort-week rows.

## Data and publication

Keep API tokens in local environment variables or an untracked `.env`. Raw sessions and local databases are excluded from Git; aggregate exports should be reviewed before publishing, especially when cohorts are small. Dataset attribution, download coverage, and any applicable reuse conditions should accompany results. No dataset license is asserted by this repository.

The SQL was organized from the supplied project queries. Synthetic verification checks that the pipeline works on a small fixture; it does not establish completeness or accuracy of the actual CSV.

