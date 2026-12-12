import { fmt } from '../../lib/format.js'
import { mapsUrl } from '../../lib/maps.js'

// Tüm liste ve Sağlam bölgeler tablolarının ortak sütunları (satır = hücre)
export function areaColumn(onShow) {
    return {
        key: 'name',
        label: 'Bölge',
        value: (r) => r.name,
        render: (r) => (
            <button type="button" className="linkish" onClick={() => onShow(r.id)}>
                {r.name} <small>#{r.id}</small>
            </button>
        ),
    }
}

export const demandColumn = {
    key: 'demand',
    label: 'Hareketlilik',
    num: true,
    value: (r) => r.demand,
    render: (r) => (
        <span className="inline-bar">
            <span>
                <i style={{ width: `${r.demand}%` }} />
            </span>
            {fmt(r.demand)}
        </span>
    ),
}

export const cafeColumns = [
    { key: 'cafes', label: 'Alandaki kafe', num: true, value: (r) => r.cafes },
    {
        key: 'expected',
        label: 'Benzer yerlerde',
        num: true,
        value: (r) => r.expected,
        render: (r) => fmt(r.expected),
    },
    { key: 'gap', label: 'Fark', num: true, value: (r) => r.gap, render: (r) => fmt(r.gap) },
]

export const mapsColumn = {
    key: 'maps',
    label: 'Harita',
    value: (r) => r.id,
    render: (r) => (
        <a href={mapsUrl(r)} target="_blank" rel="noopener noreferrer">
            Aç
        </a>
    ),
}
