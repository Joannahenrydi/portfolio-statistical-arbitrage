"""Data coverage only. No forward returns, fitted parameters or orders."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from features.fundamental_surprise_v14 import (
    quarterly_surprise_events, next_tradable_session, build_fundamental_score, _industry_z,
)
from scripts.v14_facts import TAGS, KEY


def normalize(facts):
    x = facts.copy()
    x["span"] = (x.period_end - x.period_start).dt.days + 1
    x["q"] = x.fiscal_period.str[1].astype(int)
    x["kind"] = np.select([x.span.between(75, 105),
                           (x.q > 1) & (x.span - 91*x.q).abs().le(18)], ["direct", "ytd"], "")
    x = x[x.kind.ne("") & x.value_as_filed.notna()]
    x = x[x.accepted_at.dt.normalize().lt(pd.Timestamp("2025-01-01", tz="UTC")) &
          x.accepted_at.dt.tz_localize(None).ge(x.period_end) &
          x.accepted_at.ne(x.accepted_at.dt.normalize())]
    keys = KEY + ["fiscal_year", "q", "period_end", "accepted_at", "form", "is_amendment"]
    x = x.drop_duplicates(keys+["standard_concept", "kind", "period_start", "value_as_filed"])
    x = x[~x.duplicated(keys+["standard_concept", "kind"], keep=False)]
    state, events = {}, {}
    for row in x.sort_values(["accepted_at", "accession_id", "kind"]).itertuples():
        key = (row.entity_id, row.accession_id)
        rec = events.setdefault(key, {k: getattr(row, k) for k in keys})
        tag = TAGS[row.standard_concept]
        series = (row.entity_id, row.fiscal_year, tag, row.period_start)
        value = row.value_as_filed
        if row.kind == "ytd":
            prior = state.get((series, row.q-1))
            if prior and prior[0] < row.accepted_at and 75 <= (row.period_end-prior[1]).days <= 105:
                rec.setdefault(tag, value - prior[2])
        else:
            rec[tag] = value
        if row.kind == "ytd" or row.q == 1:
            state[series, row.q] = (row.accepted_at, row.period_end, value)
    result = pd.DataFrame(events.values()).rename(columns={"q": "fiscal_quarter"})
    for col in TAGS.values():
        if col not in result:
            result[col] = np.nan
    return result


def snapshot(events, members, momentum, day):
    # Most recent economic period first. A late old amendment cannot roll the firm back.
    known = events[events.available_session <= day].sort_values(
        ["period_end", "accepted_at", "accession_id"]).drop_duplicates("entity_id", keep="last")
    block = members[members.date == day].merge(
        known.drop(columns=["symbol", "sector"]), how="left", on="entity_id", validate="one_to_one")
    block["available_session"] = day
    block = build_fundamental_score(block)
    raw = block.symbol.map(momentum)
    residual = raw - raw.groupby(block.sector).transform("mean")
    block["momentum"] = residual.groupby(block.sector).transform(_industry_z)
    block["blend"] = .5 * (block.fundamental_surprise + block.momentum)
    return block


def bars(paths, name):
    frames = []
    for path in paths:
        x = pd.read_csv(path / name, usecols=["t", "symbol", "c", "v"])
        x["date"] = pd.to_datetime(x.t.str[:10])
        frames.append(x.loc[x.date.dt.year.between(2017, 2024), ["date", "symbol", "c", "v"]])
    x = pd.concat(frames).drop_duplicates()
    x = x[~x.duplicated(["date", "symbol"], keep=False)]
    return x[x.c.gt(0) & x.v.gt(0)].pivot(index="date", columns="symbol", values="c")


def main(root, membership, prices, supplement):
    filings = pd.read_parquet(root / "filings.parquet")
    events = normalize(pd.read_parquet(root / "linked.parquet"))
    # Static labels are deliberately absent until the dated membership join.
    events["sector"] = events["symbol"] = pd.NA
    sessions = pd.DatetimeIndex(pd.read_csv(prices / "market_calendar.csv", parse_dates=["date"]).date)
    sessions = sessions[(sessions.year >= 2017) & (sessions.year <= 2024)]
    if not sessions.is_monotonic_increasing or sessions.has_duplicates:
        raise ValueError("Invalid session calendar")
    features = next_tradable_session(quarterly_surprise_events(events), sessions)
    m = pd.read_parquet(membership)
    dates = sessions[sessions.year >= 2018]
    m = m[m.date.isin(dates)].sort_values("date").copy()
    if m.duplicated(["date","entity_id"]).any() or m.duplicated(["date","symbol"]).any():
        raise ValueError("Ambiguous member mapping")
    adj, raw = [bars([prices, supplement], n).reindex(dates.union(sessions))
                for n in ["bars_all.csv", "bars_raw.csv"]]
    def lookup(panel, lag):
        return panel.shift(lag).stack().reindex(pd.MultiIndex.from_frame(m[["date","symbol"]])).values
    m["prices"] = np.isfinite(lookup(adj, 0)) & np.isfinite(lookup(raw, 0))
    # Restrict the proxy to continuous, same-entity ticker matches over the lookback.
    by_name = m.groupby(["entity_id", "symbol"], sort=False)
    ordinal = m.date.map(pd.Series(np.arange(len(sessions)), index=sessions))
    m["ordinal"] = ordinal
    stable = ordinal.sub(by_name.ordinal.shift(126)).eq(126)
    m["mom"] = np.where(stable & m.prices, np.log(lookup(adj, 21)/lookup(adj, 126)), np.nan)
    rows, snapshots = [], []
    for day in dates[::21]:
        current = m[m.date == day]
        b = snapshot(features, current, current.set_index("symbol").mom, day)
        snapshots.append(b[["date", "entity_id", "symbol", "sector", "accepted_at", "period_end",
                            "accession_id", "fundamental_surprise", "momentum", "blend"]])
        rows.append(dict(date=str(day.date()), members=len(b), prices=int(b.prices.sum()),
                         fundamental=int(b.fundamental_surprise.count()), momentum=int(b.momentum.count()),
                         blend=int(b.blend.count())))
    panel = pd.concat(snapshots, ignore_index=True)
    panel.to_parquet(root / "private_scores.parquet", index=False)
    stats = pd.DataFrame(rows)
    stats.to_csv(root / "coverage.csv", index=False)
    stats.groupby(stats.date.str[:4]).median(numeric_only=True).to_csv(root / "annual_medians.csv")
    events.to_parquet(root / "normalized_private.parquet")
    report = dict(filings=len(filings), normalized=len(events), amendments=int(events.is_amendment.sum()),
                  original_amendments=int(filings.form.eq("10-Q/A").sum()),
                  complete=int(events[list(TAGS.values())].notna().all(axis=1).sum()),
                  sessions=len(dates), missing_sessions=int(len(dates.difference(m.date))),
                  member_days=len(m), missing_sector=int(m.sector.isna().sum()),
                  matched_price_days=int(m.prices.sum()), snapshots=len(stats),
                  medians=stats.median(numeric_only=True).to_dict(),
                  borrow_verified=False, orders_allowed=False, status="BLOCKED")
    (root / "coverage.json").write_text(json.dumps(report, indent=2)+"\n")
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ["root", "membership", "prices", "supplement"]:
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
