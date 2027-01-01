/* OYUN ODASI · oyun süresi. Oyun da bir maç gibi oynanır: yarılar, devre arası, son düdük. Süreyi uygulama tutar, arayı o verir, bitişi o çalar.
   Saf hesap: ekran, ses ve bildirim bilmez (arayuz/oyunKatman.jsx yürütür). Saat gerçek saattir; uygulama kapanıp açılsa da kaymaz.
   Hak: her günün bir taban süresi vardır, üstüne o günkü gerçek ders dakikası süre açar. Hak hiçbir şeyi kilitlemez, yalnız ölçer.
   Ödül oyuna değil bırakmaya verilir: hak içinde kalıp düdükte (ya da tek uzatmada) bırakana yeşil kart. Kartın sandığı da yine ders dakikasıyla açılır.
   Durum d.y86: ayar · mac (süren maç) · oto (Mac'in kendiliğinden gördüğü oyun) · gun (biten oyunlar) · oyunlar (adlar). Bilinmeyen alan silinmez. */
import { DK, GUN_MS, gunAdi, saatMs, saatAdi, sayacYaz } from "./etut.js";
export const HAK0 = { hici: 60, hsonu: 120, ders: 50, oyun: 10, tavan: 180 };
export const EN_AZ = 10, EN_COK = 240, TOLERANS = 3, UZATMA = 10, CEVAP = 45, DONUS = 15, DONUS_DK = 25, SERI = 5, OTO_EN_AZ = 3;
export const SURELER = [25, 50, 90];
const nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {}), dizi = (x) => (Array.isArray(x) ? x : []), kis = (v, a, b) => Math.max(a, Math.min(b, v)), say = (v, o) => (Number.isFinite(Number(v)) && v !== null && v !== "" ? Number(v) : o);

/* ══ KAYIT ══ */
export function y86Al(d) {
  const y = nes(d && d.y86), a = nes(y.ayar), h = nes(a.hak);
  return { ayar: { sure: 50, ara: true, oto: true, ...a, hak: { hici: kis(say(h.hici, HAK0.hici), 0, 600), hsonu: kis(say(h.hsonu, HAK0.hsonu), 0, 600), ders: kis(say(h.ders, HAK0.ders), 10, 180), oyun: kis(say(h.oyun, HAK0.oyun), 0, 60), tavan: kis(say(h.tavan, HAK0.tavan), 15, 720) } },
    mac: y.mac && y.mac.id && dizi(y.mac.blok).length ? y.mac : null, oto: y.oto && y.oto.bas ? y.oto : null, gun: nes(y.gun), oyunlar: dizi(y.oyunlar).filter((q) => q && q.ad), kim: nes(y.kim) };
}
export const y86Yaz = (d, ek) => ({ ...d, y86: { ...nes(d.y86), ...ek } });
export const macAl = (d) => y86Al(d).mac;
const macYaz = (d, ek) => { const m = macAl(d); return m ? y86Yaz(d, { mac: { ...m, ...ek } }) : d; };
export const gunListe = (d, t) => dizi(y86Al(d).gun[t]).filter((k) => k && k.id);
const kayitYaz = (d, t, f) => { const g = y86Al(d).gun; return y86Yaz(d, { gun: { ...g, [t]: f(dizi(g[t])) } }); };
const adDuz = (s) => String(s || "").replace(/\s+/g, " ").trim().slice(0, 40);
/* son oynanan başa gelir; ad bir kez durur */
function adYaz(d, ad, now) { const a = adDuz(ad); if (!a) return d; const L = y86Al(d).oyunlar, k = (s) => s.toLocaleLowerCase("tr"), e = L.find((q) => k(q.ad) === k(a)); return y86Yaz(d, { oyunlar: [{ ...(e || {}), ad: e ? e.ad : a, n: ((e && e.n) || 0) + 1, son: now }, ...L.filter((q) => q !== e)].slice(0, 24) }); }

