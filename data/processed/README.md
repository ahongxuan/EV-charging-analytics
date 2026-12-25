# Processed Data and Validation Results

This directory contains the existing SQL exports and recomputed aggregate results used by the [project README](../../README.md) and [dashboard](../../reports/figures/project_dashboard.png).

## SQL Exports

| File | Contents |
| --- | --- |
| [sessions_clean.csv](sessions_clean.csv) | Parsed timestamps and normalized identifiers |
| [sessions_analysis.csv](sessions_analysis.csv) | Sessions in the analysis window beginning January 2019 |
| [first_session.csv](first_session.csv) | First observed analysis-window week per identified user |
| [sessions_with_cohort.csv](sessions_with_cohort.csv) | Identified sessions with cohort membership and week offsets |
| [cohort_with_users.csv](cohort_with_users.csv) | Distinct users by cohort and eligible week |
| [funnel_summary.csv](funnel_summary.csv) | Session identification and repeat-user summary |
| [customer_sessions_count.csv](customer_sessions_count.csv) | Mean and sample standard deviation of per-user session counts |

Load `data/raw/jpl_sessions.csv` into DuckDB as `jpl_sessions`, then run the four files in `sql/` in numerical order to rebuild the analysis tables.

## Display and Validation Results

These tables are recomputed from the repository source CSV and SQL.

| File | Contents |
| --- | --- |
| [dashboard_metrics.csv](dashboard_metrics.csv) | Dashboard metrics and denominators |
| [dashboard_metrics.json](dashboard_metrics.json) | Metrics, observation dates, source snapshot, and seven-table reconciliation |
| [retention_summary.csv](retention_summary.csv) | Weekly retention for all cohorts |
| [weekly_sessions.csv](weekly_sessions.csv) | Sessions per calendar week; weeks without records are zero-filled |
| [identification_by_quarter.csv](identification_by_quarter.csv) | Quarterly identification rates over the source window |
| [validation_results.csv](validation_results.csv) | Results of 14 internal consistency checks |
| [cohort_outliers.csv](cohort_outliers.csv) | Cohort size flags requiring investigation |

The dashboard's aggregate Week 1 metric excludes cohorts without a complete Week 1 observation. The detailed retention table retains the SQL output, including unfinished final weeks that should not be compared with mature cohorts. Passing internal checks does not establish complete API coverage.
