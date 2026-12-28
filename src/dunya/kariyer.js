/* KARİYER · ders ustalığı ve "bir blok daha" hesabı. Saf işlevler: yalnız kaydedilmiş gerçek çalışma dakikalarını okur, hiçbir şey yazmaz.
   Ustalık 1–99: ilk seviyeler dakikalarla, son seviyeler haftalarla ölçülür. 99 yaklaşık 417 saattir. */
import { BOLUM, PERDE } from "./icerik/hikaye.js";
export const EN_UST = 99;
export const esik = (sv) => { const n = Math.max(0, Math.min(EN_UST, sv) - 1); return Math.round(30 * n + 2.3 * n * n); };
export function ustalik(dk) { const t = Math.max(0, Number(dk) || 0); let a = 1, b = EN_UST; while (a < b) { const m = (a + b + 1) >> 1; if (esik(m) <= t) a = m; else b = m - 1; } const bas = esik(a), son = a >= EN_UST ? bas : esik(a + 1); return { sv: a, dk: t, kalan: a >= EN_UST ? 0 : Math.ceil(son - t), oran: a >= EN_UST ? 1 : (t - bas) / Math.max(1, son - bas) }; }
export const ustalikAd = (sv) => (sv >= 90 ? "Efsane" : sv >= 70 ? "Dünya klası" : sv >= 50 ? "Yıldız" : sv >= 30 ? "As oyuncu" : sv >= 15 ? "Kadroda" : sv >= 5 ? "Genç yetenek" : "Aday");
/* en yakın ödül: gol, ders seviyesi ya da günün hedefi; hangisi daha azsa o */
export function birBlokDaha({ dersler = [], mac, sev = (x) => ustalik(x.dkToplam) }) { const l = []; if (mac && mac.siradaki > 0 && mac.durum !== "gecti") l.push({ tur: "gol", dk: Math.ceil(mac.siradaki), ad: `${mac.rakip.ad} maçında gol` }); for (const x of dersler) { const u = sev(x); if (u.kalan > 0) l.push({ tur: "seviye", dk: u.kalan, did: x.id, ad: `${x.ad} ${u.sv + 1}. seviye` }); } return l.sort((a, b) => a.dk - b.dk); }

/* ══ İTİBAR ══ eski çalışman da sayılır: tanınmayan hoca kayıttaki ilk dakikadan beri bu yoldadır. Hiçbir sonuç itibarı düşürmez. */
export const UN = [[0, "Tanınmayan hoca"], [12, "Mahallenin hocası"], [25, "Şehrin konuştuğu isim"], [40, "Ülkenin tanıdığı hoca"], [55, "Kıtanın aradığı hoca"], [70, "Dünya hocası"], [85, "Yaşayan efsane"]];
export function itibar({ toplamDk = 0, galibiyet = 0, kupa = 0, olcum = 0, iyi = 0, efsane = 0 }) { const saat = Math.max(0, toplamDk) / 60; const p = 62 * (1 - Math.exp(-saat / 420)) + Math.min(16, galibiyet * 0.6) + Math.min(14, kupa * 2.5) + Math.min(14, olcum * 0.35 + iyi * 0.65) + Math.min(6, efsane * 0.5); const puan = Math.min(100, Math.round(p * 10) / 10); let i = 0; while (i < UN.length - 1 && puan >= UN[i + 1][0]) i++; return { puan, ad: UN[i][1], sira: i, sonraki: UN[i + 1] ? { ad: UN[i + 1][1], kalan: Math.round((UN[i + 1][0] - puan) * 10) / 10 } : null, milli: puan >= 40 }; }

