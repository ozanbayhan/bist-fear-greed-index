"""Command line: `bist-fgi update` writes the data files, `bist-fgi show` prints today."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from . import __version__, compute, scoring
from .components import COMPONENTS

NAMES_TR = {
    "momentum": "Piyasa momentumu",
    "strength": "Hisse gücü (52 hf. zirve/dip)",
    "breadth": "Piyasa genişliği",
    "volatility": "Volatilite",
    "safe_haven": "Güvenli liman (altın)",
    "currency": "Kur baskısı (USD/TRY)",
    "bank_appetite": "Banka iştahı",
}


def _ago(hist: pd.DataFrame, days: int) -> float | None:
    """Index value `days` calendar days before the latest row."""
    target = hist.index[-1] - pd.Timedelta(days=days)
    past = hist.loc[:target, "index"]
    return None if past.empty else float(past.iloc[-1])


def build_latest(hist: pd.DataFrame) -> dict:
    last = hist.iloc[-1]
    key, tr, en = scoring.band(float(last["index"]))
    return {
        "date": hist.index[-1].strftime("%Y-%m-%d"),
        "value": float(last["index"]),
        "label": key,
        "label_tr": tr,
        "label_en": en,
        "previous_close": float(hist["index"].iloc[-2]) if len(hist) > 1 else None,
        "one_week_ago": _ago(hist, 7),
        "one_month_ago": _ago(hist, 30),
        "one_year_ago": _ago(hist, 365),
        "components": {
            name: (None if pd.isna(last[name]) else float(last[name])) for name in COMPONENTS
        },
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "version": __version__,
    }


def cmd_update(args: argparse.Namespace) -> None:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    hist = compute(args.period)
    hist.index.name = "date"
    hist.to_csv(out / "history.csv", float_format="%.1f")
    latest = build_latest(hist)
    (out / "latest.json").write_text(
        json.dumps(latest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{latest['date']}  {latest['value']:.1f}  {latest['label_tr']}  "
          f"({len(hist)} days -> {out})")


def cmd_show(args: argparse.Namespace) -> None:
    hist = compute(args.period)
    latest = build_latest(hist)
    if args.json:
        print(json.dumps(latest, ensure_ascii=False, indent=2))
        return
    print(f"BIST Korku & Açgözlülük Endeksi — {latest['date']}")
    print(f"  {latest['value']:5.1f}  {latest['label_tr']} / {latest['label_en']}")
    for label, k in (("Önceki kapanış", "previous_close"), ("1 hafta önce", "one_week_ago"),
                     ("1 ay önce", "one_month_ago"), ("1 yıl önce", "one_year_ago")):
        v = latest[k]
        print(f"  {label:15s} {'-' if v is None else f'{v:5.1f}'}")
    print("  Bileşenler:")
    for name, v in latest["components"].items():
        print(f"    {NAMES_TR[name]:30s} {'-' if v is None else f'{v:5.1f}'}")


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Turkish labels on Windows consoles
    p = argparse.ArgumentParser(prog="bist-fgi", description="BIST Fear & Greed Index")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    u = sub.add_parser("update", help="compute and write history.csv + latest.json")
    u.add_argument("--out", default="data")
    u.add_argument("--period", default="10y")
    u.set_defaults(func=cmd_update)

    s = sub.add_parser("show", help="print today's reading")
    s.add_argument("--period", default="5y")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_show)

    args = p.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
