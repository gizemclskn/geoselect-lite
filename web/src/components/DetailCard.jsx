import { useState } from 'react'
import Icon from './Icon.jsx'
import HowCalculated from './HowCalculated.jsx'
import { fmt } from '../lib/format.js'
import { mapsUrl } from '../lib/maps.js'

function Badge({ rank, eligible }) {
    if (rank) return <span className="badge in">Öneri #{rank}</span>
    if (eligible) return <span className="badge cand">Aday bölge</span>
    return <span className="badge out">Öneri dışı</span>
}

function WhyNot({ cell, meta, fullRank, listSize }) {
    const reasons = []
    if (cell.demand < meta.demand_threshold) {
        reasons.push(
            `Hareketlilik düşük (${fmt(cell.demand, 1)}; eşik ${fmt(meta.demand_threshold, 1)}).`,
        )
    }
    if (cell.gap <= 0) reasons.push('Kafe açığı bulunmuyor.')
    if (fullRank) {
        reasons.push(`Sıralamada ${fullRank}. sırada; listede ilk ${listSize} gösteriliyor.`)
    }
    if (!reasons.length) {
        reasons.push('Aday bölge, ancak daha yüksek puanlı bölgeler veya yakınlık kuralı öne geçti.')
    }

    return (
        <div className="why">
            <b>Neden öneri listesinde yok?</b>
            <br />
            {reasons.join(' ')}
        </div>
    )
}

// Streamlit'teki karşılaştırma: bu alandaki kafe ile benzer yerlerdeki ortanca
function Compare({ have, typical }) {
    const scale = Math.max(have, typical, 1)
    const missing = typical - have
    const rows = [
        { key: 'here', label: 'Bu alanda', value: have },
        { key: 'typical', label: 'Benzer hareketlilikteki yerlerde genelde', value: typical },
    ]

    return (
        <div className="compare">
            {rows.map((r) => (
                <div key={r.key} className={`cmp ${r.key}`}>
                    <span>
                        {r.label}
                        <b>{fmt(r.value)} kafe</b>
                    </span>
                    <i style={{ width: `${Math.max(2, (r.value / scale) * 100)}%` }} />
                </div>
            ))}
            <p className="verdict">
                {missing > 0 && (
                    <>
                        Benzer yerlere göre <b>yaklaşık {fmt(missing)} kafe daha az</b> görünüyor.
                    </>
                )}
                {missing < 0 && <>Benzer yerlere göre yaklaşık {fmt(-missing)} kafe daha fazla.</>}
                {missing === 0 && <>Kafe sayısı benzer yerlerle aynı düzeyde.</>}
            </p>
        </div>
    )
}

function Stat({ icon, label, value }) {
    return (
        <div className="stat plain">
            <Icon name={icon} />
            <div>
                <small className="sub">{label}</small>
                <strong>{value}</strong>
            </div>
        </div>
    )
}

