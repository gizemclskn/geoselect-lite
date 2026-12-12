"""İETT GTFS dosyalarından Kadıköy çevresindeki durak/sefer tablosunu üretir.

Çalıştırma (proje klasöründen):
    python src\\prepare_gtfs.py              # dosyalar İndirilenler klasöründe
    python src\\prepare_gtfs.py D:\\gtfs      # başka klasör
Girdi : trips.csv, stops.csv, stop_times.txt (tam dosya; stop_times.csv kesik)
Çıktı : data/external/iett_durak_sefer.csv
"""
import sys
from pathlib import Path

import pandas as pd

OUT = Path("data/external/iett_durak_sefer.csv")
WEEKDAY = 0                                   # calendar.csv: 0 = WEEKDAYS
LAT, LON = (40.935, 41.035), (28.99, 29.13)   # Kadıköy ve yaklaşık 1,5 km çevresi


def find(folder, name):
    """Dosyayı klasörde, yoksa alt klasörlerde (açılmış zip) arar."""
    found = [folder / name] if (folder / name).exists() else sorted(folder.rglob(name))
    if not found:
        raise SystemExit(f"{name} bulunamadı: {folder}")
    print(f"Okunuyor: {found[0]}")
    return found[0]


def read_csv(path):
    return pd.read_csv(path, sep=";", encoding="utf-8-sig", dtype=str)


def coordinate(values):
    """'410.191.700.005.564' -> 41.0191700005564 (ilk iki rakam tam kısım)."""
    digits = values.str.replace(".", "", regex=False)
    return pd.to_numeric(digits.str[:2] + "." + digits.str[2:], errors="coerce")


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads"
    trips = read_csv(find(folder, "trips.csv")).astype(
        {"trip_id": int, "route_id": int, "service_id": int})
    stops = read_csv(find(folder, "stops.csv"))
    stops["stop_id"] = stops["stop_id"].astype(int)
    stops["lat"], stops["lon"] = coordinate(stops["stop_lat"]), coordinate(stops["stop_lon"])
    near = stops[stops["lat"].between(*LAT) & stops["lon"].between(*LON)]

    times = pd.read_csv(find(folder, "stop_times.txt"), usecols=["trip_id", "stop_id"])
    # Dosya kesik mi? Tam dosyada her seferin saat kaydı vardır.
    coverage = trips["trip_id"].isin(times["trip_id"].unique()).mean()
    print(f"Saat kaydı olan sefer: %{coverage * 100:.1f}")
    if coverage < 0.99:
        raise SystemExit("stop_times eksik görünüyor; dosya yazılmadı.")

    weekday = trips.loc[trips["service_id"] == WEEKDAY, ["trip_id", "route_id"]]
    times = times[times["stop_id"].isin(near["stop_id"])].merge(weekday, on="trip_id")
    table = (times.groupby(["stop_id", "route_id"])["trip_id"].nunique()
             .rename("weekday_trips").reset_index()
             .merge(near[["stop_id", "stop_name", "lat", "lon"]], on="stop_id"))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False, encoding="utf-8")
    per_stop = table.groupby("stop_id")["weekday_trips"].sum()
    print(f"Kadıköy çevresindeki durak: {len(near)}, seferi bulunan: {len(per_stop)}")
    print("Durak başına hafta içi sefer (ortanca):", int(per_stop.median()))
    print(f"Yazıldı: {OUT}")


if __name__ == "__main__":
    main()
