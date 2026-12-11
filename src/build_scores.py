"""GeoSelect Lite: talep ve "fırsat açığı" modeli.

Çalıştırma (proje klasöründen): python src\\build_scores.py
"""
import json
from pathlib import Path

import folium
import geopandas as gpd
import numpy as np
import osmnx as ox
import pandas as pd
from branca.colormap import LinearColormap

from population import match_neighbourhoods, population_points
from scoring import TRANSIT_WEIGHT, normalize, pick_top, rank_candidates, transit_score
from walking import WalkNetwork, by_node, within_walk

CRS = "EPSG:32635"
RAW = Path("data/raw")
OUT = Path("data/results")
POPULATION = Path("data/external/kadikoy_nufus_2025.csv")

# Varsayımlar (hepsi değiştirilebilir)
GRID_STEP = 150          # aday noktalar arası (m)
RADIUS = 400             # yürüme mesafesi (m), yaklaşık 5 dakika
ACTIVITY_RADIUS = 150    # adayın çevresinde işletme arama yarıçapı (m)
MIN_BUSINESSES = 3       # bundan az işletme varsa aday sayılmaz
POI_WEIGHTS = {"shops": 0.35, "offices": 0.30, "universities": 0.15,
               "schools": 0.10, "hospitals": 0.10}


def load(name):
    gdf = gpd.read_file(RAW / f"{name}.gpkg").to_crs(CRS)
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].copy()
    gdf["geometry"] = gdf.geometry.make_valid()
    return gdf


def as_points(gdf):
    out = gdf.copy()
    out["geometry"] = out.geometry.representative_point()
    if "name" not in out.columns:
        out["name"] = None
    return out[["name", "geometry"]].reset_index(drop=True)


def count_within(grid, pois, radius):
    buf = gpd.GeoDataFrame({"gid": grid.index}, geometry=grid.geometry.buffer(radius).values, crs=CRS)
    joined = gpd.sjoin(pois[["geometry"]], buf, predicate="within")
    return joined.groupby("gid").size().reindex(grid.index, fill_value=0)


def coords(gdf):
    return np.c_[gdf.geometry.x, gdf.geometry.y]


def make_grid(area, green_union, businesses):
    minx, miny, maxx, maxy = area.bounds
    X, Y = np.meshgrid(np.arange(minx, maxx, GRID_STEP), np.arange(miny, maxy, GRID_STEP))
    grid = gpd.GeoDataFrame(geometry=gpd.points_from_xy(X.ravel(), Y.ravel()), crs=CRS)
    grid = grid[grid.within(area)]
    grid = grid[~grid.within(green_union)].reset_index(drop=True)
    active = count_within(grid, businesses, ACTIVITY_RADIUS) >= MIN_BUSINESSES
    return grid[active].reset_index(drop=True)


def evaluate(grid, layers, network, people, radius=RADIUS, transit_weight=TRANSIT_WEIGHT,
             with_areas=False):
    """Tüm sayımlar sokak ağı üzerinde, yürüme mesafesiyle yapılır."""
    g = grid.copy()
    g["x_m"], g["y_m"] = g.geometry.x, g.geometry.y
    origins = coords(g)
    g["rail_dist_m"], station = network.nearest_target(origins, coords(layers["rail"]))
    g["station"] = layers["rail"]["name"].to_numpy()[station]
    g["ferry_dist_m"], _ = network.nearest_target(origins, coords(layers["ferry"]))
    g["T"] = transit_score(g[["rail_dist_m", "ferry_dist_m"]].min(axis=1))

    targets = {name: coords(layers[name]) for name in [*POI_WEIGHTS, "cafes"]}
    people_xy, weights = people[["x", "y"]].to_numpy(), people["people"].to_numpy()
    snapped = {name: by_node(network.snap(xy)) for name, xy in targets.items()}
    people_snapped = by_node(network.snap(people_xy))
    counts = {name: [] for name in targets}
    population, cafe_ids, areas = [], [], []
    for node, offset in zip(*network.snap(origins)):
        reached = network.reach(node, offset, radius)
        for name in targets:
            found = within_walk(reached, snapped[name], radius)
            counts[name].append(len(found))
            if name == "cafes":
                cafe_ids.append(";".join(map(str, found)))
        population.append(weights[within_walk(reached, people_snapped, radius)].sum())
        if with_areas:
            areas.append(network.area(reached))

    g["H"] = 0.0
    for name, weight in POI_WEIGHTS.items():
        g[f"n_{name}"] = counts[name]
        g["H"] += weight * normalize(np.log1p(g[f"n_{name}"]))
    g["cafe_count"] = counts["cafes"]
    g["population"] = np.round(population).astype(int)
    g["N"] = normalize(g["population"])
    g["cafe_ids"] = cafe_ids
    g["walk_radius_m"] = radius
    g.attrs["areas"] = areas
    return rank_candidates(g, transit_weight)


