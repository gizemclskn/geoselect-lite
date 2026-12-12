# GeoSelect Lite

Kadıköy'de yeni bir kafe için **sahada incelenmesi gereken bölgeleri** seçen bir mekânsal karar destek prototipi.

Soru: *Çevredeki hareketliliğe göre nerede az kafe var?*

Satış, kâr veya müşteri sayısı tahmini yapmaz.

![Dashboard](docs/dashboard.png)

**Teknolojiler:** Python, GeoPandas, OSMnx, pandas, pydeck, Folium, Streamlit, React, Vite, MapLibre, pytest

## Proje yapısı

```text
app.py               # Streamlit dashboard
web/                 # React arayüzü
src/fetch_osm.py     # OpenStreetMap verisini çeker
src/build_scores.py  # mekânsal analiz, doğrulama, çıktılar
src/scoring.py       # saf hesap fonksiyonları
src/export_web.py    # React arayüzü için JSON üretir
tests/               # birim testleri
data/results/        # üretilen sonuçlar
```

## Kurulum (Windows, Python 3.12)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Depoda hazır sonuçlar bulunduğu için dashboard doğrudan açılır.

## React arayüzü

Harita, öneri listesi, bölge ayrıntısı, analiz sayfası ve filtreler (liste boyu, ulaşıma yakınlığın ağırlığı). Sunucu gerektirmez; `web/public/data/` içindeki hazır JSON dosyalarını okur.

[Node.js](https://nodejs.org) 22.13 veya üstü gerekir.

```powershell
cd web
npm install
npm run dev
```

Terminalde yazan adresi açın (genellikle http://localhost:5173). Harita altlığı CARTO'dan geldiği için internet bağlantısı gerekir.

Yayına hazır sürüm: `npm run build` (çıktı `web/dist/`), önizleme: `npm run preview`.

Arayüz şimdilik yalnızca 5 dakikalık yürüme sonuçlarını gösterir.

## Analizi yeniden üretme

Aşağıdaki komutlar proje klasöründe, sanal ortam açıkken çalıştırılır:

```powershell
python src\fetch_osm.py
python src\build_scores.py 5
python src\export_web.py
python -m pytest -q
```

OpenStreetMap sürekli güncellendiği için yeniden çekilen veriyle sonuçlar değişebilir.

## Yöntem

**Yürüme mesafesi ve nüfus:** sayımlar sokak ağı üzerinde 400 m yürüme mesafesiyle yapılır. Talep = %30 ulaşım + %45 ticari faaliyet + %25 nüfus. Mahalle nüfusu (`data/external/`, TÜİK 2025 verisini aktaran haber kaynağından) mahalle içine eşit dağıtılır.

1. 150 m aralıklı aday noktalar üretilir; yeşil ve su alanları ile 150 m içinde 3'ten az mağaza, ofis, restoran veya bar olan noktalar elenir .
2. **Talep** istasyon veya iskele yakınlığı, nüfus ve ticari faaliyetten (400 m yürüme içindeki mağaza, ofis, restoran, bar, üniversite, okul, hastane). Kafeler bu hesaba girmez.
3. Noktalar talebe göre beş gruba ayrılır; grubun ortanca kafe sayısı **beklenen** değerdir.
4. **Açık** = beklenen − mevcut kafe.
5. Talebi yüksek ve açığı pozitif noktalar sıralanır; aralarında en az 400 m bırakılır.

Tüm ağırlık ve eşikler varsayımdır.

## Doğrulama

> Aşağıdaki sayılar önceki modele (kuş uçuşu mesafe, nüfussuz) aittir. Yeni analiz çalıştırılınca güncellenecek.

Talep puanı ile kafe sayısının sıra korelasyonu **0,47**. Pratik eşik olan 0,4'ün üzerindedir, ancak ilişki orta düzeydedir.

| Değişiklik | İlk 10'dan korunan |
|---|---|
| Ulaşım ağırlığı 0,25 | 9/10 |
| Ulaşım ağırlığı 0,55 | 5/10 |
| Yarıçap 200 m | 5/10 |
| Yarıçap 500 m | 4/10 |

Sonuçlar özellikle yarıçap seçimine duyarlıdır. Liste kesin sıralama olarak okunmamalıdır.

## Sınırlılıklar

- Kira, boş dükkân, yaya trafiği ve satış verisi yoktur.
- Nüfus mahalle içinde eşit dağılmış kabul edilir; Kadıköy dışındaki nüfus sayılmaz.
- OpenStreetMap'te eksik veya tekrarlı kayıt olabilir.
- Az kafe, talep fazlası olduğunu kanıtlamaz.

## Sonraki adımlar

Tekrarlı kayıt temizliği, geniş hassasiyet analizi, otobüs durakları.

## Veri

© OpenStreetMap contributors, ODbL lisansı.
