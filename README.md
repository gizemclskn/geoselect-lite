# GeoSelect Lite

[![tests](https://github.com/gizemclskn/geoselect-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/gizemclskn/geoselect-lite/actions/workflows/tests.yml)

**Canlı site:** https://gizemclskn.github.io/geoselect-lite/

Kadıköy'de yeni bir kafe için **sahada incelenmesi gereken bölgeleri** seçen bir mekânsal karar destek prototipi.

Soru: *Çevredeki hareketliliğe göre nerede az kafe var?*

Sonuç, yerinde bakılacak bir kısa listedir. Satış, kâr veya müşteri sayısı tahmini yapmaz.

![Harita görünümü: öneri listesi, hareketlilik haritası ve bölge ayrıntısı](docs/screenshots/harita.png)

## İçindekiler

- [Ekran görüntüleri](#ekran-görüntüleri)
- [Kurulum](#kurulum)
- [Yürüme süresine göre sonuçlar](#yürüme-süresine-göre-sonuçlar)
- [Yöntem](#yöntem)
- [Teknik karşılıklar](#teknik-karşılıklar)
- [Sonuçlar](#sonuçlar)
- [Doğrulama](#doğrulama)
- [Sınırlılıklar](#sınırlılıklar)
- [Analizi yeniden üretme](#analizi-yeniden-üretme)
- [Proje yapısı](#proje-yapısı)
- [Veri](#veri)

## Ekran görüntüleri

React arayüzündeki Analiz sayfası (görüntüler önceki modelin sonuçlarını gösterir):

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

Dashboard'un üstünde yürüme mesafesi (5, 10 veya 15 dk), ulaşıma yakınlığın ağırlığı ve liste boyu (5–10) seçilir; sonuçlar `data/results/walk<dk>/` klasörlerinden okunur.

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

Sol paneldeki düğmelerden yürüme süresi (5, 10 veya 15 dakika) seçilir. Her sürenin sonuçları önceden hesaplanıp `web/public/data/walk<dk>/` altına yazılır; tarayıcı yalnızca seçilen süreyi indirir. Sonucu olmayan sürenin düğmesi kapalı kalır.

## Yürüme süresine göre sonuçlar

Analiz üç yürüme süresiyle çalıştırıldı. "Yöntem" bölümü seçilen süreye göre anlatılır; sayısal değerler, "Örnek", "Sonuçlar" ve "Doğrulama" bölümleri ise aksi belirtilmedikçe 5 dk (400 m) sonuçlarıdır.

|                             | 5 dk                 | 10 dk                 | 15 dk                 |
| --------------------------- | -------------------- | --------------------- | --------------------- |
| Mesafe                      | 400 m                | 800 m                 | 1200 m                |
| Aday nokta                  | 679                  | 679                   | 679                   |
| İncelenecek bölge           | 10                   | 10                    | 6                     |
| Talep–kafe sıra korelasyonu | 0,62                 | 0,63                  | 0,66                  |
| Bölgelerdeki kafe sayısı    | 2–12                 | 9–37                  | 20–78                 |
| Beklenen kafe sayısı        | 15                   | 25,5–49               | 63,5–104,5            |
| Sağlam bölge (≥%80)         | 6                    | 5                     | 2                     |
| 5 senaryolu kararlılık      | yapıldı              | yapılmadı             | yapılmadı             |
| Çıktı klasörü               | `data/results/walk5` | `data/results/walk10` | `data/results/walk15` |

İstasyon adına göre Erenköy, Emin Ali Paşa, Göztepe ve Yenisahra üç sürede de listede; Erenköy ve Emin Ali Paşa çevresi üçünde de ilk iki sırada. Feneryolu ve Söğütlüçeşme yalnızca 10 ve 15 dk'da, Bostancı, Acıbadem ve Ayşekadın 5 ve 10 dk'da çıkıyor; Suadiye yalnızca 5 dk'da.

15 dk'da seçim kurallarını sağlayan yalnızca 6 bölge kaldı. Puanlar yalnızca aynı süre içinde karşılaştırılabilir. Rastgele ağırlık denemeleri (sağlamlık) üç sürede de çalışır ve arayüzdeki "Sağlam bölgeler" sekmesine yansır. Ama "5 senaryonun kaçında çıktı" (tutarlılık) bilgisi 10 ve 15 dk için henüz üretilmedi (`--stability`).

## Yöntem

Analiz, "benzer hareketlilikteki yerlerde genelde kaç kafe var, burada kaç tane var?" sorusuna dayanır. Aşağıdaki ağırlık ve eşiklerin tamamı **varsayımdır**; gerçek satış veya yaya verisiyle ayarlanmamıştır.

```text
OpenStreetMap + mahalle nüfusu + İETT sefer verisi
  → aday noktalar → yürüme mesafesiyle sayımlar → talep puanı
  → beklenen kafe ve açık → sıralama → doğrulama
```

### 1. Veri

- **OpenStreetMap:** kafeler, restoranlar, bar ve publar, mağazalar, ofisler, üniversiteler, okullar, hastane ve klinikler, raylı sistem istasyonları, iskeleler, yeşil ve su alanları, mahalle sınırları ve yürüme ağı. Veri, Kadıköy sınırının 1.500 m dışına kadar çekilir; böylece sınıra yakın noktalarda karşı taraftaki yerler de sayılır (15 dk için gereken 1.200 m'yi de karşılar).
- **İETT GTFS (İBB Açık Veri):** otobüs durakları ve hafta içi planlanan seferler. `src/prepare_gtfs.py`, Kadıköy ve çevresindeki her durak ve güzergâh için günlük sefer sayısını `data/external/iett_durak_sefer.csv` dosyasına yazar. Portaldaki `stop_times.csv` 1.048.576 satırda (Excel satır sınırı) kesik olduğu için zip içindeki tam `stop_times.txt` kullanılır.
- **Nüfus:** TÜİK 2025 mahalle nüfusu (haber kaynağından, `data/external/`). Her mahallenin nüfusu, yeşil ve su alanları dışında kalan 50 m aralıklı noktalara eşit dağıtılır.
- Hesaplar metre cinsinden (EPSG:32635) yapılır.

### 2. Aday noktalar

Kadıköy üzerine 150 m aralıklı bir ızgara kurulur. Yeşil ve su alanlarına düşen noktalar ile 150 m çevresinde 3'ten az mağaza, ofis, restoran veya bar olan noktalar elenir. Geriye **679 aday nokta** kalır.

### 3. Yürüme mesafesi

Sayımlar ve uzaklıklar kuş uçuşu değil, sokak ağı üzerinden hesaplanır (en kısa yol). Nokta ve işletmeler ağdaki en yakın düğüme bağlanır, aradaki mesafe yola eklenir. Bir noktanın çevresi seçilen yürüme mesafesi içinde kalan yerlerdir: **400 m** (yaklaşık 5 dakika, varsayılan), **800 m** (10 dakika) veya **1200 m** (15 dakika). Süre ile mesafe arasındaki dönüşüm yaklaşık 80 m/dakika yürüme hızına dayanır.

### 4. Ulaşım puanı (T, 0–100)

```text
raylı/iskele puanı = 100 × max(0, 1 − en yakın istasyon veya iskele (m) / 1000)
otobüs puanı       = 0,5 × ölçekle(log(1 + seçilen yürüme mesafesi içindeki hafta içi sefer))
T                  = max(raylı/iskele puanı, otobüs puanı)
```

Yürüme mesafesi içindeki durakların seferleri toplanır. Aynı güzergâh birkaç durakta geçse de bir kez sayılır; gidiş ve dönüş ayrı güzergâhtır. `ölçekle`, 5. ve 95. yüzdeliğin dışını kırpıp 0–100 aralığına getirir. Otobüs en fazla 50 puan verir; puanlar toplanmaz, büyük olan alınır. Tramvay durakları raylı sistem sayılmaz.

### 5. Ticari faaliyet puanı (H, 0–100)

Seçilen yürüme mesafesi içindeki (5 dk'da 400 m) her işletme türü sayılır:

| Mağaza | Ofis | Restoran | Bar/pub | Üniversite | Okul | Hastane |
|---|---|---|---|---|---|---|
| %30 | %25 | %15 | %10 | %10 | %5 | %5 |

Her sayıya önce `log(1 + sayı)` uygulanır; böylece 100. mağaza, 5. mağaza kadar fark yaratmaz. Sonra 5. ve 95. yüzdelik değerlerin dışı kırpılıp 0–100 aralığına ölçeklenir (veri çok seyrekse en küçük ve en büyük değer kullanılır). H, bu puanların tablodaki paylarla toplamıdır. Kafeler rakip olduğu için hesaba girmez.

### 6. Nüfus puanı (N, 0–100)

Seçilen yürüme mesafesi içinde yaşayan tahmini nüfus, aynı yöntemle 0–100 aralığına ölçeklenir.

### 7. Talep puanı

```text
talep = 0,75 × (0,40 × T + 0,60 × H) + 0,25 × N
```

Sonuçta payı: **%30 ulaşım, %45 ticari faaliyet, %25 nüfus**.

### 8. Beklenen kafe ve açık

Noktalar talep puanına göre beş eşit gruba ayrılır. Her grubun **ortanca** kafe sayısı, o gruptaki noktalar için beklenen değerdir. Ortanca, birkaç çok yoğun noktadan ortalama kadar etkilenmez. Alan büyüdükçe sayımlar da büyüdüğü için gruplar her yürüme süresinde ayrı hesaplanır; aşağıdaki değerler 5 dk içindir.

| Grup (düşükten yükseğe talep, 5 dk) | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Ortanca kafe sayısı | 1 | 2 | 3 | 6 | 15 |

```text
açık = beklenen kafe − seçilen yürüme mesafesi içindeki kafe
```

### 9. Sıralama ve seçim

```text
puan = 60 × (talebin yüzdelik sırası) + 40 × (açığın yüzdelik sırası)
```

Bir nokta, talebi en yüksek %40'ta (5 dk'da 48,3 ve üzeri) ve açığı pozitifse adaydır. Adaylar puana göre seçilir; seçilen bir noktaya, seçilen yürüme mesafesinden (5 dk'da 400 m, 10 dk'da 800 m, 15 dk'da 1200 m) kuş uçuşu yakın olanlar atlanır. En fazla ilk 10 nokta listelenir; geniş alanlarda bu kural daha az bölge bırakır (15 dk'da 6).

### Örnek: 1 numaralı bölge (Erenköy)

| Adım | Değer |
|---|---|
| İstasyona yürüme / 400 m içindeki otobüs seferi | 215 m / 33 |
| T = max(78,5 ; 23,1) | 78,5 |
| H (42 mağaza, 6 ofis, 2 restoran, 3 okul) | 53,9 |
| N (5.498 kişi) | 100 |
| Talep = 0,75 × (0,40 × 78,5 + 0,60 × 53,9) + 0,25 × 100 | 72,8 |
| Beklenen / mevcut kafe | 15 / 2 |
| Açık | 13 |
| Sıralama puanı | 98,7 |

## Teknik karşılıklar

Yukarıdaki adımların yaygın teknik adları ve bu projede nasıl uygulandıkları. Genel çerçeve: **GIS tabanlı çok kriterli konum uygunluk analizi** (multi-criteria site suitability analysis) ve buna bağlı bir **arz-talep açığı analizi** (retail gap analysis).

| Adım | Teknik adı | Bu projede nasıl uygulandı |
|---|---|---|
| Aday noktalar | Düzenli ızgara örnekleme (regular grid / fishnet sampling) | Kadıköy üzerine 150 m aralıklı noktalar üretilir (`make_grid`, `build_scores.py`). Hesaplar metre cinsinden EPSG:32635'te yapılır. |
| Yeşil ve su alanlarını elemek | Dışlama maskesi (exclusion mask, mutlak kısıt) | Yeşil ve su alanlarının birleşimine düşen noktalar silinir. |
| 150 m çevresinde en az 3 işletme | Tampon + mekânsal birleştirme (buffer + spatial join) | Her noktanın etrafına 150 m'lik daire tampon çizilir, işletmeler `sjoin` ile sayılır (`count_within`). |
| Veri çekme alanı | Tampon (buffer) | İlçe sınırı 1.500 m genişletilir; sınıra yakın noktalar karşı taraftaki yerleri de sayabilir (`fetch_osm.py`). |
| Yürüme alanı (400, 800 veya 1200 m) | Ağ tabanlı hizmet alanı (network service area, walkshed) | Noktalar en yakın sokak düğümüne oturtulur (snapping, `cKDTree`). NetworkX ile Dijkstra en kısa yol algoritması seçilen mesafede kesilir. Yürünebilen sokaklar haritada 30 m tamponlanıp çokgene çevrilir (`walking.py`). |
| Alandaki kafe, işletme ve nüfus sayıları | Alan içi toplulaştırma (spatial aggregation) | Yürüme alanında kalan noktalar sayılır; kafeler `cafe_ids` olarak kaydedilir. |
| Mahalle nüfusunu noktalara dağıtmak | Dasimetrik dağıtım (dasymetric mapping) | Mahalle nüfusu, yeşil ve su dışında kalan 50 m aralıklı noktalara eşit bölünür (`population.py`). |
| Ulaşım puanı | Erişilebilirlik analizi (accessibility analysis), uzaklıkla azalma (distance decay) | İstasyon veya iskeleye uzaklık 0 m'de 100, 1000 m'de 0 puan olacak şekilde doğrusal azalır. |
| Raylı ve otobüs puanı | Telafi etmeyen birleştirme (non-compensatory aggregation) | İkisinin toplamı değil `max`'ı alınır; otobüs en fazla 50 puan verir. |
| Seferlerin sayımı | Tekilleştirme (deduplication) | Aynı güzergâh birkaç durakta geçse de bir kez sayılır (`reachable_bus_trips`). |
| `log(1 + sayı)` | Logaritmik dönüşüm | Çarpık dağılımı yumuşatır, 100. mağazanın 5. mağaza kadar fark yaratmamasını sağlar. |
| 5.–95. yüzdelik kırpma ve 0–100 ölçekleme | Kırpmalı min-max ölçekleme (winsorized min-max normalization) | `normalize` fonksiyonu (`scoring.py`). Veri seyrekse kırpmadan en küçük ve en büyük değer kullanılır. |
| Talep puanı | Ağırlıklı doğrusal birleştirme (weighted linear combination, weighted overlay) | `talep = 0,75 × (0,40 × T + 0,60 × H) + 0,25 × N`. Ağırlıklar uzman yargısına dayalı varsayımdır, veriyle ayarlanmamıştır. |
| Beş talep grubu | Beşte birlik dilimleme (quintile binning) | `pd.qcut` ile noktalar talep sırasına göre beş eşit gruba bölünür. |
| Beklenen kafe ve açık | Benzer gruplara göre kıyaslama (peer benchmarking), gözlenen − beklenen artığı (residual / gap analysis) | Her grubun ortanca kafe sayısı beklenen değerdir; açık = beklenen − mevcut kafe. |
| Sıralama puanı | Sıra tabanlı puanlama (percentile-rank scoring) | `60 × talebin yüzdelik sırası + 40 × açığın yüzdelik sırası`. |
| Adaylık şartı | Eşikle eleme (threshold screening) | Talep ilk %40'ta ve açık pozitif olmalı. |
| Öneri listesi | En az mesafe kısıtlı açgözlü seçim (greedy selection with minimum-distance constraint) | Puana göre sıralı adaylar alınır, seçilene yürüme mesafesinden (5 dk'da 400 m) yakın olanlar atlanır (`pick_top`). |
| Ağırlık denemeleri | Monte Carlo duyarlılık analizi (Monte Carlo sensitivity analysis) | Ulaşım ve nüfus payı rastgele seçilen 300 denemede liste yeniden kurulur, bölgenin denemelerin yüzde kaçında çıktığı **sağlamlık** olarak ölçülür (sabit tohum, `sensitivity`). |
| 5 senaryo | Teker teker değiştirme duyarlılığı (one-at-a-time sensitivity) | Her seferinde yalnızca yürüme mesafesi ya da ulaşım payı değiştirilir. |
| Talep ve kafe ilişkisi | Sıra korelasyonu (Spearman rank correlation) | Talep ve kafe sayısının sıraları arasındaki korelasyon hesaplanır. |
| Gruptaki dağılım | Çeyrekler arası aralık (interquartile range, IQR) | Arayüzdeki "yarısında X ile Y arası kafe var" ifadesi grubun 25. ve 75. yüzdeliğidir. |
| Haritadaki "Hareketlilik" katmanı | Koroplet harita (choropleth) | Yürüme alanı çokgenleri talep puanına göre boyanır (MapLibre). Sürekli yoğunluk yüzeyi (ısı haritası) değildir. |
| Arayüzdeki ulaşım payı kaydırıcısı | Önceden hesaplanmış senaryolar (precomputed scenarios) | Her yürüme süresi ve her ulaşım payı (%0–100, 10'ar adım) için sonuçlar Python'da üretilip JSON'a yazılır; tarayıcı yalnızca seçilen senaryoyu gösterir (`export_web.py`). |

**Kullanılmayanlar:** makine öğrenmesi, Huff çekim modeli, kernel density (ısı haritası) ve mekânsal otokorelasyon (Moran's I, Getis-Ord) yoktur. Bu bir tahmin modeli değil, açıklanabilir kurallara dayanan bir karar destek prototipidir.

## Sonuçlar

Varsayılan ayarlarla (5 dk, 400 m) ilk 10 bölge. "Senaryo" ve "sağlamlık" sütunları [Doğrulama](#doğrulama) bölümünde açıklanır.

| Sıra | Bölge (mahalle) | Talep | Kafe (beklenen 15) | Puan | Senaryo (5 üzerinden) | Sağlamlık |
|---|---|---|---|---|---|---|
| 1 | Erenköy | 73 | 2 | 99 | 5 | %100 |
| 2 | Bostancı | 75 | 8 | 97 | 5 | %91 |
| 3 | Bostancı | 71 | 7 | 96 | 4 | %90 |
| 4 | Göztepe | 68 | 6 | 95 | 5 | %99 |
| 5 | Suadiye | 73 | 11 | 94 | 2 | %55 |
| 6 | Acıbadem | 64 | 2 | 94 | 4 | %92 |
| 7 | Sahrayıcedit | 64 | 4 | 93 | 4 | %91 |
| 8 | Sahrayıcedit | 64 | 6 | 92 | 2 | %64 |
| 9 | Kozyatağı | 63 | 6 | 91 | 2 | %42 |
| 10 | 19 Mayıs | 68 | 12 | 91 | 2 | %25 |

## Doğrulama

Gerçek satış verisi olmadığı için önerilerin **doğruluğu** ölçülemez. Aşağıdaki kontroller yalnızca sonuçların varsayımlara ne kadar bağlı olduğunu gösterir. Bu bölümdeki sayılar 5 dk (400 m) analizine aittir. 10 ve 15 dk için talep–kafe korelasyonu ve sağlam bölge sayısı [yukarıdaki tabloda](#yürüme-süresine-göre-sonuçlar); 5 senaryolu kararlılık testi yalnızca 5 dk'da yapıldı.

### Talep ile kafe sayısı ilişkisi

679 noktada talep puanı ile kafe sayısının sıra (Spearman) korelasyonu **0,62**. İlişki orta düzeydedir. Restoran ve barlar çoğu zaman kafelerle aynı sokaklarda bulunduğu için bu sayı, önerilerin isabetli olduğunu göstermez.

### Tek ayar değiştirme (5 senaryo)

Her seferinde bir ayar değiştirilir. Temel listedeki bir bölgenin 200 m yakınında yeni listede de bölge varsa "korundu" sayılır.

| Değişiklik | İlk 10'dan korunan |
|---|---|
| Yürüme 300 m | 4/10 |
| Yürüme 600 m | 5/10 |
| Ulaşım payı 0,25 (varsayılan 0,40) | 9/10 |
| Ulaşım payı 0,55 | 7/10 |

Temel ayar dahil 5 senaryonun en az 4'ünde çıkan bölge sayısı 10 üzerinden **6**'dır. Liste en çok **yürüme mesafesine** duyarlıdır.

### Rastgele ağırlık denemeleri (sağlamlık)

Ulaşım payı %20–60, nüfus payı %10–40 arasında rastgele seçilerek 300 deneme yapılır (sabit tohum, aynı veri aynı sonucu verir). **Sağlamlık**, bir bölgenin (200 m içindeki karşılığıyla) denemelerin yüzde kaçında ilk 10'a girdiğidir. En az %80 olan **6 bölge** vardır:

| Bölge | Sağlamlık | Kafe / beklenen |
|---|---|---|
| Erenköy (#284) | %100 | 2 / 15 |
| Göztepe (#404) | %100 | 6 / 15 |
| Kozyatağı (#69) | %93 | 6 / 15 |
| Acıbadem (#647) | %92 | 2 / 15 |
| Bostancı (#9) | %91 | 5 / 15 |
| Sahrayıcedit (#382) | %91 | 4 / 15 |

Yalnızca kafe açığı pozitif olan noktalar sağlam bölge sayılır. Bu test yürüme mesafesini, işletme türü paylarını ve otobüs varsayımını değiştirmez. Liste kesin sıralama olarak okunmamalıdır.

### Otobüs varsayımı

Otobüsün en fazla 50 puan vermesi varsayımdır. Bu üst sınır 0–100 arasında değiştirilerek denendiğinde:

| En fazla puan | İlk 10'dan korunan | Korelasyon | Sağlam bölge |
|---|---|---|---|
| 0 (otobüs sayılmaz) | 7/10 | 0,58 | 7 |
| 25 | 7/10 | 0,60 | 7 |
| 50 (varsayılan) | 10/10 | 0,62 | 6 |
| 75 | 7/10 | 0,60 | 8 |
| 100 | 5/10 | 0,55 | 5 |

Otobüs ağırlığı listeyi belirgin biçimde etkiler; 50 puanlık sınır sonuçlar okunurken akılda tutulmalıdır. 50 puandaki korelasyon denenen değerlerin en yükseğidir, ancak farklar küçüktür ve bu, değerin doğru olduğunu kanıtlamaz. Tablo için: `python src/bus_check.py`.

## Sınırlılıklar

- Kira, boş dükkân, yaya trafiği ve satış verisi yoktur.
- Nüfus mahalle içinde eşit dağılmış kabul edilir; Kadıköy dışındaki nüfus sayılmaz.
- Seferler planlanan tarifedir; gecikme, iptal, yolcu sayısı ve araç kapasitesi bilinmez.
- Yalnızca hafta içi İETT seferleri sayılır. Hafta sonu ve minibüs/dolmuş yoktur.
- Metrobüs de otobüs sayılır, yani en fazla 50 puan verir.
- Sefer verisi indirildiği tarihteki tarifeyi yansıtır; tarife değişirse sonuçlar da değişebilir.
- Otobüsün en fazla 50 puan vermesi bir varsayımdır.
- OpenStreetMap'te eksik veya tekrarlı kayıt olabilir.
- Sonuçlar yürüme mesafesi seçimine çok duyarlıdır; 5, 10 ve 15 dk listeleri birbirinden belirgin biçimde farklıdır.
- 10 ve 15 dk için 5 senaryolu kararlılık testi yoktur (arayüzdeki "Tutarlılık" sütunu yalnızca 5 dk'da dolu). 15 dk'da seçim kuralları yalnızca 6, sağlamlık süzgeci 2 bölge bırakır.
- Az kafe, talep fazlası olduğunu kanıtlamaz.

## Analizi yeniden üretme

Aşağıdaki komutlar proje klasöründe, sanal ortam açıkken çalıştırılır:

```powershell
python src\fetch_osm.py
python src\prepare_gtfs.py     # isteğe bağlı: sefer tablosu depoda hazır
python src\build_scores.py 5      # 5 dk, kararlılık senaryolarıyla
python src\build_scores.py 10 15   # geniş alanlar; 5 dakikadan belirgin uzun sürer
python src\export_web.py
python -m pytest -q
```

`build_scores.py` argümansız çalışırsa üç süreyi de hesaplar. Tek bir OpenStreetMap katmanını yenilemek için katman adı verilebilir (`python src\fetch_osm.py bars`). Ham veri `data/raw/` altına iner ve depoya girmez.

OpenStreetMap sürekli güncellendiği için yeniden çekilen veriyle sonuçlar değişebilir.

## Proje yapısı

**Teknolojiler:** Python, GeoPandas, OSMnx, pandas, pydeck, Folium, Streamlit, React, Vite, MapLibre, Tailwind CSS, pytest

```text
app.py               # Streamlit dashboard
web/                 # React arayüzü
src/fetch_osm.py     # OpenStreetMap verisini çeker
src/prepare_gtfs.py  # İETT GTFS'ten durak/sefer tablosu
src/build_scores.py  # mekânsal analiz, doğrulama, çıktılar
src/scoring.py       # saf hesap fonksiyonları
src/walking.py       # sokak ağında yürüme mesafesi
src/population.py    # mahalle nüfusunu noktalara dağıtır
src/export_web.py    # React arayüzü için JSON üretir
src/bus_check.py     # otobüs varsayımı denemesi
tests/               # birim testleri
docs/screenshots/    # README görselleri
.github/workflows/   # testler ve GitHub Pages yayını
data/external/       # mahalle nüfusu, İETT durak/sefer tablosu
data/results/        # üretilen sonuçlar (walk5, walk10, walk15)
```

## Veri

- © OpenStreetMap contributors, ODbL lisansı.
- [İETT GTFS verisi](https://data.ibb.gov.tr/dataset/iett-gtfs-verisi), İstanbul Büyükşehir Belediyesi Açık Veri Lisansı.
