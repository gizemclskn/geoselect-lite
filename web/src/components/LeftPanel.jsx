import { fmt } from '../lib/format.js'

const WALK_OPTIONS = [5, 10, 15]

export default function LeftPanel({
    data, selectedId, onSelect, open, minutes, onWalk, pending, walkError,
}) {
    const { top, cells, robustIds, meta, walkOptions } = data
    const hasConsistency = top.some((t) => t.consistency != null)

    return (
        <aside className={`float panel-left${open ? ' is-open' : ''}`}>
            <h2>Öneri listesi</h2>
            <p className="intro">
                Hareketli olup beklenenden az kafesi olan 150 m'lik hücreleri sıralar.
                Bir bölgeye tıklayıp ayrıntıyı görün.
            </p>

            <div className="seg" role="group" aria-label="Yürüme süresi">
                {WALK_OPTIONS.map((m) => {
                    const available = walkOptions.includes(m)
                    return (
                        <button
                            key={m}
                            type="button"
                            aria-pressed={m === (walkError ? meta.minutes : minutes)}
                            disabled={!available}
                            onClick={() => onWalk(m)}
                            title={available ? undefined : 'Bu süre için veri henüz eklenmedi'}
                        >
                            {m} dk
                        </button>
                    )
                })}
            </div>
            <p className="small walknote" role="status" aria-live="polite">
                {pending
                    ? `${minutes} dk sonuçları yükleniyor…`
                    : walkError
                      ? `${minutes} dk sonuçları yüklenemedi, önceki liste gösteriliyor.`
                      : `${meta.radius_m} m yürüme mesafesi`}
            </p>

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