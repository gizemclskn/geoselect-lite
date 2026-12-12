import { useEffect, useState } from 'react'

const KEY = 'geoselect-theme'

function initialTheme() {
    try {
        return localStorage.getItem(KEY) === 'dark' ? 'dark' : 'light'
    } catch {
        return 'light'
    }
}

export default function useTheme() {
    const [theme, setTheme] = useState(initialTheme)

    useEffect(() => {
        document.documentElement.dataset.theme = theme
        try {
            localStorage.setItem(KEY, theme)
        } catch {
            // tarayıcı depolamayı engelliyorsa sessizce geç
        }
    }, [theme])

    const toggle = () => setTheme((t) => (t === 'dark' ? 'light' : 'dark'))
    return [theme, toggle]
}