# Can machine learning improve the two-signal ranking?

**No model met the promotion rule.** XGBoost had the highest average sector-adjusted rank IC at 0.0079. Its paired improvement over the equal blend was 0.0119, with a 95% interval of −0.0398 to +0.0636. The strongest point estimate still leaves considerable uncertainty across 35 dates.

[Protocol committed before fitting](https://github.com/Joannahenrydi/portfolio-statistical-arbitrage/blob/6e0b57f/docs/ML_C.md) · [Earlier signal study](../predictability_b/README.md) · [Source](../../scripts/ml_study.py)

![Paired IC improvements and spread stress](comparison.png)

## Same observations, different models

| Model | Rank IC | ICIR | Paired p | Gross Q5−Q1 (bp) | After 5 bp per side per leg |
|---|---:|---:|---:|---:|---:|
| Equal blend | −0.0040 | −0.0255 | — | −9.55 | −29.55 |
| Ridge | 0.0014 | 0.0093 | 0.878 | −7.82 | −27.82 |
| Elastic Net | −0.0034 | −0.0231 | 0.987 | −16.39 | −36.39 |
| Random forest | 0.0043 | 0.0527 | 0.763 | −29.21 | −49.21 |
| LightGBM | 0.0060 | 0.0748 | 0.712 | −1.58 | −21.58 |
| XGBoost | 0.0079 | 0.1041 | 0.652 | +5.47 | −14.53 |

**Protocol correction.** The original text lists five estimators but says four comparisons. All five named estimators were fitted. The code applied Holm correction across all five from the first run. Every adjusted p-value was 1.000. The table shows unadjusted two-sided tests. Intervals are pointwise, using Bartlett HAC with three date lags. ICIR is mean IC divided by its sample standard deviation without annualization.

## Where did the apparent improvement come from?

In 2022 XGBoost averaged +0.0165 versus −0.0302 for the blend. It lagged in both 2023 (−0.0038 versus +0.0014) and 2024 (+0.0114 versus +0.0189). Its aggregate lead was concentrated in the first year.

Permuting fundamental scores within each sector reduced XGBoost IC by 0.0128 on average, compared with 0.0035 for momentum. The five seeded permutations per date measure dependence on the input. They cannot establish a causal driver or new alpha.

## Validation and costs

- The 2018–2021 initial training set had 14,209 labeled rows. Refit each model for each decision using only outcomes ending strictly before that date. The final fit used 27,280 rows. The target is a sector-centered percentile rank of adjusted returns from t+1 to t+22. Linear model scaling uses the training fold only.
- All models consume the same fundamental change and residual momentum inputs. The 13,928 evaluation rows yield 35 paired dates. The equal-blend IC series matches Study B date by date. The 2022–2024 labels were previously inspected. This is retrospective development evidence.
- Form quintiles on the decision-date universe before removing missing outcomes. Study B grouped after outcome filtering, hence its slightly different baseline spread. XGBoost had 11 missing outcomes among 5,586 tail observations. Equal sector weighting requires both tails. Ties use average ranks.
- The spread contrast assumes one unit long and one unit short, fully opened and closed. Four charges of 5 bp consume 20 bp per episode. There is no position carry, borrow, capacity or delisting adjustment. Actual trading remains disabled. The data limitations in the [input audit](../equity_v14/coverage/README.md) still apply.

[All folds](folds.csv) · [Scenario and test results](summary.csv) · [Annual IC](annual.csv) · [Permutation effects](importance.csv)

## Reproduction

From the repository root, install the ML extra with an OpenMP runtime available. Public aggregates support the chart and regression tests. Refitting requires the same licensed private inputs as Study B. Two local full runs produced byte-identical CSVs.

```bash
python -m pip install -e '.[dev,ml]'
python -m scripts.plot_ml_study
python -m pytest -q
# Optional full fit with local inputs
python -m scripts.ml_study /path/to/private_scores.parquet /path/to/security_mapping_scd.parquet /path/to/main_prices /path/to/supplement
```
