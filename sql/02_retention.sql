-- Legacy spelling first_corhot is kept for compatibility.
CREATE OR REPLACE TABLE first_session AS
SELECT userID_clean, min(connection_week) AS first_corhot
FROM sessions_analysis WHERE userID_clean IS NOT NULL GROUP BY userID_clean;

CREATE OR REPLACE TABLE sessions_with_cohort AS
SELECT *, datediff('week', f.first_corhot, s.connection_week) AS week_since_first
FROM first_session f LEFT JOIN sessions_analysis s USING (userID_clean);

CREATE OR REPLACE TABLE cohort_with_users AS
WITH raw_counts AS (
    SELECT first_corhot, week_since_first, count(DISTINCT userID_clean) AS distinct_users
    FROM sessions_with_cohort GROUP BY 1, 2
), cohorts AS (
    SELECT DISTINCT first_corhot FROM first_session
), all_weeks AS (
    SELECT f.first_corhot, g.generate_series AS week_since_first
    FROM cohorts f,
    generate_series(0, CAST(datediff('week', f.first_corhot,
        (SELECT max(connection_week) FROM sessions_analysis)) AS INTEGER)) g
)
SELECT aw.first_corhot, aw.week_since_first,
    coalesce(rc.distinct_users, 0) AS distinct_users
FROM all_weeks aw LEFT JOIN raw_counts rc USING (first_corhot, week_since_first)
ORDER BY aw.first_corhot, aw.week_since_first;

CREATE OR REPLACE TABLE retention_summary AS
SELECT *, round(100.0 * distinct_users / nullif(first_value(distinct_users)
    OVER (PARTITION BY first_corhot ORDER BY week_since_first), 0), 2)
    AS retention_rate_by_week
FROM cohort_with_users ORDER BY first_corhot, week_since_first;

