# EV Charging 用户行为分析

基于 ACN-Data 的 JPL 充电 session 数据，使用 DuckDB SQL 分析 session 识别、用户复访、周 cohort 留存与充电频次，并探索三个 A/B 实验设计方向。

![JPL 用户行为分析：基于实际 SQL 结果的展示图](reports/figures/project_dashboard.png)

> 图表参考提供的示例布局重新绘制。所有数字来自仓库 CSV 与 SQL 重算结果；A/B 文件为模拟或可行性研究，没有真实上线实验的效果结论。

## 核心结果

以下指标使用 `connectionTime_ts >= '2019-01-01'` 的分析窗口，数据实际覆盖 **2019-01-02 至 2021-05-26（UTC）**。

| 指标 | 实际结果 | 定义与分母 |
| --- | ---: | --- |
| 分析窗口 session 总数 | **25,975** | `sessions_analysis` 的行数 |
| 可识别 session | **25,226** | `userID_clean` 非空的 session |
| 未识别 session | **749（2.88%）** | 25,975 − 25,226 |
| 可识别唯一用户 | **458** | 对非空 `userID_clean` 去重 |
| Session 识别率 | **97.12%** | 25,226 / 25,975 |
| 复访用户 | **417（91.05%）** | 窗口内至少 2 次 session 的用户 / 458 |
| Week 1 加权留存率 | **54.73%** | 249 / 455；仅纳入 Week 1 已完整观察的 cohort |
| 每位可识别用户的平均 session 数 | **55.08** | 25,226 / 458；样本标准差 70.99 |
| 首次观察周 cohort 数 | **92** | 分析窗口内首次观察到用户的周数 |

直接来源：[漏斗结果](data/processed/funnel_summary.csv)、[用户 session 汇总](data/processed/customer_sessions_count.csv)、[cohort 计数](data/processed/cohort_with_users.csv)。新增的[展示指标 CSV](reports/tables/dashboard_metrics.csv)和[指标及核对记录 JSON](reports/tables/dashboard_metrics.json)便于核查。

原始数据有 **30,750 条 session**，时间范围为 **2018-09-05 11:04:13 至 2021-05-26 20:24:19 UTC**。其中 4,775 条在分析起点之前，因此原始行数与分析 session 数不同。当前仓库快照不等于整个 ACN-Data 服务的完整历史。

## 分析方法与发现

### 1. 数据清洗与窗口选择

[01_clean_data.sql](sql/01_clean_data.sql) 解析时间戳，并将格式不一致的用户 ID（如带小数点、前导零的表示）统一为九位字符串。源 CSV 读入时保留字符串，避免再次引入 ID 类型推断问题。

使用 2019-01-01 起的数据进行主要分析，并导出[季度识别率](reports/tables/identification_by_quarter.csv)用于检查缺失模式。时间上的识别率变化不能单独证明 app 采用率变化，也不能排除采集覆盖差异。

### 2. Session 识别与用户复访

[03_funnel.sql](sql/03_funnel.sql) 的历史字段 `pct_activated` 实际表示 **session 是否具有可识别用户 ID**，本 README 将其准确标注为「Session 识别率」，不视为注册到激活的产品转化率。

25,975 次 session 中，25,226 次可关联到用户；458 位可识别用户中，417 位至少充电两次。这两个比例的单位不同，因此展示图分别绘制 session 识别和用户复访，避免把它们串成同一分母的漏斗。

### 3. 周 cohort 留存

[02_retention.sql](sql/02_retention.sql) 以用户在分析窗口内的首次观察周分 cohort，按周统计再次出现的去重用户。W0 为首次观察周，W1 为下一自然周；周一为周起点。`first_corhot` 保留原项目的字段拼写。

留存率 = 对应周活跃的 cohort 用户数 / cohort 的 W0 用户数。下表与图中的热力图对应，展示最早三个 cohort：

| 首次观察周 | W0 用户数 | W0 | W1 | W2 | W3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2018-12-31 | 94 | 100.00% | 73.40% | 80.85% | 71.28% |
| 2019-01-07 | 50 | 100.00% | 66.00% | 64.00% | 68.00% |
| 2019-01-14 | 16 | 100.00% | 43.75% | 68.75% | 56.25% |

2018-12-31 是包含首条 2019 年分析记录的周起点，并不表示重新纳入了被过滤的 2018 年 session。完整数据见[留存结果表](reports/tables/retention_summary.csv)。

**全局 Week 1 留存使用人数加权，并排除未观察完整 Week 1 的 cohort**：249 / 455 = **54.73%**。最近 3 位用户所在 cohort 的 W1 尚未完整结束，因此不进入这个分母。若直接将所有已出现的 W1 行相加，会得到 250 / 458 = 54.59%，但会混入末周尚未结束的观察。相关计算可在下方 SQL 中复现。

复访率 91.05% 允许同一周内的多次充电，而 Week 1 留存要求下一周再次出现，因此二者不可互换。

### 4. 按周 session 趋势

[周趋势表](reports/tables/weekly_sessions.csv) 统计分析窗口内每周的 session 行数，不限制是否有用户 ID。无记录的周按 0 展示；首周受分析起点截断，末周仅截至 2021-05-26。

