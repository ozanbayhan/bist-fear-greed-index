"""BIST Fear & Greed Index."""

from __future__ import annotations

import pandas as pd

from . import components, data, scoring

__version__ = "0.1.0"
__all__ = ["compute", "components", "data", "scoring"]


def compute(period: str = "10y") -> pd.DataFrame:
    """Download data and return the daily index history with component scores."""
    md = data.load(period)
    raw = components.compute_all(md)
    return scoring.score(raw)
