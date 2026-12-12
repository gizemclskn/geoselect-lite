// :root'taki bir CSS değişkeninin değerini okur (harita renkleri için)
export const cssVar = (name) =>
    getComputedStyle(document.documentElement).getPropertyValue(name).trim()