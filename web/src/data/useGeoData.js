import { useEffect, useRef, useState } from 'react'

const BASE = import.meta.env.BASE_URL

export const DEFAULT_WALK = 5

async function getJson(url) {
    const res = await fetch(url)
    if (!res.ok) throw new Error(`${url} yüklenemedi (${res.status})`)
    return res.json()
}

// Süreden bağımsız veriler (kafeler, ayarlar): bir kez yüklenir
function loadShared() {
    return Promise.all([getJson(`${BASE}data/cafes.json`), getJson(`${BASE}data/meta.json`)]).then(
        ([cafes, meta]) => ({ cafes, meta }),
    )
}

// Tek bir yürüme süresinin dosyaları
function loadWalk(minutes) {
    const url = (name) => `${BASE}data/walk${minutes}/${name}.json`
    return Promise.all([
        getJson(url('cells')),
        getJson(url('areas')),
        getJson(url('top')),
        getJson(url('weights')),
    ]).then(([cells, areas, top, weights]) => {
        if (!Array.isArray(cells) || cells.length !== areas.length) {
            throw new Error(`walk${minutes}: cells.json ile areas.json uyumsuz`)
        }
        // Kodun geri kalanı cells[id] diye erişiyor; kimlikler sıralı olmalı
        if (!cells.every((c, i) => c.id === i)) {
            throw new Error(`walk${minutes}: cells.json içindeki id değerleri 0..N sırasında değil`)
        }
        return { cells, areas, top, weights }
    })
}

/**
 * @param {number} minutes Gösterilecek yürüme süresi (dk). meta.json'da olmayan süre hata verir.
 * Süre değişince eski veri ekranda kalır; yeni süre gelince yerine geçer (`pending`).
 */
export default function useGeoData(minutes = DEFAULT_WALK) {
    const [state, setState] = useState({
        status: 'loading',
        data: null,
        error: null,
        loaded: null, // data şu an hangi süreye ait
        failed: null, // yüklenemeyen son süre
    })
    const shared = useRef(null) // Promise: { cafes, meta }
    const walks = useRef(new Map()) // dakika -> Promise: bir süre bir kez indirilir

    useEffect(() => {
        let cancelled = false
        shared.current ??= loadShared()

        shared.current
            .then(({ cafes, meta }) => {
                const info = meta.walks.find((w) => w.minutes === minutes)
                if (!info) throw new Error(`${minutes} dk için sonuç yok`)
                if (!walks.current.has(minutes)) walks.current.set(minutes, loadWalk(minutes))
                return walks.current.get(minutes).then((walk) => ({ cafes, meta, info, walk }))
            })
            .then(({ cafes, meta, info, walk }) => {
                if (cancelled) return
                setState({
                    status: 'ready',
                    error: null,
                    loaded: minutes,
                    failed: null,
                    data: {
                        cells: walk.cells, // her süre için aynı 150 m'lik ızgara
                        areas: walk.areas, // areas[i] = cells[i] için yürüme alanı halkası ([lon, lat])
                        cafes,
                        weights: walk.weights, // ulaşım payına göre puanlar ve ilk 10
                        top: walk.top.top, // ilk 10 öneri
                        robustIds: walk.top.robust.ids,
                        robustFallback: walk.top.robust.fallback,
                        settings: meta, // ağırlık aralıkları vb.
                        walkOptions: meta.walks.map((w) => w.minutes), // sonucu olan süreler
                        meta: info, // seçili yürüme süresinin özeti
                        nDraws: meta.n_draws, // sağlamlık hesabındaki rastgele deneme sayısı
                    },
                })
            })
            .catch((err) => {
                if (cancelled) return
                walks.current.delete(minutes) // bir sonraki denemede yeniden indirilsin
                // Veri zaten ekrandaysa onu bozma; yalnızca bu süre yüklenemedi diye işaretle
                setState((prev) =>
                    prev.data
                        ? { ...prev, failed: minutes, error: err.message }
                        : { status: 'error', data: null, error: err.message, loaded: null, failed: minutes },
                )
            })

        return () => {
            cancelled = true
        }
    }, [minutes])

    return {
        status: state.status,
        data: state.data,
        error: state.status === 'error' ? state.error : null,
        loaded: state.loaded,
        pending: state.data != null && state.loaded !== minutes && state.failed !== minutes,
        walkError: state.failed === minutes ? state.error : null,
    }
}
