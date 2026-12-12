"""Web arayüzünün okuyacağı JSON dosyalarını üretir.

Çalıştırma (proje klasöründen): python src\\export_web.py
Girdi : data/results/cafes.csv ve data/results/walk<dk>/{scores.csv, top10.csv, areas.json}
Çıktı : web/public/data/{meta.json, cafes.json} ve walk<dk>/{cells.json, top.json, areas.json,
        weights.json}

Hücre kimliği (id) scores.csv'deki satır sırasıdır; areas.json aynı sırayla yazılır.
Kafe kimliği cafes.csv'deki satır sırasıdır; cells.json içindeki cafe_ids bunu gösterir.
"""
import json
from pathlib import Path

import pandas as pd

from scoring import (MIN_SPACING, N_DRAWS, POPULATION_RANGE, POPULATION_WEIGHT, ROBUST_SHARE,
                     TRANSIT_RANGE, TRANSIT_WEIGHT, WALK_OPTIONS, pick_top, rank_candidates,
                     robust_areas, sensitivity)

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "data" / "results"
OUT = ROOT / "web" / "public" / "data"
WEIGHT_STEPS = range(0, 101, 10)   # arayüzdeki ulaşım kaydırıcısının adımları (%)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    path.write_text(text, encoding="utf-8")


def parse_ids(value):
    """'32;50;95' -> [32, 50, 95]; boş hücre -> []."""
    if pd.isna(value):
        return []
    return [int(float(part)) for part in str(value).split(";") if part]


def optional_int(value):
    return None if value is None or pd.isna(value) else int(value)


def build_cells(data, robust):
    cells = []
    for i, r in enumerate(data.to_dict("records")):
        station = "Adsız durak" if pd.isna(r["station"]) else r["station"]
        mahalle = r.get("mahalle")
        cells.append({
            "id": i,
            "name": station if pd.isna(mahalle) else mahalle,
            "lat": round(float(r["lat"]), 5),
            "lon": round(float(r["lon"]), 5),
            "demand": round(float(r["demand"]), 1),
            "band": int(r["demand_band"]),
            "cafes": int(r["cafe_count"]),
            "expected": round(float(r["expected_cafes"]), 1),
            "gap": round(float(r["gap"]), 1),
            "score": round(float(r["score"]), 1),
            "eligible": bool(r["eligible"]),
            "robustness": round(float(robust.iloc[i]), 3),
            "T": round(float(r["T"]), 1),
            "H": round(float(r["H"]), 1),
            "N": round(float(r["N"]), 1),
            "population": int(r["population"]),
            "shops": int(r["n_shops"]),
            "offices": int(r["n_offices"]),
            # eski sonuçlarda bu sütunlar yok; arayüz boşsa göstermez
            "restaurants": optional_int(r.get("n_restaurants")),
            "bars": optional_int(r.get("n_bars")),
            "station": station,
            "rail_m": round(float(r["rail_dist_m"])),
            "ferry_m": round(float(r["ferry_dist_m"])),
            "bus_m": optional_int(r.get("bus_dist_m")),
            "bus_trips": optional_int(r.get("bus_trips")),
            "cafe_ids": parse_ids(r["cafe_ids"]),
        })
    return cells


def consistency_by_place(folder):
    """top10.csv'deki '5 senaryonun kaçında çıktı' bilgisi (yoksa boş)."""
    path = folder / "top10.csv"
    if not path.exists():
        return {}
    saved = pd.read_csv(path)
    if "senaryo_sayisi" not in saved:
        return {}
    return {(round(r.lat, 5), round(r.lon, 5)): int(r.senaryo_sayisi) for r in saved.itertuples()}