/* ══ HAK ══ taban + o günkü dersin açtığı süre, tavanla sınırlı */
export const haftaSonu = (t) => { const g = new Date(saatMs(t, 12)).getDay(); return g === 0 || g === 6; };
export function canliDk(d, now, t) { const y = y86Al(d); let ms = 0; if (y.mac && gunAdi(y.mac.bas) === t) ms += simdi(y.mac, now).oynanan; if (y.oto && gunAdi(y.oto.bas) === t) ms += Math.max(0, (y.oto.son || now) - y.oto.bas - (y.oto.bos || 0)); return ms / DK; }
export function hakHesap(d, t, dersDk, now) {
  const h = y86Al(d).ayar.hak, taban = haftaSonu(t) ? h.hsonu : h.hici, kazanc = Math.floor((Math.max(0, dersDk) / h.ders) * h.oyun + 1e-6);
  const toplam = Math.min(Math.max(h.tavan, taban), taban + kazanc), kul = gunListe(d, t).reduce((n, k) => n + (k.dk || 0), 0) + (now ? canliDk(d, now, t) : 0);
  return { taban, kazanc: toplam - taban, toplam, kul: Math.round(kul), kalan: Math.round(toplam - kul), dolu: taban + kazanc >= Math.max(h.tavan, taban), h };
}
/* şu kadar oyun için kaç dakika ders gerekir */
export const dersIcin = (dk, h) => (h.oyun > 0 ? Math.ceil((dk / h.oyun) * h.ders / 5) * 5 : 0);

