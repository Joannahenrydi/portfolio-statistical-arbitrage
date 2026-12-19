import numpy as np
import pandas as pd

from scripts.ml_study import OUT, center, holm, tails, train_before


def test_purge_strictly_before_prediction():
    f = pd.DataFrame(
        {"date": [1, 2, 3, 5], "label_end": [3, 4, 5, 6], "target": [0.2, 0.1, 0.3, 0.5]}
    )
    assert train_before(f, 4).index.tolist() == [0]


def test_holm_preserves_model_order():
    p = pd.Series([0.05, 0.01, 0.02, 0.9], index=list("abcd"))
    np.testing.assert_allclose(holm(p), [0.1, 0.04, 0.06, 0.9])


def test_sector_ranks_and_ties():
    x = np.array([5.0, 5.0, 8.0, 100.0, 101.0])
    np.testing.assert_allclose(
        center(x, [np.arange(3), np.arange(3, 5)]), [-1 / 6, -1 / 6, 1 / 3, -0.25, 0.25]
    )


def test_missing_outcome_never_promotes_next_name():
    x = pd.DataFrame(
        {"sector": "a", "entity_id": np.arange(10), "outcome": np.arange(10, dtype=float)}
    )
    x.loc[9, "outcome"] = np.nan
    spread, n, missing = tails(x, np.arange(10))
    assert (spread, n, missing) == (75000, 4, 1)


def test_public_fold_integrity():
    x = pd.read_csv(OUT / "folds.csv", parse_dates=["date", "train_end"])
    assert (x.train_end < x.date).all()
    assert x.groupby("model").size().eq(35).all()
    assert x.groupby("date").names.nunique().eq(1).all()
    assert x.query("model=='Blend'").names.sum() == 13928
