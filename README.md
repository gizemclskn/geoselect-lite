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
- [Sonuçlar](#sonuçlar)
- [Doğrulama](#doğrulama)
- [Sınırlılıklar](#sınırlılıklar)
- [Analizi yeniden üretme](#analizi-yeniden-üretme)
- [Proje yapısı](#proje-yapısı)
- [Sonraki adımlar](#sonraki-adımlar)

## Ekran görüntüleri

React arayüzündeki Analiz sayfası (görüntüler otobüs durakları eklenmeden önceki sonuçları gösterir):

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

Harita, öneri listesi, bölge ayrıntısı, analiz sayfası ve filtreler (liste boyu, ulaşıma yakınlığın ağırlığı). Haritada herhangi bir aday hücreye tıklayarak o noktanın ayrıntısını da inceleyebilirsiniz. Sunucu gerektirmez; `web/public/data/` içindeki hazır JSON dosyalarını okur.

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

Analiz, "benzer hareketlilikteki yerlerde genelde kaç kafe var, burada kaç tane var?" sorusuna dayanır. Aşağıdaki ağırlık ve eşiklerin tamamı **varsayımdır**; gerçek satış veya yaya verisiyle ayarlanmamıştır.

```text
OpenStreetMap + mahalle nüfusu
  → aday noktalar → yürüme mesafesiyle sayımlar → talep puanı
  → beklenen kafe ve açık → sıralama → doğrulama
```

### 1. Veri

- **OpenStreetMap:** kafeler, restoranlar, bar ve publar, mağazalar, ofisler, üniversiteler, okullar, hastane ve klinikler, raylı sistem istasyonları, iskeleler, otobüs durakları, yeşil ve su alanları, mahalle sınırları ve yürüme ağı. Veri, Kadıköy sınırının 1.500 m dışına kadar çekilir; böylece sınıra yakın noktalarda karşı taraftaki yerler de sayılır.
- **Nüfus:** TÜİK 2025 mahalle nüfusu (haber kaynağından, `data/external/`). Her mahallenin nüfusu, yeşil ve su alanları dışında kalan 50 m aralıklı noktalara eşit dağıtılır.
- Hesaplar metre cinsinden (EPSG:32635) yapılır.

### 2. Aday noktalar

Kadıköy üzerine 150 m aralıklı bir ızgara kurulur. Yeşil ve su alanlarına düşen noktalar ile 150 m çevresinde 3'ten az mağaza, ofis, restoran veya bar olan noktalar elenir. Geriye **679 aday nokta** kalır.

### 3. Yürüme mesafesi

Sayımlar ve uzaklıklar kuş uçuşu değil, sokak ağı üzerinden hesaplanır (en kısa yol). Nokta ve işletmeler ağdaki en yakın düğüme bağlanır, aradaki mesafe yola eklenir. Bir noktanın çevresi **400 m yürüme** (yaklaşık 5 dakika) içinde kalan yerlerdir.

### 4. Ulaşım puanı (T, 0–100)

```text
raylı/iskele puanı = 100 × max(0, 1 − en yakın istasyon veya iskele (m) / 1000)
otobüs puanı       =  50 × max(0, 1 − en yakın otobüs durağı (m) / 400)
T                  = max(raylı/iskele puanı, otobüs puanı)
```

Otobüs durakları sık olduğu için en fazla 50 puan verir ve etkisi 400 m'de biter. Puanlar toplanmaz, büyük olan alınır. Tramvay durakları raylı sistem sayılmaz.

### 5. Ticari faaliyet puanı (H, 0–100)

400 m içindeki her işletme türü sayılır:

| Mağaza | Ofis | Restoran | Bar/pub | Üniversite | Okul | Hastane |
|---|---|---|---|---|---|---|
| %30 | %25 | %15 | %10 | %10 | %5 | %5 |

Her sayıya önce `log(1 + sayı)` uygulanır; böylece 100. mağaza, 5. mağaza kadar fark yaratmaz. Sonra 5. ve 95. yüzdelik değerlerin dışı kırpılıp 0–100 aralığına ölçeklenir (veri çok seyrekse en küçük ve en büyük değer kullanılır). H, bu puanların tablodaki paylarla toplamıdır. Kafeler rakip olduğu için hesaba girmez.

### 6. Nüfus puanı (N, 0–100)

400 m yürüme içinde yaşayan tahmini nüfus, aynı yöntemle 0–100 aralığına ölçeklenir.

### 7. Talep puanı

```text
talep = 0,75 × (0,40 × T + 0,60 × H) + 0,25 × N
```

Sonuçta payı: **%30 ulaşım, %45 ticari faaliyet, %25 nüfus**.

### 8. Beklenen kafe ve açık

Noktalar talep puanına göre beş eşit gruba ayrılır. Her grubun **ortanca** kafe sayısı, o gruptaki noktalar için beklenen değerdir. Ortanca, birkaç çok yoğun noktadan ortalama kadar etkilenmez.

| Grup (düşükten yükseğe talep) | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Ortanca kafe sayısı | 1 | 2 | 3 | 6 | 13,5 |

```text
açık = beklenen kafe − 400 m içindeki kafe
```

### 9. Sıralama ve seçim

```text
puan = 60 × (talebin yüzdelik sırası) + 40 × (açığın yüzdelik sırası)
```

Bir nokta, talebi en yüksek %40'ta (46,7 ve üzeri) ve açığı pozitifse adaydır. Adaylar puana göre seçilir; seçilen bir noktaya 400 m'den (kuş uçuşu) yakın olanlar atlanır. İlk 10 nokta listelenir.

### Örnek: 1 numaralı bölge (Erenköy)

| Adım | Değer |
|---|---|
| İstasyona / otobüs durağına yürüme | 215 m / 257 m |
| T = max(78,5 ; 17,9) | 78,5 |
| H (42 mağaza, 6 ofis, 2 restoran, 3 okul) | 53,9 |
| N (5.498 kişi) | 100 |
| Talep = 0,75 × (0,40 × 78,5 + 0,60 × 53,9) + 0,25 × 100 | 72,8 |
| Beklenen / mevcut kafe | 13,5 / 2 |
| Açık | 11,5 |
| Sıralama puanı | 98,6 |

## Sonuçlar

Varsayılan ayarlarla ilk 10 bölge. "Senaryo" ve "sağlamlık" sütunları [Doğrulama](#doğrulama) bölümünde açıklanır.

| Sıra | Bölge | Talep | Kafe (beklenen 13,5) | Puan | Senaryo (5 üzerinden) | Sağlamlık |
|---|---|---|---|---|---|---|
| 1 | Erenköy | 73 | 2 | 99 | 5 | %100 |
| 2 | Bostancı | 75 | 8 | 96 | 5 | %92 |
| 3 | Bostancı | 71 | 7 | 96 | 4 | %90 |
| 4 | Erenköy | 64 | 4 | 94 | 4 | %90 |
| 5 | Acıbadem | 64 | 2 | 94 | 4 | %95 |
| 6 | Suadiye | 73 | 11 | 92 | 2 | %48 |
| 7 | Göztepe | 64 | 6 | 92 | 3 | %65 |
| 8 | Kozyatağı | 63 | 6 | 92 | 1 | %53 |
| 9 | Kozyatağı | 61 | 1 | 91 | 3 | %55 |
| 10 | Fenerbahçe | 62 | 5 | 91 | 2 | %42 |

## Doğrulama

Gerçek satış verisi olmadığı için önerilerin **doğruluğu** ölçülemez. Aşağıdaki kontroller yalnızca sonuçların varsayımlara ne kadar bağlı olduğunu gösterir.

### Talep ile kafe sayısı ilişkisi

679 noktada talep puanı ile kafe sayısının sıra (Spearman) korelasyonu **0,60**. İlişki orta düzeydedir. Restoran ve barlar çoğu zaman kafelerle aynı sokaklarda bulunduğu için bu sayı, önerilerin isabetli olduğunu göstermez.

### Tek ayar değiştirme (5 senaryo)

Her seferinde bir ayar değiştirilir. Temel listedeki bir bölgenin 200 m yakınında yeni listede de bölge varsa "korundu" sayılır.

| Değişiklik | İlk 10'dan korunan |
|---|---|
| Yürüme 300 m | 3/10 |
| Yürüme 600 m | 5/10 |
| Ulaşım payı 0,25 (varsayılan 0,40) | 9/10 |
| Ulaşım payı 0,55 | 6/10 |

Temel ayar dahil 5 senaryonun en az 4'ünde çıkan bölge sayısı 10 üzerinden **5**'tir. Liste en çok **yürüme mesafesine** duyarlıdır.

### Rastgele ağırlık denemeleri (sağlamlık)

Ulaşım payı %20–60, nüfus payı %10–40 arasında rastgele seçilerek 300 deneme yapılır (sabit tohum, aynı veri aynı sonucu verir). **Sağlamlık**, bir bölgenin (200 m içindeki karşılığıyla) denemelerin yüzde kaçında ilk 10'a girdiğidir. En az %80 olan **6 bölge** vardır:

| Bölge | Sağlamlık | Kafe / beklenen |
|---|---|---|
| Erenköy (#284) | %100 | 2 / 13,5 |
| Göztepe (#404) | %96 | 6 / 13,5 |
| Acıbadem (#647) | %95 | 2 / 13,5 |
| Kozyatağı (#69) | %94 | 6 / 13,5 |
| Erenköy (#339) | %90 | 4 / 13,5 |
| Bostancı (#3) | %90 | 7 / 13,5 |

Yalnızca kafe açığı pozitif olan noktalar sağlam bölge sayılır. Bu test yürüme mesafesini, işletme türü paylarını ve otobüs varsayımını değiştirmez. Liste kesin sıralama olarak okunmamalıdır.

### Otobüs varsayımı

Otobüs durağının en fazla 50 puan vermesi ve 400 m'de etkisinin bitmesi varsayımdır. En yüksek puan (25–100) ve mesafe (200–600 m) değiştirilerek denendiğinde:

| En fazla puan | İlk 10'dan korunan |
|---|---|
| Otobüs hiç sayılmazsa | 8/10 |
| 25 | 8/10 |
| 50 (varsayılan) | 9–10/10 |
| 75 | 8/10 |
| 100 | 7–8/10 |

Liste bu varsayıma, yürüme mesafesine göre çok daha az duyarlıdır. Ayrıntılı tablo için: `python src/bus_check.py`.

## Sınırlılıklar

- Kira, boş dükkân, yaya trafiği ve satış verisi yoktur.
- Nüfus mahalle içinde eşit dağılmış kabul edilir; Kadıköy dışındaki nüfus sayılmaz.
- Otobüs durağının varlığı sayılır; hat ve sefer sıklığı bilinmez.
- OpenStreetMap'te eksik veya tekrarlı kayıt olabilir.
- Sonuçlar yürüme mesafesi seçimine çok duyarlıdır.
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
src/bus_check.py     # otobüs varsayımı denemesi
tests/               # birim testleri
data/external/       # mahalle nüfusu
data/results/        # üretilen sonuçlar
```

## Sonraki adımlar

- 10 ve 15 dakikalık yürüme sonuçlarını üretip React arayüzüne eklemek (analiz kodu ve Streamlit bunu destekliyor).
- OpenStreetMap'teki tekrarlı kayıtları temizlemek.
- Rastgele denemelere yürüme mesafesini ve işletme türü paylarını katmak.
- Otobüs hat ve sefer sıklığını ulaşım puanına eklemek.

## Veri

© OpenStreetMap contributors, ODbL lisansı.
