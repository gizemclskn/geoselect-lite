import { fmt } from '../../lib/format.js'

export default function MethodTab({ data }) {
    const { meta, settings } = data

    return (
        <>
            <ul className="method">
                <li>
                    <b>Hareketlilik:</b> %{fmt(settings.population_weight * 100)} nüfus; kalanı
                    ulaşım ve iş yerleri (bu kalanın %{fmt(data.transit)} kadarı ulaşım; Filtreler'den
                    değişir). Ulaşım istasyon veya iskeleye yakınlıktan{data.cells[0].bus_trips != null && ' ve otobüs sefer sayısından'},
                    iş yerleri{' '}
                    {meta.minutes} dk yürüme ({fmt(meta.radius_m)} m) içindeki mağaza, ofis, restoran, bar,
                    üniversite, okul ve hastanelerden hesaplanır. Gerçek yaya sayımı değildir.
                </li>
                <li>
                    <b>Ne kadar güvenilir?</b> {fmt(meta.cell_count)} noktada hareketlilik ile kafe
                    sayısı arasındaki ilişki orta düzeyde (sıra korelasyonu{' '}
                    {fmt(meta.correlation, 2)}).
                </li>
                <li>
                    <b>Nüfus:</b> TÜİK 2025 mahalle nüfusu (haber kaynağından), mahalle içine eşit
                    dağıtılır. Kadıköy dışındaki komşular sayılmaz.
                </li>
                <li>
                    <b>Otobüs:</b> İETT'nin planlanan hafta içi seferleri sayılır; ulaşım puanında
                    en fazla 50 puan verir. Metrobüs de otobüs sayılır. Gecikme, iptal, yolcu
                    sayısı ve araç kapasitesi bilinmez.
                </li>
                <li>
                    <b>Hesaba katılmayanlar:</b> kira, boş dükkân, yaya trafiği, satış, hafta sonu
                    seferleri ve minibüs/dolmuş.
                </li>
                <li>Her bölgeyi karar vermeden önce yerinde kontrol edin.</li>
            </ul>
            <p className="small">Veri: © OpenStreetMap contributors (ODbL), İETT GTFS (İBB Açık Veri Lisansı). Altlık harita: © CARTO.</p>
        </>
    )
}
