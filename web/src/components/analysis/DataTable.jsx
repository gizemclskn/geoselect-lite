import { useState } from 'react'

// Sütun: { key, label, value(row), render?(row), num? }. Başlığa basınca sıralar.
export default function DataTable({ columns, rows }) {
    const [sort, setSort] = useState(null) // { key, dir: 1 | -1 }

    const column = sort && columns.find((c) => c.key === sort.key)
    const sorted = column
        ? [...rows].sort((a, b) => {
              const x = column.value(a)
              const y = column.value(b)
              const diff = typeof x === 'string' ? x.localeCompare(y, 'tr') : x - y
              return diff * sort.dir
          })
        : rows

    const toggle = (key) =>
        setSort((s) => ({ key, dir: s?.key === key ? -s.dir : 1 }))

    return (
        <div className="table-wrap">
            <table>
                <thead>
                    <tr>
                        {columns.map((c) => (
                            <th
                                key={c.key}
                                className={c.num ? 'r' : undefined}
                                aria-sort={
                                    sort?.key === c.key
                                        ? sort.dir === 1 ? 'ascending' : 'descending'
                                        : undefined
                                }
                            >
                                <button type="button" onClick={() => toggle(c.key)}>
                                    {c.label}
                                    {sort?.key === c.key && (sort.dir === 1 ? ' ↑' : ' ↓')}
                                </button>
                            </th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {sorted.map((row) => (
                        <tr key={row.id}>
                            {columns.map((c) => (
                                <td key={c.key} className={c.num ? 'r' : undefined}>
                                    {c.render ? c.render(row) : c.value(row)}
                                </td>
                            ))}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    )
}
