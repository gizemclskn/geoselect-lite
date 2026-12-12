const TEAL = [
    'var(--scale-1)',
    'var(--scale-2)',
    'var(--scale-3)',
    'var(--scale-4)',
    'var(--scale-5)',
]

const COMP_VARS = [
    'var(--comp-0)',
    'var(--comp-1)',
    'var(--comp-2)',
    'var(--comp-3)',
    'var(--comp-4)',
]

// Panelde ve lejantta gösterilen bilgiler
export const CATEGORIES = [
    { key: 'talep', label: 'Hareketlilik', icon: 'chart', low: 'Az hareketli', high: 'Çok hareketli', swatches: TEAL },
    { key: 'rekabet', label: 'Rekabet', icon: 'users', low: 'Kafe yok', high: '40+ kafe', swatches: COMP_VARS },
    { key: 'firsat', label: 'Fırsat', icon: 'star', low: 'Düşük fırsat', high: 'Yüksek fırsat', swatches: TEAL },
]

// Haritadaki hücre rengi için MapLibre ifadesi.
// scale: [scale-1 ... scale-5] ve comp: [comp-0 ... comp-4] için gerçek renk değerleri
export function fillColorExpr(cat, scale, comp) {
    if (cat === 'rekabet') {
        // 0 | 1-2 | 3-11 | 12-39 | 40+ kafe
        return ['step', ['get', 'cafes'], comp[0], 1, comp[1], 3, comp[2], 12, comp[3], 40, comp[4]]
    }
    if (cat === 'firsat') {
        // puan: <40 | 40-54 | 55-69 | 70-84 | 85+
        return ['step', ['get', 'score'], scale[0], 40, scale[1], 55, scale[2], 70, scale[3], 85, scale[4]]
    }
    // talep: band 0..4
    return ['match', ['get', 'band'], 0, scale[0], 1, scale[1], 2, scale[2], 3, scale[3], scale[4]]
}