/* ══ MAÇ ══ istenen dakika yarılara bölünür: otuza kadar tek yarı, yüze kadar iki, sonrası kırk beşi geçmeyen yarılar */
export const yariSay = (dk) => (dk <= 30 ? 1 : dk <= 100 ? 2 : Math.ceil(dk / 45));
export const araDk = (dk) => { const y = dk / yariSay(dk); return y > 35 ? 10 : 5; };
export function macKur({ dk, ad = "", ara = true, bas, hak = null, cihaz = null }, now) {
  const D = kis(Math.round(dk), EN_AZ, EN_COK), n = ara ? yariSay(D) : 1, m = araDk(D), b0 = bas || now, L = []; let t = b0;
  for (let i = 0; i < n; i++) { const s = Math.round(D / n * (i + 1)) - Math.round(D / n * i); L.push({ id: "y" + (i + 1), tip: "yari", no: i + 1, bas: t, bit: t + s * DK }); t += s * DK; if (i < n - 1) { L.push({ id: "a" + (i + 1), tip: "ara", bas: t, bit: t + m * DK }); t += m * DK; } }
  return { id: "m" + Math.floor(now).toString(36), ad: adDuz(ad), bas: b0, dk: D, blok: L, hak, cihaz, haber: "" };
}
export const sonDuduk = (m) => m.blok[m.blok.length - 1].bit;
const oyunMu = (b) => b.tip !== "ara";
/* now anına kadar oynanan süre (ms); son düdükten sonrası da oynanmış sayılır, çünkü "bıraktım" denmemiştir */
function oynanan(m, now) { let ms = 0; for (const b of m.blok) if (oyunMu(b)) ms += Math.max(0, Math.min(now, b.bit) - b.bas); return ms + Math.max(0, now - sonDuduk(m)); }
export function simdi(m, now0) {
  const now = m.dur || now0, B = m.blok, son = sonDuduk(m), n = B.filter((b) => b.tip === "yari").length, oy = oynanan(m, now), planli = Math.min(oy, m.dk * DK);
  const o = { n, oynanan: oy, son, dakika: Math.min(90, Math.floor((planli / (m.dk * DK)) * 90 + 1e-6)), ek: 0, dur: !!m.dur, kalanOyun: 0 }; for (const b of B) if (oyunMu(b)) o.kalanOyun += Math.max(0, b.bit - Math.max(now, b.bas));
  if (now < B[0].bas) return { ...o, faz: "once", i: -1, b: B[0], kalan: B[0].bas - now, gecen: 0 };
  const i = B.findIndex((b) => now >= b.bas && now < b.bit);
  if (i >= 0) { const b = B[i]; return { ...o, faz: m.dur ? "dur" : b.tip, tip: b.tip, i, b, no: b.no || n, kalan: b.bit - now, gecen: now - b.bas, ek: b.tip === "uzatma" ? Math.floor((now - b.bas) / DK) + 1 : 0, sonYari: b.tip === "yari" && b.no === n, sonraki: B[i + 1] || null }; }
  const g = now - son; return { ...o, faz: g < TOLERANS * DK ? "duduk" : "gec", i: B.length, b: B[B.length - 1], no: n, kalan: 0, gecen: g, gecDk: Math.floor(g / DK), uzVar: !m.uz };
}
/* yaklaşan ya da değişen evreleri bir kez haber verir; cihazlar ve yeniden açılışlar aynı haberi yinelemez */
export function adim(d, now) {
  const m = macAl(d); if (!m || m.dur) return { d, olay: [] }; const s = simdi(m, now); if (s.faz === "once") return { d, olay: [] };
  if (s.faz === "gec" && s.gecen > CEVAP * DK) { const t = gunAdi(m.bas), k = { ...kayit(m, sonDuduk(m), null), soru: 1, k: "" }; return { d: kayitYaz(y86Yaz(adYaz(d, m.ad, m.bas), { mac: null }), t, (l) => [...l, k]), olay: [{ ne: "cevapsiz", k }] }; }
  const L = s.faz === "gec" ? [`gec${Math.floor((s.gecen / DK - TOLERANS) / 10)}`, "gec"] : s.faz === "duduk" ? ["duduk" + (m.uz ? 2 : 1), "duduk"] : s.sonYari && s.kalan <= 5 * DK && s.b.bit - s.b.bas > 8 * DK ? ["son5", "son5"] : [s.b.id, s.faz];
  if (m.haber === L[0]) return { d, olay: [] }; return { d: macYaz(d, { haber: L[0] }), olay: [{ ne: L[1], b: s.b, s, ilk: !m.haber, gecikti: s.faz !== "gec" && s.faz !== "duduk" && L[1] !== "son5" && s.gecen > 90000 }] };
}
export const baslat = (d, m) => adYaz(y86Yaz(d, { mac: m, oto: null }), m.ad, m.bas);
export const duraklat = (d, now) => { const m = macAl(d); return !m || m.dur || now < m.bas || now >= sonDuduk(m) ? d : macYaz(d, { dur: now }); };
export function surdur(d, now) { const m = macAl(d); if (!m || !m.dur) return d; const f = Math.max(0, now - m.dur); return macYaz(d, { dur: null, bekledi: (m.bekledi || 0) + f, blok: m.blok.map((b) => (b.bit <= m.dur ? b : { ...b, bas: b.bas >= m.dur ? b.bas + f : b.bas, bit: b.bit + f, ...(b.bas < m.dur ? { bos: (b.bos || 0) + f } : {}) })) }); }
/* devre arasını bitirip sıradaki yarıya geç: kalan program öne gelir */
export function araGec(d, now) { const m = macAl(d); if (!m) return d; const s = simdi(m, now); if (s.faz !== "ara") return d; const f = s.b.bit - now; return macYaz(d, { blok: m.blok.map((b, j) => (j < s.i ? b : j === s.i ? { ...b, bit: now } : { ...b, bas: b.bas - f, bit: b.bit - f })) }); }
/* uzatma: tek sefer, on dakika. Düdükten sonra istenirse düdük anından sayılır */
export function uzat(d, now, dk = UZATMA) { const m = macAl(d); if (!m || m.uz || m.dur) return d; const t = sonDuduk(m); if (now - t > TOLERANS * DK) return d; return macYaz(d, { uz: dk, blok: [...m.blok, { id: "u1", tip: "uzatma", bas: t, bit: t + dk * DK }] }); }

