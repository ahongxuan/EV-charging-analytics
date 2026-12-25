# Analysis notes

## Source coverage

The source CSV is a partial download. Validate the downloader's pagination, checkpointing, duplicate handling, date boundaries, and reported source totals before drawing final conclusions. SQL reconciliation detects internal inconsistencies but cannot prove that missing API pages were downloaded.

## User identity and missingness

The cleaning query preserves the supplied normalization: numeric IDs are converted to integer strings and user IDs are padded to nine characters. Reading source columns as strings prevents additional CSV type inference changes. The numeric conversion still assumes valid integer IDs within range; non-integer values, overflow, negative IDs, and overlong IDs require investigation rather than silent acceptance.

Quarterly identification rates describe whether a session has a user ID. An increase over time is consistent with several explanations, including changes in claiming behavior, source instrumentation, and collection coverage. The rate alone does not establish app adoption or rule out extraction problems.

## Retention

`first_corhot` is the first observed week **within the filtered analysis window**, not necessarily the customer's first-ever session. Users present before January 2019 may therefore be classified as new when they return after the cutoff.

Weekly retention is the percentage of identified cohort users with at least one session in a given week. It is not cumulative retention. Future weeks are excluded by the cohort grid; the last observed week may still be partial. The first observed week of 2019 can also start in December because weeks start on Monday.

Zero-filling assumes coverage for eligible weeks. A missing download page can create artificial zeroes or low rates. Complete the pull and document the observation cutoff before interpreting changes.

## Funnel terminology

The original column names are retained for compatibility:

| Column | Actual meaning |
| --- | --- |
| `active_sessions` | Sessions with a non-null cleaned user ID |
| `actived_users` | Distinct identified users |
| `retained_users` | Identified users with more than one session anywhere in the window |
| `pct_activated` | Identified sessions divided by all sessions |
| `pct_retained_to_activated` | Repeat users divided by identified users |

These values are not a measured signup-to-activation conversion funnel. Multiple sessions may occur in the same week, so the repeat-user share differs from later-week cohort retention. Users first observed late in the data have less opportunity to return.

## Reconciliation

The checks use independent cohort membership for week-0 comparison. The normalization check allows different raw representations when they resolve to one cleaned ID. Grid checks compare expected and actual cohort-week keys, which catches an entirely absent cohort and gaps that a simple row-count comparison can miss. Outlier cohorts are flagged for investigation, not automatically treated as data errors.

Passing checks establishes internal consistency under these assumptions, not source completeness or causal validity. The root README now reports results recomputed from the repository CSV: all 14 reconciliation checks passed, and the seven uploaded SQL exports matched after numeric CSV representation normalization and floating-point tolerance. The dashboard's aggregate Week 1 retention includes only cohorts with a fully observed Week 1; see the README for its eligibility query. The experiment scripts still contain older baselines and have not been recalibrated.

