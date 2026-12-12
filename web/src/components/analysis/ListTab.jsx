import DataTable from './DataTable.jsx'
import { areaColumn, cafeColumns, demandColumn, mapsColumn } from './columns.jsx'
import { top10Csv, downloadText } from '../../lib/csv.js'
import { fmt } from '../../lib/format.js'

export default function ListTab({ data, onShow }) {
    const rows = data.top.map((t) => ({
        ...data.cells[t.id],
        rank: t.rank,
        consistency: t.consistency,
    }))

    const columns = [
        { key: 'rank', label: 'Sıra', num: true, value: (r) => r.rank },
        areaColumn(onShow),
        demandColumn,
        ...cafeColumns,
        {
            key: 'score',
            label: 'Sıralama puanı',
            num: true,
            value: (r) => r.score,
            render: (r) => fmt(r.score),
        },
        {
            key: 'consistency',
            label: '5 denemede kaç kez',
            num: true,
            value: (r) => r.consistency ?? 0,
            render: (r) => r.consistency ?? '–',
        },
        {
            key: 'robustness',
            label: `Sağlamlık (%), ${fmt(data.nDraws)} deneme`,
            num: true,
            value: (r) => r.robustness,
            render: (r) => fmt(r.robustness * 100),
        },
        mapsColumn,
    ]

    return (
        <>
            <DataTable columns={columns} rows={rows} />
            <button
                type="button"
                className="btn"
                onClick={() => downloadText(`geoselect_ilk${data.top.length}.csv`, top10Csv(data))}
            >
                Listeyi CSV indir
            </button>
        </>
    )
}
