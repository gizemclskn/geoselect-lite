"""GeoSelect Lite dashboard. Çalıştırma (proje klasöründen): streamlit run app.py"""
import sys
from pathlib import Path

import folium
import pandas as pd
import streamlit as st
from branca.colormap import LinearColormap
from streamlit_folium import st_folium

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from scoring import TRANSIT_WEIGHT, pick_top, rank_candidates  # noqa: E402

SCORES = ROOT / "data" / "results" / "scores.csv"
TOP10 = ROOT / "data" / "results" / "top10.csv"
TILES = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"

st.set_page_config(page_title="GeoSelect Lite", page_icon="☕", layout="wide")
st.title("GeoSelect Lite: Kadıköy'de incelenecek kafe bölgeleri")
st.caption("Benzer talebe sahip yerlere göre az kafesi olan noktalar. "
           "Satış veya kâr tahmini değildir. Veri: © OpenStreetMap contributors")

if not SCORES.exists():
    st.error("Sonuç dosyası yok. Önce şunu çalıştır: python src\\build_scores.py")
    st.stop()

st.sidebar.header("Ayarlar")
weight = st.sidebar.slider("Ulaşım ağırlığı", 0.0, 1.0, TRANSIT_WEIGHT, 0.05,
                           help="Kalan ağırlık ticari faaliyete verilir.")
count = st.sidebar.slider("Öneri sayısı", 5, 10, 10)

data = rank_candidates(pd.read_csv(SCORES), weight)
top = pick_top(data, n=count).copy()
if top.empty:
    st.warning("Bu ayarlarla uygun bölge bulunamadı.")
    st.stop()
top.insert(0, "sira", range(1, len(top) + 1))
top["station"] = top["station"].fillna("Adsız durak")

# Tutarlılık yalnızca script'in temel ayarındaki bölgeler için biliniyor
stability = {}
if TOP10.exists():
    saved = pd.read_csv(TOP10)
    if "senaryo_sayisi" in saved:
        stability = {(r.lat, r.lon): int(r.senaryo_sayisi) for r in saved.itertuples()}
top["tutarlilik"] = [f"{stability[(a, b)]}/5" if (a, b) in stability else "-"
                     for a, b in zip(top["lat"], top["lon"])]

strong = sum(v >= 4 for v in (stability.get((a, b), 0) for a, b in zip(top["lat"], top["lon"])))
corr = data["demand"].rank().corr(data["cafe_count"].rank())
k1, k2, k3, k4 = st.columns(4)
k1.metric("Aday nokta", len(data))
k2.metric("Önerilen bölge", len(top))
k3.metric("Güçlü aday (4/5 ve üzeri)", strong)
k4.metric("Talep-kafe korelasyonu", f"{corr:.2f}",
          help="Sıra korelasyonu. 0,4 altındaysa talep göstergesi zayıf kabul edilir.")

tab_map, tab_compare, tab_method = st.tabs(["Harita ve liste", "Karşılaştırma", "Yöntem ve sınırlılıklar"])

m = folium.Map(location=[data["lat"].mean(), data["lon"].mean()], zoom_start=13, tiles=TILES,
               attr="Tiles © Esri | Data © OpenStreetMap contributors")
cmap = LinearColormap(["red", "yellow", "green"], vmin=0, vmax=100, caption="Talep puanı")
candidates = folium.FeatureGroup("Aday noktalar (renk: talep)").add_to(m)
suggestions = folium.FeatureGroup("İncelenecek bölgeler").add_to(m)
for r in data.itertuples():
    folium.CircleMarker([r.lat, r.lon], radius=4, weight=0, fill=True, fill_opacity=0.7,
                        fill_color=cmap(r.demand),
                        tooltip=f"Talep {r.demand:.0f} | Kafe {r.cafe_count}").add_to(candidates)
for r in top.itertuples():
    icon = folium.DivIcon(
        icon_size=(26, 26), icon_anchor=(13, 13),
        html=(f'<div style="width:26px;height:26px;border-radius:50%;background:#1f3a93;'
              f'color:#fff;font:bold 13px/26px sans-serif;text-align:center;">{r.sira}</div>'))
    folium.Marker([r.lat, r.lon], icon=icon, tooltip=f"#{r.sira} {r.station}").add_to(suggestions)
with tab_map:
    cmap.add_to(m)
    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, height=550, use_container_width=True, returned_objects=[])

    st.subheader("İncelenecek bölgeler")
    table = top[["sira", "station", "demand", "cafe_count", "expected_cafes", "gap",
                 "score", "tutarlilik", "maps_link"]]
    st.dataframe(
        table.round({"demand": 0, "score": 0}),
        hide_index=True,
        column_config={
            "sira": "Sıra", "station": "En yakın istasyon", "demand": "Talep",
            "cafe_count": "Kafe", "expected_cafes": "Beklenen", "gap": "Açık",
            "score": "Puan", "tutarlilik": "Tutarlılık",
            "maps_link": st.column_config.LinkColumn("Harita", display_text="Aç"),
        },
    )
    st.caption("Tutarlılık: bölgenin 5 farklı yarıçap ve ağırlık senaryosunun kaçında çıktığı.")
    st.download_button("Listeyi CSV indir", top.to_csv(index=False).encode("utf-8-sig"),
                       "incelenecek_bolgeler.csv", "text/csv")

with tab_compare:
    labels = [f"{r.sira} · {r.station}" for r in top.itertuples()]
    chosen = st.multiselect("En fazla 3 bölge seç", labels, default=labels[:2], max_selections=3)
    if chosen:
        picked = top.iloc[[labels.index(c) for c in chosen]]
        columns = st.columns(2)
        with columns[0]:
            st.markdown("**Talep (0–100)**")
            st.bar_chart(pd.DataFrame({"Talep": picked["demand"].values}, index=chosen))
        with columns[1]:
            st.markdown("**Kafe sayısı (300 m)**")
            st.bar_chart(pd.DataFrame({"Mevcut": picked["cafe_count"].values,
                                       "Beklenen": picked["expected_cafes"].values}, index=chosen),
                         stack=False)

with tab_method:
    st.markdown(
        "- **Talep:** istasyon/iskele yakınlığı ve 300 m içindeki mağaza, ofis, üniversite, "
        "okul, hastane yoğunluğu.\n"
        "- **Beklenen kafe:** benzer talepteki noktaların ortanca kafe sayısı.\n"
        "- Nüfus, kira, yaya trafiği ve satış verisi yoktur. Mesafeler kuş uçuşudur.\n"
        "- OpenStreetMap'te eksik kafe olabilir; her bölge yerinde kontrol edilmelidir."
    )
