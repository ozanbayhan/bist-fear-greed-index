# BIST Fear & Greed Index · BIST Korku & Açgözlülük Endeksi

[Türkçe](#türkçe) · [English](#english)

Borsa İstanbul için günlük, 0–100 arası bir piyasa duyarlılığı göstergesi. CNN Fear & Greed
Index'in mantığıyla, tamamen ücretsiz ve açık verilerle hesaplanır; her iş günü GitHub Actions
ile otomatik güncellenir.

A daily 0–100 market sentiment gauge for Borsa Istanbul, built on the CNN Fear & Greed design
from free, open data and refreshed every trading day by GitHub Actions.

**▶ Canlı gösterge / Live dashboard: https://ozanbayhan.github.io/bist-fear-greed-index/**

```
0 ──────── 25 ──────── 45 ──── 55 ──────── 75 ──────── 100
 Aşırı Korku │   Korku   │ Nötr │ Açgözlülük │ Aşırı Açgözlülük
Extreme Fear │   Fear    │Neutral│   Greed    │ Extreme Greed
```

---

## Türkçe

### Güncel değer

En son değer her zaman [`data/latest.json`](data/latest.json), tüm geçmiş ise
[`data/history.csv`](data/history.csv) dosyasındadır. Başka bir uygulamadan doğrudan okumak için:

```
https://raw.githubusercontent.com/ozanbayhan/bist-fear-greed-index/main/data/latest.json
```

### Bileşenler

Yedi gösterge eşit ağırlıklıdır. Her biri kendi son ~2 yıllık (504 işlem günü) geçmişine göre
yüzdelik dilime çevrilir (0–100), endeks bunların ortalamasıdır. Yalnızca geçmiş veri kullanılır,
ileriye bakma (look-ahead) yoktur.

| # | Bileşen | Ölçüm | Yüksek değer = |
|---|---|---|---|
| 1 | **Momentum** | BIST 100'ün 125 günlük ortalamasından uzaklığı | Açgözlülük |
| 2 | **Hisse gücü** | 52 haftalık zirvedeki hisse oranı − dipteki oran (50 hisselik sepet, 10 gün ort.) | Açgözlülük |
| 3 | **Piyasa genişliği** | Yükselen hisselerdeki TL işlem hacmi − düşenlerdeki, toplam hacme oranla (20 gün) | Açgözlülük |
| 4 | **Volatilite** | BIST 100'ün 21 günlük gerçekleşen oynaklığı / 1 yıllık ortalaması (ters çevrilir) | Düşük oynaklık |
| 5 | **Güvenli liman** | BIST 100'ün 20 günlük getirisi − TL bazlı altının 20 günlük getirisi | Hisse > altın |
| 6 | **Kur baskısı** | USD/TRY'nin 20 günlük değişimi (ters çevrilir) | Sakin kur |
| 7 | **Banka iştahı** | BIST Banka endeksinin 20 günlük getirisi − BIST 100'ünki | Risk iştahı |

CNN'in kullandığı put/call oranı, VIX ve yüksek getirili tahvil spread'inin Türkiye'de ücretsiz
ve günlük bir karşılığı yok. Bu yüzden yerlerine gerçekleşen volatilite, altın/döviz talebi ve
yüksek betalı banka sektörü kullanıldı.

### Geçmiş dönemlerde ne gösterdi?

| Dönem | En düşük | En yüksek |
|---|---|---|
| Ağustos 2018 kur krizi | 6,6 | 36,8 |
| Mart 2020 Covid çöküşü | 5,3 | 35,4 |
| Ekim–Aralık 2022 rallisi | 41,4 | 80,5 |
| Haziran–Ağustos 2023 seçim sonrası ralli | 41,4 | 80,1 |
| Mart–Nisan 2025 | 9,2 | 64,8 |

### Kurulum ve kullanım

```bash
uv sync
uv run bist-fgi show                # bugünkü değer ve bileşenler
uv run bist-fgi show --json
uv run bist-fgi update --out data   # history.csv + latest.json yaz
```

Python'dan:

```python
import bist_fear_greed
hist = bist_fear_greed.compute()   # tarih indeksli DataFrame
hist["index"].tail()
```

### Bilinen sınırlamalar

- **Nominal TL:** Fiyatlar TL cinsindendir. Sert kur şoklarında (ör. Aralık 2021) hisseler TL bazında
  yükselebilir; kur baskısı ve güvenli liman bileşenleri bunu kısmen dengeler ama tamamen değil.
- **Sabit hisse sepeti:** Genişlik ve güç bileşenleri bugünkü büyük şirketlerden oluşan 50 hisselik
  bir sepet kullanır, resmi BIST 30/50 listesi değildir. Geçmiş seride hayatta kalma yanlılığı vardır.
- **Veri kaynağı:** Yahoo Finance (yfinance). Gecikmeli ve resmi olmayan bir kaynaktır.
- **Yatırım tavsiyesi değildir.** Bu bir duyarlılık göstergesidir, alım-satım sinyali değildir.

---

## English

### Latest reading

The latest value lives in [`data/latest.json`](data/latest.json) and the full history in
[`data/history.csv`](data/history.csv). Raw URL for other apps:

```
https://raw.githubusercontent.com/ozanbayhan/bist-fear-greed-index/main/data/latest.json
```

### Components

Seven equally weighted indicators. Each is converted to a percentile (0–100) of its own trailing
~2-year (504 trading days) history; the index is their mean. Only past data is used.

| # | Component | Measure | High value = |
|---|---|---|---|
| 1 | **Momentum** | BIST 100 distance from its 125-day average | Greed |
| 2 | **Strength** | Share of basket stocks at 52-week highs minus lows (50 stocks, 10-day avg) | Greed |
| 3 | **Breadth** | TRY volume in advancing minus declining stocks, as a share of total (20 days) | Greed |
| 4 | **Volatility** | BIST 100 21-day realized vol / its 1-year average (inverted) | Calm market |
| 5 | **Safe haven** | BIST 100 20-day return minus gold-in-TRY 20-day return | Stocks over gold |
| 6 | **Currency** | 20-day USD/TRY change (inverted) | Stable lira |
| 7 | **Bank appetite** | BIST Banks 20-day return minus BIST 100's | Risk-on |

CNN's put/call ratio, VIX and junk-bond spread have no free daily equivalent for Turkey, so
realized volatility, gold/FX demand and the high-beta bank sector stand in for them.

### Install and use

```bash
uv sync
uv run bist-fgi show
uv run bist-fgi update --out data
```

### Limitations

- Prices are in nominal TRY; sharp lira shocks can lift stocks in TRY terms.
- Breadth/strength use a fixed 50-stock basket of today's large caps (survivorship bias in history).
- Data comes from Yahoo Finance via yfinance: delayed and unofficial.
- **Not investment advice.**

## License

MIT
