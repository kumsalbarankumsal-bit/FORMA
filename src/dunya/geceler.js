/* NADİR GECELER · 40 dakikayı geçen her çalışma o gece için bir çekiliş hakkıdır; sonuç günün kaçıncı çalışması olduğundan tohumlanır; silip yeniden kaydetmek sonucu değiştirmez. Kazanılan gece ertesi öğlene kadar sürer.
   Olasılıklar burada yazdığı gibi ekranda da yazar. Uyku penceresindeki seans çekilişe girmez. Hiçbir şey kaydedilmez: kayıttan yeniden hesaplanır. */
import { tohumla, gunEkle } from "./turnuva.js";
export const NADIR = [
  ["kar", "Karlı gece", 3, "Çizgiler bir kaybolup bir görünüyor. Turuncu top masada hazır.", (a) => a === 12 || a <= 3],
  ["firtina", "Fırtına", 2, "Uzakta şimşek çakıyor, tabela sallanıyor. Maç yine de oynanacak.", () => true],
  ["isiksiz", "Işıkların söndüğü gece", 1, "Jeneratör durdu. Sahayı yalnız tribündeki telefonlar aydınlatıyor.", () => true],
  ["sis", "Sisli gece", 2, "Karşı tribün yok oldu. Sesi geliyor, kendisi görünmüyor.", (a) => a >= 10 || a <= 4],
  ["dolunay", "Dolunay", 2, "Yağmur dindi, bulutlar açıldı. Çim gümüş gibi.", () => true],
];
export const ESIK_DK = 40; export const oranYazi = (n) => `yüzde ${n}`;
const cek = (n, t) => { const a = Number(t.slice(5, 7)); const r = tohumla(`gece|${n}|${t}`)() * 100; let k = 0; for (const [id, , p, , uy] of NADIR) { if (!uy(a)) continue; k += p; if (r < k) return id; } return null; };
export function geceler(d, bugun, simdi = 720, uykuda = null) { const bas = d.y82 && d.y82.geceBas; if (!bas) return { bu: null, acilan: {} }; const acilan = {}; let sonuc = null; const an = d.antrenman || {}; for (const t of Object.keys(an).sort()) { if (t < bas) continue; let n = 0; for (const s of an[t] || []) { if (!s || !(s.dakika >= ESIK_DK)) continue; if (uykuda && uykuda(s, t)) continue; const g = cek(n++, t); if (!g) continue; if (!acilan[g]) acilan[g] = { ilk: t, sayi: 0 }; acilan[g].sayi++; if (t === bugun || (t === gunEkle(bugun, -1) && simdi < 720)) sonuc = g; } } return { bu: sonuc, acilan }; }
