import Icon from './Icon.jsx'

const ITEMS = [
    { id: 'map', icon: 'map', label: 'Harita' },
    { id: 'analysis', icon: 'chart', label: 'Analiz' },
    { id: 'filters', icon: 'filter', label: 'Filtreler' },
    { id: 'report', icon: 'file', label: 'Rapor' },
]

export default function Rail({ active = 'map', theme, onToggleTheme }) {
    const isDark = theme === 'dark'
    const themeLabel = isDark ? 'Gündüz moduna geç' : 'Gece moduna geç'

    return (
        <nav className="rail" aria-label="Ana menü">
            {ITEMS.map((it) => (
                <button
                    key={it.id}
                    type="button"
                    aria-current={it.id === active ? 'page' : undefined}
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