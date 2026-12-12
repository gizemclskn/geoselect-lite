import { fmt } from '../lib/format.js'
import { distanceM } from '../lib/distance.js'

export default function HowCalculated({ cell, meta, cafes }) {
    const band = meta.bands[cell.band]
    const typical = Math.round(cell.expected)
    const missing = typical - cell.cafes
    const inside = cell.cafe_ids
        .map((id) => ({ ...cafes[id], distance: distanceM(cell, cafes[id]) }))
        .sort((a, b) => a.distance - b.distance)

    return (
        <details>
            <summary>Bu sayılar nasıl hesaplanıyor?</summary>
            <ol>
                <li>
                    Haritada bir nokta alıp {meta.minutes} dk yürüme ({fmt(meta.radius_m)} m) içinde
                    kalan alanı buluyoruz. Bu alanda <b>{fmt(cell.cafes)} kafe</b> var.
                </li>
                <li>
                    Kadıköy'deki noktaları hareketliliğe göre beş gruba ayırıyoruz. Bu bölgenin
                    grubunda <b>{fmt(band.points)} nokta</b> var.
                </li>
                <li>
                    Bu noktaları kafe sayısına göre sıralayınca ortadakinde <b>{fmt(typical)} kafe</b>{' '}
                    çıkıyor (istatistikte buna ortanca denir).
                </li>
                <li>
                    {fmt(typical)} − {fmt(cell.cafes)} = <b>{fmt(missing)}</b>
                </li>
            </ol>
            <p>
                <b>Dikkat:</b> Aynı gruptaki yerler birbirinden çok farklı. Yarısında{' '}
                {fmt(band.q25)} ile {fmt(band.q75)} arasında kafe var. Bu yüzden farkı kesin bir sayı
                olarak değil, kaba bir işaret olarak okuyun.
            </p>
            <p>
                Kafeler OpenStreetMap'ten gelir. Gönüllülerin hazırladığı bu haritada eksik veya
                kapanmış işletmeler olabilir.
            </p>

            {inside.length > 0 && (
                <>
                    <h5>Bu alanda sayılan kafeler (kuş uçuşu uzaklık)</h5>
                    <ul className="cafe-list">
                        {inside.map((c) => (
                            <li key={c.id}>
                                <span>{c.name === 'Kafe' ? 'Adsız kafe' : c.name}</span>
                                <span>{fmt(c.distance)} m</span>
                            </li>
                        ))}
                    </ul>
                </>
            )}
        </details>
    )
}
