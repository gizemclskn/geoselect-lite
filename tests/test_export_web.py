"""export_web.py çıktısının şeması (web arayüzü bu alanlara güvenir)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from export_web import export  # noqa: E402

CELL_FIELDS = {"id", "name", "lat", "lon", "demand", "band", "cafes", "expected", "gap", "score",
               "eligible", "robustness", "T", "H", "N", "population", "shops", "offices",
               "station", "rail_m", "ferry_m", "cafe_ids"}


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
