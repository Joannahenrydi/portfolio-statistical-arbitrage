"""Research-only portfolio and signal diagnostics. No broker interface."""
import numpy as np
import pandas as pd
from scipy.optimize import linprog

from portfolio.fundamental_long_short_v14 import incremental_admission


def target(frame):
    """Maximize tail rank separation subject to portfolio and locate constraints."""
    if not frame.index.is_unique or frame.sector.isna().any():
        raise ValueError("Invalid universe")
    if not pd.api.types.is_bool_dtype(frame.available) or frame.available.isna().any():
        raise ValueError("Missing locate flag")
    if not np.isfinite(frame[["score", "beta", "borrow_annual"]]).all().all() or (frame.borrow_annual < 0).any():
        raise ValueError("Incomplete risk inputs")
    side = pd.Series(0., index=frame.index)
    for _, group in frame.groupby("sector"):
        values = group.score.sort_values()
        if len(values) < 10:
            continue
        k = len(values)//5
        if values.iloc[k-1] == values.iloc[k] or values.iloc[-k] == values.iloc[-k-1]:
            continue
        side.loc[values.index[:k]] = -1
        side.loc[values.index[-k:]] = 1
    side[(side < 0) & ~frame.available] = 0
    sectors = pd.get_dummies(frame.sector, dtype=float).mul(side, axis=0).T
    beta = frame.beta * side
    result = linprog(-frame.score*side, A_ub=np.vstack([np.ones(len(side)), beta, -beta]),
                     b_ub=[1, .05, .05], A_eq=sectors, b_eq=np.zeros(len(sectors)),
                     bounds=list(zip(np.zeros(len(side)), .01*side.abs())), method="highs")
    if not result.success:
        raise ValueError(result.message)
    return side*result.x


def screen(frame, covariance, days):
    """Expected returns and covariance must be expressed over the same holding period."""
    cols = ["old", "new", "alpha", "spread_bps", "slippage_bps", "impact_bps", "borrow_annual"]
    if not frame.index.equals(covariance.index) or not frame.index.equals(covariance.columns):
        raise ValueError("Risk labels do not align")
    if not np.isfinite(frame[cols]).all().all() or (frame[cols[3:]] < 0).any().any() or days <= 0:
        raise ValueError("Invalid costs or horizon")
    if not np.isfinite(covariance).all().all() or not np.allclose(covariance, covariance.T):
        raise ValueError("Invalid covariance")
    if np.linalg.eigvalsh(covariance).min() < -1e-10:
        raise ValueError("Indefinite covariance")
    if not pd.api.types.is_bool_dtype(frame.available) or frame.available.isna().any():
        raise ValueError("Unknown availability")
    if ((frame.new < 0) & ~frame.available).any():
        raise ValueError("Unlocated short")
    old, new = frame.old, frame.new
    rate = frame[cols[3:6]].sum(axis=1)/10000
    borrow = ((-new).clip(lower=0)-(-old).clip(lower=0)) @ frame.borrow_annual * days/365
    # Total-return forecasts already include dividends on both legs.
    result = incremental_admission(frame.alpha, old, new, abs(new-old) @ rate + max(0., borrow),
                                   old.abs() @ rate, new.abs() @ rate,
                                   old @ covariance @ old, new @ covariance @ new)
    result["incremental_borrow"] = borrow
    return result


def rank_diagnostics(panel):
    """Use completed labels only. No cross-boundary outcomes."""
    if panel.duplicated(["date", "entity_id"]).any() or (panel.label_end <= panel.date).any():
        raise ValueError("Invalid forward labels")
    if panel[["date", "entity_id", "label_end", "window_end"]].isna().any().any():
        raise ValueError("Missing label metadata")
    x = panel[panel.label_end <= panel.window_end].dropna(subset=["score", "forward_return"])
    observations = {}
    for day, block in x.groupby("date"):
        if len(block) >= 10 and min(block.score.nunique(), block.forward_return.nunique()) > 1:
            observations[day] = block.score.rank().corr(block.forward_return.rank())
    ic = pd.Series(observations, dtype=float)
    return ic, ic.mean()/ic.std() if ic.std() > 0 else np.nan
