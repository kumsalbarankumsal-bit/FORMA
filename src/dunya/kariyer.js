/* KARİYER · ders ustalığı ve "bir blok daha" hesabı. Saf işlevler: yalnız kaydedilmiş gerçek çalışma dakikalarını okur, hiçbir şey yazmaz.
   Ustalık 1–99: ilk seviyeler dakikalarla, son seviyeler haftalarla ölçülür. 99 yaklaşık 417 saattir. */
export const EN_UST = 99;
export const esik = (sv) => { const n = Math.max(0, Math.min(EN_UST, sv) - 1); return Math.round(30 * n + 2.3 * n * n); };
export function ustalik(dk) { const t = Math.max(0, Number(dk) || 0); let a = 1, b = EN_UST; while (a < b) { const m = (a + b + 1) >> 1; if (esik(m) <= t) a = m; else b = m - 1; } const bas = esik(a), son = a >= EN_UST ? bas : esik(a + 1); return { sv: a, dk: t, kalan: a >= EN_UST ? 0 : Math.ceil(son - t), oran: a >= EN_UST ? 1 : (t - bas) / Math.max(1, son - bas) }; }
export const ustalikAd = (sv) => (sv >= 90 ? "Efsane" : sv >= 70 ? "Dünya klası" : sv >= 50 ? "Yıldız" : sv >= 30 ? "As oyuncu" : sv >= 15 ? "Kadroda" : sv >= 5 ? "Genç yetenek" : "Aday");
/* en yakın ödül: gol, ders seviyesi ya da günün hedefi; hangisi daha azsa o */
export function birBlokDaha({ dersler = [], mac }) { const l = []; if (mac && mac.siradaki > 0 && mac.durum !== "gecti") l.push({ tur: "gol", dk: Math.ceil(mac.siradaki), ad: `${mac.rakip.ad} maçında gol` }); for (const x of dersler) { const u = ustalik(x.dkToplam); if (u.kalan > 0) l.push({ tur: "seviye", dk: u.kalan, did: x.id, ad: `${x.ad} ${u.sv + 1}. seviye` }); } return l.sort((a, b) => a.dk - b.dk); }
