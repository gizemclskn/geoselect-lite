import { useState } from 'react'
import Header from './components/Header.jsx'
import Rail from './components/Rail.jsx'
import MapView from './components/MapView.jsx'
import LeftPanel from './components/LeftPanel.jsx'
import ListToggle from './components/ListToggle.jsx'
import LayerChips from './components/LayerChips.jsx'
import CategoryPanel from './components/CategoryPanel.jsx'
import DetailCard from './components/DetailCard.jsx'
import Analysis from './components/Analysis.jsx'
import useGeoData from './data/useGeoData.js'
import useTheme from './lib/useTheme.js'
import { top10Csv, downloadText } from './lib/csv.js'
import './styles/theme.css'
import './styles/panels.css'
import './styles/card.css'
import './styles/search.css'
import './styles/analysis.css'
import './styles/responsive.css' // en sonda kalmalı: diğer dosyaları ezer

export default function App() {
  const [theme, toggleTheme] = useTheme()
  const [view, setView] = useState('map') // 'map' | 'analysis'
  const geo = useGeoData()
  const [pickedId, setPickedId] = useState(null)
  const [focusKey, setFocusKey] = useState(0) // her seçimde artar (haritayı kaydırmak için)
  const [cardOpen, setCardOpen] = useState(true)
  const [listOpen, setListOpen] = useState(false) // sadece mobilde anlamlı
  const [cat, setCat] = useState('talep')
  const [layers, setLayers] = useState({ cells: true, cafes: true, pins: true })

  const data = geo.data
  // Kullanıcı bir şey seçmediyse 1 numaralı öneri seçili başlar
  const selectedId = pickedId ?? data?.top[0]?.id ?? null

  const select = (id) => {
    setView('map') // aramadan ya da tablodan seçim haritaya döner
    setPickedId(id)
    setFocusKey((k) => k + 1)
    setCardOpen(true) // kapatılmış kart yeni seçimde tekrar açılır
    setListOpen(false) // mobilde liste seçimden sonra kapanır
  }
  const toggleLayer = (key) => setLayers((l) => ({ ...l, [key]: !l[key] }))
  const exportCsv = () => {
    if (data) downloadText('geoselect_ilk10.csv', top10Csv(data))
  }

  return (
    <>
      <Header data={data} onPick={select} onExportCsv={exportCsv} />
      <div className="body">
        <Rail active={view} onChange={setView} theme={theme} onToggleTheme={toggleTheme} />
        <MapView
          geo={geo}
          theme={theme}
          selectedId={selectedId}
          focusKey={focusKey}
          onSelect={select}
          layers={layers}
          cat={cat}
        >
          {data && view === 'analysis' && <Analysis data={data} onShow={select} />}
          {data && view === 'map' && (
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
                  cafes={data.cafes}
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