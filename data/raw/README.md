# Raw data

The current repository contains `jpl_sessions.csv`, the source used for the README analysis. A downloader checkpoint may be named `jpl_sessions_partial.csv`. The ignore rules prevent newly added raw files from being staged automatically; already tracked files remain tracked.

Expected columns: `sessionID`, `userID`, `siteID`, `clusterID`, `connectionTime`, `disconnectTime`, and `kWhDelivered`. Additional columns are preserved in `sessions_clean`.

Expected timestamp format: `Tue, 22 Jan 2019 15:17:39 GMT`.

The uploaded snapshot has 30,750 sessions spanning September 5, 2018 through May 26, 2021 (UTC). The maximum timestamp and a successful SQL run do not establish that every source page has been retrieved.

