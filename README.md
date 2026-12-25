# EV Charging User Behavior Analysis

A product analytics project using JPL charging sessions from ACN-Data. DuckDB SQL covers session identification, repeat usage, weekly cohort retention, and charging frequency. Three Python scripts explore A/B experiment feasibility and simulated outcomes.

![JPL charging behavior dashboard based on verified SQL results](reports/figures/project_dashboard.png)

> All descriptive metrics are recomputed from the repository data. A/B test outcomes are simulations under assumed treatment effects, not results from experiments run on real users.

## Key Results

The analysis includes sessions on or after **January 1, 2019**. Observed sessions in this window span **January 2, 2019 to May 26, 2021 (UTC)**.

| Metric | Result | Definition |
| --- | ---: | --- |
| Sessions in the analysis window | **25,975** | Rows in `sessions_analysis` |
| Identified sessions | **25,226** | Sessions with a non-null `userID_clean` |
| Unidentified sessions | **749 (2.88%)** | All sessions minus identified sessions |
| Unique identified users | **458** | Distinct non-null `userID_clean` values |
| Session identification rate | **97.12%** | 25,226 / 25,975 |
| Repeat users | **417 (91.05%)** | Users with at least two sessions / 458 identified users |
| Weighted Week 1 retention | **54.73%** | 249 / 455 users in cohorts with a fully observed Week 1 |
| Mean sessions per identified user | **55.08** | 25,226 / 458; sample standard deviation: 70.99 |
| First-observed weekly cohorts | **92** | Distinct first-observed weeks within the analysis window |

Sources: [funnel summary](data/processed/funnel_summary.csv), [user session summary](data/processed/customer_sessions_count.csv), and [cohort counts](data/processed/cohort_with_users.csv). The [dashboard metrics CSV](reports/tables/dashboard_metrics.csv) and [metrics and reconciliation JSON](reports/tables/dashboard_metrics.json) record the displayed values and denominators.

The source CSV contains **30,750 sessions**, from **September 5, 2018 at 11:04:13 to May 26, 2021 at 20:24:19 UTC**. The analysis excludes 4,775 sessions before January 2019. This repository snapshot does not establish complete coverage of ACN-Data history.

## Analysis

### Data Cleaning and Observation Window

[01_clean_data.sql](sql/01_clean_data.sql) parses timestamps and normalizes inconsistent user ID representations, such as decimal and zero-padded forms, into nine-character strings. Read CSV columns as strings to avoid introducing further ID type-inference differences.

The main analysis begins on January 1, 2019. [Quarterly identification rates](reports/tables/identification_by_quarter.csv) help assess missing-ID patterns. Changes in identification over time cannot by themselves establish app adoption or rule out differences in collection coverage.

### Identification and Repeat Usage

In [03_funnel.sql](sql/03_funnel.sql), the legacy `pct_activated` field measures whether a session can be associated with a user ID. This project calls it the **session identification rate**, rather than interpreting it as signup-to-activation conversion.

Of 25,975 sessions, 25,226 have an identified user. Of 458 identified users, 417 have at least two sessions. These proportions have different units and denominators. The dashboard therefore displays session identification and user repeat usage separately.

### Weekly Cohort Retention

[02_retention.sql](sql/02_retention.sql) groups identified users by their first observed week within the analysis window. W0 is that week; W1 is the next calendar week. Weeks start on Monday. The original `first_corhot` column spelling is retained for compatibility.

Retention is the number of distinct cohort users returning in a given week divided by the cohort's W0 size. The dashboard shows the first three cohorts:

| First-observed week | W0 users | W0 | W1 | W2 | W3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2018-12-31 | 94 | 100.00% | 73.40% | 80.85% | 71.28% |
| 2019-01-07 | 50 | 100.00% | 66.00% | 64.00% | 68.00% |
| 2019-01-14 | 16 | 100.00% | 43.75% | 68.75% | 56.25% |

The December 31 label is the Monday of the week containing the first January 2019 observation; excluded 2018 sessions are not reintroduced. See the [complete retention table](reports/tables/retention_summary.csv).

