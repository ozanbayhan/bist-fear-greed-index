"""Market data download (Yahoo Finance via yfinance). No API key needed."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import yfinance as yf

from . import universe


@dataclass
class MarketData:
    """Daily, date-indexed frames. Columns of `close`/`volume` are ticker symbols."""

    close: pd.DataFrame
    volume: pd.DataFrame
    index_close: pd.Series
    banks_close: pd.Series
    usdtry: pd.Series
    gold_try: pd.Series


def _download(symbols: list[str], period: str) -> pd.DataFrame:
    df = yf.download(
        symbols,
        period=period,
        interval="1d",
        auto_adjust=True,
        group_by="column",
        progress=False,
        threads=True,
    )
    if df is None or df.empty:
        raise RuntimeError(f"No data returned for {symbols[:3]}...")
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    return df


def load(period: str = "10y") -> MarketData:
    """Download everything the index needs, aligned to BIST trading days."""
    stocks = universe.basket_symbols()
    raw = _download(stocks, period)
    close = raw["Close"].dropna(axis=1, how="all")
    volume = raw["Volume"].reindex(columns=close.columns)

    macro = _download(
        [universe.INDEX, universe.BANKS, universe.USDTRY, universe.GOLD_USD], period
    )["Close"]

    index_close = macro[universe.INDEX].dropna()
    days = index_close.index  # BIST trading calendar
    usdtry = macro[universe.USDTRY].reindex(days).ffill()
    gold_try = (macro[universe.GOLD_USD].reindex(days).ffill() * usdtry).rename("gold_try")

    return MarketData(
        close=close.reindex(days),
        volume=volume.reindex(days),
        index_close=index_close,
        banks_close=macro[universe.BANKS].reindex(days).ffill(),
        usdtry=usdtry,
        gold_try=gold_try,
    )
