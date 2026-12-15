import { useMemo, useState } from 'react'
import Header from './components/Header.jsx'
import Rail from './components/Rail.jsx'
import MapView from './components/MapView.jsx'
import LeftPanel from './components/LeftPanel.jsx'
import ListToggle from './components/ListToggle.jsx'
import LayerChips from './components/LayerChips.jsx'
import CategoryPanel from './components/CategoryPanel.jsx'
import DetailCard from './components/DetailCard.jsx'
import Analysis from './components/Analysis.jsx'
import FilterPanel from './components/FilterPanel.jsx'
import useGeoData, { DEFAULT_WALK } from './data/useGeoData.js'
import useTheme from './lib/useTheme.js'
import { DEFAULT_FILTERS, applyFilters } from './lib/filters.js'
import { top10Csv, downloadText } from './lib/csv.js'
import './styles/theme.css'
import './styles/panels.css'
import './styles/card.css'
import './styles/search.css'
import './styles/analysis.css'
import './styles/filters.css'
import './styles/responsive.css' // en sonda kalmalı: diğer dosyaları ezer

export default function App() {
  const [theme, toggleTheme] = useTheme()
  const [view, setView] = useState('map') // 'map' | 'analysis' | 'filters'
  const [minutes, setMinutes] = useState(DEFAULT_WALK) // yürüme süresi (dk)
  const geo = useGeoData(minutes)
  const [filters, setFilters] = useState(DEFAULT_FILTERS)
  const [pickedId, setPickedId] = useState(null)
  const [focusKey, setFocusKey] = useState(0) // her seçimde artar (haritayı kaydırmak için)
  const [cardOpen, setCardOpen] = useState(true)
  const [listOpen, setListOpen] = useState(false) // sadece mobilde anlamlı
  const [cat, setCat] = useState('talep')
  const [layers, setLayers] = useState({ cells: true, cafes: true, pins: true })

  const data = useMemo(
    () => (geo.data ? applyFilters(geo.data, filters) : null),
    [geo.data, filters],
  )
  // Kullanıcı bir şey seçmediyse 1 numaralı öneri seçili başlar
  const selectedId = pickedId ?? data?.top[0]?.id ?? null

  // Seçimi yapar ama bulunulan sayfada kalır (filtre listesi için)
  const pick = (id) => {
    setPickedId(id)
    setFocusKey((k) => k + 1)
    setCardOpen(true) // kapatılmış kart yeni seçimde tekrar açılır
    setListOpen(false) // mobilde liste seçimden sonra kapanır
  }
  const select = (id) => {
    setView('map') // aramadan, haritadan ya da tablodan seçim haritaya döner
    pick(id)
  }
  // Süre değişince bölgeler değişir; önceki seçim yeni listede anlamsız kalır
  const changeWalk = (m) => {
    if (m === minutes) return
    setMinutes(m)
    setPickedId(null)
  }
  const toggleLayer = (key) => setLayers((l) => ({ ...l, [key]: !l[key] }))
  const exportCsv = () => {
    if (data) downloadText(`geoselect_ilk${data.top.length}.csv`, top10Csv(data))
  }

  return (
    <>
      <Header data={data} onPick={select} onExportCsv={exportCsv} />
      <div className="body">
        <Rail active={view} onChange={setView} theme={theme} onToggleTheme={toggleTheme} />
        <MapView
          geo={{ ...geo, data }}
          theme={theme}
          selectedId={selectedId}
          focusKey={focusKey}
          onSelect={select}
          layers={layers}
          cat={cat}
        >
          {data && view === 'analysis' && <Analysis data={data} onShow={select} />}
          {data && view === 'filters' && (
            <>
              <FilterPanel
                data={data}
                filters={filters}
                onChange={setFilters}
                selectedId={selectedId}
                onSelect={pick}
                onDone={() => setView('map')}
              />
              <LayerChips layers={layers} onToggle={toggleLayer} />
              <CategoryPanel cat={cat} onChange={setCat} />
            </>
          )}
          {data && view === 'map' && (
            <>
              <LeftPanel
                data={data}
                selectedId={selectedId}
                onSelect={select}
                open={listOpen}
                minutes={minutes}
                onWalk={changeWalk}
                pending={geo.pending}
                walkError={geo.walkError}
              />
              <ListToggle open={listOpen} onToggle={() => setListOpen((v) => !v)} />
              <LayerChips layers={layers} onToggle={toggleLayer} />
              <CategoryPanel cat={cat} onChange={setCat} />
              {cardOpen && selectedId != null && (
                <DetailCard
                  key={selectedId}
                  cell={data.cells[selectedId]}
                  ranking={data.top.find((t) => t.id === selectedId)}
                  fullRank={data.allTop.find((t) => t.id === selectedId)?.rank}
                  listSize={data.top.length}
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