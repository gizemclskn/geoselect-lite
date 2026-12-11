"""GeoSelect Lite: dosya ve internet kullanmayan saf hesap fonksiyonları."""
import numpy as np
import pandas as pd

TRANSIT_WEIGHT = 0.40    # nüfus dışındaki talep payının ulaşıma düşen kısmı
POPULATION_WEIGHT = 0.25 # talebin nüfustan gelen kısmı
MIN_SPACING = 400        # öneriler arası en az mesafe (m)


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


def rank_candidates(df, transit_weight=TRANSIT_WEIGHT):
    """T, H, (varsa) N ve cafe_count sütunlarından talep, açık ve puanı üretir."""
    g = df.copy()
    # Talep: kafeler bu hesaba bilerek girmez
    g["demand"] = transit_weight * g["T"] + (1 - transit_weight) * g["H"]
    if "N" in g:    # nüfus puanı
        g["demand"] = (1 - POPULATION_WEIGHT) * g["demand"] + POPULATION_WEIGHT * g["N"]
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