import { DEFAULT_FILTERS } from '../lib/filters.js'
import { fmt } from '../lib/format.js'

// Hareketlilik puanının üç parçası (yüzde). Nüfus payı sabittir.
function shares(transit, populationWeight) {
    const rest = 1 - populationWeight
    return [
        { key: 'transit', label: 'Ulaşım', value: transit * rest },
        { key: 'business', label: 'İş yerleri', value: (100 - transit) * rest },
        { key: 'people', label: 'Nüfus', value: populationWeight * 100 },
    ]
}

export default function FilterPanel({ data, filters, onChange, selectedId, onSelect, onDone }) {
    const { top, cells, settings } = data
    const parts = shares(filters.transit, settings.population_weight)
    const defaults = data.weights[String(DEFAULT_FILTERS.transit)].top.slice(0, filters.count)
    const fresh = top.filter((t) => !defaults.includes(t.id)).length
    const isDefault =
        filters.count === DEFAULT_FILTERS.count && filters.transit === DEFAULT_FILTERS.transit
    const set = (key) => (e) => onChange({ ...filters, [key]: Number(e.target.value) })

    return (
        <aside className="float panel-left is-open filters" aria-label="Filtreler">
            <h2>Filtreler</h2>

            <label className="field">
                <span>
                    Kaç bölge listelensin?
                    <b>{filters.count}</b>
                </span>
                <input type="range" min="5" max="10" value={filters.count} onChange={set('count')} />
                <small>
                    <i>5</i>
                    <i>10</i>
                </small>
            </label>

            <label className="field">
                <span>
                    Ulaşıma yakınlık ne kadar önemli?
                    <b>%{filters.transit}</b>
                </span>
                <input
                    type="range"
                    min="0"
                    max="100"
                    step="10"
                    value={filters.transit}
                    onChange={set('transit')}
                />
                <small>
                    <i>Hiç</i>
                    <i>Çok</i>
                </small>
            </label>

            <p className="small">Bu ayarla hareketlilik puanı şunlardan oluşur:</p>
            <div className="mix" aria-hidden="true">
                {parts.map((p) => (
                    <i key={p.key} className={p.key} style={{ width: `${p.value}%` }} />
                ))}
            </div>
            <ul className="mix-key">
                {parts.map((p) => (
                    <li key={p.key} className={p.key}>
                        {p.label} %{fmt(p.value)}
                    </li>
                ))}
            </ul>

            <div className="listhead">
                <span role="status">
                    {fresh === 0
                        ? 'Varsayılan listeyle aynı bölgeler'
                        : `Varsayılana göre ${fresh} farklı bölge`}
                </span>
                <button
                    type="button"
                    className="linkish"
                    disabled={isDefault}
                    onClick={() => onChange(DEFAULT_FILTERS)}
                >
                    Sıfırla
                </button>
            </div>

            <ul className="list">
                {top.map((t) => (
                    <li key={t.id}>
                        <button
                            type="button"
                            aria-current={t.id === selectedId}
                            onClick={() => onSelect(t.id)}
                        >
                            <span className="num">{t.rank}</span>
                            <span className="nm">
                                <b>Bölge #{t.id}</b>
                                <small>{cells[t.id].name}</small>
                            </span>
                        </button>
                    </li>
                ))}
            </ul>

            <button type="button" className="done" onClick={onDone}>
                Haritaya dön
            </button>
        </aside>
    )
}
