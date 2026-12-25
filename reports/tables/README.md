# Display and Validation Results

These tables are recomputed from the repository source CSV and SQL. They support the root README and `../figures/project_dashboard.png`.

| File | Contents |
| --- | --- |
| `dashboard_metrics.csv` | Dashboard metrics and denominators |
| `dashboard_metrics.json` | Metrics, observation dates, source snapshot, and seven-table reconciliation |
| `retention_summary.csv` | Weekly retention for all cohorts |
| `weekly_sessions.csv` | Sessions per calendar week; weeks without records are zero-filled |
| `identification_by_quarter.csv` | Quarterly identification rates over the source window |
| `validation_results.csv` | Results of 14 internal consistency checks |
| `cohort_outliers.csv` | Cohort size flags requiring investigation |

The dashboard's aggregate Week 1 metric excludes cohorts without a complete Week 1 observation. The detailed retention table retains the SQL output, including unfinished final weeks that should not be compared with mature cohorts. Passing internal checks does not establish complete API coverage.
