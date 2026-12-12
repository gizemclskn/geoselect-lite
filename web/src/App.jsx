import { useState } from 'react'
import Header from './components/Header.jsx'
import Rail from './components/Rail.jsx'
import MapView from './components/MapView.jsx'
import LeftPanel from './components/LeftPanel.jsx'
import ListToggle from './components/ListToggle.jsx'
import LayerChips from './components/LayerChips.jsx'
import CategoryPanel from './components/CategoryPanel.jsx'
import DetailCard from './components/DetailCard.jsx'
import useGeoData from './data/useGeoData.js'
import useTheme from './lib/useTheme.js'
import './styles/theme.css'
import './styles/panels.css'
import './styles/card.css'
import './styles/responsive.css' // en sonda kalmalı: diğer dosyaları ezer

export default function App() {
  const [theme, toggleTheme] = useTheme()
  const geo = useGeoData()
  const [pickedId, setPickedId] = useState(null)
  const [cardOpen, setCardOpen] = useState(true)
  const [listOpen, setListOpen] = useState(false) // sadece mobilde anlamlı
  const [cat, setCat] = useState('talep')
  const [layers, setLayers] = useState({ cells: true, cafes: true, pins: true })

  const data = geo.data
  // Kullanıcı bir şey seçmediyse 1 numaralı öneri seçili başlar
  const selectedId = pickedId ?? data?.top[0]?.id ?? null

  const select = (id) => {
    setPickedId(id)
    setCardOpen(true) // kapatılmış kart yeni seçimde tekrar açılır
    setListOpen(false) // mobilde liste seçimden sonra kapanır
  }
  const toggleLayer = (key) => setLayers((l) => ({ ...l, [key]: !l[key] }))

  return (
    <>
      <Header />
      <div className="body">
        <Rail theme={theme} onToggleTheme={toggleTheme} />
        <MapView
          geo={geo}
          theme={theme}
          selectedId={selectedId}
          onSelect={select}
          layers={layers}
          cat={cat}
        >
          {data && (
            <>
              <LeftPanel
                data={data}
                selectedId={selectedId}
                onSelect={select}
                open={listOpen}
              />
              <ListToggle open={listOpen} onToggle={() => setListOpen((v) => !v)} />
              <LayerChips layers={layers} onToggle={toggleLayer} />
              <CategoryPanel cat={cat} onChange={setCat} />
              {cardOpen && selectedId != null && (
                <DetailCard
                  key={selectedId}
                  cell={data.cells[selectedId]}
                  ranking={data.top.find((t) => t.id === selectedId)}
                  meta={data.meta}
                  nDraws={data.nDraws}
                  onClose={() => setCardOpen(false)}
                />
              )}
            </>
          )}
        </MapView>
      </div>
    </>
  )
}