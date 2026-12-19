"""Observational signal study. Outputs contain only aggregate statistics."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from scripts.v14_coverage import bars

SCORES = ["fundamental_surprise", "momentum", "blend"]
OUT = Path("reports/predictability_b")


def inference(values):
    x = np.asarray(values, dtype=float)
    n = len(x)
    if n < 5 or not np.isfinite(x).all():
        raise ValueError("Too few valid observations")
    u = x - x.mean()
    variance = u @ u + 2*sum((1-k/4)*(u[k:] @ u[:-k]) for k in range(1, 4))
    se = np.sqrt(max(0., variance))/n
    return dict(n=n, mean=x.mean(), icir=x.mean()/x.std(ddof=1) if x.std() else np.nan,
                low=x.mean()-1.96*se, high=x.mean()+1.96*se,
                p=2*norm.sf(abs(x.mean()/se)) if se else np.nan, positive=(x > 0).mean())


def labels(block, prices, mapping, start, end):
    x = block.reset_index(drop=True).copy()
    x["row"] = x.index
    joined = x.merge(mapping, how="left", on=["entity_id", "symbol"])
    valid = joined.valid_from.le(start) & (joined.valid_to.isna() | joined.valid_to.gt(end))
    ok = joined.loc[valid].groupby("row").size().eq(1)
    x["mapped"] = x.row.map(ok).eq(True)
    r = prices.loc[end]/prices.loc[start]-1
    x["outcome"] = x.symbol.map(r).where(x.mapped)
    x["tail"] = np.ceil(5*x.groupby("sector").blend.rank(pct=True))
    return x


def measure(x):
    x = x.dropna(subset=["outcome"]).copy()
    x = x[x.groupby("sector").symbol.transform("size") >= 10]
    if len(x) < 50 or x.sector.nunique() < 3:
        return []
    ranks = x.groupby("sector")[SCORES+["outcome"]].rank(pct=True)
    centered = ranks - ranks.groupby(x.sector).transform("mean")
    rows = []
    for name in SCORES:
        bucket = np.ceil(5*ranks[name])
        table = x.outcome.groupby([x.sector, bucket]).mean().unstack().reindex(columns=range(1,6)).dropna()
        q = table.mean()
        rows.append(dict(signal=name, names=len(x), sectors=len(table),
                         raw=x[name].rank().corr(x.outcome.rank()),
                         ic=centered[name].corr(centered.outcome),
                         **{f"q{k}": q[k] for k in range(1,6)}, spread=q[5]-q[1]))
    return rows


def bounds(calendar, date, h, last):
    i = calendar.get_loc(date)+1
    if i+h >= len(calendar) or calendar[i+h] > last:
        return None
    return calendar[i], calendar[i+h]


def main(scores, security, prices, supplement):
    panel = pd.read_parquet(scores).dropna(subset=SCORES+["sector"]).copy()
    if panel.duplicated(["date","entity_id"]).any() or panel.duplicated(["date","symbol"]).any():
        raise ValueError("Ambiguous snapshot")
    known = panel.accepted_at.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    if not (known < panel.date).all() or not panel.date.dt.year.between(2018, 2024).all():
        raise ValueError("Invalid timing")
    np.testing.assert_allclose(panel.blend, (panel.fundamental_surprise+panel.momentum)/2)
    mapping = pd.read_parquet(security, columns=["entity_id","symbol","valid_from","valid_to"])
    px = bars([prices, supplement], "bars_all.csv")
    calendar = pd.DatetimeIndex(pd.read_csv(prices/"market_calendar.csv", parse_dates=["date"]).date)
    if not calendar.is_monotonic_increasing or calendar.has_duplicates:
        raise ValueError("Invalid calendar")
    px = px.reindex(calendar)
    stats, coverage = [], []
    for date, block in panel.groupby("date", sort=True):
        window, year = ("reference", 2021) if date.year <= 2021 else ("development", 2024)
        for h in (1, 5, 10, 21, 42, 63):
            period = bounds(calendar, date, h, pd.Timestamp(year, 12, 31))
            if period is None:
                continue
            x = labels(block, px, mapping, *period)
            key = dict(window=window, horizon=h, date=date)
            counts = dict(eligible=len(x), mapped=int(x.mapped.sum()), labeled=x.outcome.count())
            for k in (1,5):
                tail = x[x["tail"] == k]
                counts.update({f"tail{k}": len(tail), f"missing{k}": tail.outcome.isna().sum()})
            coverage.append({**key, **counts})
            stats.extend({**key, **row} for row in measure(x))
    OUT.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(stats)
    frame.to_csv(OUT/"snapshots.csv", index=False)
    pd.DataFrame(coverage).drop(columns="date").groupby(["window","horizon"]).sum().to_csv(OUT/"coverage.csv")
    summary, pairs, yearly = [], [], []
    for (window,h), group in frame.groupby(["window","horizon"]):
        wide = group.pivot(index="date", columns="signal", values="ic")
        for name in SCORES[:2]:
            pairs.append(dict(window=window, horizon=h, versus=name, **inference(wide.blend-wide[name])))
        for signal,z in group.groupby("signal"):
            summary.append(dict(window=window, horizon=h, signal=signal, **inference(z.ic),
                                **z[["raw","q1","q2","q3","q4","q5","spread"]].mean().to_dict()))
            if h == 21:
                for yr in z.date.dt.year.unique():
                    subset = z.date.dt.year.eq(yr)
                    yearly.append(dict(window=window, year=yr, signal=signal,
                                       ic=z.ic[subset].mean(), without=z.ic[~subset].mean()))
    for name, rows in [("summary",summary),("paired",pairs),("annual",yearly)]:
        pd.DataFrame(rows).to_csv(OUT/f"{name}.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("scores","security","prices","supplement"):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
