# SQL 导出表

此目录保存已上传的 `sessions_clean`、`sessions_analysis`、`first_session`、`sessions_with_cohort`、`cohort_with_users`、`funnel_summary` 和 `customer_sessions_count` CSV。

根目录 README 说明指标口径；`reports/tables/` 保存本次重算的展示及核对结果。原始 CSV 位于 `data/raw/jpl_sessions.csv`。在 DuckDB 中导入为 `jpl_sessions`，再按顺序运行 `sql/` 中的四个文件即可重建分析表。
