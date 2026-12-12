import Icon from './Icon.jsx'
import { CATEGORIES } from '../data/categories.js'

export default function CategoryPanel({ cat, onChange }) {
    const current = CATEGORIES.find((c) => c.key === cat) ?? CATEGORIES[0]

    return (
        <div className="float cat-panel">
            <h3>Analiz Kategorisi</h3>
            <div className="cats" role="group" aria-label="Analiz kategorisi">
                {CATEGORIES.map((c) => (
                    <button
                        key={c.key}
                        type="button"
                        aria-pressed={c.key === cat}
                        onClick={() => onChange(c.key)}
                    >
                        <Icon name={c.icon} size={16} />
                        {c.label}
                    </button>
                ))}
            </div>

            <div className="legend">
                <div className="bar">
                    {current.swatches.map((color, i) => (
                        <i key={i} style={{ background: color }} />
                    ))}
                </div>
                <div className="lab">
                    <span>{current.low}</span>
                    <span>{current.high}</span>
                </div>
            </div>
        </div>
    )
}