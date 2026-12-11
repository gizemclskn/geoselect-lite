import { useEffect, useRef, useState } from 'react'
import * as maplibregl from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import 'maplibre-gl/dist/maplibre-gl.css'

// maplibre-gl v6 için worker dosyasını Vite'a tanıt
maplibregl.setWorkerUrl(workerUrl)

// Altlık harita stili. Çalışmazsa diğerini dene (satırı değiştir).
const STYLE = 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json'
// const STYLE = 'https://tiles.openfreemap.org/styles/positron'

export default function App() {
  const ref = useRef(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    const map = new maplibregl.Map({
      container: ref.current,
      style: STYLE,
      center: [29.05, 40.98],
      zoom: 12,
    })

    map.addControl(new maplibregl.NavigationControl(), 'top-right')

    map.on('error', (e) => {
      console.error('HARITA HATASI:', e.error)
      setError(e.error?.message || 'Bilinmeyen harita hatası')
    })

    return () => map.remove()
  }, [])

  return (
    <div style={{ position: 'relative', width: '100vw', height: '100vh' }}>
      {/* Harita kutusunun boyutu bilerek style ile veriliyor */}
      <div ref={ref} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }} />

      <h1 className="absolute left-4 top-4 z-10 rounded-xl bg-[#10293F] px-4 py-2 text-xl font-bold text-white">
        GeoSelect Lite
      </h1>

      {error && (
        <div className="absolute bottom-4 left-4 z-10 max-w-md rounded-lg bg-red-600 px-3 py-2 text-sm text-white">
          Harita hatası: {error}
        </div>
      )}
    </div>
  )
}