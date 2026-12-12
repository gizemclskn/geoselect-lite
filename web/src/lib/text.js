// Arama için metni sadeleştirir: küçük harf, aksansız, ı → i
// "Kadıköy" → "kadikoy", "İstanbul" → "istanbul"
export const fold = (s) =>
    String(s)
        .toLocaleLowerCase('tr-TR')
        .normalize('NFD')
        .replace(/\p{M}/gu, '')
        .replace(/ı/g, 'i')