**Weighted Week 1 retention includes only cohorts whose Week 1 has fully elapsed by the observation cutoff:** 249 / 455 = **54.73%**. The most recent cohort's three users are excluded because their Week 1 is incomplete. Summing all available W1 rows without that restriction gives 250 / 458 = 54.59%, which includes an unfinished week.

The 91.05% repeat-user share allows multiple sessions in the same week. It is different from returning specifically in Week 1.

### Weekly Session Volume

The [weekly session table](reports/tables/weekly_sessions.csv) counts all sessions in the analysis window, whether or not the user is identified. Weeks without records are shown as zero. The first week is truncated by the analysis start and the final week ends on May 26, 2021.

Volume declines during parts of 2020, including a stretch with no records. This describes recorded sessions in the current snapshot; it does not identify whether changes reflect demand, site operations, or collection coverage, and does not establish a causal explanation.

## A/B Test Design and Simulation

The three existing scripts keep their original structure, seed 42, and analysis sequence. Baselines now use the current SQL results; treatment targets remain hypotheses. The legacy activation label in console output refers to session identification.

| Script | SQL baseline | Hypothetical target |
| --- | --- | --- |
| [Charge_frequency.py](reports/AB%20test/Charge_frequency.py) | 458 users; mean 55.07860262008734; sample SD 70.99010887902443 | +10% and +35% session-count lifts |
| [Small_corhort_Retation.py](reports/AB%20test/Small_corhort_Retation.py) | February 11, 2019 cohort: 11 users; 1 returned in W20 (1/11) | 40% return rate |
| [Unclaim_users.py](reports/AB%20test/Unclaim_users.py) | 25,226 identified / 25,975 sessions | Halve the remaining unidentified share |

### Updated Simulation Results

These results were produced by running the updated scripts. Complete console output is saved in [the results directory](reports/AB%20test/results/README.md), together with [Python and package versions](reports/AB%20test/results/environment.json).

| Scenario | Power / feasibility result | Simulated test result |
| --- | --- | --- |
| Session identification | 97.12% baseline; 98.56% target; 1,553 observations per arm, 3,106 total | Control 1,512/1,553; treatment 1,535/1,553; z = 3.023; p = 0.0025 |
| Small-cohort recall | 28 users per arm, 56 total needed; only 11 available; shortfall 45 | Control 1/5; treatment 3/6; z = 1.030; p = 0.3031 |
| Charging frequency: +10% | 2,609 users per arm, 5,218 total needed; only 458 available | Not feasible under the original power assumptions |
| Charging frequency: +35% | 214 users per arm, 428 total needed; 458 available; simulation uses 229 per arm | Control mean 62.58; treatment mean 80.57; t = 3.230; p = 0.0013 |

With all 458 users, the charging-frequency script estimates an MDE of **18.63 sessions (33.8%)** at two-sided alpha 0.05 and 80% power. For the small cohort, 1,000 simulations yield a **10.4% rejection frequency**. Of these tests, 34 have undefined statistics and are explicitly counted as non-rejections.

The session-identification target is computed from the exact SQL fraction: `baseline + (1 - baseline) / 2`, or approximately **98.5582%**. Updating only the baseline while retaining the old fixed target of 98.535% would change the original “halve the remaining unidentified share” hypothesis. Consequently, the earlier 1,622-per-arm output is superseded by the new run.

### Interpretation and Limitations

- A simulated significant p-value does not demonstrate that a real push notification, reminder, or loyalty program works.
- The session-identification model uses independent Bernoulli draws. Repeated sessions from one real user are correlated; a real design must address the randomization unit and clustering.
- The frequency simulation retains the original clipped normal draws. Clipping negative values changes generated means, so realized lift differs from the assumed +35%. Its power calculation uses the original unclipped mean/SD assumptions. Cumulative counts also reflect unequal observation durations.
- The small-cohort script retains the original z-test for illustration. Its normal approximation is unreliable with 5 versus 6 users. The repeated-run rejection frequency is a Monte Carlo estimate for that procedure, not exact power or a real experimental finding.