/* ══ BİTİŞ ══ yeşil kart: hak içinde kalıp düdükte ya da tek uzatmada bırakana. Sarı kart bir şey götürmez, yalnız görünür */
export function kartBul({ dk, gc, hak, kay, gece }) { if (kay || dk < EN_AZ) return ""; if (gc > TOLERANS || (hak != null && dk > hak + 10)) return "s"; return !gece && (hak == null || dk <= hak + TOLERANS) ? "y" : ""; }
function kayit(m, an, yatis) {
  const son = sonDuduk(m), b0 = m.blok.reduce((n, b) => n + (b.bos || 0), 0), dk = Math.round((oynanan(m, an) - b0) / DK), gc = Math.max(0, Math.round((an - son) / DK)), uz = m.uz ? kis(Math.round((an - (son - m.uz * DK)) / DK), 0, m.uz) : 0;
  const k = { id: m.id, ad: m.ad, bas: m.bas, bit: Math.round(an), dk, pl: m.dk, hak: m.hak }; if (uz) k.uz = uz; if (gc > 0) k.gc = gc; if (an < son - 2 * DK) k.er = 1; k.k = kartBul({ dk, gc, hak: m.hak, gece: yatis != null && an > yatis }); return k;
}
/* şu an bırakılsa çıkacak kart: ekran ve bildirim aynı sözü versin */ export const kartOlur = (m, an, yatis) => kayit(m, an, yatis).k;
/* an: gerçekte bırakılan an (sonradan söylenebilir). Üç dakikadan kısa deneme kayda geçmez */
export function bitir(d, now, { an = now, yatis = null } = {}) { const m = macAl(d); if (!m) return { d, k: null }; const t0 = m.dur ? Math.min(an, m.dur) : an, k = kayit(m, Math.max(m.bas, t0), yatis); if (k.dk < 3) return { d: y86Yaz(d, { mac: null }), k: null }; return { d: kayitYaz(y86Yaz(d, { mac: null }), gunAdi(m.bas), (l) => [...l.filter((q) => q.id !== k.id), k]), k }; }
/* cevapsız kalan düdük: "zamanında bıraktım" ya da "şu kadar geçti" */
export function cevapla(d, t, id, gec, yatis = null) { const k = gunListe(d, t).find((q) => q.id === id); if (!k) return { d, k: null }; const { soru: _, ...x } = k, gc = Math.max(0, Math.round(gec)), y = { ...x, dk: k.dk + gc, bit: k.bit + gc * DK }; if (gc) y.gc = gc; y.k = kartBul({ dk: y.dk, gc, hak: k.hak, gece: yatis != null && y.bit > yatis }); return { d: kayitYaz(d, t, (l) => l.map((q) => (q && q.id === id ? y : q))), k: y }; }
export const sorular = (d, now) => { const L = [], g = y86Al(d).gun; for (let i = 0; i < 4; i++) { const t = gunAdi(now - i * GUN_MS); for (const k of dizi(g[t])) if (k && k.soru) L.push({ t, k }); } return L; };
/* elle: konsolda, telefonda, arkadaşta oynanan */
export function elleYaz(d, { ad, dk, bit }, now) { const D = kis(Math.round(dk), 1, 720), b = bit || now, k = { id: "e" + Math.floor(now).toString(36), ad: adDuz(ad), bas: b - D * DK, bit: b, dk: D, kay: "elle", k: "" }; return { d: kayitYaz(adYaz(d, ad, now), gunAdi(k.bas), (l) => [...l, k]), k }; }
export const sil = (d, t, id) => kayitYaz(d, t, (l) => l.filter((q) => q && q.id !== id));
export const duzelt = (d, t, id, ek) => kayitYaz(d, t, (l) => l.map((q) => (q && q.id === id ? { ...q, ...ek, ...(ek.dk != null && ek.dk !== q.dk ? { bit: q.bas + ek.dk * DK, kay: q.kay || "elle", k: q.k === "y" ? "" : q.k } : {}) } : q)));

