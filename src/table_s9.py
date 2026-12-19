"""Yeni duyarlılık analizlerinin CSV'lerini sayısal sütunlara ayırır (Table S9 için).

Girdi : data/results/{yuksek_tuketim_duyarliligi, s4_reformulasyon_esit_fiyat, esitlik_tuketim_varsayimi}.csv
Çıktı : data/results/tablo_S9_yeni_duyarlilik_analizleri.csv

Kaynak CSV'lerde değerler "ortalama [alt; üst]" metni olarak durur (alt/üst = 2,5. ve 97,5. yüzdelik).
"""
import re
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parents[1] / "data" / "results"
NUM = re.compile(r"^\s*(-?[\d,]*\.?\d+)\s*(?:\[\s*(-?[\d,]*\.?\d+)\s*;\s*(-?[\d,]*\.?\d+)\s*\])?\s*$")


def parse(value):
    m = NUM.match(str(value).replace("−", "-"))
    if not m:
        raise ValueError(f"Sayı çözülemedi: {value!r}")
    to_float = lambda x: None if x is None else float(x.replace(",", ""))
    return to_float(m.group(1)), to_float(m.group(2)), to_float(m.group(3))


def long_rows(df, analysis, group_col, scenario_col, first_metric_col):
    rows = []
    for _, r in df.iterrows():
        for metric in df.columns[first_metric_col:]:
            mean, lo, hi = parse(r[metric])
            rows.append({"analiz": analysis, "grup": r[group_col] if group_col else "", "senaryo_veya_varsayim": r[scenario_col],
                         "metrik": metric, "ortalama": mean, "alt_2_5": lo, "ust_97_5": hi})
    return rows


def main():
    rows = []
    rows += long_rows(pd.read_csv(RESULTS / "yuksek_tuketim_duyarliligi.csv"), "1. Vergiye tabi tüketim çarpanı", "Tüketim çarpanı", "Senaryo", 2)
    rows += long_rows(pd.read_csv(RESULTS / "s4_reformulasyon_esit_fiyat.csv"), "2. S4 şeker azaltımı ve eşit fiyat artışlı kademeli vergi", None, "Senaryo", 1)
    rows += long_rows(pd.read_csv(RESULTS / "esitlik_tuketim_varsayimi.csv"), "3. Eşitlik: gelir dilimine göre tüketim varsayımı", "Varsayım", "Dilim", 2)
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "tablo_S9_yeni_duyarlilik_analizleri.csv", index=False, encoding="utf-8-sig")
    print(f"yazıldı: {len(out)} satır")


if __name__ == "__main__":
    main()
