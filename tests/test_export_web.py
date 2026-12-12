"""export_web.py çıktısının şeması (web arayüzü bu alanlara güvenir)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from export_web import export  # noqa: E402

CELL_FIELDS = {"id", "name", "lat", "lon", "demand", "band", "cafes", "expected", "gap", "score",
               "eligible", "robustness", "T", "H", "N", "population", "shops", "offices",
               "restaurants", "bars",
               "station", "rail_m", "ferry_m", "bus_m",
               "bus_trips", "cafe_ids"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def out(tmp_path_factory):
    folder = tmp_path_factory.mktemp("web")
    export(out=folder)    # depodaki gerçek sonuçlarla, geçici klasöre
    return folder


def test_cells_match_polygons_and_cafes(out):
    cafe_count = len(read(out / "cafes.json"))
    for walk in read(out / "meta.json")["walks"]:
        folder = out / f"walk{walk['minutes']}"
        cells, areas = read(folder / "cells.json"), read(folder / "areas.json")
        assert len(cells) == len(areas) == walk["cell_count"]
        assert [c["id"] for c in cells] == list(range(len(cells)))
        for cell in cells:
            assert set(cell) == CELL_FIELDS
            assert len(cell["cafe_ids"]) == cell["cafes"]
            assert all(0 <= i < cafe_count for i in cell["cafe_ids"])


def test_top_points_to_eligible_cells(out):
    for walk in read(out / "meta.json")["walks"]:
        folder = out / f"walk{walk['minutes']}"
        cells, top = read(folder / "cells.json"), read(folder / "top.json")
        assert 0 < len(top["top"]) <= 10
        assert [t["rank"] for t in top["top"]] == list(range(1, len(top["top"]) + 1))
        assert all(cells[t["id"]]["eligible"] for t in top["top"])
        assert all(0 <= i < len(cells) for i in top["robust"]["ids"])


def test_weights_match_default_output(out):
    """%40 ulaşım payı, filtresiz sonuçla birebir aynı olmalı."""
    for walk in read(out / "meta.json")["walks"]:
        folder = out / f"walk{walk['minutes']}"
        cells, top = read(folder / "cells.json"), read(folder / "top.json")
        weights = read(folder / "weights.json")
        assert list(weights) == [str(p) for p in range(0, 101, 10)]

        default = weights["40"]
        assert default["top"] == [t["id"] for t in top["top"]]
        for key in ("demand", "band", "expected", "gap", "score", "eligible"):
            assert default[key] == [c[key] for c in cells]

        for w in weights.values():
            assert len(w["score"]) == len(cells)
            assert all(w["eligible"][i] for i in w["top"])
