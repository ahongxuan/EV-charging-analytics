CREATE OR REPLACE TABLE validation_results AS
WITH expected_week0 AS (
    SELECT first_corhot, count(DISTINCT userID_clean) AS expected_users
    FROM first_session GROUP BY first_corhot
), actual_week0 AS (
    SELECT first_corhot, count(*) AS rows_in_week0, max(distinct_users) AS actual_users
    FROM cohort_with_users WHERE week_since_first = 0 GROUP BY first_corhot
), expected_grid AS (
    SELECT f.first_corhot, g.generate_series AS week_since_first
    FROM (SELECT DISTINCT first_corhot FROM first_session) f,
    generate_series(0, CAST(datediff('week', f.first_corhot,
        (SELECT max(connection_week) FROM sessions_analysis)) AS INTEGER)) g
), missing_grid AS (
    SELECT * FROM expected_grid
    EXCEPT SELECT first_corhot, week_since_first FROM cohort_with_users
), extra_grid AS (
    SELECT first_corhot, week_since_first FROM cohort_with_users
    EXCEPT SELECT * FROM expected_grid
), checks AS (
    SELECT 'source_not_empty' AS check_name, count(*) > 0 AS passed FROM jpl_sessions
    UNION ALL SELECT 'clean_row_count',
        (SELECT count(*) FROM jpl_sessions) = (SELECT count(*) FROM sessions_clean)
    UNION ALL SELECT 'analysis_row_count',
        (SELECT count(*) FROM sessions_analysis) <= (SELECT count(*) FROM sessions_clean)
    UNION ALL SELECT 'identified_cohort_rows',
        (SELECT count(*) FROM sessions_with_cohort) =
        (SELECT count(*) FROM sessions_analysis WHERE userID_clean IS NOT NULL)
    UNION ALL SELECT 'sessionid_uniqueness', count(*) = 0 FROM (
        SELECT sessionID FROM sessions_clean GROUP BY sessionID HAVING count(*) > 1
    ) d
    UNION ALL SELECT 'sessionid_not_null', count(*) = 0
        FROM sessions_clean WHERE sessionID IS NULL OR trim(sessionID) = ''
    UNION ALL SELECT 'userid_format', count(*) = 0 FROM sessions_clean
        WHERE userID_clean IS NOT NULL AND NOT regexp_full_match(userID_clean, '[0-9]{9}')
    UNION ALL SELECT 'normalized_id_consistency', count(*) = 0 FROM (
        SELECT try_cast(userID AS DOUBLE) AS normalized_id
        FROM sessions_clean WHERE userID IS NOT NULL
        GROUP BY 1 HAVING normalized_id IS NULL
            OR count(DISTINCT userID_clean) <> 1 OR count(*) <> count(userID_clean)
    ) n
    UNION ALL SELECT 'week0_matches_cohort_membership', count(*) = 0
        FROM expected_week0 e FULL OUTER JOIN actual_week0 a USING (first_corhot)
        WHERE e.expected_users IS NULL OR a.actual_users IS NULL
            OR a.rows_in_week0 <> 1 OR a.actual_users <> e.expected_users
    UNION ALL SELECT 'cohort_total_matches_users',
        (SELECT coalesce(sum(distinct_users), 0) FROM cohort_with_users WHERE week_since_first = 0)
        = (SELECT count(DISTINCT userID_clean) FROM sessions_analysis WHERE userID_clean IS NOT NULL)
    UNION ALL SELECT 'cohort_week_keys_unique', count(*) = 0 FROM (
        SELECT first_corhot, week_since_first FROM cohort_with_users
        GROUP BY 1, 2 HAVING count(*) <> 1
    ) d
    UNION ALL SELECT 'cohort_grid_complete',
        (SELECT count(*) FROM missing_grid) = 0 AND (SELECT count(*) FROM extra_grid) = 0
    UNION ALL SELECT 'retention_within_bounds', count(*) = 0 FROM retention_summary
        WHERE retention_rate_by_week IS NULL OR retention_rate_by_week < 0
            OR retention_rate_by_week > 100
    UNION ALL SELECT 'timestamps_present_and_ordered', count(*) = 0 FROM sessions_clean
        WHERE connectionTime_ts IS NULL OR disconnectTime_ts IS NULL
            OR disconnectTime_ts < connectionTime_ts
)
SELECT check_name, CASE WHEN passed THEN 'PASS' ELSE 'FAIL' END AS status FROM checks;

-- Diagnostic only: a large cohort can be valid and needs investigation.
CREATE OR REPLACE TABLE cohort_outliers AS
WITH week0_sizes AS (
    SELECT first_corhot, distinct_users FROM cohort_with_users WHERE week_since_first = 0
), week0_median AS (
    SELECT median(distinct_users) AS median_size FROM week0_sizes
)
SELECT first_corhot, distinct_users,
    round(distinct_users / nullif(median_size, 0), 1) AS x_median
FROM week0_sizes CROSS JOIN week0_median
WHERE distinct_users > 3 * median_size ORDER BY distinct_users DESC;

