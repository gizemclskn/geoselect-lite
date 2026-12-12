import Icon from './Icon.jsx'
import SearchBox from './SearchBox.jsx'

export default function Header({ data, onPick, onExportCsv }) {
    return (
        <header className="top">
            <div className="logo">
                <Icon name="pin" strokeWidth={1.5} />
                <div>
                    <div className="wordmark">GeoSelect</div>
                    <small>Kadıköy · Kafe analizi</small>
                </div>
            </div>

            <SearchBox data={data} onPick={onPick} />

            <div className="spacer" />

            <button className="pill" type="button">
                <Icon name="pin" />
                Kadıköy, İstanbul
                <Icon name="chevron" />
            </button>
            <button className="btn" type="button" disabled={!data} onClick={onExportCsv}>
                <Icon name="download" />
                <span>CSV İndir</span>
            </button>
        </header>
    )
}