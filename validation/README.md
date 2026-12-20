# Equity residual reversal R01 | Historical validation audit

**Independent OOS unavailable.** Freeze retained. No live deployment. The first window is historical development including calibration. The second is reused validation, also development evidence. No new test was carved out of previously inspected history. The 2025–26 audit is excluded.

| Evidence | Sessions | Net Sharpe [95%] | Net CAGR | Max DD | Calmar | Vol | Turnover × | Trading / borrow bp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Development 2018-01-02 to 2022-12-30 | 1259 | -0.403 [-1.395, 0.518] | -0.79% | -6.54% | -0.120 | 1.92% | 19.97 | 70.15 / 53.59 |
| Reused validation 2023-01-03 to 2024-12-31 | 502 | -0.824 [-2.024, 0.493] | -1.07% | -2.13% | -0.501 | 1.30% | 20.96 | 73.58 / 57.39 |
| Independent OOS | 0 | — | — | — | — | — | — | — |

![Validation wealth and underwater curve](paths.png)

## What survived scrutiny?

This is the original US equity v7 R01 reference, not the v13 ETF study or the data-blocked v14 proposal. The [v7 experiment](v7_REPORT.md) rejected all eight candidates including one invalid transition. The [candidate table](v7_candidate_selection.csv) retains them. Rebalancing every 2/3/5 days produced net Sharpe −0.795/−0.824/−1.280. There is no promotion.

The 341-name snapshot lacks point-in-time membership, earnings and stock loan histories. Past diagnostics exposed 2018–2026. The source backtest/residual_reversal.py earns returns on opening positions before setting new weights. Using closing residuals for immediate closing fills risks optimism. The archive does not establish executable prices. One-day [rank IC](v7_signal_decay.csv) was 0.0116 in development and 0.0189 in validation, fading to 0.0086 by five sessions. Daily IC dispersion is missing, so R01 ICIR is unavailable. The separate [21-session blend](../reports/predictability_b/) had IC −0.0040 and ICIR −0.025 on reused 2022–24 data. Do not splice these studies.

Gross CAGR of 0.234% could not cover about 131 bp per year in execution and borrow charges. Both validation years lost money. Retain the rejection. No paper orders. The copied v7 artifacts carry the [source license](v7_LICENSE).

## Walk-forward and stress tests

[All annual folds](walk_forward.csv) score the frozen return path without resetting holdings. Each expanding prefix estimates next-year volatility only. No signal parameters are refitted. This is ledger-level walk-forward validation, not a fresh raw-data training run. Fold Sharpe ratios in order: 2023 (-0.806), 2024 (-0.841). The [source snapshot](https://github.com/Joannahenrydi/portfolio-stat-arb-strategy/tree/fdacfc957edbf85d37cad7cc6539aec0ce15cef1) and [digest manifest](freeze.json) pin the evidence. Public archives cannot exclude upstream restatements or survivor selection.

The [benchmark](context.csv) is zero with CAGR 0.00%. [Regime means](regimes.csv) after negative versus nonnegative prior S&P 500 price returns were 0.05 versus -0.80 bp/day. The bundled [context](context.csv) uses the sign of the previous available close-to-close move from [FRED SP500](https://fred.stlouisfed.org/series/SP500). This descriptive split was never used to place trades.

Gross Sharpe 0.187. [Fixed-trade stresses](stress.csv) give Sharpe -2.394 with 10 additional bp per unit turnover and -1.117 with a hypothetical 100 bp annual gross capital charge. Financing is a hurdle, not observed margin interest. Extra borrow applies to (gross − net)/2. Turnover and costs are annualized sums. Risky fraction scenarios mix with the benchmark daily without additional rebalancing fees. No fill response, capacity model or parameter selection.

## Inference and reproduction

252 sessions per year, sample volatility, zero-rate Sharpe, geometric CAGR, drawdown from initial wealth one and Calmar = CAGR / absolute drawdown. [Circular paired bootstrap](inference.csv) uses 4,000 draws with fixed seeds, 21-session primary blocks and 5/63 sensitivities. Percentile intervals describe standalone Sharpe. The separate two-sided centered test concerns mean net return minus benchmark, p=0.2104, Bonferroni p=0.8418 across T1, Dual, 50/50 and R01. No adjustment for all historical experimentation is possible. [Deflated Sharpe scenarios](selection.csv) assume 10/100/1,000 independent trials, zero null mean and 0.5 annual Sharpe dispersion with skew and Pearson kurtosis correction. Unknown search breadth, serial dependence and shared assets preclude a calibrated DSR. These are exploratory diagnostics.

Run from repository root using Python 3.12.

```bash
python -m pip install -r validation/requirements.txt
python -m unittest discover -s validation
python validation/replay.py
```

[Full metrics](periods.csv) · [Prospective logging and limitations](PAPER.md). Original results and release tags are retained.
