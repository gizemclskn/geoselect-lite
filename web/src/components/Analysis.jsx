import { useState } from 'react'
import ListTab from './analysis/ListTab.jsx'
import CompareTab from './analysis/CompareTab.jsx'
import RobustTab from './analysis/RobustTab.jsx'
import MethodTab from './analysis/MethodTab.jsx'

const TABS = [
    { id: 'list', label: 'Tüm liste', Body: ListTab },
    { id: 'compare', label: 'Karşılaştırma', Body: CompareTab },
    { id: 'robust', label: 'Sağlam bölgeler', Body: RobustTab },
    { id: 'method', label: 'Yöntem ve sınırlılıklar', Body: MethodTab },
]

// Haritanın üstünü kaplar; harita altta yüklü kaldığı için konum ve seçim korunur
export default function Analysis({ data, onShow }) {
    const [tab, setTab] = useState('list')
    const { Body } = TABS.find((t) => t.id === tab)

    return (
        <section className="analysis" aria-label="Analiz">
            <div className="analysis-inner">
                <h1>Kadıköy'de bir sonraki kafe nereye?</h1>
                <p className="lead">
                    İnsanların çok uğradığı ama benzer yerlere göre az kafesi olan noktalar. Gidip
                    yerinde bakmanız için bir kısa listedir; kazanç tahmini değildir.
                </p>
                <div className="tabs" role="group" aria-label="Analiz bölümü">
                    {TABS.map((t) => (
                        <button
                            key={t.id}
                            type="button"
                            aria-pressed={t.id === tab}
                            onClick={() => setTab(t.id)}
                        >
                            {t.label}
                        </button>
                    ))}
                </div>
                <Body data={data} onShow={onShow} />
            </div>
        </section>
    )
}
