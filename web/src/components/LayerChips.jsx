import Icon from './Icon.jsx'

const CHIPS = [
    { key: 'cells', long: 'Talep Yoğunluğu', short: 'Talep', swatch: 'var(--accent)' },
    { key: 'cafes', long: 'Mevcut Kafeler', short: 'Kafeler', swatch: 'var(--cafe)' },
    { key: 'pins', long: 'Aday Lokasyonlar', short: 'Adaylar', icon: 'pin' },
]

export default function LayerChips({ layers, onToggle }) {
    return (
        <div className="float chips" role="group" aria-label="Katmanlar">
            {CHIPS.map((c) => (
                <button
                    key={c.key}
                    type="button"
                    className="chip"
                    aria-pressed={layers[c.key]}
                    onClick={() => onToggle(c.key)}
                >
                    {c.icon ? (
                        <Icon name={c.icon} size={16} />
                    ) : (
                        <span className="sw" style={{ background: c.swatch }} />
                    )}
                    <span className="long">{c.long}</span>
                    <span className="short">{c.short}</span>
                </button>
            ))}
        </div>
    )
}