# Fundamental surprise and residual momentum | Input audit

**384 stocks had both signals at the median decision date.** The study covers 84 snapshots spaced 21 sessions apart from January 2018 through December 2024. Of 41,661 member observations, 29,491 had both scores. Six initial warm-up snapshots had no combined score. This measures data availability only. No forward returns, strategy IC, P&L or order instructions were generated.

| Median names per snapshot | Members | Both price feeds | Fundamental | Momentum | Both scores |
|---|---:|---:|---:|---:|---:|
| 2018 | 490 | 467 | 339 | 225 | 113 |
| 2019 | 494 | 474 | 346 | 459 | 321.5 |
| 2020 | 497 | 483 | 414 | 465 | 384 |
| 2021 | 498 | 486 | 436.5 | 472.5 | 415 |
| 2022 | 497 | 490.5 | 435 | 476 | 418.5 |
| 2023 | 497 | 493.5 | 432.5 | 482.5 | 421 |
| 2024 | 499 | 496 | 436 | 483 | 424 |

[Aggregate audit](coverage.json) · [Yearly medians](annual_medians.csv) · [Research windows](../../../docs/V14_WINDOWS.md) · [Frozen design](../../../docs/EQUITY_RESEARCH_PROTOCOL_V14.md)

## From filings to scores

1. Join Valuein filing and fact extracts by stable entity and accession. Keep 10-Q and 10-Q/A acceptances in 2014–2024, current report periods and unestimated USD as-filed values. Exclude ambiguous competing values. Of 22,725 filings, 22,186 yielded at least one mapped record and 13,770 had all three flows.
2. Prefer direct quarter flows (75–105 days). Difference cumulative Q2/Q3 values only against an earlier accepted period with the same fiscal start and an adjacent quarter end. No reconstructed Q4 from annual statements. Q1 revenue acceleration therefore lacks a preceding Q4 and needs both other components.
3. Use the next exchange session after the New York acceptance date. Select the latest reported fiscal period then the latest known accession for that period. Compute sector-relative winsorized z-scores for revenue growth acceleration, operating margin change and operating cash flow quality change. Require two components. No age filter was applied, so stale observations can inflate coverage.
4. Use the historical membership snapshot at each decision. Require continuous same-entity ticker membership for the 126-session price lookback, which depresses early 2018 coverage and excludes recent entrants. Subtract sector mean from log price change between t−126 and t−21. Average the standardized momentum and fundamental scores equally. Sector is a coverage proxy pending industry-history validation.

## Why the trading study remains blocked

- **Borrow** — no verified daily locates and annualized fees. Current availability or a constant fee would distort the short side.
- **Filings** — 99 of 199 amendments mapped. Investigate the other 100 for nonfinancial amendments, missing concepts and timestamp issues. Validate the vendor timestamps and revision chain against original filings before relying on them.
- **Universe** — membership rows exist on all 1,761 exchange sessions. Of 873,480 member-days, 1,092 lack sector labels. Historical industry classification, delisting proceeds and ticker continuity still require verification.
- **Prices** — 852,673 member-days had both positive raw and adjusted closes with positive volume. Reconcile the remaining 20,807, including conflicting duplicates. No zero-filled returns.
- **Execution** — the constrained optimizer and incremental cost screen are isolated test components. Realistic quotes, impact calibration, recalls, daily borrow accrual and dividend reconciliation remain unverified. The IC helper requires completed forward labels within each sample. Only synthetic tests exercise these components.

The older [gate record](../DATA_GATE.json) describes the initial repository inputs. This newer audit uses separate local files. It cannot release the existing gate or start the prospective clock.

## Reproduce with licensed local inputs

Use an output directory outside the repository. The first command reads filing.parquet and fact.parquet. The second reads dated membership, a market calendar and two batches of adjusted and raw Alpaca SIP bars. The main price folder contains market_calendar.csv and both folders contain bars_all.csv and bars_raw.csv.

```bash
python -m pip install -e '.[dev,data]'
mkdir -p ../private-v14
python -m scripts.v14_facts /path/to/valuein_snapshot ../private-v14
python -m scripts.v14_coverage ../private-v14 /path/to/sp500_membership_daily.parquet /path/to/main_prices /path/to/supplement
python -m pytest -q
```

Source vintage: Valuein snapshot 2026-10-01 and local SIP history through 2024. The extracts, accession-level records and stock-level scores remain private. Only aggregate counts are included.
