# Raw data

Place `jpl_sessions_partial.csv` here for a local run. Raw files are excluded from Git.

Expected columns: `sessionID`, `userID`, `siteID`, `clusterID`, `connectionTime`, `disconnectTime`, and `kWhDelivered`. Additional columns are preserved in `sessions_clean`.

Expected timestamp format: `Tue, 22 Jan 2019 15:17:39 GMT`.

The filename identifies a partial download. The maximum timestamp and a successful SQL run do not establish that every source page has been retrieved.

