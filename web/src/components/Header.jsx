import Icon from './Icon.jsx'

export default function Header() {
    return (
        <header className="top">
            <div className="logo">
                <Icon name="pin" strokeWidth={1.5} />
                <div>
                    <div className="wordmark">GeoSelect</div>
                    <small>Kadıköy · Kafe analizi</small>
                </div>
            </div>

            <label className="search">
                <Icon name="search" />
                <input placeholder="Kadıköy'de ara…" aria-label="Ara" />
            </label>

            <div className="spacer" />

            <button className="pill" type="button">
                <Icon name="pin" />
                Kadıköy, İstanbul
                <Icon name="chevron" />
            </button>
            <button className="btn" type="button">
                <Icon name="download" />
                <span>CSV İndir</span>
            </button>
        </header>
    )
}