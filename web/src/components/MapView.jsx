import { useEffect, useRef, useState } from 'react'
import * as maplibregl from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import 'maplibre-gl/dist/maplibre-gl.css'
import Icon from './Icon.jsx'
import { EMPTY, cellFeature, cellsToGeoJSON, cafesToGeoJSON } from '../data/geo.js'
import { fillColorExpr } from '../data/categories.js'
import { cssVar } from '../lib/css.js'

// maplibre-gl v6 için worker dosyasını Vite'a tanıt
maplibregl.setWorkerUrl(workerUrl)

// Altlık harita stilleri. Çalışmazsa positron için alternatif:
// 'https://tiles.openfreemap.org/styles/positron'
const STYLES = {
    light: 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json',
    dark: 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json',
}

const PIN_PATH = 'M0 0C-4-8-15-16-15-26A15 15 0 1 1 15-26C15-16 4-8 0 0Z'
const CELL_LAYERS = ['cells-fill']
const CAFE_LAYERS = ['cafes-dot', 'cafes-mine']

const scaleColors = () => [1, 2, 3, 4, 5].map((i) => cssVar(`--scale-${i}`))
const compColors = () => [0, 1, 2, 3, 4].map((i) => cssVar(`--comp-${i}`))

export default function MapView({
    geo, theme, selectedId, focusKey, onSelect, layers, cat, children,
}) {
    const containerRef = useRef(null)
    const mapRef = useRef(null)
    const markersRef = useRef([]) // { id, el, marker }
    const onSelectRef = useRef(onSelect)
    const appliedTheme = useRef(theme) // haritada şu an yüklü olan altlık teması
    const noFlyId = useRef(null) // haritadan tıklanan hücre: bu seçimde haritayı kaydırma
    const lastFocus = useRef(focusKey) // haritanın en son kaydığı seçim
    // styleKey 0: stil henüz yüklenmedi. Her stil yüklenişinde 1 artar;
    // katman efektleri buna bağlı, böylece stil değişince yeniden eklenir.
    const [styleKey, setStyleKey] = useState(0)
    const [mapError, setMapError] = useState(null)

    const data = geo.data
    // Filtre değişince aynı kalan veri: katmanlar bunlar için yeniden kurulmaz
    const cafes = data?.cafes
    const cells = data?.cells

    useEffect(() => {
        onSelectRef.current = onSelect
    })

    // 1) Haritayı oluştur
    useEffect(() => {
        const map = new maplibregl.Map({
            container: containerRef.current,
            style: STYLES[appliedTheme.current],
            center: [29.05, 40.98],
            zoom: 12.3,
            attributionControl: { compact: true },
        })
        mapRef.current = map

        map.on('style.load', () => setStyleKey((k) => k + 1))
        map.on('error', (e) => {
            console.error('HARITA HATASI:', e.error)
            setMapError(e.error?.message || 'Bilinmeyen harita hatası')
        })

        // Yan paneller açılıp kapanınca harita boyutunu güncelle
        const ro = new ResizeObserver(() => map.resize())
        ro.observe(containerRef.current)

        return () => {
            ro.disconnect()
            map.remove()
            mapRef.current = null
            setStyleKey(0)
        }
    }, [])

    // 2) Tema değişince altlık stilini değiştir (katmanlar style.load ile yeniden eklenir)
    useEffect(() => {
        const map = mapRef.current
        if (!map || appliedTheme.current === theme) return
        appliedTheme.current = theme
        map.setStyle(STYLES[theme])
    }, [theme])

    // 3) Stil hazır ve veri geldiyse kaynakları, katmanları ve tıklamayı ekle
    useEffect(() => {
        const map = mapRef.current
        if (!map || !styleKey || !cafes) return

        const brand = cssVar('--brand')
        const cafeColor = cssVar('--cafe')
        const cafeRing = cssVar('--cafe-ring')
        const ink = cssVar('--ink')

        // Etiketler katmanların üstünde kalsın
        const before = map.getStyle().layers.find((l) => l.type === 'symbol')?.id

        map.addSource('cells', { type: 'geojson', data: EMPTY })
        map.addSource('cafes', { type: 'geojson', data: cafesToGeoJSON(cafes) })
        map.addSource('walk-area', { type: 'geojson', data: EMPTY })
        map.addSource('selected-cell', { type: 'geojson', data: EMPTY })

        map.addLayer(
            {
                id: 'cells-fill',
                type: 'fill',
                source: 'cells',
                paint: {
                    // Başlangıçta talep; kategori efekti hemen ardından günceller
                    'fill-color': fillColorExpr('talep', scaleColors(), compColors()),
                    'fill-opacity': 0.72,
                    'fill-antialias': false, // hücreler arası ince çizgileri önler
                },
            },
            before,
        )

        // Seçili bölgenin yürüme alanı
        map.addLayer(
            {
                id: 'walk-fill',
                type: 'fill',
                source: 'walk-area',
                paint: { 'fill-color': '#ffffff', 'fill-opacity': 0.18 },
            },
            before,
        )
        map.addLayer(
            {
                id: 'walk-casing',
                type: 'line',
                source: 'walk-area',
                layout: { 'line-join': 'round' },
                paint: { 'line-color': '#ffffff', 'line-width': 5 },
            },
            before,
        )
        map.addLayer(
            {
                id: 'walk-line',
                type: 'line',
                source: 'walk-area',
                layout: { 'line-join': 'round' },
                paint: { 'line-color': brand, 'line-width': 2 },
            },
            before,
        )

        // Seçili hücre çerçevesi
        map.addLayer(
            {
                id: 'cell-selected-line',
                type: 'line',
                source: 'selected-cell',
                paint: { 'line-color': ink, 'line-width': 2 },
            },
            before,
        )

        map.addLayer(
            {
                id: 'cafes-dot',
                type: 'circle',
                source: 'cafes',
                paint: {
                    'circle-color': cafeColor,
                    'circle-radius': ['interpolate', ['linear'], ['zoom'], 10, 1.5, 13, 3, 16, 6],
                    'circle-stroke-color': cafeRing,
                    'circle-stroke-width': 1,
                    'circle-opacity': 0.9,
                },
            },
            before,
        )

        // Seçili hücredeki kafeler daha büyük
        map.addLayer(
            {
                id: 'cafes-mine',
                type: 'circle',
                source: 'cafes',
                filter: ['in', ['get', 'id'], ['literal', []]],
                paint: {
                    'circle-color': cafeColor,
                    'circle-radius': ['interpolate', ['linear'], ['zoom'], 10, 3, 13, 5, 16, 9],
                    'circle-stroke-color': cafeRing,
                    'circle-stroke-width': 2,
                },
            },
            before,
        )

        // Hücreye tıklayınca seç
        const onClick = (e) => {
            const f = e.features?.[0]
            if (!f) return
            noFlyId.current = Number(f.properties.id) // tıklanan yer zaten ekranda
            onSelectRef.current(Number(f.properties.id))
        }
        const onEnter = () => { map.getCanvas().style.cursor = 'pointer' }
        const onLeave = () => { map.getCanvas().style.cursor = '' }
        map.on('click', 'cells-fill', onClick)
        map.on('mouseenter', 'cells-fill', onEnter)
        map.on('mouseleave', 'cells-fill', onLeave)

        return () => {
            if (!mapRef.current) return // harita zaten kaldırıldı
            map.off('click', 'cells-fill', onClick)
            map.off('mouseenter', 'cells-fill', onEnter)
            map.off('mouseleave', 'cells-fill', onLeave)
            for (const id of [
                'cafes-mine', 'cafes-dot', 'cell-selected-line',
                'walk-line', 'walk-casing', 'walk-fill', 'cells-fill',
            ]) {
                if (map.getLayer(id)) map.removeLayer(id)
            }
            for (const id of ['selected-cell', 'walk-area', 'cafes', 'cells']) {
                if (map.getSource(id)) map.removeSource(id)
            }
        }
    }, [styleKey, cafes])

    // 3b) Hücre verisi (ilk yükleme, tema ve filtre değişimi)
    useEffect(() => {
        if (!styleKey || !cells) return
        mapRef.current?.getSource('cells')?.setData(cellsToGeoJSON(cells))
    }, [styleKey, cells])

    // 4) Analiz kategorisi: hücre renklerini değiştir
    useEffect(() => {
        const map = mapRef.current
        if (!map || !styleKey || !data) return
        if (map.getLayer('cells-fill')) {
            map.setPaintProperty(
                'cells-fill',
                'fill-color',
                fillColorExpr(cat, scaleColors(), compColors()),
            )
        }
    }, [styleKey, data, cat])

    // 5) Listedeki adaylar için pin işaretleri
    useEffect(() => {
        const map = mapRef.current
        if (!map || !styleKey || !data) return

        const markers = data.top.map((t) => {
            const c = data.cells[t.id]
            const el = document.createElement('button')
            el.type = 'button'
            el.className = 'pin'
            el.setAttribute('aria-label', `Öneri ${t.rank}: Bölge ${t.id}`)
            el.innerHTML =
                `<span class="pin-body">` +
                `<svg viewBox="-15 -41 30 41" aria-hidden="true"><path d="${PIN_PATH}"/></svg>` +
                `<span>${t.rank}</span></span>`
            el.addEventListener('click', (e) => {
                e.stopPropagation() // haritanın kendi tıklamasını tetiklemesin
                onSelectRef.current(t.id)
            })
            const marker = new maplibregl.Marker({ element: el, anchor: 'bottom' })
                .setLngLat([c.lon, c.lat])
                .addTo(map)
            return { id: t.id, el, marker }
        })
        markersRef.current = markers

        return () => {
            if (!mapRef.current) return
            markers.forEach((m) => m.marker.remove())
            markersRef.current = []
        }
    }, [styleKey, data])

    // 6) Katman çipleri: aç / kapat
    useEffect(() => {
        const map = mapRef.current
        if (!map || !styleKey || !data) return

        const setVisible = (ids, on) => {
            for (const id of ids) {
                if (map.getLayer(id)) map.setLayoutProperty(id, 'visibility', on ? 'visible' : 'none')
            }
        }
        setVisible(CELL_LAYERS, layers.cells)
        setVisible(CAFE_LAYERS, layers.cafes)
        markersRef.current.forEach((m) => {
            m.el.style.display = layers.pins ? '' : 'none'
        })
    }, [styleKey, data, layers])

    // 7) Seçili bölgenin vurguları (stil yeniden yüklenince de tekrar çizilir)
    useEffect(() => {
        const map = mapRef.current
        if (!map || !styleKey || !data || selectedId == null) return
        const cell = data.cells[selectedId]
        if (!cell) return

        map.getSource('selected-cell')?.setData(cellFeature(cell))
        map.getSource('walk-area')?.setData({
            type: 'Feature',
            properties: {},
            geometry: { type: 'Polygon', coordinates: [data.areas[selectedId]] },
        })
        if (map.getLayer('cafes-mine')) {
            map.setFilter('cafes-mine', ['in', ['get', 'id'], ['literal', cell.cafe_ids]])
        }

        markersRef.current.forEach((m) => {
            const on = m.id === selectedId
            m.el.classList.toggle('on', on)
            m.el.style.zIndex = on ? 2 : ''
        })
    }, [styleKey, data, selectedId])

    // 8) Her seçimde (aynı bölge tekrar seçilse de, focusKey değişir) haritayı kaydır.
    //    Haritadan tıklamada, ilk varsayılan seçimde, tema ve filtre değişiminde kaydırmaz.
    useEffect(() => {
        const map = mapRef.current
        if (!map || !data || selectedId == null) return
        if (lastFocus.current === focusKey) return
        lastFocus.current = focusKey

        const cell = data.cells[selectedId]
        if (!cell) return
        if (noFlyId.current === selectedId) {
            noFlyId.current = null
            return
        }
        noFlyId.current = null

        map.easeTo({
            center: [cell.lon, cell.lat],
            zoom: Math.max(map.getZoom(), 14),
            // sol panelin altında kalmasın (geniş ekranlarda)
            padding: { top: 0, right: 0, bottom: 0, left: window.innerWidth > 1100 ? 372 : 0 },
            duration: 600,
        })
    }, [data, selectedId, focusKey])

    return (
        <main className="mapwrap">
            <div ref={containerRef} className="map" />

            {children}

            <div className="float zoom">
                <button type="button" aria-label="Yakınlaştır" onClick={() => mapRef.current?.zoomIn()}>
                    <Icon name="plus" />
                </button>
                <button type="button" aria-label="Uzaklaştır" onClick={() => mapRef.current?.zoomOut()}>
                    <Icon name="minus" />
                </button>
            </div>

            {geo.status === 'loading' && <div className="map-status">Veriler yükleniyor…</div>}
            {geo.status === 'error' && <div className="map-error">Veri hatası: {geo.error}</div>}
            {mapError && <div className="map-error">Harita hatası: {mapError}</div>}
        </main>
    )
}