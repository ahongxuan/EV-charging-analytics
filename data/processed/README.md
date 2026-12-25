# SQL Exports

This directory contains the uploaded CSV exports of `sessions_clean`, `sessions_analysis`, `first_session`, `sessions_with_cohort`, `cohort_with_users`, `funnel_summary`, and `customer_sessions_count`.

The root README defines the metrics. `reports/tables/` contains recomputed aggregate display and validation results. Load `data/raw/jpl_sessions.csv` into DuckDB as `jpl_sessions`, then run the four SQL files in numerical order to rebuild the analysis tables.
