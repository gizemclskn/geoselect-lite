export const DEFAULT_FILTERS = { count: 10, transit: 40 }

const COLUMNS = ['demand', 'band', 'expected', 'gap', 'score', 'eligible']

// Seçilen ulaşım payının sütunlarını hücrelere yazar, listeyi istenen boya kısaltır.
// Sayılar export_web.py'de hesaplanır; burada yalnızca seçim yapılır.
export function applyFilters(data, { count, transit }) {
    const w = data.weights[String(transit)]
    const isDefault = transit === DEFAULT_FILTERS.transit
    const consistency = new Map(data.top.map((t) => [t.id, t.consistency]))

    const cells = data.cells.map((c, i) => {
        const next = { ...c }
        for (const key of COLUMNS) next[key] = w[key][i]
        return next
    })
    const allTop = w.top.map((id, i) => ({
        id,
        rank: i + 1,
        // "5 senaryoda kaç kez" yalnızca varsayılan ağırlık için hesaplanmıştı
        consistency: isDefault ? (consistency.get(id) ?? null) : null,
    }))

    return {
        ...data,
        cells,
        top: allTop.slice(0, count),
        allTop,
        transit,
        meta: {
            ...data.meta,
            correlation: w.correlation,
            demand_threshold: w.demand_threshold,
            bands: w.bands,
        },
    }
}
