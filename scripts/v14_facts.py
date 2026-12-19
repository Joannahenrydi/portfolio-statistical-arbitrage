"""Normalize accession-level Valuein extracts without using current/restated values."""
import argparse
from pathlib import Path

import pandas as pd

TAGS = {"TotalRevenue": "revenue", "OperatingIncome": "operating_income",
        "OperatingCashFlow": "operating_cash_flow"}
KEY = ["entity_id", "accession_id"]


def extract(root):
    files = pd.read_parquet(root / "filing.parquet", columns=KEY+[
        "accepted_at", "report_date", "form_type", "is_amendment"])
    files = files[files.form_type.isin(["10-Q", "10-Q/A"])].rename(columns={"form_type": "form"})
    files["accepted_at"] = pd.to_datetime(files.accepted_at, utc=True, errors="coerce")
    files = files[files.accepted_at.dt.year.between(2014, 2024)]
    cols = KEY + ["standard_concept", "period_start", "period_end", "fiscal_period",
                  "fiscal_year", "value_as_filed", "unit", "is_estimated"]
    facts = pd.read_parquet(root / "fact.parquet", columns=cols,
                            filters=[("standard_concept", "in", list(TAGS)), ("unit", "=", "USD")])
    facts = facts[facts.is_estimated.eq(False)].merge(files, on=KEY, validate="many_to_one")
    for c in ["period_start", "period_end", "report_date"]:
        facts[c] = pd.to_datetime(facts[c])
    facts = facts[facts.period_end.eq(facts.report_date) & facts.fiscal_period.isin(["Q1","Q2","Q3"])]
    return files, facts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    files, facts = extract(args.root)
    print(len(files), len(facts), facts.standard_concept.value_counts())
    facts.to_parquet(args.out / "linked.parquet")
    files.to_parquet(args.out / "filings.parquet")
