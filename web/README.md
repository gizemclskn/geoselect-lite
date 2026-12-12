# GeoSelect Lite

[![tests](https://github.com/gizemclskn/geoselect-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/gizemclskn/geoselect-lite/actions/workflows/tests.yml)

Kadıköy'de yeni bir kafe için **sahada incelenmesi gereken bölgeleri** seçen bir mekânsal karar destek prototipi.

Soru: *Çevredeki hareketliliğe göre nerede az kafe var?*

Sonuç, yerinde bakılacak bir kısa listedir. Satış, kâr veya müşteri sayısı tahmini yapmaz.

![Harita görünümü: öneri listesi, hareketlilik haritası ve bölge ayrıntısı](docs/screenshots/harita.png)

## İçindekiler

- [Ekran görüntüleri](#ekran-görüntüleri)
- [Kurulum](#kurulum)
- [Yöntem](#yöntem)
- [Doğrulama](#doğrulama)
- [Sınırlılıklar](#sınırlılıklar)
- [Analizi yeniden üretme](#analizi-yeniden-üretme)
- [Proje yapısı](#proje-yapısı)

## Ekran görüntüleri

React arayüzündeki Analiz sayfası:

**Tüm liste:** ilk 10 bölge; hareketlilik, kafe sayısı, fark ve sağlamlık.

![İlk 10 bölgenin tablosu](docs/screenshots/liste.png)

**Karşılaştırma:** en fazla 3 bölge yan yana.

![Üç bölgenin hareketlilik ve kafe sayısı karşılaştırması](docs/screenshots/karsilastirma.png)

**Sağlam bölgeler:** ağırlıklar değiştiğinde listede kalmaya devam eden bölgeler.

![Sağlam bölgeler tablosu](docs/screenshots/saglam-bolgeler.png)

<details>
<summary><b>Yöntem ve sınırlılıklar sekmesi</b></summary>

![Yöntem ve sınırlılıklar sekmesi](docs/screenshots/yontem.png)

</details>

## Kurulum

İki arayüz vardır; ikisi de depodaki hazır sonuçlarla çalışır, analizi yeniden çalıştırmanız gerekmez.

### Streamlit dashboard

Python 3.12 gerekir. Komutlar Windows (PowerShell) içindir:

```powershell
git clone https://github.com/gizemclskn/geoselect-lite.git
cd geoselect-lite
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

macOS ve Linux'ta sanal ortam `source .venv/bin/activate` ile açılır.

### React arayüzü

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

## Yöntem

Sayımlar sokak ağı üzerinde 400 m yürüme mesafesiyle yapılır. Varsayılan ayarda **talep = %30 ulaşım + %45 ticari faaliyet + %25 nüfus**. Mahalle nüfusu (`data/external/`, TÜİK 2025 verisini aktaran haber kaynağından) mahalle içine eşit dağıtılır.

1. 150 m aralıklı aday noktalar üretilir; yeşil ve su alanları ile 150 m içinde 3'ten az mağaza, ofis, restoran veya bar olan noktalar elenir.
2. **Talep** puanı istasyon veya iskele yakınlığı, nüfus ve ticari faaliyetten (400 m yürüme içindeki mağaza, ofis, restoran, bar, üniversite, okul, hastane) hesaplanır. Kafeler bu hesaba girmez. Ticari faaliyetin kendi içindeki payları:

   | Mağaza | Ofis | Restoran | Bar/pub | Üniversite | Okul | Hastane |
   |---|---|---|---|---|---|---|
   | %30 | %25 | %15 | %10 | %10 | %5 | %5 |

3. Noktalar talebe göre beş gruba ayrılır; grubun ortanca kafe sayısı **beklenen** değerdir.
4. **Açık** = beklenen − mevcut kafe.
5. Talebi en yüksek %40'ta olan ve açığı pozitif noktalar, puana göre sıralanır (%60 talep sırası + %40 açık sırası). Seçilen noktalar arasında en az 400 m bırakılır.

Tüm ağırlık ve eşikler varsayımdır. React arayüzündeki Filtreler sayfasından ulaşımın payı değiştirilebilir.

## Doğrulama

5 dakikalık yürüme, 679 aday nokta.

Talep puanı ile kafe sayısının sıra korelasyonu **0,58**. İlişki orta düzeydedir. Restoran ve barlar çoğu zaman kafelerle aynı sokaklarda bulunduğu için bu sayı, önerilerin isabetli olduğunu göstermez.

| Değişiklik | İlk 10'dan korunan |
|---|---|
| Ulaşım payı 0,25 (varsayılan 0,40) | 8/10 |
| Ulaşım payı 0,55 | 8/10 |

Ulaşım payı ve yürüme mesafesi (300 m, 600 m) değiştirilerek yapılan karşılaştırmada, temel ayar dahil 5 senaryonun en az 4'ünde çıkan bölge sayısı 10 üzerinden 7'dir. 3 bölge yalnızca 2 senaryoda çıkar.

Ayrıca ulaşım payı (%20–60) ve nüfus payı (%10–40) 300 kez rastgele değiştirildiğinde, 7 bölge denemelerin en az %80'inde listede kalır (200 m içindeki karşılığı aynı bölge sayılır). Bunların 5'inde kafe açığı pozitiftir; diğer 2'sinde fark 0 ve −1'dir.

Liste kesin sıralama olarak okunmamalıdır.

## Sınırlılıklar

- Kira, boş dükkân, yaya trafiği ve satış verisi yoktur.
- Nüfus mahalle içinde eşit dağılmış kabul edilir; Kadıköy dışındaki nüfus sayılmaz.
- OpenStreetMap'te eksik veya tekrarlı kayıt olabilir.
- Az kafe, talep fazlası olduğunu kanıtlamaz.

## Analizi yeniden üretme

Aşağıdaki komutlar proje klasöründe, sanal ortam açıkken çalıştırılır:

```powershell
python src\fetch_osm.py
python src\build_scores.py 5
python src\export_web.py
python -m pytest -q
```

OpenStreetMap sürekli güncellendiği için yeniden çekilen veriyle sonuçlar değişebilir.

## Proje yapısı

**Teknolojiler:** Python, GeoPandas, OSMnx, pandas, pydeck, Folium, Streamlit, React, Vite, MapLibre, Tailwind CSS, pytest

```text
app.py               # Streamlit dashboard
web/                 # React arayüzü
src/fetch_osm.py     # OpenStreetMap verisini çeker
src/build_scores.py  # mekânsal analiz, doğrulama, çıktılar
src/scoring.py       # saf hesap fonksiyonları
src/walking.py       # sokak ağında yürüme mesafesi
src/population.py    # mahalle nüfusunu noktalara dağıtır
src/export_web.py    # React arayüzü için JSON üretir
tests/               # birim testleri
data/external/       # mahalle nüfusu
data/results/        # üretilen sonuçlar
```

## Sonraki adımlar

10 ve 15 dakikalık yürüme sonuçları, haritada kendi noktanı seçme, tekrarlı kayıt temizliği, geniş hassasiyet analizi, otobüs durakları.

## Veri

© OpenStreetMap contributors, ODbL lisansı.
