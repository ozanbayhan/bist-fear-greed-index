import numpy as np
import pandas as pd
import pytest

from bist_fear_greed import scoring
from bist_fear_greed.cli import build_latest


def _idx(n):
    return pd.bdate_range("2020-01-01", periods=n)


def test_percentile_rising_series_is_max():
    s = pd.Series(np.arange(600, dtype=float), index=_idx(600))
    p = scoring.rolling_percentile(s, window=100, min_periods=50)
    assert p.iloc[:49].isna().all()
    # newest value is the highest in its window
    assert p.iloc[-1] == pytest.approx(100 * (99 + 0.5) / 100)


def test_percentile_constant_series_is_neutral():
    s = pd.Series(5.0, index=_idx(300))
    p = scoring.rolling_percentile(s, window=100, min_periods=50)
    assert p.dropna().eq(50).all()


def test_percentile_has_no_lookahead():
    rng = np.random.default_rng(0)
    s = pd.Series(rng.normal(size=400), index=_idx(400))
    full = scoring.rolling_percentile(s, window=100, min_periods=50)
    cut = scoring.rolling_percentile(s.iloc[:300], window=100, min_periods=50)
    pd.testing.assert_series_equal(full.iloc[:300], cut)


@pytest.mark.parametrize("value,key", [
    (0, "extreme_fear"), (24, "extreme_fear"), (24.5, "fear"), (44, "fear"),
    (50, "neutral"), (55, "neutral"), (60, "greed"), (75, "greed"),
    (80, "extreme_greed"), (100, "extreme_greed"),
])
def test_bands(value, key):
    assert scoring.band(value)[0] == key


def test_score_requires_min_components():
    n = 600
    rng = np.random.default_rng(1)
    raw = pd.DataFrame(rng.normal(size=(n, 7)), index=_idx(n),
                       columns=list("abcdefg"))
    raw.iloc[:, :3] = np.nan  # only 4 of 7 available
    assert scoring.score(raw).empty
    raw.iloc[:, 2] = rng.normal(size=n)  # now 5
    out = scoring.score(raw)
    assert not out.empty
    assert out["index"].between(0, 100).all()


def test_build_latest_shape():
    n = 400
    idx = pd.bdate_range("2024-01-01", periods=n)
    cols = ["momentum", "strength", "breadth", "volatility",
            "safe_haven", "currency", "bank_appetite"]
    hist = pd.DataFrame(50.0, index=idx, columns=cols)
    hist["index"] = np.linspace(10, 90, n)
    latest = build_latest(hist)
    assert latest["value"] == pytest.approx(90)
    assert latest["label"] == "extreme_greed"
    assert latest["one_year_ago"] is not None
    assert set(latest["components"]) == set(cols)
