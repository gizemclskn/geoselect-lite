const HEAD = [
    'sira', 'hucre', 'semt', 'enlem', 'boylam', 'firsat_puani',
    'mevcut_kafe', 'beklenen_kafe', 'kafe_acigi', 'hareketlilik', 'nufus',
    'magaza', 'ofis', 'restoran', 'bar', 'rayli_durak', 'rayli_m', 'iskele_m',
    'saglamlik', 'tutarlilik',
]

// Listedeki önerileri CSV metnine çevirir (noktalı virgül ayırıcı, Excel için BOM'lu)
export function top10Csv(data) {
    const rows = data.top.map((t) => {
        const c = data.cells[t.id]
        return [
            t.rank, c.id, c.name, c.lat, c.lon, c.score,
            c.cafes, c.expected, c.gap, c.demand, c.population,
            c.shops, c.offices, c.restaurants ?? '', c.bars ?? '', c.station, c.rail_m, c.ferry_m,
            c.robustness, t.consistency ?? '',
        ]
    })
    return toCsv(HEAD, rows)
}

export function toCsv(head, rows) {
    const body = [head, ...rows]
        .map((r) => r.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(';'))
        .join('\n')
    return '\uFEFF' + body
}

export function downloadText(filename, text, mime = 'text/csv;charset=utf-8') {
    const url = URL.createObjectURL(new Blob([text], { type: mime }))
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    a.remove()
    URL.revokeObjectURL(url)
}