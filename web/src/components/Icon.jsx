const PATHS = {
    map: 'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15 M15 6v15',
    chart: 'M6 20v-8M12 20V5M18 20v-5',
    filter: 'M3 4h18l-7 8v6l-4 2v-8z',
    file: 'M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z M14 3v5h5 M9 13h6 M9 17h6',
    sun: 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z M12 2v2 M12 20v2 M4.9 4.9l1.4 1.4 M17.7 17.7l1.4 1.4 M2 12h2 M20 12h2 M4.9 19.1l1.4-1.4 M17.7 6.3l1.4-1.4',
    moon: 'M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z',
    search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14z M21 21l-4.3-4.3',
    download: 'M12 3v12 M7 10l5 5 5-5 M4 21h16',
    pin: 'M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z M12 7.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z',
    chevron: 'M6 9l6 6 6-6',
    close: 'M6 6l12 12 M18 6L6 18',
    coffee: 'M4 8h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z M17 10h2a2 2 0 0 1 0 4h-2 M7 3v2 M11 3v2',
    users: 'M16 20v-1a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v1 M9.5 4a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z M21 20v-1a4 4 0 0 0-3-3.9 M16 4.1a3.5 3.5 0 0 1 0 6.8',
    star: 'M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z',
    plus: 'M12 5v14M5 12h14',
    minus: 'M5 12h14',
    train: 'M7 3h10a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z M4 11h16 M8 21l2-3 M16 21l-2-3',
    ferry: 'M3 17l2 4h14l2-4 M5 17l1-6h12l1 6 M12 5v6 M9 5h6',
    shop: 'M5 8h14l-1 12H6z M9 8V6a3 3 0 0 1 6 0v2',
}

export default function Icon({ name, size, strokeWidth }) {
    const style = size ? { width: size, height: size } : undefined
    return (
        <svg
            className="i"
            viewBox="0 0 24 24"
            style={style}
            strokeWidth={strokeWidth}
            aria-hidden="true"
        >
            <path d={PATHS[name]} />
        </svg>
    )
}