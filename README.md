# EV Charging Analytics

DuckDB SQL analysis of JPL electric vehicle charging sessions from ACN-Data.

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
│   └── tables/              # Aggregate CSV exports
├── scripts/
│   └── download/
│       └── resume_load_url.py # Download JPL data using a local API token
├── sql/
│   ├── 01_clean_data.sql
│   ├── 02_retention.sql
│   ├── 03_funnel.sql
│   └── 04_reconciliation_checks.sql
└── requirements.txt
```

The downloader is adapted from the supplied `resume_load_url.py`. Existing generated tables have not yet been added.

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

Load your CSV into DuckDB as `jpl_sessions`, preserving identifier columns as text. Run the SQL files in this order: `01_clean_data.sql`, `02_retention.sql`, `03_funnel.sql`, and `04_reconciliation_checks.sql`. Review `validation_results` before interpreting results, and export the desired aggregate tables into `reports/tables/` from your SQL client.

## Analysis

- Cleaning parses timestamps and normalizes user, site, and cluster IDs.
- The analysis window starts on January 1, 2019.
- Retention counts distinct identified users by first observed cohort and weeks since first observation.
- The funnel summary reports identified sessions, identified users, and repeat users. Its legacy column names are explained in `docs/analysis_notes.md`.
- Reconciliation checks validate row counts, session uniqueness, cleaned ID formats, normalization consistency, cohort sizes, and the expected cohort-week grid.

The table/column name `first_corhot` is retained from the original SQL so existing queries remain compatible. The reconciliation queries correct the original self-comparison in the week-0 check, validate normalized rather than raw ID consistency, and detect missing cohorts, gaps, unexpected weeks, and duplicate cohort-week rows.

## Data and publication

Keep API tokens in local environment variables or an untracked `.env`. Raw sessions and local databases are excluded from Git; aggregate exports should be reviewed before publishing, especially when cohorts are small. Dataset attribution, download coverage, and any applicable reuse conditions should accompany results. No dataset license is asserted by this repository.

The SQL was organized from the supplied project queries. The actual CSV has not been independently validated.

