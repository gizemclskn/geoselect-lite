import { fmt } from '../lib/format.js'

const WALK_OPTIONS = [5, 10, 15]
const ACTIVE_WALK = 5 // şimdilik sadece 5 dk verisi var

export default function LeftPanel({ data, selectedId, onSelect, open }) {
    const { top, cells, robustIds, meta } = data
    const hasConsistency = top.some((t) => t.consistency != null)

    return (
        <aside className={`float panel-left${open ? ' is-open' : ''}`}>
            <h2>Öneri listesi</h2>
            <p className="intro">
                Hareketli olup beklenenden az kafesi olan 150 m'lik hücreleri sıralar.
                Bir bölgeye tıklayıp ayrıntıyı görün.
            </p>

            <div className="seg" role="group" aria-label="Yürüme süresi">
                {WALK_OPTIONS.map((m) => (
                    <button
                        key={m}
                        type="button"
                        aria-pressed={m === ACTIVE_WALK}
                        disabled={m !== ACTIVE_WALK}
                        title={m !== ACTIVE_WALK ? 'Bu süre için veri henüz eklenmedi' : undefined}
                    >
                        {m} dk
                    </button>
                ))}
            </div>
            <p className="small walknote">{meta.radius_m} m yürüme mesafesi</p>

            <div className="listhead">
                <span>İlk {top.length} bölge</span>
                {hasConsistency && <span>Tutarlılık</span>}
            </div>

            <ul className="list">
                {top.map((t) => {
                    const c = cells[t.id]
                    const robust = robustIds.includes(t.id)
                    return (
                        <li key={t.id}>
                            <button
                                type="button"
                                onClick={() => onSelect(t.id)}
                                aria-current={t.id === selectedId}
                            >
                                <span className="num">{t.rank}</span>
                                <span className="nm">
                                    <b>Bölge #{t.id}</b>
                                    {robust && <span className="tag">Sağlam</span>}
                                    <small>
                                        {c.name} · Skor {fmt(c.score)}
                                    </small>
                                </span>
                                {t.consistency != null && (
                                    <span
                                        className="rating"
                                        role="img"
                                        aria-label={`Tutarlılık ${t.consistency} / 5`}
                                    >
                                        {[1, 2, 3, 4, 5].map((i) => (
                                            <i key={i} className={i <= t.consistency ? '' : 'off'} />
                                        ))}
                                    </span>
                                )}
                            </button>
                        </li>
                    )
                })}
            </ul>
        </aside>
    )
}