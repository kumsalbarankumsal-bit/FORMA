/* ADRES · forma:// ile dışarıdan komut: Kestirmeler uygulaması, Sapphire'in çentik düğmeleri, Raycast, Siri.
   forma://dugme (kur, mola ver ya da derse dön: hangisi gerekiyorsa) · etut · etut/9-17 · mola · don · oyun · oyun/45 · sure · sure/biyoloji · muzik · muzik/lofi · sonraki · yaz · ac */
import { saatAraligi } from "./etut.js";
export const ADRESLER = [["Ders düğmesi", "dugme", "Etüt yoksa kurar, dersteysen mola verir, moladaysan derse döndürür"], ["Etüt kur", "etut", "Saatlerin yazılı gelir"], ["Süre tut", "sure", "Programsız, hemen başlar"], ["Mola ver", "mola", "Dakikalar yazılır, sayaç molaya geçer"], ["Derse dön", "don", "Mola biter, ders başlar"], ["Oyun süresi", "oyun", "Oyun odasını açar; sonuna /45 eklersen kırk beş dakika hazır gelir"], ["Müzik", "muzik", "Salonun müziğini açar, kapatır"]];
export function adresOku(url) {
  let y; try { y = decodeURIComponent(String(url)).replace(/^forma:\/*/i, "").replace(/[/?#]+$/, ""); } catch (e) { return null; } const i = y.search(/[/?]/), ad = (i < 0 ? y : y.slice(0, i)).toLowerCase(), ek = i < 0 ? "" : y.slice(i + 1).replace(/^(saat|ders|ad|id)=/, "").slice(0, 40);
  switch (ad) {
    case "": case "ac": return { goster: 1, s: "ana" };
    case "etut": { const q = ek && saatAraligi(ek); return { goster: 1, etut: q ? { saat: q } : 1 }; }
    case "dugme": case "mola": case "don": return { etut: { eylem: ad } };
    case "sure": return { etut: { sure: 1, ...(ek ? { ad: ek } : {}) } };
    case "oyun": { const n = Number((/\d{1,3}/.exec(ek) || [])[0]); return { goster: 1, oyun: n ? { dk: n } : 1 }; }
    case "muzik": return { muzik: /^[a-z]{2,8}$/.test(ek) ? ek : 1 };
    case "sonraki": return { muzik: 2 };
    case "yaz": return { goster: 1, elle: 1 };
    default: return null;
  }
}
