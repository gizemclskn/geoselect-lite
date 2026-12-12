// Hücre boyutu (metre), önizlemedeki değerlerle aynı
const CELL_W = 150
const CELL_H = 152
const M_PER_DEG_LAT = 110574
const M_PER_DEG_LON_EQUATOR = 111320

export const EMPTY = { type: 'FeatureCollection', features: [] }

// Hücre merkezinden 150 m'lik kare halkası üretir
function cellRing(c) {
    const dLat = CELL_H / 2 / M_PER_DEG_LAT
    const dLon = CELL_W / 2 / (M_PER_DEG_LON_EQUATOR * Math.cos((c.lat * Math.PI) / 180))
    const w = c.lon - dLon
    const e = c.lon + dLon
    const s = c.lat - dLat
    const n = c.lat + dLat
    return [[w, s], [e, s], [e, n], [w, n], [w, s]]
}

// Tek hücre (seçili hücre çerçevesi için)
export function cellFeature(c) {
    return {
        type: 'Feature',
        properties: { id: c.id },
        geometry: { type: 'Polygon', coordinates: [cellRing(c)] },
    }
}

export function cellsToGeoJSON(cells) {
    return {
        type: 'FeatureCollection',
        features: cells.map((c) => ({
            type: 'Feature',
            id: c.id,
            properties: {
                id: c.id,
                band: c.band,
                cafes: c.cafes,
                score: c.score,
                demand: c.demand,
            },
            geometry: { type: 'Polygon', coordinates: [cellRing(c)] },
        })),
    }
}

export function cafesToGeoJSON(cafes) {
    return {
        type: 'FeatureCollection',
        features: cafes.map((f) => ({
            type: 'Feature',
            id: f.id,
            properties: { id: f.id, name: f.name },
            geometry: { type: 'Point', coordinates: [f.lon, f.lat] },
        })),
    }
}