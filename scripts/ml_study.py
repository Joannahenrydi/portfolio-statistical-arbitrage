"""Expanding-window paired model study. Only snapshot aggregates leave memory."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from scripts.predictability_b import SCORES, bars, bounds, inference, labels

OUT = Path("reports/ml_study")
FEATURES = SCORES[:2]


def candidates():
    from lightgbm import LGBMRegressor
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.linear_model import ElasticNet, Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from xgboost import XGBRegressor

    args = {
        "n_estimators": 40,
        "max_depth": 3,
        "learning_rate": 0.05,
        "random_state": 2026,
        "n_jobs": 1,
    }
    return {
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=100)),
        "Elastic Net": make_pipeline(StandardScaler(), ElasticNet(alpha=0.001, l1_ratio=0.5)),
        "Random forest": RandomForestRegressor(
            n_estimators=80, max_depth=4, min_samples_leaf=100, random_state=2026, n_jobs=1
        ),
        "LightGBM": LGBMRegressor(**args, min_child_samples=100, num_leaves=8, verbosity=-1),
        "XGBoost": XGBRegressor(**args, min_child_weight=100, objective="reg:squarederror"),
    }


def holm(p):
    ordered = p.sort_values()
    return (ordered * np.arange(len(p), 0, -1)).cummax().clip(upper=1).reindex(p.index)


def train_before(panel, day):
    return panel.loc[(panel.date < day) & (panel.label_end < day) & panel.target.notna()]


def center(x, groups):
    out = np.zeros(len(x))
    for idx in groups:
        out[idx] = (rankdata(x[idx]) - (len(idx) + 1) / 2) / len(idx)
    return out


def ic(x, y, groups):
    u = center(x, groups)
    denom = np.linalg.norm(u) * np.linalg.norm(y)
    return u @ y / denom if denom else 0.0


def tails(block, score):
    f = block.assign(prediction=score)
    f = f[f.groupby("sector").entity_id.transform("size") >= 10].copy()
    bucket = np.ceil(5 * f.groupby("sector").prediction.rank(pct=True))
    t = f[bucket.isin([1, 5])]
    means = t.groupby(["sector", bucket]).outcome.mean().unstack().reindex(columns=[1, 5]).dropna()
    return (means[5] - means[1]).mean() * 10000, len(t), int(t.outcome.isna().sum())


def prepare(scores, security, prices, supplement):
    panel = pd.read_parquet(scores).dropna(subset=SCORES + ["sector"])
    known = panel.accepted_at.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    if not (known < panel.date).all() or panel.duplicated(["date", "entity_id"]).any():
        raise ValueError("Invalid timestamps or duplicate entities")
    np.testing.assert_allclose(panel.blend, panel[FEATURES].mean(axis=1))
    mapping = pd.read_parquet(security, columns=["entity_id", "symbol", "valid_from", "valid_to"])
    cal = pd.DatetimeIndex(pd.read_csv(prices / "market_calendar.csv", parse_dates=["date"]).date)
    px = bars([prices, supplement], "bars_all.csv").reindex(cal)
    rows = []
    for date, z in panel.groupby("date"):
        if not 2018 <= date.year <= 2024:
            raise ValueError("Outside study")
        end = pd.Timestamp(2021 if date.year <= 2021 else 2024, 12, 31)
        period = bounds(cal, date, 21, end)
        if period is None:
            continue
        x = labels(z, px, mapping, *period)
        x["label_end"] = period[1]
        rank = x.groupby("sector").outcome.rank(pct=True)
        x["target"] = (rank - rank.groupby(x.sector).transform("mean")).where(
            x.groupby("sector").outcome.transform("count") >= 10
        )
        valid = x.dropna(subset=["target"])
        if len(valid) >= 50 and valid.sector.nunique() >= 3:
            rows.append(x)
    return pd.concat(rows, ignore_index=True)


def run(panel):
    results = []
    rng = np.random.default_rng(2026)
    for day, block in panel[panel.date.dt.year >= 2022].groupby("date"):
        train = train_before(panel, day)
        block = block.reset_index(drop=True)
        x = block[FEATURES]
        mask = block.target.notna().to_numpy()
        valid = block[mask].reset_index(drop=True)
        groups = list(valid.groupby("sector").indices.values())
        y = valid.target.to_numpy()
        shuffles = []
        for _ in range(5):
            perm = np.arange(len(valid))
            for idx in groups:
                perm[idx] = rng.permutation(idx)
            shuffles.append(perm)
        for name, model in {"Blend": None, **candidates()}.items():
            if model is None:
                pred = block.blend.to_numpy()
            else:
                model.fit(train[FEATURES], train.target)
                pred = model.predict(x)
            value = ic(pred[mask], y, groups)
            spread, n, miss = tails(block, pred)
            row = {
                "date": day,
                "model": name,
                "train_end": train.label_end.max(),
                "train_rows": len(train),
                "names": len(valid),
                "ic": value,
                "spread_bp": spread,
                "tail_names": n,
                "missing": miss,
            }
            if model is not None:
                for feature in FEATURES:
                    drops = []
                    for perm in shuffles:
                        alt = valid[FEATURES].copy()
                        alt[feature] = alt[feature].to_numpy()[perm]
                        drops.append(value - ic(model.predict(alt), y, groups))
                    row["drop_" + feature] = np.mean(drops)
            results.append(row)
    return pd.DataFrame(results)


def report(frame):
    OUT.mkdir(exist_ok=True, parents=True)
    wide = frame.pivot(index="date", columns="model", values="ic")
    prior = pd.read_csv("reports/predictability_b/snapshots.csv", parse_dates=["date"])
    base = (
        prior.query("window=='development' and horizon==21 and signal=='blend'")
        .set_index("date")
        .ic
    )
    pd.testing.assert_index_equal(wide.index, base.index)
    np.testing.assert_allclose(wide.Blend, base, atol=1e-10)
    rows = []
    for name, z in frame.groupby("model"):
        info = inference(z.ic)
        row = {
            "model": name,
            "ic": info["mean"],
            "icir": info["icir"],
            "positive": info["positive"],
            "missing": z.missing.sum(),
            "tail_names": z.tail_names.sum(),
        }
        if name != "Blend":
            diff = inference(wide[name] - wide.Blend)
            row.update(delta=diff["mean"], low=diff["low"], high=diff["high"], p=diff["p"])
        for fee in [0, 5, 10, 20]:
            row[f"spread_{fee}"] = z.spread_bp.mean() - 4 * fee
        rows.append(row)
    summary = pd.DataFrame(rows).set_index("model")
    summary["holm"] = holm(summary.p.dropna())
    summary.to_csv(OUT / "summary.csv")
    frame.to_csv(OUT / "folds.csv", index=False)
    wide.groupby(wide.index.year).mean().to_csv(OUT / "annual.csv")
    frame.groupby("model")[["drop_" + f for f in FEATURES]].mean().dropna().to_csv(
        OUT / "importance.csv"
    )
    print(summary.round(4).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("scores", "security", "prices", "supplement"):
        parser.add_argument(arg, type=Path)
    report(run(prepare(**vars(parser.parse_args()))))
