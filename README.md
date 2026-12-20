# Equity statistical arbitrage | Testing factor constraints

**[Validation audit · Equity residual reversal R01](validation/README.md)** — Reused validation Sharpe -0.824 (95% block interval -2.024 to 0.493). No independent OOS observation is claimed.

The [fundamental alpha and machine learning study](https://github.com/Joannahenrydi/fundamental-alpha-ml) now has its own repository, tests and releases. The original files remain here for reproducibility.

## [Can machine learning improve the ranking?](reports/ml_study/README.md)

Five estimators were refitted across 35 historical decision dates. XGBoost led on mean rank IC, but its improvement was concentrated in 2022 and uncertain after paired testing.

## Factor constraints
**Can softer factor limits improve Kalman relative-value trades after costs?**

On development data, moving from exact neutrality to soft penalties reduced gross Sharpe from **0.283 to −0.354** and net Sharpe from **−0.141 to −0.652**. The weaker result was already visible before costs.

**Decision** — Reject v13. A separate incremental cost and risk screen admitted **0 of 201** decisions. The [v14 input audit](reports/equity_v14/coverage/README.md) found a median of **384 stocks with both scores** across 84 snapshots. Historical borrow and data reconciliation remain open.

[Evaluation data](reports/stat_arb_v13_soft/evaluation.csv) · [Reproduce the study](#reproduce) · [Research portfolio](https://github.com/Joannahenrydi)

![Incremental expected alpha versus the admission threshold](figures/research.svg)

## [Do fundamentals improve stock rankings?](reports/predictability_b/README.md)

The separate predictability study found a 21-session sector-adjusted rank IC of **−0.0040** for the fixed blend across 35 development dates (95% interval −0.0385 to +0.0306). No trading backtest was run.

## Detailed Research Notes

This repository is deliberately not a “profitable strategy” showcase. It documents two valuable
research outcomes:

1. **v13 Soft:** testing whether soft macro-factor penalties and an incremental cost-admission gate
   rescue a Kalman relative-value strategy that failed after portfolio construction and costs.
2. **v14 Fundamental:** a point-in-time fundamental-surprise plus residual-momentum design that
   refuses to backtest without the required historical information set.

### v13 conclusion: rejected

The cost gate compares incremental expected return
`alpha @ (new_weights - old_weights)` with incremental round-trip cost and increased risk. It does
not repeatedly credit the expected return of positions already held.

| Development experiment | CAGR | Sharpe | Gross Sharpe | Decision |
|---|---:|---:|---:|---|
| Exact-neutral Kalman RV | -0.02% | -0.141 | 0.283 | Reject |
| Soft-factor Kalman RV | -0.70% | -0.652 | -0.354 | Reject |
| Incremental cost-gated RV | 0.00% | N/A | N/A | All cash; no trade cleared the gate |
| Directional trend diagnostic | 0.51% | 0.159 | 0.308 | Too weak for promotion |

The correct recorded outcome is `V13_SOFT_PENALTY_REJECTED`. The implementation fix did not turn a
failed strategy into a profitable one.

### v14 conclusion: blocked before backtest

v14 defines a 50/50 point-in-time fundamental-change and industry-residual-momentum signal with
industry-neutral top/bottom quintiles. The evaluator fails closed because the repository does not
contain all three required inputs:

- filing events with exact SEC acceptance timestamps and amendment history;
- historical point-in-time index membership;
- historical daily borrow costs.

Current status: `V14_BLOCKED_DATA_GATE`. No return or profitability number was manufactured.

### Repository contents

- `backtest/soft_factor.py` — soft factor penalty and corrected incremental admission gate.
- `scripts/evaluate_stat_arb_v13_soft.py` — v13 ablation evaluator.
- `features/fundamental_surprise_v14.py` — accepted-time fundamental event features.
- `portfolio/fundamental_long_short_v14.py` — industry tails and incremental admission.
- `scripts/collect_sec_v14.py` — rate-limited raw SEC submissions/companyfacts collector.
- `scripts/evaluate_equity_v14.py` — fail-closed data gate.
- `docs/` — frozen protocols.
- `reports/` — complete v13 result and v14 blocked-data record.
- `tests/` — incremental-gate, amendment and industry-tail tests.

### Reproduce

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,data]'
pytest
python -m scripts.evaluate_stat_arb_v13_soft \
  --source /path/to/etf_daily.csv \
  --output reports/stat_arb_v13_soft
python -m scripts.evaluate_equity_v14 \
  --price-source /path/to/prices \
  --processed /path/to/processed_data \
  --output reports/equity_v14
```

This project demonstrates research governance, cost-aware portfolio construction and the ability
to reject unsupported strategies. Historical backtests are not a guarantee of future performance.

### Figure generation

Regenerate from the repository root with `python -m pip install matplotlib==3.11.2` and `python plot_research.py`.
