"""Turn raw indicators into 0-100 scores and the composite index."""

from __future__ import annotations

import pandas as pd

SCORE_WINDOW = 504  # ~2 trading years
SCORE_MIN_PERIODS = 252
MIN_COMPONENTS = 5

# (upper bound inclusive, key, Turkish, English)
BANDS = (
    (24, "extreme_fear", "Aşırı Korku", "Extreme Fear"),
    (44, "fear", "Korku", "Fear"),
    (55, "neutral", "Nötr", "Neutral"),
    (75, "greed", "Açgözlülük", "Greed"),
    (100, "extreme_greed", "Aşırı Açgözlülük", "Extreme Greed"),
)


def rolling_percentile(s: pd.Series, window: int = SCORE_WINDOW,
                       min_periods: int = SCORE_MIN_PERIODS) -> pd.Series:
    """Percentile (0-100) of each value within its own trailing window.

    Uses only past and current data, so there is no look-ahead.
    Ties count half, so a constant series scores 50.
    """
    def pct(w: pd.Series) -> float:
        last = w.iloc[-1]
        below = (w < last).sum()
        equal = (w == last).sum()
        return 100.0 * (below + 0.5 * equal) / len(w)

    clean = s.dropna()
    out = clean.rolling(window, min_periods=min_periods).apply(pct, raw=False)
    return out.reindex(s.index)


def score(raw: pd.DataFrame) -> pd.DataFrame:
    """Per-component scores plus `index` (equal-weight mean) and `label`."""
    scores = raw.apply(rolling_percentile)
    available = scores.notna().sum(axis=1)
    composite = scores.mean(axis=1).where(available >= MIN_COMPONENTS)
    out = scores.round(1)
    out["index"] = composite.round(1)
    out["label"] = out["index"].map(band_key)
    return out.dropna(subset=["index"])


def band(value: float) -> tuple[str, str, str]:
    for upper, key, tr, en in BANDS:
        if value <= upper:
            return key, tr, en
    return BANDS[-1][1:]


def band_key(value: float) -> str | None:
    if pd.isna(value):
        return None
    return band(value)[0]
