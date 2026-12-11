"""GeoSelect Lite: talep ve "fırsat açığı" modeli.

Çalıştırma (proje klasöründen): python src\\build_scores.py
"""
from pathlib import Path

import folium
import geopandas as gpd
import numpy as np
import pandas as pd
from branca.colormap import LinearColormap

CRS = "EPSG:32635"
RAW = Path("data/raw")
OUT = Path("data/results")

# Varsayımlar (hepsi değiştirilebilir)
GRID_STEP = 150          # aday noktalar arası (m)
RADIUS = 300             # analiz yarıçapı (m)
MIN_SPACING = 400        # önerilen adaylar arası en az mesafe (m)
ACTIVITY_RADIUS = 150    # adayın çevresinde işletme arama yarıçapı (m)
MIN_BUSINESSES = 3       # bundan az işletme varsa aday sayılmaz
TRANSIT_WEIGHT = 0.40    # talep = ulaşım + ticari faaliyet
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


def nearest(grid, targets):
    """Her aday için en yakın hedefin mesafesi ve adı."""
    j = gpd.sjoin_nearest(grid[["geometry"]], targets, distance_col="d")
    j = j[~j.index.duplicated()].reindex(grid.index)
    return j["d"], j["name"]


def normalize(s):
    lo, hi = s.quantile(0.05), s.quantile(0.95)
    if hi <= lo:                      # seyrek veri: uç değerleri kırpma
        lo, hi = s.min(), s.max()
    if hi <= lo:
        return pd.Series(0.0, index=s.index)
    return (s.clip(lo, hi) - lo) / (hi - lo) * 100


def make_grid(area, green_union, businesses):
    minx, miny, maxx, maxy = area.bounds
    X, Y = np.meshgrid(np.arange(minx, maxx, GRID_STEP), np.arange(miny, maxy, GRID_STEP))
    grid = gpd.GeoDataFrame(geometry=gpd.points_from_xy(X.ravel(), Y.ravel()), crs=CRS)
    grid = grid[grid.within(area)]
    grid = grid[~grid.within(green_union)].reset_index(drop=True)
    active = count_within(grid, businesses, ACTIVITY_RADIUS) >= MIN_BUSINESSES
    return grid[active].reset_index(drop=True)


def evaluate(grid, layers, radius=RADIUS, transit_weight=TRANSIT_WEIGHT):
    g = grid.copy()
    g["rail_dist_m"], g["station"] = nearest(g, layers["rail"])
    g["ferry_dist_m"], _ = nearest(g, layers["ferry"])
    transit = g[["rail_dist_m", "ferry_dist_m"]].min(axis=1)
    g["T"] = 100 * np.maximum(0, 1 - transit / 1000)

    g["H"] = 0.0
    for name, weight in POI_WEIGHTS.items():
        g[f"n_{name}"] = count_within(g, layers[name], radius)
        g["H"] += weight * normalize(np.log1p(g[f"n_{name}"]))

    # Talep: kafeler bu hesaba bilerek girmez
    g["demand"] = transit_weight * g["T"] + (1 - transit_weight) * g["H"]
    g["cafe_count"] = count_within(g, layers["cafes"], radius)

    # Beklenen kafe: benzer talepteki noktaların ortanca kafe sayısı
    g["demand_band"] = pd.qcut(g["demand"].rank(method="first"), 5, labels=False)
    g["expected_cafes"] = g.groupby("demand_band")["cafe_count"].transform("median")
    g["gap"] = g["expected_cafes"] - g["cafe_count"]

    g["score"] = 60 * g["demand"].rank(pct=True) + 40 * g["gap"].rank(pct=True)
    g["eligible"] = (g["demand"] >= g["demand"].quantile(0.60)) & (g["gap"] > 0)
    return g


def pick_top(g, n=10):
    chosen = []
    for idx, row in g[g["eligible"]].sort_values("score", ascending=False).iterrows():
        if all(row.geometry.distance(g.geometry[i]) >= MIN_SPACING for i in chosen):
            chosen.append(idx)
        if len(chosen) == n:
            break
    return g.loc[chosen]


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
    print(f"Aday nokta sayısı: {len(grid)}")
    print("Raylı sistem durakları:", ", ".join(sorted(layers["rail"]["name"].dropna().unique())))
    print("İskeleler:", ", ".join(sorted(layers["ferry"]["name"].dropna().unique())))

    g = evaluate(grid, layers)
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
    for label, kwargs in [("yarıçap 200 m", {"radius": 200}),
                          ("yarıçap 500 m", {"radius": 500}),
                          ("ulaşım ağırlığı 0.25", {"transit_weight": 0.25}),
                          ("ulaşım ağırlığı 0.55", {"transit_weight": 0.55})]:
        print(f"  {label:22s}: {overlap(top, pick_top(evaluate(grid, layers, **kwargs)))}/{len(top)}")

    g.drop(columns="geometry").to_csv(OUT / "scores.csv", index=False, encoding="utf-8-sig")
    top.drop(columns="geometry").to_csv(OUT / "top10.csv", index=False, encoding="utf-8-sig")
    area_wgs = gpd.GeoSeries([area], crs=CRS).to_crs("EPSG:4326").iloc[0]
    draw_map(g, top, layers, area_wgs)
    print("\nKaydedildi: data/results/ (scores.csv, top10.csv, map.html)")


if __name__ == "__main__":
    main()