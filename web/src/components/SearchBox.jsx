import { useMemo, useState } from 'react'
import Icon from './Icon.jsx'
import { fold } from '../lib/text.js'

const LIST_ID = 'search-list'
const MAX_RESULTS = 6

// Mahalle dizini: her mahalle için seçilecek hücre
function buildHoods(data) {
    const rank = new Map(data.top.map((t) => [t.id, t.rank]))
    const hoods = new Map()
    for (const c of data.cells) {
        let h = hoods.get(c.name)
        if (!h) {
            h = { name: c.name, key: fold(c.name), count: 0, best: c }
            hoods.set(c.name, h)
        }
        h.count += 1
        // Öneri listesindeki en iyi sıra, yoksa en yüksek puan
        const a = rank.get(c.id) ?? Infinity
        const b = rank.get(h.best.id) ?? Infinity
        if (a < b || (a === b && c.score > h.best.score)) h.best = c
    }
    return [...hoods.values()].sort((x, y) => x.name.localeCompare(y.name, 'tr'))
}

function search(query, data, hoods) {
    const q = fold(query.trim())
    if (!q) return []

    const results = []

    // "284", "#284", "bölge 284", "hücre 284"
    const num = q.replace(/^(bolge|hucre)\s*/, '').replace(/^#/, '')
    if (/^\d+$/.test(num) && Number(num) < data.cells.length) {
        const c = data.cells[Number(num)]
        results.push({
            key: `cell-${c.id}`,
            id: c.id,
            label: `Bölge #${c.id}`,
            sub: c.name,
            icon: 'pin',
        })
    }

    const starts = hoods.filter((h) => h.key.startsWith(q))
    const contains = hoods.filter((h) => !h.key.startsWith(q) && h.key.includes(q))
    for (const h of [...starts, ...contains]) {
        results.push({
            key: `hood-${h.name}`,
            id: h.best.id,
            label: h.name,
            sub: `${h.count} hücre · en iyi bölge #${h.best.id}`,
            icon: 'map',
        })
    }
    return results.slice(0, MAX_RESULTS)
}

export default function SearchBox({ data, onPick }) {
    const [query, setQuery] = useState('')
    const [open, setOpen] = useState(false)
    const [active, setActive] = useState(0)

    const hoods = useMemo(() => (data ? buildHoods(data) : []), [data])
    const results = data ? search(query, data, hoods) : []
    const showList = open && query.trim() !== ''

    const pick = (item) => {
        if (!item) return
        onPick(item.id)
        setQuery('')
        setOpen(false)
    }

    const onKeyDown = (e) => {
        if (e.key === 'ArrowDown') {
            e.preventDefault()
            setOpen(true)
            setActive((i) => (results.length ? (i + 1) % results.length : 0))
        } else if (e.key === 'ArrowUp') {
            e.preventDefault()
            setActive((i) => (results.length ? (i - 1 + results.length) % results.length : 0))
        } else if (e.key === 'Enter') {
            e.preventDefault()
            pick(results[active])
        } else if (e.key === 'Escape') {
            if (query) setQuery('')
            setOpen(false)
        }
    }

    return (
        <div className="search-wrap">
            <label className="search">
                <Icon name="search" />
                <input
                    role="combobox"
                    aria-label="Mahalle veya bölge ara"
                    aria-expanded={showList}
                    aria-controls={LIST_ID}
                    aria-autocomplete="list"
                    aria-activedescendant={showList && results[active] ? `sr-${active}` : undefined}
                    placeholder={data ? 'Mahalle veya bölge no ara…' : 'Veriler yükleniyor…'}
                    disabled={!data}
                    value={query}
                    onChange={(e) => {
                        setQuery(e.target.value)
                        setActive(0)
                        setOpen(true)
                    }}
                    onFocus={() => setOpen(true)}
                    onBlur={() => setOpen(false)}
                    onKeyDown={onKeyDown}
                />
            </label>

            {showList && (
                <ul
                    id={LIST_ID}
                    className="search-list"
                    role="listbox"
                    // tıklama input'un blur'ünden önce gelsin
                    onMouseDown={(e) => e.preventDefault()}
                >
                    {results.length === 0 && <li className="empty">Sonuç bulunamadı</li>}
                    {results.map((r, i) => (
                        <li
                            key={r.key}
                            id={`sr-${i}`}
                            role="option"
                            aria-selected={i === active}
                            onMouseEnter={() => setActive(i)}
                            onClick={() => pick(r)}
                        >
                            <Icon name={r.icon} />
                            <span>
                                <b>{r.label}</b>
                                <small>{r.sub}</small>
                            </span>
                        </li>
                    ))}
                </ul>
            )}
        </div>
    )
}