## Product Implications

- Unidentified sessions make up 2.88% of the analysis sample. Claim guidance is a possible experiment direction whose remaining opportunity and implementation costs need assessment.
- Repeat usage is more common than returning specifically in the next week. Explore return intervals, long-term retention, and charging frequency before choosing an intervention.
- The 11-user cohort is insufficient for the proposed recall test under the original power calculation. Exploratory research or an appropriately enlarged experiment population would be more informative.
- Investigate the recorded zero-volume weeks and extraction coverage before interpreting demand trends.

## Data Validation

The source CSV was loaded into DuckDB and all four SQL files were rerun. **All 14 internal reconciliation checks passed:** [validation results](reports/tables/validation_results.csv). Checks cover row counts, session ID uniqueness, ID formats, timestamps, cohort W0 membership, cohort-week grid completeness, and retention bounds.

The seven existing SQL exports also reconcile. Numeric CSV representations are canonicalized for comparison, and floating-point summaries use a tolerance of 1e-12. The [reconciliation record](reports/tables/dashboard_metrics.json) identifies the source-data snapshot `6d08f1f`.

[Cohort size outliers](reports/tables/cohort_outliers.csv) are investigation flags rather than automatic data errors. Passing checks establishes internal consistency, not complete API extraction or causal validity.

## Repository Structure

```text
EV-charging-analytics/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/jpl_sessions.csv
│   └── processed/                  # Existing SQL exports
├── sql/
│   ├── 01_clean_data.sql
│   ├── 02_retention.sql
│   ├── 03_funnel.sql
│   └── 04_reconciliation_checks.sql
├── scripts/download/resume_load_url.py
├── reports/
│   ├── AB test/                    # Original experiment files and results/
│   ├── figures/project_dashboard.png
│   └── tables/                     # Aggregate display and validation outputs
└── docs/analysis_notes.md
```

Original script paths and SQL identifiers are retained. Documentation, chart labels, comments, and console explanations are in English; source data values are preserved.

## Reproduce the Analysis

Install the Python dependencies in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

In a DuckDB SQL client, import the CSV while preserving identifier strings:

```sql
CREATE OR REPLACE TABLE jpl_sessions AS
SELECT * FROM read_csv('data/raw/jpl_sessions.csv', header=true, all_varchar=true);
```

Run the four files in `sql/` in numerical order. In the DuckDB CLI:

```text
.read sql/01_clean_data.sql
.read sql/02_retention.sql
.read sql/03_funnel.sql
.read sql/04_reconciliation_checks.sql
```

Inspect `funnel_summary`, `retention_summary`, `customer_sessions_count`, and `validation_results`. The weighted Week 1 calculation is:

```sql
SELECT
    sum(c.distinct_users) AS week1_returned,
    sum(w.distinct_users) AS eligible_users,
    round(100.0 * sum(c.distinct_users) / sum(w.distinct_users), 2) AS week1_retention_pct
FROM cohort_with_users c
JOIN cohort_with_users w
  ON c.first_corhot = w.first_corhot AND w.week_since_first = 0
WHERE c.week_since_first = 1
  AND c.first_corhot + INTERVAL '2 weeks'
      <= (SELECT max(connectionTime_ts) FROM sessions_analysis);
```

Run the simulations from the repository root:

```bash
python "reports/AB test/Unclaim_users.py"
python "reports/AB test/Small_corhort_Retation.py"
python "reports/AB test/Charge_frequency.py"
```

## Data Source and Scope

Data comes from the JPL site in [ACN-Data / Caltech](https://ev.caltech.edu/dataset.html). Follow that page's citation and data-use requirements when publishing research.

A “new user” here means first observed since the January 2019 cutoff, not necessarily a first-time charging customer. The mean of 55.08 is cumulative sessions over the analysis window, not a fixed-duration charging rate. GMT source timestamps are interpreted in UTC. Historical coverage, missing IDs, and unequal exposure durations limit generalization.

The download script reads `ACN_API_TOKEN` from the local environment. Keep tokens out of tracked files and commits.
