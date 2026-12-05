"""The seven raw indicators.

Every function returns a daily series oriented so that HIGHER = GREEDIER.
Scoring (scoring.py) turns each one into a 0-100 percentile, so units do not matter.

The set mirrors the CNN Fear & Greed design, adapted to what is freely available for
Turkey: there is no listed BIST implied-volatility index, put/call ratio or junk-bond
spread, so realized volatility, gold/USD demand and bank-sector beta stand in for them.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .data import MarketData

MOMENTUM_WINDOW = 125
HIGH_LOW_WINDOW = 252
SHORT_WINDOW = 20
VOL_WINDOW = 21
VOL_BASE_WINDOW = 252


def momentum(d: MarketData) -> pd.Series:
    """BIST 100 distance from its 125-day moving average."""
    px = d.index_close
    return px / px.rolling(MOMENTUM_WINDOW).mean() - 1


def strength(d: MarketData) -> pd.Series:
    """Net share of basket stocks at 52-week highs minus 52-week lows (10-day avg)."""
    c = d.close
    hi = c.rolling(HIGH_LOW_WINDOW, min_periods=HIGH_LOW_WINDOW).max()
    lo = c.rolling(HIGH_LOW_WINDOW, min_periods=HIGH_LOW_WINDOW).min()
    valid = hi.notna() & c.notna()
    at_high = (c >= hi) & valid
    at_low = (c <= lo) & valid
    n = valid.sum(axis=1).replace(0, np.nan)
    net = (at_high.sum(axis=1) - at_low.sum(axis=1)) / n
    return net.rolling(10).mean()


def breadth(d: MarketData) -> pd.Series:
    """Up-volume minus down-volume (TRY traded value) as a share of total, 20-day sum."""
    c = d.close
    value = c * d.volume
    chg = c.diff()
    up = value.where(chg > 0, 0.0).sum(axis=1)
    down = value.where(chg < 0, 0.0).sum(axis=1)
    total = value.where(chg.notna(), 0.0).sum(axis=1)
    up_s = up.rolling(SHORT_WINDOW).sum()
    down_s = down.rolling(SHORT_WINDOW).sum()
    total_s = total.rolling(SHORT_WINDOW).sum().replace(0, np.nan)
    return (up_s - down_s) / total_s


def volatility(d: MarketData) -> pd.Series:
    """21-day realized vol of BIST 100 relative to its 1-year average, negated."""
    r = np.log(d.index_close).diff()
    vol = r.rolling(VOL_WINDOW).std() * np.sqrt(252)
    rel = vol / vol.rolling(VOL_BASE_WINDOW).mean()
    return -rel


def safe_haven(d: MarketData) -> pd.Series:
    """20-day return of BIST 100 minus 20-day return of gold in TRY."""
    stocks = d.index_close.pct_change(SHORT_WINDOW)
    gold = d.gold_try.pct_change(SHORT_WINDOW)
    return stocks - gold


def currency(d: MarketData) -> pd.Series:
    """20-day USD/TRY change, negated: a fast-weakening lira signals fear."""
    return -np.log(d.usdtry).diff(SHORT_WINDOW)


def bank_appetite(d: MarketData) -> pd.Series:
    """Banks' 20-day return minus BIST 100's. Banks are the high-beta, risk-on sector."""
    return d.banks_close.pct_change(SHORT_WINDOW) - d.index_close.pct_change(SHORT_WINDOW)


COMPONENTS = {
    "momentum": momentum,
    "strength": strength,
    "breadth": breadth,
    "volatility": volatility,
    "safe_haven": safe_haven,
    "currency": currency,
    "bank_appetite": bank_appetite,
}


def compute_all(d: MarketData) -> pd.DataFrame:
    return pd.DataFrame({name: fn(d) for name, fn in COMPONENTS.items()})
