-- These legacy names describe identification and repeat usage; see analysis_notes.md.
CREATE OR REPLACE TABLE funnel_summary AS
WITH session_counts AS (
    SELECT count(*) AS total_sessions, count(userID_clean) AS active_sessions
    FROM sessions_analysis
), users_with_sessions AS (
    SELECT userID_clean, count(*) AS session_count
    FROM sessions_analysis WHERE userID_clean IS NOT NULL GROUP BY userID_clean
), actived_users_count AS (
    SELECT count(*) AS actived_users FROM users_with_sessions
), retained_users_count AS (
    SELECT count(*) AS retained_users FROM users_with_sessions WHERE session_count > 1
)
SELECT sc.total_sessions, sc.active_sessions, ac.actived_users, rc.retained_users,
    round(100.0 * sc.active_sessions / nullif(sc.total_sessions, 0), 2) AS pct_activated,
    round(100.0 * rc.retained_users / nullif(ac.actived_users, 0), 2)
        AS pct_retained_to_activated
FROM session_counts sc CROSS JOIN actived_users_count ac CROSS JOIN retained_users_count rc;

