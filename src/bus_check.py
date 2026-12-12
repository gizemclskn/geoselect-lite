"""Otobüs varsayımı (BUS_FACTOR) değişince ilk 10 ne kadar değişiyor?

Çalıştırma (proje klasöründen): python src/bus_check.py
Kayıtlı sonuçları kullanır; internet ve ham veri gerekmez.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from scoring import (BUS_FACTOR, combined_transit_score, pick_top, rank_candidates,
                     robust_areas, sensitivity)

SCORES = Path(__file__).resolve().parent.parent / "data" / "results" / "walk5" / "scores.csv"
FACTORS = (0.0, 0.25, 0.50, 0.75, 1.0)   # 0 = otobüs hiç sayılmaz
MATCH_M = 200                            # bu kadar yakınsa "aynı bölge"


def evaluate(scores, factor):
    g = scores.copy()
    g["T"] = combined_transit_score(g[["rail_dist_m", "ferry_dist_m"]].min(axis=1),
                                    g["bus_trips"], factor)
    return g, rank_candidates(g)


def kept(base, other):
    """Temel listedeki kaç bölgenin yakınında diğer listede de bölge var?"""
    return sum(np.hypot(other["x_m"] - r.x_m, other["y_m"] - r.y_m).min() <= MATCH_M
               for r in base.itertuples())


def main():
    scores = pd.read_csv(SCORES)
    base = pick_top(evaluate(scores, BUS_FACTOR)[1])
    rows = []
    for factor in FACTORS:
        g, ranked = evaluate(scores, factor)
        rows.append({
            "puan": round(factor * 100),
            "ilk10_korunan": kept(base, pick_top(ranked)),
            "korelasyon": round(ranked["demand"].rank().corr(ranked["cafe_count"].rank()), 2),
            "saglam_bolge": len(robust_areas(ranked, sensitivity(g))),
        })
    print(f"Temel ayar: otobüs en fazla {BUS_FACTOR * 100:.0f} puan")
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
