# v14 research windows | fixed before return analysis

The input audit covers U.S. trading sessions from 2018 through 2024. Earlier observations provide warm-up history only. No forward labels were inspected to choose these dates.

| Interval | Permitted use |
|---|---|
| 2018–2021 | Training only, including expected-return calibration and cost assumptions |
| 2022–2024 | Historical development only, after data quality review |
| 2025 through final implementation freeze | Excluded from performance claims |
| First 252 full sessions strictly after a documented, data-ready implementation freeze | Prospective test, one evaluation after completion |

The prospective clock has not started. Require a dated manifest with hashes of all inputs, mappings, code, cost assumptions, model settings and decision thresholds before starting it. Drop labels ending beyond each window. Never backfill a prospective session. No model changes based on the future test.

The [original protocol](EQUITY_RESEARCH_PROTOCOL_V14.md) remains controlling. These windows do not release the data gate. Orders remain disabled.
