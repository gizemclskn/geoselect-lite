"""GeoSelect Lite dashboard. Çalıştırma (proje klasöründen): streamlit run app.py"""
import json
import sys
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
import pydeck as pdk
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
from scoring import (MIN_SPACING, N_DRAWS, POPULATION_RANGE, POPULATION_WEIGHT,  # noqa: E402
                     ROBUST_SHARE, TRANSIT_RANGE, TRANSIT_WEIGHT, WALK_OPTIONS, pick_top,
                     rank_candidates, robust_areas, sensitivity)

RESULTS = ROOT / "data" / "results"
CAFES = RESULTS / "cafes.csv"

NAVY, ORANGE = [16, 41, 63], [200, 70, 27]
DEMAND_LOW, DEMAND_HIGH = [185, 216, 222], [14, 94, 120]

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1320px;}
.hero {background:#10293F; color:#fff; border-radius:16px; padding:34px 38px;}
.hero h1 {color:#fff; font-size:clamp(2rem,4.4vw,3.4rem); font-weight:800; line-height:1.05;
          letter-spacing:-.02em; padding:0; margin:0 0 12px;}
.hero p {color:#C5D8E2; font-size:1.08rem; max-width:62ch; margin:0;}
.spot h2 {font-size:1.7rem; font-weight:800; padding:0; margin:0 0 4px;}
.spot p {margin:0 0 14px;}
.bar {margin:0 0 12px;}
.bar span {display:flex; justify-content:space-between; gap:12px; margin-bottom:4px;}
.bar div {height:14px; border-radius:7px; background:#10293F;}
.bar.typical div {background:#9DB4C0;}
.verdict {background:#FBEAE3; border-radius:10px; padding:12px 14px; margin:0 0 8px;}
.facts {width:100%; border-collapse:collapse; margin-top:8px;}
.facts td {padding:7px 0; border:0; border-top:1px solid #D3E0E4;}
.facts td:last-child {text-align:right; font-weight:700; white-space:nowrap;}
.legend {display:flex; flex-wrap:wrap; gap:18px; font-size:.88rem; color:#4A6272;}
.legend i {display:inline-block; width:11px; height:11px; border-radius:50%; margin-right:6px;}
</style>
"""


@st.cache_data(show_spinner="Ağırlıklar yüzlerce kez değiştirilerek deneniyor...")
def robustness(frame, spacing):
    """Hassasiyet analizi yavaş sayılabilir; ayar değişince tekrar hesaplanmasın diye önbelleğe alınır."""
    return sensitivity(frame, min_spacing=spacing)


def demand_color(value):
    t = value / 100
    return [int(a + (b - a) * t) for a, b in zip(DEMAND_LOW, DEMAND_HIGH)] + [175]


def meters(value):
    return f"{value / 1000:.1f} km".replace(".", ",") if value >= 1000 else f"{value:.0f} m"


st.set_page_config(page_title="GeoSelect Lite", page_icon="☕", layout="wide")
st.html(CSS)
st.html('<div class="hero"><h1>Kadıköy\'de bir sonraki kafe nereye?</h1>'
        "<p>İnsanların çok uğradığı ama benzer yerlere göre az kafesi olan noktalar. "
        "Gidip yerinde bakmanız için bir kısa listedir; kazanç tahmini değildir.</p></div>")

# Her yürüme süresinin sonucu data/results/walk<dk>/ altındadır; eski tek dosyalı çıktı da açılır
available = [m for m in WALK_OPTIONS if (RESULTS / f"walk{m}" / "scores.csv").exists()]
if not available and not (RESULTS / "scores.csv").exists():
    st.error("Sonuç dosyası yok. Önce şunu çalıştır: python src\\build_scores.py")
    st.stop()

c0, c1, c2, _ = st.columns([2, 2, 2, 1], gap="large")
minutes = None
folder = RESULTS
if available:
    minutes = c0.segmented_control(
        "Yürüme mesafesi", available, default=available[0], required=True,
        format_func=lambda m: f"{m} dk",
        help="Bir noktanın çevresi olarak sayılacak yürüme süresi. 5 dk yaklaşık 400 m, "
             "10 dk 800 m, 15 dk 1,2 km eder.")
    folder = RESULTS / f"walk{minutes}"
SCORES, TOP10, AREAS = folder / "scores.csv", folder / "top10.csv", folder / "areas.json"
weight = c1.slider("Ulaşıma yakınlık ne kadar önemli? (%)", 0, 100, int(TRANSIT_WEIGHT * 100), 5,
                   help="Bir yerin ne kadar hareketli olduğunu iki şeyden tahmin ediyoruz: istasyon "
                        "veya iskeleye yakınlık ve çevredeki iş yerleri. Bu ayar ilkinin payını belirler.") / 100
count = c2.slider("Kaç bölge listelensin?", 5, 10, 10)

scores = pd.read_csv(SCORES)
# Yeni analizde sayımlar yürüme mesafesiyle yapılır; eski sonuç dosyası kuş uçuşu 300 m'dir
walking = "walk_radius_m" in scores
has_people = "population" in scores
radius = int(scores["walk_radius_m"].iloc[0]) if walking else 300
reach_text = (f"{minutes} dk yürüme ({radius} m)" if minutes else f"{radius} m yürüme mesafesi") \
    if walking else f"{radius} m (kuş uçuşu)"
spacing = radius if walking else MIN_SPACING   # öneriler arası en az mesafe
areas = json.loads(AREAS.read_text()) if walking and AREAS.exists() else None
data = rank_candidates(scores, weight)
data["station"] = data["station"].fillna("Adsız durak")
# Mahalle adı varsa onu, yoksa en yakın istasyonu kullan
data["name"] = data["mahalle"].fillna(data["station"]) if "mahalle" in data else data["station"]
robust = robustness(scores, spacing)    # 0-1, ağırlık kaydırıcısından bağımsız
data["saglamlik"] = robust.reindex(data.index) * 100
top = pick_top(data, n=count, min_spacing=spacing).copy()
if top.empty:
    st.warning("Bu ayarlarla uygun bölge yok. Ulaşım ağırlığını değiştirmeyi dene.")
    st.stop()
top["sira"] = range(1, len(top) + 1)

# Tutarlılık yalnızca script'in temel ayarındaki bölgeler için biliniyor
stability = {}
if TOP10.exists():
    saved = pd.read_csv(TOP10)
    if "senaryo_sayisi" in saved:
        stability = {(r.lat, r.lon): int(r.senaryo_sayisi) for r in saved.itertuples()}
top["tutarlilik"] = [stability.get((a, b)) for a, b in zip(top["lat"], top["lon"])]

if st.session_state.get("spot") not in range(1, len(top) + 1):
    st.session_state.spot = 1


def select_from_map():
    picked = st.session_state.map.selection.objects.get("spots", [])
    if picked:
        st.session_state.spot = int(picked[0]["sira"])


st.pills("İncelemek istediğiniz bölgeyi seçin",
         list(top["sira"]), key="spot", required=True,
         format_func=lambda i: f"{i}. {top['name'].iloc[i - 1]}")
spot = top.iloc[st.session_state.spot - 1]
station, name = str(spot["station"]), str(spot["name"])
have, typical = int(spot["cafe_count"]), int(round(spot["expected_cafes"]))
missing = max(typical - have, 0)

cafes = pd.read_csv(CAFES) if CAFES.exists() else pd.DataFrame(columns=["lat", "lon", "name"])
cafes["name"] = cafes["name"].astype("object").fillna("Kafe")
cafes["distance"] = np.hypot((cafes["lat"] - spot["lat"]) * 111_050,
                             (cafes["lon"] - spot["lon"]) * 111_320 * np.cos(np.radians(spot["lat"])))
if walking:
    ids = [int(i) for i in str(spot["cafe_ids"]).split(";") if i not in ("", "nan")]
    cafes["inside"] = cafes.index.isin(ids)
else:
    cafes["inside"] = cafes["distance"] <= radius

map_col, card_col = st.columns([2, 1], gap="medium")

with map_col:
    view = st.segmented_control("Harita görünümü", ["Seçili bölge", "Tüm Kadıköy"],
                                default="Seçili bölge", required=True, label_visibility="collapsed")
    close = view == "Seçili bölge"

    spots = top[["lat", "lon", "sira", "name"]].copy()
    spots["color"] = [NAVY if i == spot["sira"] else ORANGE for i in spots["sira"]]
    spots["label"] = spots["sira"].astype(str)
    spots["tip"] = [f"{r.sira}. bölge: {r.name}" for r in spots.itertuples()]

    layers = []
    if close:
        area = pd.DataFrame([{"lat": spot["lat"], "lon": spot["lon"],
                              "tip": f"{spot['sira']}. bölge: {reach_text}"}])
        outline = areas[spot.name] if areas else []
        if outline:
            area["polygon"] = [outline]
        dots = cafes[["lat", "lon", "name", "inside"]].copy()
        dots["color"] = [NAVY + [255] if inside else [120, 140, 155, 130] for inside in dots["inside"]]
        dots["tip"] = dots["name"]
        style = dict(id="area", get_fill_color=ORANGE + [35], get_line_color=ORANGE,
                     stroked=True, line_width_min_pixels=3)
        layers += [
            pdk.Layer("PolygonLayer", area, get_polygon="polygon", **style) if outline else
            pdk.Layer("ScatterplotLayer", area, get_position="[lon, lat]", get_radius=radius, **style),
            pdk.Layer("ScatterplotLayer", dots, id="cafes", get_position="[lon, lat]",
                      get_fill_color="color", get_radius=9, radius_min_pixels=5,
                      stroked=True, get_line_color=[255, 255, 255], line_width_min_pixels=1,
                      pickable=True),
        ]
        view_state = pdk.ViewState(latitude=float(spot["lat"]), longitude=float(spot["lon"]),
                                zoom=15 - np.log2(max(radius, 400) / 400))
    else:
        points = data[["lat", "lon", "demand", "cafe_count"]].copy()
        points["color"] = points["demand"].map(demand_color)
        points["tip"] = [f"Hareketlilik {d:.0f}/100, {c} kafe"
                         for d, c in zip(points["demand"], points["cafe_count"])]
        layers.append(pdk.Layer("ScatterplotLayer", points, id="points", get_position="[lon, lat]",
                                get_fill_color="color", get_radius=55, pickable=True))
        view_state = pdk.ViewState(
            latitude=float((data["lat"].min() + data["lat"].max()) / 2),
            longitude=float((data["lon"].min() + data["lon"].max()) / 2), zoom=12.3)

    layers += [
        pdk.Layer("ScatterplotLayer", spots, id="spots", get_position="[lon, lat]",
                  get_fill_color="color", get_radius=22 if close else 110,
                  radius_min_pixels=12, pickable=True),
        pdk.Layer("TextLayer", spots, id="labels", get_position="[lon, lat]", get_text="label",
                  get_size=13, get_color=[255, 255, 255], font_weight=800),
    ]
    st.pydeck_chart(pdk.Deck(layers=layers, map_provider="carto", map_style="road",
                             initial_view_state=view_state, tooltip={"text": "{tip}"}),
                    height=560, key="map", on_select=select_from_map, selection_mode="single-object")
    if close:
        st.html('<div class="legend"><span><i style="background:#C8461B"></i>Turuncu alan: '
                f"sayımın yapıldığı yer ({reach_text})</span>"
                '<span><i style="background:#10293F"></i>Alan içindeki kafe</span>'
                '<span><i style="background:#9DB4C0"></i>Alan dışındaki kafe</span></div>')
    else:
        st.html('<div class="legend"><span><i style="background:#C8461B"></i>Önerilen bölge</span>'
                '<span><i style="background:#10293F"></i>Seçili bölge</span>'
                '<span><i style="background:#0E5E78"></i>Koyu nokta: daha hareketli yer</span></div>')

with card_col, st.container(border=True):
    scale = max(have, typical, 1)
    bars = "".join(
        f'<div class="bar {css}"><span>{text}<b>{value} kafe</b></span>'
        f'<div style="width:{max(value / scale * 100, 2):.0f}%"></div></div>'
        for css, text, value in [("", "Bu alanda", have),
                                 ("typical", "Benzer hareketlilikteki yerlerde genelde", typical)])
    stable = ("Bu ayarlar için denenmedi" if pd.isna(spot["tutarlilik"])
              else f"5 denemenin {spot['tutarlilik']:.0f} tanesinde")
    facts = [
        (f"{escape(station)} istasyonuna {'yürüme' if walking else 'uzaklık'}", meters(spot["rail_dist_m"])),
        (f"En yakın iskeleye {'yürüme' if walking else 'uzaklık'}", meters(spot["ferry_dist_m"])),
        ("Alandaki mağaza sayısı", f"{spot['n_shops']:.0f}"),
        ("Alandaki ofis sayısı", f"{spot['n_offices']:.0f}"),
        *[(f"Alandaki {label} sayısı", f"{spot[col]:.0f}")
          for label, col in [("restoran", "n_restaurants"), ("bar", "n_bars")] if col in spot],
        ("Hareketlilik puanı", f"{spot['demand']:.0f} / 100"),
        ("Listede çıkma sıklığı", stable),
        (f"Ağırlıklar değişince listede kalma ({N_DRAWS} deneme)", f"%{spot['saglamlik']:.0f}"),
    ]
    if "bus_dist_m" in spot:
        facts.insert(2, ("En yakın otobüs durağına yürüme", meters(spot["bus_dist_m"])))
    if "bus_trips" in spot:
        facts.insert(3, ("Alandaki otobüs seferi (hafta içi)", f"{spot['bus_trips']:.0f}"))
    if has_people:
        facts.insert(2, ("Alanda yaşayan (tahmini)", f"{spot['population']:,.0f} kişi".replace(",", ".")))
    rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in facts)
    st.html(f'<div class="spot"><h2>{spot["sira"]}. bölge: {escape(name)}</h2>'
            f"<p>Haritada turuncu ile gösterilen yer.</p>{bars}"
            f'<p class="verdict">Benzer yerlere göre <b>yaklaşık {missing} kafe daha az</b> görünüyor.</p>'
            f'<table class="facts">{rows}</table></div>')
    st.link_button("Merkez noktayı Google Haritalar'da aç", spot["maps_link"],
                   type="primary", width="stretch")

with st.expander("Bu sayılar nasıl hesaplanıyor?"):
    peers = data.loc[data["demand_band"] == spot["demand_band"], "cafe_count"]
    st.markdown(
        f"1. Haritada bir nokta alıp **{reach_text}** içinde kalan alanı buluyoruz. "
        f"Bu alanda **{have} kafe** var.\n"
        f"2. Kadıköy'deki noktaları hareketliliğe göre beş gruba ayırıyoruz. Bu bölgenin grubunda "
        f"**{len(peers)} nokta** var.\n"
        f"3. Bu noktaları kafe sayısına göre sıralayınca ortadakinde **{typical} kafe** çıkıyor "
        "(istatistikte buna ortanca denir).\n"
        f"4. {typical} − {have} = **{missing}**.\n\n"
        f"**Dikkat:** Aynı gruptaki yerler birbirinden çok farklı. Yarısında {peers.quantile(0.25):.0f} "
        f"ile {peers.quantile(0.75):.0f} arasında kafe var. Bu yüzden farkı kesin bir sayı olarak değil, "
        "kaba bir işaret olarak okuyun.\n\n"
        "Kafeler OpenStreetMap'ten gelir. Gönüllülerin hazırladığı bu haritada eksik veya kapanmış "
        "işletmeler olabilir."
    )
    inside = cafes[cafes["inside"]].sort_values("distance")
    if (inside["name"] != "Kafe").any():
        st.markdown("**Bu alanda sayılan kafeler**")
        st.dataframe(inside[["name", "distance"]], hide_index=True, column_config={
            "name": "Ad", "distance": st.column_config.NumberColumn("Uzaklık (m)", format="%.0f")})

tab_list, tab_compare, tab_robust, tab_method = st.tabs(
    ["Tüm liste", "Karşılaştırma", "Sağlam bölgeler", "Yöntem ve sınırlılıklar"])

with tab_list:
    table = top[["sira", "name", "demand", "cafe_count", "expected_cafes", "gap", "score",
                 "tutarlilik", "saglamlik", "maps_link"]]
    st.dataframe(
        table, hide_index=True,
        column_config={
            "sira": "Sıra", "name": "Bölge",
            "demand": st.column_config.ProgressColumn("Hareketlilik", min_value=0, max_value=100, format="%.0f"),
            "cafe_count": "Alandaki kafe", "expected_cafes": st.column_config.NumberColumn("Benzer yerlerde", format="%.0f"),
            "gap": st.column_config.NumberColumn("Fark", format="%.0f"),
            "score": st.column_config.NumberColumn("Sıralama puanı", format="%.0f"),
            "tutarlilik": st.column_config.NumberColumn("5 denemede kaç kez", format="%.0f"),
            "saglamlik": st.column_config.NumberColumn(f"Sağlamlık (%), {N_DRAWS} deneme", format="%.0f"),
            "maps_link": st.column_config.LinkColumn("Harita", display_text="Aç"),
        },
    )
    st.download_button("Listeyi CSV indir", top.to_csv(index=False).encode("utf-8-sig"),
                       "incelenecek_bolgeler.csv", "text/csv")

with tab_compare:
    labels = [f"{r.sira}. {r.name}" for r in top.itertuples()]
    chosen = st.multiselect("En fazla 3 bölge seç", labels, default=labels[:2], max_selections=3)
    if chosen:
        picked = top.iloc[[labels.index(c) for c in chosen]]
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown("**Hareketlilik (0–100)**")
            st.bar_chart(pd.DataFrame({"Hareketlilik": picked["demand"].values}, index=chosen),
                         color="#0E5E78", horizontal=True)
        with right:
            st.markdown("**Kafe sayısı**")
            st.bar_chart(pd.DataFrame({"Bu alanda": picked["cafe_count"].values,
                                       "Benzer yerlerde": picked["expected_cafes"].values}, index=chosen),
                         color=["#10293F", "#C8461B"], stack=False, horizontal=True)

with tab_robust:
    people_text = (f" ve nüfus payını %{POPULATION_RANGE[0] * 100:.0f}-%{POPULATION_RANGE[1] * 100:.0f}"
                   if "N" in scores else "")
    st.markdown(
        f"Ulaşım payını %{TRANSIT_RANGE[0] * 100:.0f}-%{TRANSIT_RANGE[1] * 100:.0f}{people_text} "
        f"arasında **{N_DRAWS} kez rastgele değiştirdik** ve her seferinde ilk 10 bölgeyi yeniden seçtik. "
        "**Sağlamlık**, bir bölgenin (200 m içindeki bir karşılığıyla) denemelerin yüzde kaçında "
        "listeye girdiğidir. Yüksek olması, ağırlık tercihine fazla bağlı olmadığını gösterir; "
        "kafe için iyi bir yer olduğunu kanıtlamaz."
    )
    base = rank_candidates(scores, TRANSIT_WEIGHT)     # varsayılan ayarın sıralaması, kaydırıcıdan bağımsız
    base["name"] = data["name"]
    stable_areas = robust_areas(base, robust, min_spacing=spacing)
    if stable_areas.empty:
        st.info(f"Denemelerin en az %{ROBUST_SHARE * 100:.0f}'inde çıkan bölge yok. "
                "En sık çıkan beş bölge aşağıda; bunları kesin sıralama olarak okumayın.")
        stable_areas = robust_areas(base, robust, min_share=0.01, n=5, min_spacing=spacing)
    else:
        st.success(f"{len(stable_areas)} bölge denemelerin en az %{ROBUST_SHARE * 100:.0f}'inde listede kaldı.")
    stable_areas = stable_areas.assign(robustness=stable_areas["robustness"] * 100)
    st.dataframe(
        stable_areas[["name", "robustness", "demand", "cafe_count", "expected_cafes", "gap", "maps_link"]],
        hide_index=True,
        column_config={
            "name": "Bölge",
            "robustness": st.column_config.ProgressColumn("Sağlamlık (%)", min_value=0, max_value=100,
                                                           format="%.0f"),
            "demand": st.column_config.NumberColumn("Hareketlilik", format="%.0f"),
            "cafe_count": "Alandaki kafe",
            "expected_cafes": st.column_config.NumberColumn("Benzer yerlerde", format="%.0f"),
            "gap": st.column_config.NumberColumn("Fark", format="%.0f"),
            "maps_link": st.column_config.LinkColumn("Harita", display_text="Aç"),
        },
    )
    st.download_button("Sağlam bölgeleri CSV indir", stable_areas.to_csv(index=False).encode("utf-8-sig"),
                       "saglam_bolgeler.csv", "text/csv")
    st.caption("Yalnızca ulaşım" + (" ve nüfus" if "N" in scores else "") + " payları değiştirildi. "
               "İş yeri türlerinin payları ve sayım alanı sabit tutuldu.")

with tab_method:
    corr = data["demand"].rank().corr(data["cafe_count"].rank())
    shares = f"%{POPULATION_WEIGHT * 100:.0f} nüfus; kalanı ulaşım ve iş yerleri. " if has_people else ""
    st.markdown(
        f"- **Hareketlilik:** {shares}Ulaşım istasyon veya iskeleye yakınlıktan ve otobüs sefer sayısından, iş yerleri "
        f"{reach_text} içindeki mağaza, ofis, restoran, bar, üniversite, okul ve hastanelerden hesaplanır. "
        "Gerçek yaya sayımı değildir.\n"
        f"- **Ne kadar güvenilir?** {len(data)} noktada hareketlilik ile kafe sayısı arasındaki "
        f"ilişki orta düzeyde (sıra korelasyonu {corr:.2f}).\n"
        + ("- **Nüfus:** TÜİK 2025 mahalle nüfusu (haber kaynağından), mahalle içine eşit dağıtılır. "
           "Kadıköy dışındaki komşular sayılmaz.\n" if has_people else "")
        + "- **Otobüs:** İETT'nin planlanan hafta içi seferleri sayılır; ulaşım puanında en fazla 50 puan verir. "
        "Metrobüs de otobüs sayılır. Gecikme, iptal, yolcu sayısı ve araç kapasitesi bilinmez.\n"
        + f"- **Hesaba katılmayanlar:** {'' if has_people else 'nüfus, yürüme yolları, '}kira, boş dükkân, "
        "yaya trafiği, satış, hafta sonu seferleri ve minibüs/dolmuş.\n"
        "- Her bölgeyi karar vermeden önce yerinde kontrol edin."
    )

st.caption("Veri: © OpenStreetMap contributors (ODbL), İETT GTFS (İBB Açık Veri Lisansı). Altlık harita: © CARTO.")