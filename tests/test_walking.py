import geopandas as gpd
import networkx as nx
import pandas as pd
import pytest
from shapely.geometry import box

from population import clean_name, match_neighbourhoods, population_points
from scoring import rank_candidates
from walking import WalkNetwork, by_node, within_walk


def u_street():
    """İki uç kuş uçuşu 100 m, ama aradaki engel yüzünden yürüyerek 900 m."""
    graph = nx.MultiDiGraph()
    for node, (x, y) in enumerate([(0, 0), (0, 400), (100, 400), (100, 0)]):
        graph.add_node(node, x=x, y=y)
    for a, b, length in [(0, 1, 400), (1, 2, 100), (2, 3, 400)]:
        graph.add_edge(a, b, length=length)
    return WalkNetwork(graph)


def test_barrier_is_respected():
    net = u_street()
    reached = net.reach(0, 0, 450)
    assert within_walk(reached, by_node(net.snap([(100, 0), (0, 390)])), 450) == [1]


def test_nearest_target_uses_streets():
    distance, index = u_street().nearest_target([(0, 0)], [(100, 0), (100, 400)])
    assert distance[0] == pytest.approx(500)
    assert index == [1]


def test_clean_name():
    assert clean_name("19 Mayıs Mahallesi") == clean_name("19 MAYIS")
    assert clean_name("İstiklal Mah.") == "istiklal"


def test_population_is_preserved():
    shapes = gpd.GeoDataFrame({"name": ["Moda Mahallesi"]}, geometry=[box(0, 0, 500, 500)], crs="EPSG:32635")
    table = pd.DataFrame({"mahalle": ["Moda"], "nufus_2025": [1000]})
    points = population_points(match_neighbourhoods(shapes, table), excluded=box(0, 0, 250, 500))
    assert points["people"].sum() == pytest.approx(1000)
    assert (points["x"] > 250).all()


def test_missing_neighbourhood_is_reported():
    shapes = gpd.GeoDataFrame({"name": ["A"]}, geometry=[box(0, 0, 1, 1)], crs="EPSG:32635")
    with pytest.raises(ValueError, match="B"):
        match_neighbourhoods(shapes, pd.DataFrame({"mahalle": ["B"], "nufus_2025": [1]}))


def test_population_raises_demand():
    df = pd.DataFrame({"T": [50] * 10, "H": [50] * 10, "N": range(0, 100, 10), "cafe_count": [1] * 10})
    assert rank_candidates(df)["demand"].is_monotonic_increasing
