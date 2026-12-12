import numpy as np
import pandas as pd
import pytest

from scoring import POPULATION_WEIGHT, rank_candidates, robust_areas, sensitivity


def one_clear_winner(n=50):
    """Tek aday her ağırlıkta en üstte: en yüksek talep, diğerleri 2 kafeli, o 0 kafeli."""
    values = [i * 2 for i in range(n)]
    cafes = [2] * (n - 1) + [0]
    return pd.DataFrame({"T": values, "H": values, "N": values, "cafe_count": cafes,
                         "x_m": [i * 1000.0 for i in range(n)], "y_m": [0.0] * n})


def test_default_population_weight_is_unchanged():
    df = one_clear_winner()
    same = rank_candidates(df, 0.40, POPULATION_WEIGHT)
    assert same["demand"].equals(rank_candidates(df)["demand"])
    assert not rank_candidates(df, 0.40, 0.10)["demand"].equals(same["demand"])


def test_sensitivity_finds_the_clear_winner_every_time():
    share = sensitivity(one_clear_winner(), draws=20)
    assert share.iloc[-1] == 1.0
    assert (share.iloc[:-1] == 0).all()


def test_sensitivity_is_reproducible_and_in_range():
    df = one_clear_winner()
    first, second = sensitivity(df, draws=20), sensitivity(df, draws=20)
    assert first.equals(second)
    assert first.between(0, 1).all()


def test_neighbour_within_200_m_counts_but_far_point_does_not():
    df = one_clear_winner()
    df.loc[48, "x_m"] = df.loc[49, "x_m"] - 150     # 150 m yanında
    share = sensitivity(df, draws=10)
    assert share.iloc[48] == 1.0                     # 200 m içinde karşılığı var
    assert share.iloc[47] == 0.0                     # 2 km uzakta


def test_works_without_population_column():
    df = one_clear_winner().drop(columns="N")
    assert sensitivity(df, draws=10).iloc[-1] == 1.0


def test_no_eligible_candidate_gives_zeros():
    df = one_clear_winner()
    df["cafe_count"] = 2                             # hiçbirinde açık yok
    assert (sensitivity(df, draws=5) == 0).all()


def test_robust_areas_threshold_and_spacing():
    df = rank_candidates(one_clear_winner())
    share = pd.Series(0.0, index=df.index)
    share.iloc[[10, 11, 20]] = [0.9, 0.95, 0.5]
    df["gap"] = 1.0                                  # hepsinde kafe açığı var
    df["x_m"] = [i * 100.0 for i in range(len(df))]  # 10 ve 11 arası 100 m
    areas = robust_areas(df, share, min_share=0.8)
    assert list(areas.index) == [11]                 # 11 daha sağlam, 10 ona 400 m'den yakın, 20 eşik altı
    assert areas["robustness"].iloc[0] == pytest.approx(0.95)
    assert "score" in areas and np.isfinite(areas["score"]).all()


def test_robust_areas_empty_when_nothing_reaches_threshold():
    df = rank_candidates(one_clear_winner())
    assert robust_areas(df, pd.Series(0.3, index=df.index), min_share=0.8).empty


def test_robust_areas_skips_places_without_gap():
    df = rank_candidates(one_clear_winner())
    share = pd.Series(0.9, index=df.index)
    df["gap"] = 0.0
    df.loc[df.index[0], "gap"] = -1.0
    assert robust_areas(df, share, min_share=0.8).empty
