import numpy as np
import pandas as pd
import pytest
from scripts.predictability_b import bounds, inference, labels, measure


def test_lag_and_cutoff():
    t = pd.bdate_range("2021-12-27", periods=8)
    assert bounds(t, t[0], 3, t[4]) == (t[1], t[4])
    assert bounds(t, t[0], 4, t[4]) is None


def test_exit_retained_invalid_identity_removed():
    t = pd.bdate_range("2022-03-01", periods=3)
    x = pd.DataFrame(dict(entity_id=[1,2,3], symbol=list("ABC"), blend=[1,2,3], sector="X"))
    mapping = x[["entity_id","symbol"]].copy()
    mapping["valid_from"] = t[0]
    mapping["valid_to"] = [pd.NaT,t[2],pd.NaT]
    prices = pd.DataFrame([[10,10,10],[11,12,np.nan]], index=t[1:],columns=list("ABC"))
    z = labels(x, prices, mapping, t[1], t[2])
    assert z.outcome.iloc[0] == pytest.approx(.1)
    assert z.outcome.iloc[1:].isna().all()


def test_sector_centering_and_tail_spread():
    s = np.repeat([0,1,2],20)
    v = np.tile(np.arange(20),3)
    x = pd.DataFrame(dict(symbol=np.arange(60),sector=s,blend=v+100*s,
                          momentum=-v,fundamental_surprise=v,outcome=v-100*s))
    a,b,c = measure(x)
    assert c["raw"] < 0
    assert c["ic"] == pytest.approx(1)
    assert b["ic"] == pytest.approx(-1)
    assert a["spread"] == pytest.approx(16)
    assert measure(x.iloc[:40]) == []


def test_independent_primary_reconciliation():
    from scripts.predictability_b import OUT
    x = pd.read_csv(OUT/"snapshots.csv")
    x = x.query("window == 'development' and horizon == 21 and signal == 'blend'").ic.to_numpy()
    assert len(x) == 35
    assert x.mean() == pytest.approx(-.00395957666)
    u = x-x.mean()
    w = np.maximum(0,1-np.abs(np.subtract.outer(np.arange(len(x)),np.arange(len(x))))/4)
    assert inference(x)["high"] == pytest.approx(x.mean()+1.96*np.sqrt(u@w@u)/len(x))
