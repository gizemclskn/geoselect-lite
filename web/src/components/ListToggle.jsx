import Icon from './Icon.jsx'

// Sadece mobilde görünür (CSS ile); öneri listesini açıp kapatır
export default function ListToggle({ open, onToggle }) {
    return (
        <button
            type="button"
            className="list-toggle"
            aria-expanded={open}
            onClick={onToggle}
        >
            Öneri listesi
            <Icon name="chevron" size={16} />
        </button>
    )
}