/* ══ KENDİLİĞİNDEN ÖLÇÜM ══ Mac öndeki oyunu bildirir: { ad, kim } ya da null. Maç kuruluysa yalnız bitişi doğrular, değilse süre arkada birikir */
/* menü çubuğu, çentik, sekme başlığı: oyunun tek satırlık hâli */
export function satir(d, now) {
  const y = y86Al(d), m = y.mac; if (!m) return y.oto ? { ad: y.oto.ad, faz: "oto", sayi: `${Math.max(1, Math.floor((now - y.oto.bas) / DK))} dk`, alt: "Süre kurmadın", ana: "Süre kur", uz: "", oran: -1, mola: false } : null;
  const s = simdi(m, now), dd = s.faz === "gec" || s.faz === "duduk", top = (m.dk + (m.uz || 0)) * DK; return { ad: s.faz === "ara" ? "Devre arası" : m.ad || "Oyun", faz: s.faz, sayi: s.faz === "gec" ? "+" + sayacYaz(s.gecen) : s.faz === "duduk" ? "0:00" : sayacYaz(s.kalan), alt: dd ? "Son düdük çaldı" : s.faz === "ara" ? `${s.sonraki ? `${s.sonraki.no}. yarı` : "Devam"} ${saatAdi(s.b.bit)}` : s.faz === "dur" ? "Duraklatıldı" : s.sonraki ? `Devre arası ${saatAdi(s.b.bit)}` : `Son düdük ${saatAdi(s.son)}`,
    ana: dd ? "Bıraktım" : s.faz === "ara" ? (s.sonraki ? `${s.sonraki.no}. yarıya geç` : "Sürdür") : s.faz === "dur" ? "Sürdür" : "Duraklat", uz: s.faz === "duduk" && s.uzVar ? `${UZATMA} dk uzat` : "", oran: dd ? 1 : kis(1 - s.kalanOyun / top, 0, 1), mola: s.faz === "ara" || s.faz === "dur" };
}
export const OTO_BOSLUK = 3 * DK;
export function otoAdim(d, oyun, now) {
  const y = y86Al(d); if (!y.ayar.oto || y.mac) return y.oto ? otoKapat(d, now) : { d, olay: [] };
  const o = y.oto; if (o && ((oyun && oyun.ad !== o.ad) || now - o.son > OTO_BOSLUK)) { const r = otoKapat(d, now); return oyun ? { d: y86Yaz(r.d, { oto: { ad: oyun.ad, kim: oyun.kim || "", bas: now, son: now, uy: 0 } }), olay: r.olay } : r; }
  if (!oyun) return { d, olay: [] }; if (!o) return { d: y86Yaz(d, { oto: { ad: oyun.ad, kim: oyun.kim || "", bas: now, son: now, uy: 0 } }), olay: [] };
  const dk = (now - o.bas) / DK, uy = Math.floor(dk / 30) + (dk >= 5 ? 1 : 0); return { d: y86Yaz(d, { oto: { ...o, son: now, uy } }), olay: uy > (o.uy || 0) ? [{ ne: "plansiz", ad: o.ad, dk: Math.round(dk) }] : [] };
}
export function otoKapat(d, now) { const o = y86Al(d).oto; if (!o) return { d, olay: [] }; const dk = Math.round(((o.son || now) - o.bas) / DK), y = y86Yaz(d, { oto: null }); if (dk < OTO_EN_AZ) return { d: y, olay: [] }; const k = { id: "o" + Math.floor(o.bas).toString(36), ad: adDuz(o.ad), bas: o.bas, bit: o.son, dk, kay: "oto", k: "", ...(o.kim ? { kim: o.kim } : {}) }; return { d: kayitYaz(adYaz(y, o.ad, now), gunAdi(o.bas), (l) => [...l, k]), olay: [{ ne: "otoBitti", k }] }; }

