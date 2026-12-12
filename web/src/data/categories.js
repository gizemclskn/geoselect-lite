// Rekabet katmanının renk skalası (turuncu tonları, az → çok kafe)
export const COMP = ['#FCEBDD', '#F7C9A4', '#EE9A63', '#D9622F', '#9E3714']

const TEAL = [
    'var(--scale-1)',
    'var(--scale-2)',
    'var(--scale-3)',
    'var(--scale-4)',
    'var(--scale-5)',
]

// Panelde ve lejantta gösterilen bilgiler
export const CATEGORIES = [
    { key: 'talep', label: 'Talep', icon: 'chart', low: 'Düşük talep', high: 'Yüksek talep', swatches: TEAL },
    { key: 'rekabet', label: 'Rekabet', icon: 'users', low: 'Kafe yok', high: '40+ kafe', swatches: COMP },
    { key: 'firsat', label: 'Fırsat', icon: 'star', low: 'Düşük fırsat', high: 'Yüksek fırsat', swatches: TEAL },
]

// Haritadaki hücre rengi için MapLibre ifadesi.
// scale: [scale-1 ... scale-5] renkleri (gerçek renk değerleri)
export function fillColorExpr(cat, scale) {
    if (cat === 'rekabet') {
        // 0 | 1-2 | 3-11 | 12-39 | 40+ kafe
        return ['step', ['get', 'cafes'], COMP[0], 1, COMP[1], 3, COMP[2], 12, COMP[3], 40, COMP[4]]
    }
    if (cat === 'firsat') {
        // puan: <40 | 40-54 | 55-69 | 70-84 | 85+
        return ['step', ['get', 'score'], scale[0], 40, scale[1], 55, scale[2], 70, scale[3], 85, scale[4]]
    }
    // talep: band 0..4
    return ['match', ['get', 'band'], 0, scale[0], 1, scale[1], 2, scale[2], 3, scale[3], scale[4]]
}