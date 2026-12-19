import numpy as np
import pandas as pd
import pytest

from features.fundamental_surprise_v14 import next_tradable_session
from portfolio.v14_diagnostics import target, screen, rank_diagnostics
from scripts.v14_coverage import normalize


def test_next_session_uses_exchange_date():
    x = pd.DataFrame({"accepted_at": pd.to_datetime(["2024-01-06T01:00Z", "2024-01-08T15:00Z"], utc=True)})
    sessions = pd.to_datetime(["2024-01-05", "2024-01-08", "2024-01-09"])
    assert next_tradable_session(x, sessions).available_session.tolist() == list(sessions[1:])


def test_ytd_subtraction_is_causal():
    x = pd.DataFrame(dict(entity_id="A", accession_id=["a","b","c"], fiscal_year=2020,
                          fiscal_period=["Q1","Q2","Q1"], period_start=pd.Timestamp("2020-01-01"),
                          period_end=pd.to_datetime(["2020-03-31","2020-06-30","2020-03-31"]),
                          form=["10-Q","10-Q","10-Q/A"], is_amendment=[False,False,True],
                          accepted_at=pd.to_datetime(["2020-05-01T10:00Z","2020-08-01T10:00Z",
                                                      "2020-09-01T10:00Z"], utc=True),
                          standard_concept="OperatingCashFlow", value_as_filed=[10, 27, 12]))
    assert normalize(x).operating_cash_flow.tolist() == [10,17,12]
    assert pd.isna(normalize(x.iloc[1:]).operating_cash_flow.iloc[0])


def test_constraints_and_locates():
    f = pd.DataFrame(dict(score=np.tile(np.arange(20),10), sector=np.repeat(np.arange(10),20),
                          available=True, borrow_annual=.01, beta=np.tile(np.linspace(0,2,20),10)))
    f.loc[0,"available"] = False
    w = target(f)
    assert 0 < w.abs().sum() <= 1.0000001
    assert abs(w @ f.beta) <= .05000001 and w.abs().max() <= .01000001
    assert w.groupby(f.sector).sum().abs().max() < 1e-9 and w[0] == 0
    f["score"] = 1.
    assert target(f).abs().sum() == 0


def test_costs_can_reject_and_locates_are_mandatory():
    f = pd.DataFrame(dict(old=0., new=[.01,-.01], alpha=[.02,-.02], spread_bps=1.,
                          slippage_bps=1., impact_bps=1., borrow_annual=.01, available=True))
    cov = pd.DataFrame(np.eye(2)*.001)
    assert screen(f,cov,30)["admitted"]
    f["borrow_annual"] = 1.
    assert not screen(f,cov,30)["admitted"]
    f.loc[1,"available"] = False
    with pytest.raises(ValueError):
        screen(f,cov,30)


def test_boundary_and_rank_ic():
    f = pd.DataFrame(dict(date=1, entity_id=np.arange(11), score=np.arange(11), label_end=2,
                          window_end=2, forward_return=np.arange(11)))
    f.loc[10, ["label_end","forward_return"]] = [3,-100]
    ic, ratio = rank_diagnostics(f)
    assert ic.iloc[0] == pytest.approx(1) and np.isnan(ratio)


def test_missing_borrow_and_date_only_acceptance_fail(tmp_path):
    pytest.importorskip("pyarrow")
    from scripts.evaluate_equity_v14 import REQUIRED_PRICE, inspect_data_gate
    from features.fundamental_surprise_v14 import REQUIRED_EVENT_COLUMNS
    for name in REQUIRED_PRICE:
        (tmp_path / name).touch()
    events = pd.DataFrame({k: [1, 2] for k in REQUIRED_EVENT_COLUMNS})
    events["is_amendment"] = [False, True]
    events["accepted_at"] = ["2020-01-01T12:02:00Z", "2020-02-01T00:00:00Z"]
    events.to_parquet(tmp_path / "fundamental_events.parquet")
    gate = inspect_data_gate(tmp_path, tmp_path)
    assert gate["status"] == "V14_BLOCKED_DATA_GATE"
    assert not gate["checks"]["exact_acceptance_timestamp"] and not gate["orders_allowed"]