/* ══ ÖDÜL ══ günün ilk yeşil kartı bir sandık; düdükten sonra on beş dakika içinde derse oturana gümüş; her beş kartta bir altın sandık */
export const kartSay = (d) => { let n = 0; const g = y86Al(d).gun; for (const t in g) for (const k of dizi(g[t])) if (k && k.k === "y") n++; return n; };
export function temizSeri(d) { const L = []; const g = y86Al(d).gun; for (const t in g) for (const k of dizi(g[t])) if (k && !k.soru && (k.k === "y" || k.k === "s")) L.push(k); L.sort((a, b) => b.bit - a.bit); let n = 0; for (const k of L) { if (k.k !== "y") break; n++; } return n; }
const sandikAl = (d) => dizi(d.oyun && d.oyun.sandikEk), sandikYaz = (d, l) => ({ ...d, oyun: { ...(d.oyun || {}), sandikEk: l } });
export const donusDersi = (d, k) => { for (const t of new Set([gunAdi(k.bit), gunAdi(k.bit + 3 * 36e5)])) for (const s of dizi((d.antrenman || {})[t])) { const dk = s && Number(s.dakika); if (!dk || dk < DONUS_DK || !s.ts) continue; const b = s.ts - dk * DK; if (b >= k.bit - 3 * DK && b <= k.bit + (DONUS + 3) * DK) return s; } return null; };
export function odulIsle(d, now) {
  let y = d; const olay = []; for (const t of [gunAdi(now - GUN_MS), gunAdi(now)]) for (const k0 of gunListe(y, t)) {
    if (k0.k !== "y") continue; let k = k0; const isaret = (ek) => { k = { ...k, ...ek }; y = kayitYaz(y, t, (l) => l.map((q) => (q && q.id === k.id ? k : q))); };
    if (!k.o) { const ilk = !gunListe(y, t).some((q) => q.id !== k.id && q.o && q.o !== "-"); if (ilk) { y = sandikYaz(y, [...sandikAl(y), { id: "y86:" + k.id, tur: "tahta", kaynak: "Yeşil kart", tarih: t }]); olay.push({ ne: "sandik", tur: "tahta", k }); } isaret({ o: ilk ? "tahta" : "-" });
      const n = kartSay(y); if (n % SERI === 0 && !sandikAl(y).some((q) => q && q.id === "y86s:" + n)) { y = sandikYaz(y, [...sandikAl(y), { id: "y86s:" + n, tur: "altin", kaynak: `${n}. yeşil kart`, tarih: t }]); olay.push({ ne: "seri", tur: "altin", n, k }); } }
    if (k.o === "tahta" && now - k.bit < 5 * 36e5 && donusDersi(y, k)) { const L = sandikAl(y), id = "y86:" + k.id; if (L.some((q) => q && q.id === id)) { y = sandikYaz(y, L.map((q) => (q && q.id === id ? { ...q, tur: "gumus", kaynak: "Yeşil kart, sonra ders" } : q))); olay.push({ ne: "donus", tur: "gumus", k }); } isaret({ o: "gumus" }); }
  } return { d: y, olay };
}

/* ══ GÖRÜNÜM ══ haftanın günleri, oyun oyun toplam */
export function hafta(d, pzt, dersDk, now) { const t0 = saatMs(pzt, 12), G = [], A = {}; for (let i = 0; i < 7; i++) { const t = gunAdi(t0 + i * GUN_MS), L = gunListe(d, t); for (const k of L) { const a = k.ad || "Oyun"; A[a] = (A[a] || 0) + k.dk; } G.push({ t, oyun: Math.round(L.reduce((n, k) => n + k.dk, 0) + (now ? canliDk(d, now, t) : 0)), ders: Math.round(dersDk(t) || 0), y: L.filter((k) => k.k === "y").length, s: L.filter((k) => k.k === "s").length, L }); }
  return { G, oyun: G.reduce((n, g) => n + g.oyun, 0), ders: G.reduce((n, g) => n + g.ders, 0), y: G.reduce((n, g) => n + g.y, 0), s: G.reduce((n, g) => n + g.s, 0), ad: Object.entries(A).sort((a, b) => b[1] - a[1]) }; }

/* "45 dakika oynayacağım" · "1,5 saat oyun" · "akşam 21'e kadar oynayacağım" → dakika */
export function oyunCumlesi(metin, now) { const m = String(metin || "").toLocaleLowerCase("tr"); if (!/\boyna|\boyun/.test(m)) return null; let r = /(\d{1,3})\s*(?:dk|dakika)/.exec(m); if (r) return kis(Number(r[1]), EN_AZ, EN_COK); r = /(\d(?:[.,]\d)?|bir buçuk|iki buçuk|yarım|bir|iki|üç)\s*saat/.exec(m); if (r) { const n = { "bir buçuk": 1.5, "iki buçuk": 2.5, "yarım": 0.5, bir: 1, iki: 2, "üç": 3 }[r[1]] || Number(r[1].replace(",", ".")); return kis(Math.round(n * 60), EN_AZ, EN_COK); }
  r = /(\d{1,2})(?:[.:](\d{2}))?\s*['’]?\s*(?:e|a|ye|ya)\s+kadar/.exec(m); if (r && now) { const x = new Date(now); let b = new Date(x.getFullYear(), x.getMonth(), x.getDate(), Number(r[1]), Number(r[2]) || 0).getTime(); if (b < now && Number(r[1]) <= 12) b += 12 * 36e5; if (b > now) return kis(Math.round((b - now) / DK), EN_AZ, EN_COK); } return null; }
