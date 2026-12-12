"""GeoSelect Lite: dosya ve internet kullanmayan saf hesap fonksiyonları."""
import numpy as np
import pandas as pd

TRANSIT_WEIGHT = 0.40    # nüfus dışındaki talep payının ulaşıma düşen kısmı
POPULATION_WEIGHT = 0.25 # talebin nüfustan gelen kısmı
BUS_FACTOR = 0.5         # otobüs, ulaşım puanında raylı/iskelenin en fazla yarısı (varsayım)
MIN_SPACING = 400        # öneriler arası en az mesafe (m)
# Yürüme süresi (dk) -> yarıçap (m); ortalama yürüme hızı ~4,8 km/s varsayılır.
WALK_OPTIONS = {5: 400, 10: 800, 15: 1200}

# Hassasiyet analizi (T-11). Tümü varsayımdır, onayınla değiştirilebilir.
N_DRAWS = 300                 # rastgele ağırlık denemesi sayısı
SEED = 42                     # aynı veri aynı sonucu versin (NFR-01)
TRANSIT_RANGE = (0.20, 0.60)  # denenen ulaşım payı (varsayılan 0,40'ın çevresi)
POPULATION_RANGE = (0.10, 0.40)  # denenen nüfus payı (varsayılan 0,25'in çevresi)
MATCH_RADIUS = 200            # bir denemedeki bölgeyle "aynı yer" sayılma mesafesi (m)
ROBUST_SHARE = 0.80           # "sağlam" sayılmak için gereken deneme oranı


def normalize(s):
    """5.-95. yüzdelik kırpmalı 0-100 ölçekleme."""
    lo, hi = s.quantile(0.05), s.quantile(0.95)
    if hi <= lo:                      # seyrek veri: uç değerleri kırpma
        lo, hi = s.min(), s.max()
    if hi <= lo:
        return pd.Series(0.0, index=s.index)
    return (s.clip(lo, hi) - lo) / (hi - lo) * 100


def transit_score(distance_m):
    """0 m = 100 puan, 1000 m ve üzeri = 0 puan."""
    return 100 * np.maximum(0, 1 - distance_m / 1000)


def combined_transit_score(rail_ferry_m, bus_trips, bus_factor=BUS_FACTOR):
    """Raylı/iskele puanı ile sefer sayısına dayanan otobüs puanından büyük olanı alır."""
    bus = bus_factor * normalize(np.log1p(bus_trips))
    return np.maximum(transit_score(rail_ferry_m), bus)


def reachable_bus_trips(stop_ids, routes_by_stop):
    """Duraklardan geçen hafta içi sefer sayısı; aynı hat birden çok durakta bir kez sayılır."""
    best = {}
    for stop in stop_ids:
        for route, trips in routes_by_stop[stop]:
            best[route] = max(best.get(route, 0), trips)
    return sum(best.values())


def rank_candidates(df, transit_weight=TRANSIT_WEIGHT, population_weight=POPULATION_WEIGHT):
    """T, H, (varsa) N ve cafe_count sütunlarından talep, açık ve puanı üretir."""
    g = df.copy()
    # Talep: kafeler bu hesaba bilerek girmez
    g["demand"] = transit_weight * g["T"] + (1 - transit_weight) * g["H"]
    if "N" in g:    # nüfus puanı
        g["demand"] = (1 - population_weight) * g["demand"] + population_weight * g["N"]
    # Beklenen kafe: benzer talepteki noktaların ortanca kafe sayısı
    g["demand_band"] = pd.qcut(g["demand"].rank(method="first"), 5, labels=False)
    g["expected_cafes"] = g.groupby("demand_band")["cafe_count"].transform("median")
    g["gap"] = g["expected_cafes"] - g["cafe_count"]
    g["score"] = 60 * g["demand"].rank(pct=True) + 40 * g["gap"].rank(pct=True)
    g["eligible"] = (g["demand"] >= g["demand"].quantile(0.60)) & (g["gap"] > 0)
    return g


def pick_top(df, n=10, min_spacing=MIN_SPACING):
    """Puan sırasıyla, birbirinden en az min_spacing uzak uygun adayları seçer."""
    chosen = []
    for idx, row in df[df["eligible"]].sort_values("score", ascending=False).iterrows():
        if all(np.hypot(row["x_m"] - df.at[i, "x_m"], row["y_m"] - df.at[i, "y_m"]) >= min_spacing
               for i in chosen):
            chosen.append(idx)
        if len(chosen) == n:
            break
    return df.loc[chosen]


def sensitivity(df, n=10, draws=N_DRAWS, seed=SEED, match_m=MATCH_RADIUS,
                min_spacing=MIN_SPACING):
    """Ağırlıkları rastgele değiştirip her adayın listede kaç kez çıktığını bulur (0-1).

    Her denemede ulaşım ve nüfus payı rastgele seçilir, ilk n bölge yeniden bulunur.
    Bir aday, o denemenin listesinde match_m içinde bir bölge varsa "çıktı" sayılır.
    Nüfus sütunu (N) yoksa yalnızca ulaşım payı değişir.
    """
    rng = np.random.default_rng(seed)
    xy = df[["x_m", "y_m"]].to_numpy(dtype=float)
    hits = np.zeros(len(df))
    for _ in range(draws):
        transit = rng.uniform(*TRANSIT_RANGE)
        people = rng.uniform(*POPULATION_RANGE)   # N yoksa kullanılmaz, ama sıra sabit kalır
        top = pick_top(rank_candidates(df, transit, people), n=n, min_spacing=min_spacing)
        if top.empty:
            continue
        picked = top[["x_m", "y_m"]].to_numpy(dtype=float)
        near = np.hypot(xy[:, None, 0] - picked[None, :, 0],
                        xy[:, None, 1] - picked[None, :, 1]) <= match_m
        hits += near.any(axis=1)
    return pd.Series(hits / draws, index=df.index)


def robust_areas(df, share, min_share=ROBUST_SHARE, n=10, min_spacing=MIN_SPACING):
    """Denemelerin en az min_share oranında çıkan bölgeleri, en sağlamdan başlayarak seçer.

    df: rank_candidates çıktısı, share: sensitivity çıktısı (aynı indeks).
    Sonuca 'robustness' (0-1) sütunu eklenir. Seçimde 400 m aralık kuralı geçerlidir.
    """
    g = df.copy()
    g["robustness"] = share
    g["eligible"] = (g["robustness"] >= min_share) & (g["gap"] > 0)   # açığı olmayan yer önerilmez
    g["score"] = g["robustness"] * 100 + df["score"] / 1000   # eşitlikte ana puan belirler
    picked = pick_top(g, n=n, min_spacing=min_spacing)
    return df.loc[picked.index].assign(robustness=picked["robustness"])