def build_weights(scores, radius):
    """Filtreler sayfası: her ulaşım payı için ağırlığa bağlı sütunlar ve ilk 10.

    Hesap tarayıcıda tekrar yazılmasın diye burada, aynı fonksiyonlarla yapılır.
    Anahtar yüzdedir ("40" = 0,40); diziler cells.json ile aynı sıradadır.
    """
    weights = {}
    for percent in WEIGHT_STEPS:
        data = rank_candidates(scores, percent / 100)
        bands = [{"band": int(band), "points": int(len(c)), "q25": float(c.quantile(0.25)),
                  "median": float(c.median()), "q75": float(c.quantile(0.75))}
                 for band, c in data.groupby("demand_band")["cafe_count"]]
        weights[str(percent)] = {
            "demand": [round(float(x), 1) for x in data["demand"]],
            "band": [int(x) for x in data["demand_band"]],
            "expected": [round(float(x), 1) for x in data["expected_cafes"]],
            "gap": [round(float(x), 1) for x in data["gap"]],
            "score": [round(float(x), 1) for x in data["score"]],
            "eligible": [bool(x) for x in data["eligible"]],
            "top": [int(i) for i in pick_top(data, n=10, min_spacing=radius).index],
            "correlation": round(float(data["demand"].rank().corr(data["cafe_count"].rank())), 2),
            "demand_threshold": round(float(data["demand"].quantile(0.60)), 1),
            "bands": bands,
        }
    return weights


def export_walk(minutes, results, out):
    folder = results / f"walk{minutes}"
    scores = pd.read_csv(folder / "scores.csv")
    areas = json.loads((folder / "areas.json").read_text(encoding="utf-8"))
    if len(areas) != len(scores):
        raise ValueError(f"walk{minutes}: {len(scores)} hücre var ama {len(areas)} poligon var")

    radius = int(scores["walk_radius_m"].iloc[0])
    data = rank_candidates(scores, TRANSIT_WEIGHT)
    robust = sensitivity(scores, min_spacing=radius)
    top = pick_top(data, n=10, min_spacing=radius)

    stable = robust_areas(data, robust, min_spacing=radius)
    fallback = stable.empty    # hiç sağlam bölge yoksa en sık çıkan 5 bölge gösterilir
    if fallback:
        stable = robust_areas(data, robust, min_share=0.01, n=5, min_spacing=radius)

    consistency = consistency_by_place(folder)
    top_list = [{"id": int(i), "rank": rank,
                 "consistency": consistency.get((round(data.at[i, "lat"], 5),
                                                 round(data.at[i, "lon"], 5)))}
                for rank, i in enumerate(top.index, start=1)]

    target = out / f"walk{minutes}"
    write_json(target / "cells.json", build_cells(data, robust))
    write_json(target / "top.json", {
        "top": top_list,
        "robust": {"fallback": fallback, "ids": [int(i) for i in stable.index]},
    })
    write_json(target / "areas.json",
               [[[round(x, 5), round(y, 5)] for x, y in ring] for ring in areas])

    weights = build_weights(scores, radius)
    write_json(target / "weights.json", weights)

    default = weights[str(round(TRANSIT_WEIGHT * 100))]
    return {
        "minutes": minutes,
        "radius_m": radius,
        "cell_count": len(data),
        "correlation": default["correlation"],
        "demand_threshold": default["demand_threshold"],
        "bands": default["bands"],
    }


def export(results=RESULTS, out=OUT):
    walks = [m for m in WALK_OPTIONS if (results / f"walk{m}" / "scores.csv").exists()]
    if not walks:
        raise SystemExit("Sonuç yok. Önce: python src\\build_scores.py 5")

    cafes = pd.read_csv(results / "cafes.csv")
    write_json(out / "cafes.json", [
        {"id": i, "lat": round(float(r.lat), 6), "lon": round(float(r.lon), 6),
         "name": "Kafe" if pd.isna(r.name) else str(r.name)}
        for i, r in enumerate(cafes[["lat", "lon", "name"]].itertuples(index=False))
    ])

    meta = {
        "walks": [export_walk(m, results, out) for m in walks],
        "n_draws": N_DRAWS,
        "robust_share": ROBUST_SHARE,
        "transit_weight": TRANSIT_WEIGHT,
        "transit_range": list(TRANSIT_RANGE),
        "population_weight": POPULATION_WEIGHT,
        "population_range": list(POPULATION_RANGE),
        "min_spacing_default_m": MIN_SPACING,
    }
    write_json(out / "meta.json", meta)
    return meta


if __name__ == "__main__":
    for walk in export()["walks"]:
        print(f"walk{walk['minutes']}: {walk['cell_count']} hücre, "
              f"korelasyon {walk['correlation']}")
    print(f"Yazıldı: {OUT}")
