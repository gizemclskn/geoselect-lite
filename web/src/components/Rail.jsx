import Icon from './Icon.jsx'

const ITEMS = [
    { id: 'map', icon: 'map', label: 'Harita' },
    { id: 'analysis', icon: 'chart', label: 'Analiz' },
    { id: 'filters', icon: 'filter', label: 'Filtreler' },
    { id: 'report', icon: 'file', label: 'Rapor' },
]

const READY = ['map', 'analysis'] // diğerleri henüz yapılmadı

export default function Rail({ active, onChange, theme, onToggleTheme }) {
    const isDark = theme === 'dark'
    const themeLabel = isDark ? 'Gündüz moduna geç' : 'Gece moduna geç'

    return (
        <nav className="rail" aria-label="Ana menü">
            {ITEMS.map((it) => (
                <button
                    key={it.id}
                    type="button"
                    aria-current={it.id === active ? 'page' : undefined}
                    disabled={!READY.includes(it.id)}
                    title={READY.includes(it.id) ? undefined : 'Henüz hazır değil'}
                    onClick={() => onChange(it.id)}
                >
                    <Icon name={it.icon} />
                    {it.label}
                </button>
            ))}

            <div className="grow" />

            <button
                type="button"
                className="icon-only"
                onClick={onToggleTheme}
                aria-label={themeLabel}
                title={themeLabel}
            >
                <Icon name={isDark ? 'sun' : 'moon'} />
            </button>
        </nav>
    )
}