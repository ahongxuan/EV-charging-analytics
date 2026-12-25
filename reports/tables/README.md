# 展示与核对结果

这些表由仓库原始 CSV 与当前 SQL 重算生成，对应根目录 README 和 `../figures/project_dashboard.png`。

| 文件 | 内容 |
| --- | --- |
| `dashboard_metrics.csv` | 展示指标与分母 |
| `dashboard_metrics.json` | 指标、数据时间范围、来源快照及七张表的核对记录 |
| `retention_summary.csv` | 全部 cohort 的逐周留存率 |
| `weekly_sessions.csv` | 分析窗口内每周 session 数，无记录周为 0 |
| `identification_by_quarter.csv` | 原始窗口的季度识别率 |
| `validation_results.csv` | 14 项内部校验 |
| `cohort_outliers.csv` | cohort 规模异常提示，需人工调查 |

Week 1 展示指标排除了尚未观察完整 Week 1 的 cohort。留存明细保留 SQL 的原始输出，末期未完整周不应用于成熟期对比。内部校验不证明 API 全量下载完成。
