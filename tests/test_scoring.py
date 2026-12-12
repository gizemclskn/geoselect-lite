import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import Point

from build_scores import CRS, count_within
from scoring import (combined_transit_score, normalize, pick_top, rank_candidates,
                     reachable_bus_trips, transit_score)


def candidates(xs, eligible=True):
    return pd.DataFrame({"x_m": xs, "y_m": [0.0] * len(xs),
                         "score": range(len(xs), 0, -1), "eligible": [eligible] * len(xs)})


def sample():
    return pd.DataFrame({"T": [i % 11 * 10 for i in range(50)],
                         "H": [i * 2 for i in range(50)],
                         "cafe_count": [i % 7 for i in range(50)]})


def test_normalize_range():                     # TC-01
    result = normalize(pd.Series(range(101)))
    assert (result[0], result[50], result[100]) == pytest.approx((0, 50, 100))


def test_normalize_constant():                  # TC-02
    assert (normalize(pd.Series([7, 7, 7])) == 0).all()


@pytest.mark.parametrize("distance,expected", [(0, 100), (500, 50), (1000, 0), (1500, 0)])
def test_transit_score(distance, expected):     # TC-03
    assert transit_score(distance) == pytest.approx(expected)


def test_count_within_radius():                 # TC-04
    grid = gpd.GeoDataFrame(geometry=[Point(670000, 4535000)], crs=CRS)
    pois = gpd.GeoDataFrame(geometry=[Point(670299, 4535000), Point(670301, 4535000)], crs=CRS)
    assert count_within(grid, pois, 300).iloc[0] == 1


@pytest.mark.parametrize("gap,expected", [(399, 1), (401, 2)])
def test_pick_top_spacing(gap, expected):       # TC-05, TC-06
    assert len(pick_top(candidates([0.0, float(gap)]))) == expected


def test_pick_top_no_eligible():                # TC-07
    assert pick_top(candidates([0.0, 900.0], eligible=False)).empty


def test_rank_candidates_ranges():              # TC-08
    result = rank_candidates(sample())
    for col in ["demand", "score"]:
        assert result[col].notna().all()
        assert result[col].between(0, 100).all()


def test_eligible_has_positive_gap():           # TC-09
    result = rank_candidates(sample())
    assert result["eligible"].any()
    assert (result.loc[result["eligible"], "gap"] > 0).all()

def test_bus_counts_less_than_rail_or_ferry():
    far = np.array([2000.0, 2000.0, 2000.0, 0.0])
    score = combined_transit_score(far, pd.Series([0, 50, 700, 700]))
    assert score.iloc[0] == 0                          # sefer yok
    assert 0 < score.iloc[1] < score.iloc[2] <= 50     # sık sefer daha yüksek, en fazla 50
    assert score.iloc[3] == 100                        # raylı/iskele varsa o belirler


def test_same_route_is_counted_once():
    routes = [[("a", 40), ("b", 10)], [("a", 30)]]
    assert reachable_bus_trips([0, 1], routes) == 50
    assert reachable_bus_trips([], routes) == 0
