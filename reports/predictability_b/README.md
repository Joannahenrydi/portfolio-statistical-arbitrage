# Do quarterly fundamentals improve stock rankings?

**The fixed blend did not demonstrate a 21-session forecasting edge.** Its sector-adjusted rank IC averaged −0.0040 across 35 development snapshots. The 95% HAC interval spans −0.0385 to +0.0306 (two-sided p = 0.822). Both modest positive and negative effects remain plausible. Keep the original strategy disabled.

[Study design committed before labels](https://github.com/Joannahenrydi/portfolio-statistical-arbitrage/blob/ffd4c50/docs/PREDICTABILITY_B.md) · [Input audit](../equity_v14/coverage/README.md) · [Analysis code](../../scripts/predictability_b.py)

![Horizon and quintile comparison](study.png)

## What did blending add?

The comparison uses identical eligible stocks and dates across signals. Positive IC means higher scores tend to precede higher returns. ICIR is the mean divided by the sample standard deviation across dates, without annualization.

| Score | 2018–21 reference IC | 2022–24 development IC | ICIR | Positive dates | Q5 minus Q1 |
|---|---:|---:|---:|---:|---:|
| Fundamental change | +0.0098 | +0.0091 | +0.116 | 54.3% | +19.7 bp |
| Residual momentum | −0.0032 | −0.0058 | −0.036 | 45.7% | +5.5 bp |
| Equal blend | −0.0002 | −0.0040 | −0.025 | 45.7% | −9.1 bp |

Fundamental change had the strongest point estimate, yet its development interval also includes zero (−0.0143 to +0.0325). Adding momentum to fundamentals changed IC by −0.0131 (paired p = 0.385). Adding fundamentals to momentum changed IC by +0.0019 (p = 0.693). Neither difference warrants changing the weights. The fundamental score measures reported changes rather than analyst forecast errors.

The highest blend quintile averaged 0.735% versus 0.826% for the lowest. The fourth quintile led at 0.843%. A tail difference measures only the two ends of the ranking and can differ in sign from full-sample IC. These are raw forward outcome differences with equal sector weights, before any costs. They are not realizable portfolio returns.

## Stability

- Development blend IC was −0.0302 in 2022, +0.0014 in 2023 and +0.0189 in 2024. Omitting 2022 changes the mean to +0.0097. Omitting 2024 changes it to −0.0144.
- The largest exploratory blend IC was +0.0320 at five sessions (36 dates, p = 0.253). The horizon scan provides no basis for switching from 21 to five sessions.
- Pooled 21-session rank IC was −0.0107 before sector adjustment. The primary statistic centers within-sector percentile ranks on both axes and correlates the pooled residual ranks. Larger sectors contribute more observations to IC. Quintile outcomes weight sectors equally.

## Sample and inference

The score is observed at t. Forward returns run from the adjusted close at t+1 to t+1+h. No label crosses a window boundary. Of 14,090 development stock-date observations eligible at 21 sessions, 14 lacked a unique spanning security mapping and another 10 lacked valid endpoint prices. Sector size filters left **13,928 observations**. Missing outcomes affected 4 of 2,684 original bottom-quintile observations and 10 of 2,964 top-quintile observations. Returns after index removal are retained when identity and price coverage allow. Unobserved delisting proceeds can still bias comparisons.

Inference uses the 35 date-level ICs, not 13,928 independent trials. The Bartlett HAC estimate uses three lags and asymptotic normal critical values. The short sample makes intervals approximate. All tests beyond the preselected blend endpoint are exploratory and unadjusted. The source data retain incomplete amendment coverage, potentially stale observations and sector proxies. Neither historical window constitutes an independent prospective test.

## Reproduction

[Snapshot aggregates](snapshots.csv) · [Horizon estimates](summary.csv) · [Paired tests](paired.csv) · [Annual diagnostics](annual.csv) · [Missing outcomes](coverage.csv)

The plot and tests use public aggregates. Rebuilding labels requires the [local coverage inputs](../equity_v14/coverage/README.md) and security mapping with entity_id, symbol, valid_from and exclusive valid_to. No individual positions or security returns are published.

```bash
python -m pip install -e '.[dev,data]' matplotlib
python -m scripts.plot_predictability_b
python -m pytest -q
# Optional full rebuild with licensed local inputs
python -m scripts.predictability_b /path/to/private_scores.parquet /path/to/security_mapping_scd.parquet /path/to/main_prices /path/to/supplement
```
