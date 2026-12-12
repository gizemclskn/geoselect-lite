// Kuş uçuşu uzaklık (m). Kadıköy ölçeğinde düz yaklaşım yeterli; app.py ile aynı formül.
export function distanceM(a, b) {
    const dy = (b.lat - a.lat) * 111050
    const dx = (b.lon - a.lon) * 111320 * Math.cos((a.lat * Math.PI) / 180)
    return Math.hypot(dx, dy)
}
