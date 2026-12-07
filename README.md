# Stat-Arb v13/v14 — Failure Diagnosis and Data-Gated Research

## Executive Summary

v13 was rejected and v14 is blocked pending point-in-time fundamentals.

## Key Findings

- On the v13 development sample, net Sharpe was **−0.141** for exact neutrality and **−0.652** for soft factor penalties (gross Sharpe **−0.354**). See the [source evaluation CSV](reports/stat_arb_v13_soft/evaluation.csv).
- The corrected incremental cost gate admitted **zero trades**. v13 was rejected. v14 awaits point-in-time fundamental data.

## Research Figure

![The S3 development decision records compare incremental expected alpha with the recorded cost-and-risk gate. None of the 201 records cleared the admission threshold.](figures/research.svg)

The S3 development decision records compare incremental expected alpha with the recorded cost-and-risk gate. None of the 201 records cleared the admission threshold.

Regenerate from the repository root with `python -m pip install matplotlib==3.11.2` and `python plot_research.py`.

## Research Question

Can factor constraints and an incremental trading-cost gate rescue a relative-value strategy?

## Mathematical Framework

The gate compares expected return on the change in weights with incremental round-trip costs and increased risk.

## Data & Assumptions

Historical development data inform v13. v14 requires point-in-time fundamental observations.

## Model Architecture

Kalman relative-value signals feed factor-aware portfolio construction and then cost admission.

## Experimental Design

Compare exact neutrality, soft factor penalties and an incremental cost gate.

## Results

Net development Sharpe was −0.141 for exact neutrality and −0.652 for soft penalties (gross Sharpe −0.354). The incremental gate admitted zero trades.

## Validation

The development comparison checks feasibility after modeled costs. v14 data gating precedes any backtest.

## Failure Analysis

Neither tested portfolio restored positive after-cost development performance. The corrected cost gate found no admissible trades.

## Reproducibility

See [Reproduce](#reproduce) for the existing commands and inputs.

## Limitations

The v13 evidence is historical development. No v14 performance estimate is available.

## Research Status

**Rejected and data-gated.** v13 rejected; v14 awaits required data.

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
pip install -e '.[dev]'
pytest
python -m scripts.evaluate_stat_arb_v13_soft \
  --source /path/to/etf_daily.csv \
  --output reports/stat_arb_v13_soft
python -m scripts.evaluate_equity_v14 \
  --source /path/to/processed_data \
  --output reports/equity_v14
```

This project demonstrates research governance, cost-aware portfolio construction and the ability
to reject unsupported strategies. Historical backtests are not a guarantee of future performance.