/* ══ SÖZLEŞME ══ kulüp gerçek bir hedef ister: son haftalarının ortalamasından biraz fazlası, asla sıçrama değil */
export function sozlesmeOner({ sonHaftalar = [], planSaat = 20, zorluk = 1, zayif = null, hafta = 6, buyuk = 1 }) { const l = sonHaftalar.filter((n) => n > 0); const ort = l.length ? l.reduce((a, b) => a + b, 0) / l.length / 60 : planSaat * 0.6; /* koşul kişinin kendi ortalamasından kurulur: rahat, dengeli, iddialı */ const kat = [0.8, 0.95, 1.1][Math.max(0, Math.min(2, zorluk))]; const saat = Math.max(3, Math.min(45, Math.round(Math.max(ort, 2.5) * kat * buyuk * 2) / 2)); return { saat, hafta, gereken: Math.max(1, Math.ceil(hafta * 0.66)), ders: zayif, dersDk: zayif ? Math.max(40, Math.round((saat * 60 * [0.1, 0.12, 0.16][Math.max(0, Math.min(2, zorluk))]) / 10) * 10) : 0, zorluk }; }
/* haftaDk(i) o haftanın dakikası, dersDk(i) zayıf dersin dakikası; hedef haftaların onda yedisi yeter: hasta olunan hafta sözleşme yakmaz */
export function sozlesmeDurum(s, { haftaDk, dersDk = () => 0, kat = () => 1, gecen = 0 }) { let tut = 0; const h = []; for (let i = 0; i < Math.min(gecen, s.hafta); i++) { const ok = haftaDk(i) >= s.saat * 60 * kat(i) && (!s.ders || dersDk(i) >= s.dersDk * Math.min(1, kat(i))); h.push(ok); if (ok) tut++; } const kalan = s.hafta - h.length; return { haftalar: h, tut, gereken: s.gereken, kalan, sonuc: tut >= s.gereken ? "tuttu" : tut + kalan < s.gereken ? "tutmadi" : "suruyor" }; }

/* ══ BÖLÜMLER ══ her on gerçek saat hikâyenin bir bölümünü açar (metinler icerik/hikaye.js) */
export { BOLUM, PERDE };
export function bolumler(toplamDk) { const n = Math.floor(Math.max(0, toplamDk) / 600); const acik = Math.min(BOLUM.length, n + 1); return { acik, no: acik, ad: BOLUM[acik - 1][0], yazi: BOLUM[acik - 1][1], perde: PERDE.filter((p) => p[0] <= acik).pop()[1], kalan: acik >= BOLUM.length ? 0 : 600 - (Math.max(0, toplamDk) % 600), toplam: BOLUM.length }; }

/* ══ BASAMAKLAR (37) ══ kariyer yükseldikçe stat, ışık, kalabalık ve ses değişir. Basamak itibardan, milli görevden ve oynanan kupadan çıkar; itibar gibi hiç geri gitmez */
export const BASAMAK = [
  { ad: "Küçük stat", dolu: 0.34, isik: 0.66, ton: [1.16, 0.96, 0.70], ses: 0.55, yazi: "Tribünün üçte biri dolar, ışıklar sarı yanar." },
  { ad: "Birinci lig", dolu: 0.56, isik: 0.82, ton: [1.08, 0.98, 0.84], ses: 0.72, yazi: "Yarısı dolu tribün, daha güçlü ışıklar." },
  { ad: "Avrupa geceleri", dolu: 0.80, isik: 0.96, ton: [1, 1, 1], ses: 0.88, yazi: "Beyaz ışıklar, dolu tribün, uzun tezahüratlar." },
  { ad: "Milli takım", dolu: 0.93, isik: 1.06, ton: [0.97, 1, 1.05], ses: 1, yazi: "Bütün ülke tribünde, ses hiç kesilmez." },
  { ad: "Dünya finali", dolu: 1, isik: 1.16, ton: [0.95, 1, 1.09], ses: 1.12, yazi: "Tek boş koltuk yok, bütün ışıklar sende." },
];
export const basamakBul = ({ puan = 0, milli = false, dunya = false }) => (dunya ? 4 : milli ? 3 : puan >= 40 ? 2 : puan >= 25 ? 1 : 0);
