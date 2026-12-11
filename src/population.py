"""Mahalle nüfusunu noktalara dağıtır."""
import geopandas as gpd
import numpy as np
import pandas as pd

SAMPLE_STEP = 50  # m


def clean_name(name):
    """'19 Mayıs Mahallesi' ve '19 MAYIS' aynı anahtara dönsün."""
    text = str(name).replace("İ", "i").replace("I", "ı").lower().strip()
    for suffix in (" mahallesi", " mah.", " mah"):
        text = text.removesuffix(suffix)
    return text.replace(" ", "")


def match_neighbourhoods(boundaries, table):
    """Sınırları nüfus tablosuyla ada göre eşleştirir. Eksik mahalle varsa hata verir."""
    shapes = boundaries[boundaries.geom_type.isin(["Polygon", "MultiPolygon"])].copy()
    shapes["key"] = shapes["name"].map(clean_name)
    table = table.assign(key=table["mahalle"].map(clean_name))
    merged = shapes[["key", "geometry"]].merge(table, on="key")
    merged = merged.drop_duplicates("key").reset_index(drop=True)
    missing = sorted(set(table["mahalle"]) - set(merged["mahalle"]))
    if missing:
        raise ValueError(f"Sınırı bulunamayan mahalleler: {', '.join(missing)}")
    return gpd.GeoDataFrame(merged, geometry="geometry", crs=boundaries.crs)


def population_points(neighbourhoods, excluded=None, step=SAMPLE_STEP):
    """Her mahallenin nüfusunu, yeşil ve su alanları dışındaki noktalara eşit böler."""
    frames = []
    for row in neighbourhoods.itertuples():
        area = row.geometry if excluded is None else row.geometry.difference(excluded)
        if area.is_empty:
            area = row.geometry
        minx, miny, maxx, maxy = area.bounds
        x, y = np.meshgrid(np.arange(minx + step / 2, maxx, step), np.arange(miny + step / 2, maxy, step))
        points = gpd.GeoSeries(gpd.points_from_xy(x.ravel(), y.ravel()), crs=neighbourhoods.crs)
        points = points[points.within(area)]
        if points.empty:
            points = gpd.GeoSeries([area.representative_point()], crs=neighbourhoods.crs)
        frames.append(pd.DataFrame({"x": points.x.values, "y": points.y.values,
                                    "people": row.nufus_2025 / len(points)}))
    return pd.concat(frames, ignore_index=True)