图中可见 2020 年部分时段 session 明显减少，并存在连续无记录周。这描述的是当前数据中的记录量，不足以单独判断真实需求、站点运营或数据采集变化，更不能据此作因果解释。

## A/B 实验设计：模拟与可行性

以下是项目已有的三个 Python 文件，均不代表真实运行的线上实验：

| 文件 | 研究问题 | 当前数据核对 |
| --- | --- | --- |
| [Charge_frequency.py](reports/AB%20test/Charge_frequency.py) | 功效分析、频次提升模拟与 t 检验 | 文件仍使用旧基线：446 人、均值 54.30、标准差 68.72；当前结果为 458 人、55.08、70.99 |
| [Small_corhort_Retation.py](reports/AB%20test/Small_corhort_Retation.py) | 小 cohort 召回干预的样本量与可行性 | 2019-02-11 cohort 为 11 人，W20 有 1 人返回，9.09%；与当前表一致 |
| [Unclaim_users.py](reports/AB%20test/Unclaim_users.py) | session 识别率提升的模拟 | 文件仍使用旧基线 97.07%；当前为 25,226 / 25,975 = 97.12% |

这些脚本的模拟结果应按各自文件中的假设解读。旧基线脚本尚未重新校准，不能把其样本量、MDE、模拟 p 值当作最新数据的实验结论。对少量用户的二元结果和多次 session 的用户内相关性，也需要在真实实验设计中另行处理。

## 业务启示

- 当前未识别 session 占 2.88%，可将认领引导作为一个待验证方向，并评估剩余提升空间及实施成本。
- 用户复访率高于下一周留存率，可进一步研究回访间隔和长期使用频次；描述性结果不证明某项推送能够改善指标。
- 对只有 11 人的小 cohort，优先进行探索性研究或扩大合适的实验人群，避免将不稳定的模拟读数作为决策依据。
- 先确认连续无记录周与下载覆盖，再判断周趋势变化。

## 数据核对

本次使用原始 CSV 在 DuckDB 中依次执行四个 SQL 文件，**14 项内部校验全部通过**：[校验结果](reports/tables/validation_results.csv)。核对包含行数、sessionID 唯一性、ID 格式、时间顺序、cohort W0 人数、cohort-week 完整性及留存范围。

同时核对了仓库已有的七张导出表。整数、日期及关键分析字段一致；原始数值字段存在 CSV 文本表示差异（例如前导零或小数形式），数值规范化后结果一致。用户 session 标准差的差异仅在浮点精度范围内（容差 1e-12）。[核对记录](reports/tables/dashboard_metrics.json)记录了来源快照 `6d08f1f`。

较大的 cohort 在[异常规模提示表](reports/tables/cohort_outliers.csv)中单独列出，属于人工调查线索，不自动视为数据错误。通过上述校验说明内部一致性；不证明 API 全历史已完整下载。

## 仓库结构

```text
EV-charging-analytics/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/jpl_sessions.csv
│   └── processed/                  # 已上传的 SQL 导出表
├── sql/
│   ├── 01_clean_data.sql
│   ├── 02_retention.sql
│   ├── 03_funnel.sql
│   └── 04_reconciliation_checks.sql
├── scripts/download/resume_load_url.py
├── reports/
│   ├── AB test/                    # 三个已有的实验模拟/可行性文件
│   ├── figures/project_dashboard.png
│   └── tables/                     # 本次核对与展示用的聚合结果
└── docs/analysis_notes.md
```

## 复现 SQL 分析

在仓库根目录使用 DuckDB。将 CSV 导入为 `jpl_sessions`：

```sql
CREATE OR REPLACE TABLE jpl_sessions AS
SELECT * FROM read_csv('data/raw/jpl_sessions.csv', header=true, all_varchar=true);
```

然后在 SQL 客户端依次运行 `sql/01_clean_data.sql` 至 `sql/04_reconciliation_checks.sql`。如果使用 DuckDB CLI，可以执行：

```text
.read sql/01_clean_data.sql
.read sql/02_retention.sql
.read sql/03_funnel.sql
.read sql/04_reconciliation_checks.sql
```

查看 `funnel_summary`、`retention_summary`、`customer_sessions_count` 和 `validation_results`。完整观察周的加权 W1 指标使用：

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

A/B 文件需要 `numpy`、`scipy` 和 `statsmodels`；它们是独立的模拟脚本。

## 数据来源与边界

数据来自 [ACN-Data / Caltech 官方页面](https://ev.caltech.edu/dataset.html)，使用 JPL 站点。使用数据发表研究时，请遵循该页面的引用要求与数据使用条件。

当前分析中的「新用户」是 **2019 年起首次被观察到的用户**，不一定是首次使用充电服务的用户。不同首次观察日期带来不同累计曝光时长；55.08 是窗口内累计 session 的均值，不是固定周期内的人均充电频率。原始时间为 GMT，图表日期按 UTC 解读。下载范围、缺失用户 ID 和站点记录覆盖均限制了结论的外推。

下载脚本从环境变量 `ACN_API_TOKEN` 读取凭据，运行前在本地设置；不要将 Token 写入文件或提交到仓库。
