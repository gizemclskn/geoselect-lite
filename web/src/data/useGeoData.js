import { useEffect, useState } from 'react'

const BASE = import.meta.env.BASE_URL

const URLS = {
    cells: `${BASE}data/walk5/cells.json`,
    areas: `${BASE}data/walk5/areas.json`,
    top: `${BASE}data/walk5/top.json`,
    weights: `${BASE}data/walk5/weights.json`,
    cafes: `${BASE}data/cafes.json`,
    meta: `${BASE}data/meta.json`,
}

async function getJson(url) {
    const res = await fetch(url)
    if (!res.ok) throw new Error(`${url} yüklenemedi (${res.status})`)
    return res.json()
}

export default function useGeoData() {
    const [state, setState] = useState({ status: 'loading', data: null, error: null })

    useEffect(() => {
        let cancelled = false

        Promise.all([
            getJson(URLS.cells),
            getJson(URLS.areas),
            getJson(URLS.top),
            getJson(URLS.weights),
            getJson(URLS.cafes),
            getJson(URLS.meta),
        ])
            .then(([cells, areas, top, weights, cafes, meta]) => {
                if (!Array.isArray(cells) || cells.length !== areas.length) {
                    throw new Error('cells.json ile areas.json uyumsuz')
                }
                // Kodun geri kalanı cells[id] diye erişiyor; kimlikler sıralı olmalı
                if (!cells.every((c, i) => c.id === i)) {
                    throw new Error('cells.json içindeki id değerleri 0..N sırasında değil')
                }
                if (cancelled) return
                setState({
                    status: 'ready',
                    error: null,
                    data: {
                        cells, // 679 hücre
                        areas, // areas[i] = cells[i] için yürüme alanı halkası ([lon, lat])
                        cafes,
                        weights, // ulaşım payına göre puanlar ve ilk 10
                        top: top.top, // ilk 10 öneri
                        robustIds: top.robust.ids,
                        robustFallback: top.robust.fallback,
                        settings: meta, // ağırlık aralıkları vb.
                        meta: meta.walks[0], // 5 dk yürüme verisi
                        nDraws: meta.n_draws, // sağlamlık hesabındaki rastgele deneme sayısı
                    },
                })
            })
            .catch((err) => {
                if (!cancelled) setState({ status: 'error', data: null, error: err.message })
            })

        return () => {
            cancelled = true
        }
    }, [])

    return state
}