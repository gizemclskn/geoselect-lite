import { useState } from 'react'
import { fmt } from '../../lib/format.js'

const MAX = 3

function Bar({ label, value, max, kind, text }) {
    return (
        <div className={`cmp ${kind}`}>
            <span>
                {label}
                <b>{text}</b>
            </span>
            <i style={{ width: `${Math.max(2, (value / max) * 100)}%` }} />
        </div>
    )
}

export default function CompareTab({ data }) {
    const [chosen, setChosen] = useState(() => data.top.slice(0, 2).map((t) => t.id))
    const picked = data.top.filter((t) => chosen.includes(t.id))
    const maxCafes = Math.max(
        1,
        ...picked.flatMap((t) => [data.cells[t.id].cafes, data.cells[t.id].expected]),
    )

    const toggle = (id) =>
        setChosen((list) => (list.includes(id) ? list.filter((x) => x !== id) : [...list, id]))

    return (
        <>
            <p>En fazla {MAX} bölge seçin.</p>
            <div className="picks" role="group" aria-label="Karşılaştırılacak bölgeler">
                {data.top.map((t) => {
                    const on = chosen.includes(t.id)
                    return (
                        <button
                            key={t.id}
                            type="button"
                            aria-pressed={on}
                            disabled={!on && chosen.length >= MAX}
                            onClick={() => toggle(t.id)}
                        >
                            {t.rank}. {data.cells[t.id].name}
                        </button>
                    )
                })}
            </div>

            {picked.length > 0 && (
                <div className="compare-grid">
                    <div>
                        <h3>Hareketlilik (0–100)</h3>
                        {picked.map((t) => {
                            const c = data.cells[t.id]
                            return (
                                <Bar
                                    key={t.id}
                                    kind="here"
                                    label={`${t.rank}. ${c.name}`}
                                    value={c.demand}
                                    max={100}
                                    text={fmt(c.demand)}
                                />
                            )
                        })}
                    </div>
                    <div>
                        <h3>Kafe sayısı</h3>
                        {picked.map((t) => {
                            const c = data.cells[t.id]
                            return (
                                <div key={t.id} className="pair">
                                    <h4>{t.rank}. {c.name}</h4>
                                    <Bar
                                        kind="here"
                                        label="Bu alanda"
                                        value={c.cafes}
                                        max={maxCafes}
                                        text={fmt(c.cafes)}
                                    />
                                    <Bar
                                        kind="typical"
                                        label="Benzer yerlerde"
                                        value={c.expected}
                                        max={maxCafes}
                                        text={fmt(c.expected)}
                                    />
                                </div>
                            )
                        })}
                    </div>
                </div>
            )}
        </>
    )
}