// Seçim değişince App tarafında key ile yeniden oluşturulur
// (kaydırma başa döner, mobil sheet kapalı başlar)
export default function DetailCard({
    cell, ranking, fullRank, listSize, meta, cafes, nDraws, onClose,
}) {
    const [expanded, setExpanded] = useState(false) // sadece mobil sheet için
    const band = meta.bands[cell.band]
    const maxMedian = Math.max(...meta.bands.map((b) => b.median))
    const robustPct = Math.round(cell.robustness * 100)

    return (
        <section
            className={`float card ${expanded ? 'expanded' : 'collapsed'}`}
            aria-label={`Bölge #${cell.id} ayrıntısı`}
        >
            <button
                type="button"
                className="sheet-handle"
                aria-expanded={expanded}
                aria-label={expanded ? 'Ayrıntıları daralt' : 'Ayrıntıları genişlet'}
                onClick={() => setExpanded((v) => !v)}
            />

            <div className="top">
                <Badge rank={ranking?.rank} eligible={cell.eligible} />
                <button type="button" className="x" aria-label="Kartı kapat" onClick={onClose}>
                    <Icon name="close" />
                </button>
            </div>

            <h1>{cell.name}</h1>
            <div className="sub">Hücre #{cell.id} · mekânsal analiz sonucu</div>

            {!ranking && (
                <WhyNot cell={cell} meta={meta} fullRank={fullRank} listSize={listSize} />
            )}

            <hr />

            <div className="scorebox">
                <div className="ring" style={{ '--p': cell.score }}>
                    <div>{fmt(cell.score, 1)}</div>
                </div>
                <div>
                    <b>Sıralama puanı</b>
                    <p>Hareketlilik ve kafe açığından hesaplanır. Kazanç tahmini değildir.</p>
                </div>
            </div>

            <Compare have={cell.cafes} typical={Math.round(cell.expected)} />

            <hr />

            <div className="grid2 gap-after">
                <Stat icon="coffee" label="Mevcut kafe" value={`${fmt(cell.cafes)} adet`} />
                <Stat icon="users" label="Nüfus" value={fmt(cell.population)} />
                <Stat icon="shop" label="Mağaza" value={fmt(cell.shops)} />
                <Stat icon="file" label="Ofis" value={fmt(cell.offices)} />
                {cell.restaurants != null && (
                    <Stat icon="shop" label="Restoran" value={fmt(cell.restaurants)} />
                )}
                {cell.bars != null && <Stat icon="shop" label="Bar" value={fmt(cell.bars)} />}
            </div>

            <div className="stat">
                <small>Hareketlilik puanı</small>
                <strong>{fmt(cell.demand)} / 100</strong>
            </div>

            <div className="sec">
                <h4>Hareketlilik grubuna göre kafe sayısı</h4>
                <span>bu hücre: {fmt(cell.cafes)}</span>
            </div>
            <div className="bars">
                {meta.bands.map((b) => (
                    <div key={b.band} className={`col${b.band === cell.band ? ' me' : ''}`}>
                        {fmt(b.median)}
                        <i style={{ height: `${Math.max(4, (b.median / maxMedian) * 70)}px` }} />
                        <em>{b.band}</em>
                    </div>
                ))}
            </div>
            <div className="capt">
                <span>Hareketlilik grubu 0 → 4 · ortanca</span>
                <span>
                    grup {cell.band} çeyrekleri: {fmt(band.q25, 0)} – {fmt(band.q75, 1)}
                </span>
            </div>

            <div className="sec">
                <h4>Sağlamlık</h4>
                <span>%{robustPct}</span>
            </div>
            <div className="meter">
                <i style={{ width: `${robustPct}%` }} />
            </div>
            <p className="small">
                Ağırlıklar {fmt(nDraws)} kez rastgele değiştirildiğinde bu bölgenin öneride kalma
                oranı.
            </p>

            <div className="grid2 gap-before">
                <div className="stat">
                    <small>Raylı · {cell.station}</small>
                    <strong>{fmt(cell.rail_m)} m</strong>
                </div>
                <div className="stat">
                    <small>İskele</small>
                    <strong>{fmt(cell.ferry_m)} m</strong>
                </div>
                {cell.bus_m != null && (
                    <div className="stat">
                        <small>Otobüs durağı</small>
                        <strong>{fmt(cell.bus_m)} m</strong>
                    </div>
                )}
                {cell.bus_trips != null && (
                    <div className="stat">
                        <small>Otobüs seferi (hafta içi)</small>
                        <strong>{fmt(cell.bus_trips)}</strong>
                    </div>
                )}
            </div>

            <a
                className="cta"
                target="_blank"
                rel="noopener noreferrer"
                href={mapsUrl(cell)}
            >
                <Icon name="pin" />
                Google Haritalar'da aç
            </a>

            <HowCalculated cell={cell} meta={meta} cafes={cafes} />
        </section>
    )
}