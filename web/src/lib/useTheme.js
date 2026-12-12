import { useLayoutEffect, useState } from 'react'

const KEY = 'geoselect-theme'

function initialTheme() {
    try {
        const saved = localStorage.getItem(KEY)
        if (saved === 'dark' || saved === 'light') return saved
    } catch {
        // tarayıcı depolamayı engelliyorsa sistem ayarına bak
    }
    return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export default function useTheme() {
    const [theme, setTheme] = useState(initialTheme)

    // Layout effect: harita katmanları yeniden eklenirken renkler doğru temadan okunsun
    useLayoutEffect(() => {
        document.documentElement.dataset.theme = theme
        try {
            localStorage.setItem(KEY, theme)
        } catch {
            // sessizce geç
        }
    }, [theme])

    const toggle = () => setTheme((t) => (t === 'dark' ? 'light' : 'dark'))
    return [theme, toggle]
}