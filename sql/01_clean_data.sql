-- Parse source timestamps and retain the project's original ID normalization.
CREATE OR REPLACE TABLE sessions_clean AS
SELECT *,
    strptime(connectionTime, '%a, %d %b %Y %H:%M:%S GMT') AS connectionTime_ts,
    strptime(disconnectTime, '%a, %d %b %Y %H:%M:%S GMT') AS disconnectTime_ts,
    lpad(CAST(try_cast(userID AS DOUBLE) AS INTEGER)::VARCHAR, 9, '0') AS userID_clean,
    CAST(try_cast(siteID AS DOUBLE) AS INTEGER)::VARCHAR AS siteID_clean,
    CAST(try_cast(clusterID AS DOUBLE) AS INTEGER)::VARCHAR AS clusterID_clean
FROM jpl_sessions;

CREATE OR REPLACE TABLE identification_by_quarter AS
SELECT date_trunc('quarter', connectionTime_ts) AS quarter,
    count(*) AS total_sessions,
    count(userID_clean) AS sessions_with_user,
    round(100.0 * count(userID_clean) / nullif(count(*), 0), 2) AS pct_identified
FROM sessions_clean
GROUP BY 1
ORDER BY 1;

CREATE OR REPLACE TABLE sessions_analysis AS
SELECT sessionID, userID_clean, connectionTime_ts, disconnectTime_ts,
    kWhDelivered, date_trunc('week', connectionTime_ts) AS connection_week
FROM sessions_clean
WHERE connectionTime_ts >= TIMESTAMP '2019-01-01';

CREATE OR REPLACE TABLE customer_sessions_count AS
SELECT avg(session_count) AS mean_sessions,
    stddev(session_count) AS std_sessions, count(*) AS n_users
FROM (
    SELECT userID_clean, count(*) AS session_count
    FROM sessions_analysis WHERE userID_clean IS NOT NULL GROUP BY userID_clean
) t;

CREATE OR REPLACE TABLE session_rate_summary AS
WITH user_exposure AS (
    SELECT userID_clean, count(*) AS session_count,
        datediff('week', min(connection_week),
            (SELECT max(connection_week) FROM sessions_analysis)) + 1 AS weeks_eligible
    FROM sessions_analysis WHERE userID_clean IS NOT NULL GROUP BY userID_clean
)
SELECT avg(session_count::DOUBLE / weeks_eligible) AS mean_rate,
    stddev(session_count::DOUBLE / weeks_eligible) AS std_rate, count(*) AS n_users
FROM user_exposure;

