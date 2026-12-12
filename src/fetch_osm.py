import sys
from pathlib import Path

import geopandas as gpd
import osmnx as ox

PLACE = "Kadıköy, İstanbul, Türkiye"
BUFFER_M = 1500
METRIC_CRS = "EPSG:32635"
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

LAYERS = {
    "cafes": {"amenity": "cafe"},
    "restaurants": {"amenity": "restaurant"},
    "bars": {"amenity": ["bar", "pub"]},
    "rail_stations": {"railway": ["station", "halt", "tram_stop"]},
    "ferry_terminals": {"amenity": "ferry_terminal"},
    "bus_stops": {"highway": "bus_stop"},
    "universities": {"amenity": "university"},
    "schools": {"amenity": "school"},
    "hospitals": {"amenity": ["hospital", "clinic"]},
    "offices": {"office": True},
    "shops": {"shop": True},
    "green_water": {
        "leisure": ["park", "garden"],
        "natural": "water",
        "landuse": ["cemetery", "forest"],
    },
}


def main():
    # python src\\fetch_osm.py        -> hepsi
    # python src\\fetch_osm.py bars   -> yalnız adı yazılan katmanlar (diğer veriler değişmez)
    wanted = sys.argv[1:]
    unknown = [name for name in wanted if name not in LAYERS]
    if unknown:
        raise SystemExit(f"Bilinmeyen katman: {', '.join(unknown)}. Seçenekler: {', '.join(LAYERS)}")

    boundary = ox.geocode_to_gdf(PLACE)
    if not wanted:
        boundary.to_file(RAW_DIR / "kadikoy_boundary.gpkg", driver="GPKG")
        print(f"Sınır kaydedildi: {PLACE}")

    poly_metric = boundary.to_crs(METRIC_CRS).geometry.union_all().buffer(BUFFER_M)
    poly_wgs84 = gpd.GeoSeries([poly_metric], crs=METRIC_CRS).to_crs("EPSG:4326").iloc[0]

    for name, tags in LAYERS.items():
        if wanted and name not in wanted:
            continue
        try:
            gdf = ox.features_from_polygon(poly_wgs84, tags)
        except Exception as e:
            print(f"{name:16s} -> HATA veya boş: {e}")
            continue

        gdf = gdf.reset_index()
        for col in gdf.columns:
            if col != "geometry" and gdf[col].map(lambda v: isinstance(v, (list, dict))).any():
                gdf[col] = gdf[col].astype(str)

        gdf.to_file(RAW_DIR / f"{name}.gpkg", driver="GPKG")
        print(f"{name:16s} -> {len(gdf):5d} kayıt")

    if wanted:
        return

    # Mahalle sınırları (nüfusu dağıtmak için)
    inner = boundary.geometry.union_all()
    admin = ox.features_from_polygon(inner, {"boundary": "administrative"}).reset_index()
    admin = admin[admin.geom_type.isin(["Polygon", "MultiPolygon"]) & admin["name"].notna()]
    admin = admin[admin.representative_point().within(inner)]
    admin[["name", "geometry"]].to_file(RAW_DIR / "neighbourhoods.gpkg", driver="GPKG")
    print(f"mahalle sınırı   -> {len(admin):5d} kayıt")

    # Yürüme ağı (simplify=False: sokak boyunca sık düğüm, daha doğru mesafe)
    graph = ox.graph_from_polygon(poly_wgs84, network_type="walk", simplify=False)
    ox.save_graphml(graph, RAW_DIR / "walk.graphml")
    print(f"yürüme ağı       -> {len(graph):5d} düğüm")

    print("\nBitti. Dosyalar data/raw/ içinde.")


if __name__ == "__main__":
    main()