"""Tickers used by the index.

The breadth and strength components need a basket of individual stocks. This is a
liquid large-cap basket that broadly overlaps BIST 30 / BIST 50; it is NOT the official
index constituent list (which changes every quarter). Tickers that return no data are
dropped at run time, so a delisting does not break the daily job.

Note: a fixed basket built from today's large caps has survivorship bias in the
historical series. Keep that in mind when backtesting.
"""

from __future__ import annotations

INDEX = "XU100.IS"  # BIST 100
BANKS = "XBANK.IS"  # BIST Banks
USDTRY = "USDTRY=X"
GOLD_USD = "GC=F"  # COMEX gold futures, USD/oz; converted to TRY with USDTRY

BASKET: tuple[str, ...] = (
    "AEFES", "AKBNK", "AKSA", "AKSEN", "ALARK", "ARCLK", "ASELS", "ASTOR",
    "BIMAS", "BRSAN", "CCOLA", "CIMSA", "DOAS", "DOHOL", "EKGYO", "ENJSA",
    "ENKAI", "EREGL", "FROTO", "GARAN", "GUBRF", "HALKB", "HEKTS", "ISCTR",
    "KCHOL", "KONTR", "TRALT", "KRDMD", "MAVI", "MGROS", "OTKAR", "OYAKC",
    "PETKM", "PGSUS", "SAHOL", "SASA", "SISE", "SOKM", "TAVHL", "TCELL",
    "THYAO", "TKFEN", "TOASO", "TSKB", "TTKOM", "TUPRS", "ULKER", "VAKBN",
    "VESTL", "YKBNK",
)


def basket_symbols() -> list[str]:
    return [f"{t}.IS" for t in BASKET]
