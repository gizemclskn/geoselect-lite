// Türkçe sayı biçimi: 1.234,5
export const fmt = (n, digits = 0) =>
    Number(n).toLocaleString('tr-TR', {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
    })