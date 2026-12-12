import DataTable from './DataTable.jsx'
import { areaColumn, cafeColumns, demandColumn, mapsColumn } from './columns.jsx'
import { toCsv, downloadText } from '../../lib/csv.js'
import { fmt } from '../../lib/format.js'

const pct = (x) => `%${fmt(x * 100)}`

export default function RobustTab({ data, onShow }) {
    const { settings, nDraws, robustFallback } = data
    const rows = data.robustIds.map((id) => data.cells[id])
    const [tLow, tHigh] = settings.transit_range
    const [pLow, pHigh] = settings.population_range

    const columns = [
        areaColumn(onShow),
        {
            key: 'robustness',
            label: 'Sağlamlık (%)',
            num: true,
            value: (r) => r.robustness,
            render: (r) => fmt(r.robustness * 100),
        },
        demandColumn,
        ...cafeColumns,
        mapsColumn,
    ]

    const exportCsv = () => {
        const head = [
            'hucre', 'semt', 'enlem', 'boylam', 'saglamlik',
            'hareketlilik', 'mevcut_kafe', 'beklenen_kafe', 'kafe_acigi',
        ]
        const body = rows.map((c) => [
            c.id, c.name, c.lat, c.lon, c.robustness,
            c.demand, c.cafes, c.expected, c.gap,
        ])
        downloadText('saglam_bolgeler.csv', toCsv(head, body))
    }

    return (
        <>
            <p>
                Ulaşım payını {pct(tLow)}-{pct(tHigh)} ve nüfus payını {pct(pLow)}-{pct(pHigh)}{' '}
                arasında <b>{fmt(nDraws)} kez rastgele değiştirdik</b> ve her seferinde ilk 10
                bölgeyi yeniden seçtik. <b>Sağlamlık</b>, bir bölgenin (200 m içindeki bir
                karşılığıyla) denemelerin yüzde kaçında listeye girdiğidir. Yüksek olması, ağırlık
                tercihine fazla bağlı olmadığını gösterir; kafe için iyi bir yer olduğunu
                kanıtlamaz.
            </p>
            <p className={`note${robustFallback ? ' warn' : ''}`}>
                {robustFallback
                    ? `Denemelerin en az ${pct(settings.robust_share)}'inde çıkan bölge yok. En sık çıkan beş bölge aşağıda; bunları kesin sıralama olarak okumayın.`
                    : `${rows.length} bölge denemelerin en az ${pct(settings.robust_share)}'inde listede kaldı.`}
            </p>
            <DataTable columns={columns} rows={rows} />
            <button type="button" className="btn" onClick={exportCsv}>
                Sağlam bölgeleri CSV indir
            </button>
            <p className="small">
                Yalnızca ulaşım ve nüfus payları değiştirildi. İş yeri türlerinin payları ve sayım
                alanı sabit tutuldu.
            </p>
        </>
    )
}