def overlap(base_top, other_top):
    """Temel listedeki kaç adayın 200 m yakınında diğer listede de aday var?"""
    if other_top.empty:
        return 0
    return sum(other_top.geometry.distance(p).min() <= 200 for p in base_top.geometry)


def draw_map(g, top, layers, area_wgs):
    center = area_wgs.centroid
    m = folium.Map(
        location=[center.y, center.x], zoom_start=13,
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles © Esri | Data © OpenStreetMap contributors",
    )
    cmap = LinearColormap(["red", "yellow", "green"], vmin=0, vmax=100, caption="Talep puanı")
    fg = folium.FeatureGroup("Aday noktalar (renk: talep)")
    for _, r in g.iterrows():
        folium.CircleMarker(
            [r["lat"], r["lon"]], radius=4, weight=0, fill=True, fill_opacity=0.75,
            fill_color=cmap(r["demand"]),
            tooltip=(f"Talep: {r['demand']:.0f}<br>Kafe: {int(r['cafe_count'])} "
                     f"(beklenen {r['expected_cafes']:.0f})"),
        ).add_to(fg)
    fg.add_to(m)

    fg_top = folium.FeatureGroup("İncelenecek bölgeler")
    for rank, (_, r) in enumerate(top.iterrows(), start=1):
        folium.Marker(
            [r["lat"], r["lon"]],
            tooltip=f"#{rank} | puan {r['score']:.0f} | açık {r['gap']:.0f} kafe",
            popup=f'<a href="{r["maps_link"]}" target="_blank">Google Haritalar\'da aç</a>',
        ).add_to(fg_top)
    fg_top.add_to(m)

    fg_cafe = folium.FeatureGroup("Kafeler", show=False)
    for p in layers["cafes"].to_crs("EPSG:4326").geometry:
        folium.CircleMarker([p.y, p.x], radius=2, color="blue", weight=1).add_to(fg_cafe)
    fg_cafe.add_to(m)

    cmap.add_to(m)
    folium.LayerControl().add_to(m)
    m.save(OUT / "map.html")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    area = load("kadikoy_boundary").geometry.union_all()
    green = load("green_water")
    green_union = green[green.geom_type.isin(["Polygon", "MultiPolygon"])].geometry.union_all()

    # Nostaljik tramvay durakları raylı sistem sayılmaz
    rail = load("rail_stations")
    rail = rail[rail["railway"].isin(["station", "halt"])]

    layers = {"rail": as_points(rail), "ferry": as_points(load("ferry_terminals")),
              "cafes": as_points(load("cafes"))}
    for name in POI_WEIGHTS:
        layers[name] = as_points(load(name))

    businesses = pd.concat(
        [layers["shops"], layers["offices"], as_points(load("restaurants"))], ignore_index=True
    )
    grid = make_grid(area, green_union, businesses)
    neighbourhoods = match_neighbourhoods(load("neighbourhoods"), pd.read_csv(POPULATION))
    people = population_points(neighbourhoods, green_union)
    graph = ox.project_graph(ox.load_graphml(RAW / "walk.graphml"), to_crs=CRS)
    network = WalkNetwork(graph)
    names = gpd.sjoin(grid, neighbourhoods[["mahalle", "geometry"]], how="left", predicate="within")
    grid["mahalle"] = names.loc[~names.index.duplicated(), "mahalle"]
    print(f"Aday nokta sayısı: {len(grid)}")
    print("Raylı sistem durakları:", ", ".join(sorted(layers["rail"]["name"].dropna().unique())))
    print("İskeleler:", ", ".join(sorted(layers["ferry"]["name"].dropna().unique())))

    g = evaluate(grid, layers, network, people, with_areas=True)
    areas = g.attrs["areas"]
    corr = g["demand"].rank().corr(g["cafe_count"].rank())
    print(f"\nDOĞRULAMA - talep puanı ile kafe sayısı sıra korelasyonu: {corr:.2f}")

    wgs = g.to_crs("EPSG:4326")
    g["lat"], g["lon"] = wgs.geometry.y.round(5), wgs.geometry.x.round(5)
    g["maps_link"] = [f"https://www.google.com/maps?q={a},{b}" for a, b in zip(g["lat"], g["lon"])]
    top = pick_top(g)

    print(f"\nİncelenecek {len(top)} bölge:")
    cols = ["lat", "lon", "station", "demand", "cafe_count", "expected_cafes", "score"]
    print(top[cols].round({"demand": 0, "score": 0}).to_string(index=False))

    print("\nKARARLILIK - ilk listedeki adaylardan kaçı korunuyor?")
    top = top.copy()
    top["senaryo_sayisi"] = 1     # temel ayar dahil kaç senaryoda çıktığı (en fazla 5)
    for label, kwargs in [("yürüme 300 m", {"radius": 300}),
                          ("yürüme 600 m", {"radius": 600}),
                          ("ulaşım ağırlığı 0.25", {"transit_weight": 0.25}),
                          ("ulaşım ağırlığı 0.55", {"transit_weight": 0.55})]:
        other = pick_top(evaluate(grid, layers, network, people, **kwargs))
        print(f"  {label:22s}: {overlap(top, other)}/{len(top)}")
        top["senaryo_sayisi"] += [int(overlap(top.loc[[i]], other)) for i in top.index]

    print("\nBölgelerin tutarlılığı (5 senaryonun kaçında çıktı):")
    print(top[["station", "cafe_count", "senaryo_sayisi"]].to_string(index=False))

    g.drop(columns="geometry").to_csv(OUT / "scores.csv", index=False, encoding="utf-8-sig")
    top.drop(columns="geometry").to_csv(OUT / "top10.csv", index=False, encoding="utf-8-sig")
    # Dashboard haritada kafeleri tek tek gösterebilsin
    cafes = layers["cafes"].to_crs("EPSG:4326")
    pd.DataFrame({"lat": cafes.geometry.y.round(6), "lon": cafes.geometry.x.round(6),
                  "name": cafes["name"]}).to_csv(OUT / "cafes.csv", index=False, encoding="utf-8-sig")
    # Dashboard'un yürünebilen alanı çizebilmesi için (sıra scores.csv ile aynı)
    shapes = gpd.GeoSeries(areas, crs=CRS).to_crs("EPSG:4326")
    outlines = [[] if p is None else [[round(x, 5), round(y, 5)] for x, y in p.exterior.coords]
                for p in shapes]
    (OUT / "areas.json").write_text(json.dumps(outlines, separators=(",", ":")))
    area_wgs = gpd.GeoSeries([area], crs=CRS).to_crs("EPSG:4326").iloc[0]
    draw_map(g, top, layers, area_wgs)
    print("\nKaydedildi: data/results/ (scores.csv, top10.csv, cafes.csv, areas.json, map.html)")


if __name__ == "__main__":
    main()