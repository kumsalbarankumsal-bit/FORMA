/* ETÜT · gün modu. "9–17 çalışacağım" denince dersi kendisi başlatan, molayı veren, mola bitince derse geri çağıran programın hesabı.
   Saf hesap: ekran, ses ve bildirim bilmez. Seansın kendisi uygulamanın kendi odak seansıdır (Y: başlat, bitir, vazgeç); burada yeni ödül, yeni dakika yoktur.
   Saat gerçek saattir: program duvardaki okul zili gibi işler, uygulama kapanıp açılsa da kaymaz.
   Dürüstlük: ders boyunca masada olduğuna dair tek bir iz bile yoksa dakika kendiliğinden yazılmaz; "masadaydım" demeni bekler (d.y84.bek). Program hiç durmaz.
   Durum d.y84: ayar (son kullanılan düzen) · etut (süren program) · gun (biten günlerin özeti) · bek (onay bekleyen dersler). Bilinmeyen alan silinmez. */
export const DK = 6e4, SA = 36e5, GUN_MS = 864e5;
export const EN_AZ_DERS = 15, ACIK_HEDEF = 120, ACIK_TAVAN = 180, BEK_GUN = 7;
export const RITIM = [
  { id: "50-10", ders: 50, mola: 10, ad: "50 / 10", not: "Ders saati gibi: elli dakika ders, on dakika teneffüs" },
  { id: "25-5", ders: 25, mola: 5, uzun: [4, 20], ad: "25 / 5", not: "Pomodoro: dört turda bir yirmi dakikalık uzun ara" },
  { id: "40-10", ders: 40, mola: 10, ad: "40 / 10", not: "Okul zili: kırk dakika ders, on dakika teneffüs" },
  { id: "90-20", ders: 90, mola: 20, ad: "90 / 20", not: "Derin çalışma: uzun blok, uzun ara" },
];
export const TUR_SIRA = ["hucumHareketleri", "bitiricilik", "duranTop"]; /* aynı ders günde ikinci kez gelince soru, üçüncüde tekrar */
const nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {}), dizi = (x) => (Array.isArray(x) ? x : []);
const kis = (v, a, b) => Math.max(a, Math.min(b, v)), z2 = (n) => String(n).padStart(2, "0");
export const gunAdi = (ms) => { const x = new Date(ms); return `${x.getFullYear()}-${z2(x.getMonth() + 1)}-${z2(x.getDate())}`; };
export const saatAdi = (ms) => { const x = new Date(ms); return `${z2(x.getHours())}.${z2(x.getMinutes())}`; };
/* 9.5 → o günün 09.30'u */
export const saatMs = (gun, saat) => { const [y, a, g] = gun.split("-").map(Number); return new Date(y, a - 1, g, 0, Math.round(saat * 60)).getTime(); };
export const saatOku = (s) => { const m = /^(\d{1,2})[.:](\d{2})$/.exec(String(s || "").trim()); return m && Number(m[1]) < 24 && Number(m[2]) < 60 ? Number(m[1]) + Number(m[2]) / 60 : null; };
/* 24:13 ya da 1:02:09 */ export const sayacYaz = (ms) => { const s = Math.max(0, Math.ceil(ms / 1000 - 0.02)), h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), z = (n) => String(n).padStart(2, "0"); return h ? `${h}:${z(m)}:${z(s % 60)}` : `${z(m)}:${z(s % 60)}`; };
export const saatYazi = (h) => `${z2(Math.floor(h + 1e-6))}:${z2(Math.round((h % 1) * 60) % 60)}`;

/* ══ KAYIT ══ */
export function y84Al(d) { const y = nes(d && d.y84); return { ayar: nes(y.ayar), etut: y.etut && dizi(y.etut.blok).length ? y.etut : null, gun: nes(y.gun), bek: dizi(y.bek).filter((b) => b && b.id && b.t), }; }
export const y84Yaz = (d, ek) => ({ ...d, y84: { ...nes(d.y84), ...ek } });
export const etutAl = (d) => y84Al(d).etut;
export const etutYaz = (d, ek) => { const e = etutAl(d); return e ? y84Yaz(d, { etut: { ...e, ...ek } }) : d; };
const oyunAs = (d) => (d && d.oyun && d.oyun.aktifSeans) || null;
/* süren odak seansı bu programın dersi mi */
export const etutSeansi = (d) => { const e = etutAl(d), as = oyunAs(d); return e && as && as.etut && as.etut.e === e.id ? as : null; };

/* ══ TAKVİM ══ saatlerden zillere. Öğle arası istenen saate en yakın ders bitimine oturur; sona kalan kısa parça gün kapanışıdır */
export function ogleVar(bas, bit, saat) { return bas < saat - 60 * DK && bit > saat + 100 * DK; }
export function takvim({ bas, bit, ders, mola, uzun = null, ogle = null, kapanis = true, no0 = 0 }) {
  const L = []; let t = bas, n = no0, og = !ogle; const az = Math.min(EN_AZ_DERS, ders) * DK;
  while (bit - t >= az) {
    const son = Math.min(t + ders * DK, bit); L.push({ tip: "ders", bas: t, bit: son }); n++; t = son; if (t >= bit) break;
    let ara = uzun && n % uzun[0] === 0 ? uzun[1] : mola, tip = "mola";
    if (!og && t >= ogle.saat - ((ders + mola) * DK) / 2 && t < ogle.saat + 120 * DK && bit - t > (ogle.dk + 25) * DK) { ara = ogle.dk; tip = "ogle"; og = true; }
    if (bit - t - ara * DK < az) break; /* aradan sonra derse yetecek süre kalmıyor */
    L.push({ tip, bas: t, bit: t + ara * DK }); t += ara * DK;
  }
  if (kapanis && L.length && bit - t >= 5 * DK) L.push({ tip: "kapanis", bas: t, bit: Math.min(bit, t + 20 * DK) });
  return L;
}
export const dersSayisi = (B) => B.filter((b) => b.tip === "ders").length;
export const dersDakika = (B) => Math.round(B.reduce((n, b) => n + (b.tip === "ders" && b.bit ? b.bit - b.bas : 0), 0) / DK);

/* ══ DERSLERİ DAĞIT ══ aday: { pid, kalan (bu hafta eksik kalan dakika), agir (HL mi) }, once: önce gelmesi istenenler (haftanın planındaki bloklar).
   Her adımda en çok eksiği olan ders gelir; aynı ders art arda gelmez (tek ders seçildiyse gelir), sabahın ilk yarısı ağır derslere biraz öncelik verir */
export function dersDagit(n, dk, aday, once = []) {
  const A = aday.filter((a) => a && a.pid).map((a, i) => ({ pid: a.pid, kalan: Number(a.kalan) || 0, agir: a.agir ? 1 : 0, i, n: 0 })); if (!A.length) return Array(n).fill(null);
  const enAz = Math.min(...A.map((a) => a.kalan)); if (enAz < 0) for (const a of A) a.kalan -= enAz; const ort = A.reduce((s, a) => s + a.kalan, 0) / A.length || dk; const L = []; const bekle = once.filter((p) => A.some((a) => a.pid === p));
  for (let i = 0; i < n; i++) {
    const son = L[i - 1]; let sec = null; const j = bekle.findIndex((p) => p !== son); if (j >= 0) { sec = A.find((a) => a.pid === bekle[j]); bekle.splice(j, 1); }
    if (!sec) { let ep = -1e9; for (const a of A) { if (a.pid === son && A.length > 1) continue; const p = a.kalan - a.n * Math.max(dk * 0.35, ort * 0.5) + (i < n / 2 ? a.agir * ort * 0.12 : 0) - a.i * 0.01; if (p > ep) { ep = p; sec = a; } } }
    sec.kalan -= dk; sec.n++; L.push(sec.pid);
  }
  return L;
}
/* derse konu ve çalışma türü ver: konu listesi { pid: [konuId, …] } sırayla tüketilir */
function donat(B, pidler, konular = {}) {
  const say = {}, kn = {}; let i = 0;
  return B.map((b) => { if (b.tip !== "ders") return b; const pid = pidler[i++] || null; if (!pid) return b; const n = (say[pid] = (say[pid] || 0) + 1) - 1; const k = dizi(konular[pid]); const konuId = k[Math.floor(n / 2)] || null; kn[pid] = 1; return { ...b, pid, tur: TUR_SIRA[Math.min(n, 2)], ...(konuId ? { konuId } : {}) }; });
}

/* ══ KUR ══ a: { bas, bit (ms; bit yoksa süre tutar), ders, mola, uzun, ogle, kapanis, dersler: [pid…] ya da pidler: [her derse bir pid], konular } */
const kimlik = (now) => "et" + Math.round(now).toString(36);
const numarala = (B, k = 0) => B.map((b, i) => (b.id ? b : { id: "b" + (k + i).toString(36), ...b }));
export function programKur(a, now) {
  const bas = Math.max(a.bas || now, now - 5 * DK); const ort = { id: kimlik(now), kur: now, t: gunAdi(bas), cihaz: a.cihaz || "", ders: a.ders, mola: a.mola, ...(a.uzun ? { uzun: a.uzun } : {}), sayac: 0 };
  if (!a.bit) { const B = numarala([{ tip: "ders", bas, bit: null, pid: a.pidler && a.pidler[0], tur: a.tur || TUR_SIRA[0], ...(a.konuId ? { konuId: a.konuId } : {}) }]); return { ...ort, acik: 1, bas, bit: null, blok: B, sayac: B.length }; }
  const ogle = a.ogle && ogleVar(bas, a.bit, a.ogle.saat) ? a.ogle : null; let B = takvim({ bas, bit: a.bit, ders: a.ders, mola: a.mola, uzun: a.uzun, ogle, kapanis: a.kapanis !== false }); if (!B.length) return null;
  B = numarala(donat(B, a.pidler || dersDagit(dersSayisi(B), a.ders, dizi(a.dersler).map((pid) => ({ pid })), []), a.konular)); return { ...ort, bas, bit: a.bit, ...(ogle ? { ogle } : {}), ...(a.kapanis === false ? { kapanis: 0 } : {}), blok: B, sayac: B.length };
}
export const etutBaslat = (d, e) => y84Yaz(d, { etut: e });

/* ══ ŞU AN ══ faz: once (başlamayı bekliyor) · ders · mola · ogle · kapanis · cagri (süre tutarken mola bitti, seni bekliyor) · bitti */
export function simdi(e, now) {
  const B = e.blok, son = B[B.length - 1]; if (e.bitti) return { faz: "bitti", i: B.length - 1, b: son, gecen: 0, kalan: 0, oran: 1, sonra: null };
  if (now < B[0].bas) return { faz: "once", i: -1, b: null, gecen: 0, kalan: B[0].bas - now, oran: 0, sonra: B[0] };
  for (let i = 0; i < B.length; i++) { const b = B[i]; if (b.bit == null || now < b.bit) { const kalan = b.bit == null ? null : b.bit - now; return { faz: b.tip, i, b, gecen: Math.max(0, now - b.bas), kalan, oran: b.bit == null ? 0 : kis((now - b.bas) / Math.max(1, b.bit - b.bas), 0, 1), sonra: B[i + 1] || null, sonrakiDers: B.slice(i + 1).find((q) => q.tip === "ders") || null }; } }
  if (e.acik && son.tip !== "ders") return { faz: "cagri", i: B.length - 1, b: son, gecen: now - son.bit, kalan: null, oran: 1, sonra: null };
  return { faz: "bitti", i: B.length - 1, b: son, gecen: 0, kalan: 0, oran: 1, sonra: null };
}
export const dersNo = (e, i) => e.blok.slice(0, i + 1).filter((b) => b.tip === "ders").length;
/* bugün bu programda sayılan dakika: yazılanlar + süren ders */
export const yazilanDk = (e) => e.blok.reduce((n, b) => n + (b.durum === "kayit" ? b.dk || 0 : 0), 0);
export const bekleyenDk = (d, e) => y84Al(d).bek.reduce((n, b) => n + (b.e === e.id ? b.oner || 0 : 0), 0);

/* ══ ADIM ══ her saniye çağrılır; yapacak iş yoksa aynı d nesnesini döndürür.
   C: { cihaz, Y, iz: { blokId: 1 } masada olduğunun izi, bosluk: { blokId: ms } bilgisayarın uyuduğu süre }
   Y: { baslat(d, ayar, ms), bitir(d, gun, ms) → { d, seans }, vazgec(d), ekle(d, gun, seans) }
   olay: [{ ne: ders | dersBitti | mola | ogle | kapanis | cagri | bitti, i, b, … }] ekranın ve zilin duyacağı şeyler */
const blokYaz = (d, i, ek) => { const e = etutAl(d); return etutYaz(d, { blok: e.blok.map((b, j) => (j === i ? { ...b, ...ek } : b)) }); };
const bekYaz = (d, l) => y84Yaz(d, { bek: l.slice(-60) });
function dersKapat(d, i, an, C) {
  const e = etutAl(d), b = e.blok[i], as = etutSeansi(d); if (!as) return { d: blokYaz(d, i, { durum: "yok" }), dk: 0 };
  const t = gunAdi(an), r = C.Y.bitir(d, t, an); if (!r.seans) return { d: blokYaz(r.d, i, { durum: "yok" }), dk: 0 };
  const boy = Math.max(1, (b.bit == null ? an : b.bit) - b.bas), bos = Math.min(boy, (C.bosluk && C.bosluk[b.id]) || 0);
  if (C.iz && C.iz[b.id] && bos < boy * 0.25) return { d: blokYaz(r.d, i, { durum: "kayit", kayit: r.seans.id, dk: r.seans.dakika }), dk: r.seans.dakika, seans: r.seans, yazildi: true };
  const oner = kis(Math.round(r.seans.dakika - bos / DK), 1, r.seans.dakika); let y = blokYaz(C.Y.vazgec(d), i, { durum: "bekliyor" }); y = bekYaz(y, [...y84Al(y).bek, { id: `${e.id}:${b.id}`, e: e.id, b: b.id, t, s: r.seans, oner, ...(bos >= boy * 0.25 ? { bos: 1 } : {}) }]); return { d: y, dk: 0, bekliyor: oner };
}
/* uygulama kapalıyken geçen ders: dakikası bilinmez, sorulur. Elle kayıt gibi yazılır (odak payı olmaz) */
function kacanDers(d, i) {
  const e = etutAl(d), b = e.blok[i]; if (!b.pid) return blokYaz(d, i, { durum: "yok" }); const dk = Math.round((b.bit - b.bas) / DK); const s = { id: "s" + b.bit, pid: b.pid, dakika: dk, soru: 0, dogruluk: 0, tahmin: null, saat: new Date(b.bas).getHours(), zorluk: 2, tur: b.tur || TUR_SIRA[0], ts: b.bit, bas: b.bas, etut: e.id, ...(b.konuId ? { konuId: b.konuId } : {}) };
  return bekYaz(blokYaz(d, i, { durum: "bekliyor" }), [...y84Al(d).bek.filter((q) => q.id !== `${e.id}:${b.id}`), { id: `${e.id}:${b.id}`, e: e.id, b: b.id, t: gunAdi(b.bit), s, oner: dk, kapali: 1 }]);
}
export function adim(d, now, C) {
  const e0 = etutAl(d); if (!e0 || e0.bitti || e0.cihaz !== C.cihaz) return { d, olay: [] }; let y = d; const olay = [];
  /* 1 · süresi dolan dersi kapat */
  const as = etutSeansi(y); if (as) { const i = e0.blok.findIndex((b) => b.id === as.etut.b), b = e0.blok[i]; const an = b ? (b.bit == null ? (now - b.bas > ACIK_TAVAN * DK ? b.bas + ACIK_TAVAN * DK : null) : now >= b.bit ? b.bit : null) : now;
    if (!b) y = C.Y.vazgec(y); else if (an != null) { if (b.bit == null) y = etutYaz(y, { blok: [...e0.blok.slice(0, i), { ...b, bit: an }, { id: "b" + e0.sayac.toString(36), tip: "mola", bas: an, bit: an + e0.mola * DK }], sayac: e0.sayac + 1 }); const r = dersKapat(y, i, an, C); y = r.d; olay.push({ ne: "dersBitti", i, b, dk: r.dk, seans: r.seans || null, bekliyor: r.bekliyor || 0 }); } }
  /* 2 · başka bir seans sürerken ya da uygulama kapalıyken geçen dersler */
  let e = etutAl(y); for (let i = 0; i < e.blok.length; i++) { const b = e.blok[i]; if (b.tip === "ders" && !b.durum && b.bit != null && b.bit <= now) { const sr = oyunAs(y); y = sr && !sr.etut && sr.bas < b.bit ? blokYaz(y, i, { durum: "baska" }) : kacanDers(y, i); e = etutAl(y); } }
  /* 3 · şimdiki ders başlamadıysa başlat */
  const s = simdi(e, now); if (s.faz === "ders" && !s.b.durum && !oyunAs(y)) { const b = s.b; const bas = now - b.bas < 100 * 1000 ? b.bas : now; /* geç açıldıysa dakika şimdiden sayılır; "baştan beri masadaydım" demek elde (bastanBeri) */ const hedef = b.bit == null ? ACIK_HEDEF : Math.max(10, Math.round((b.bit - b.bas) / DK)); const y2 = C.Y.baslat(y, { pid: b.pid, konuId: b.konuId || null, tur: b.tur, hedef }, bas); const a2 = oyunAs(y2); if (a2) y = { ...y2, oyun: { ...y2.oyun, aktifSeans: { ...a2, etut: { e: e.id, b: b.id } } } }; }
  /* 4 · haber: her blok bir kez duyurulur */
  const kim = s.faz === "bitti" ? "son" : s.faz === "once" ? "" : s.faz === "cagri" ? "cagri" + s.b.id : s.b.id; if ((e.haber || "") !== kim && kim) { y = etutYaz(y, { haber: kim }); if (s.faz !== "bitti") olay.push({ ne: s.faz, i: s.i, b: s.b, gec: s.gecen > 100 * 1000 }); }
  /* 5 · gün bitti */
  if (s.faz === "bitti" || (s.faz === "cagri" && s.gecen > 120 * DK)) { y = gunKapat(y, s.faz === "bitti" ? Math.min(now, s.b.bit || now) : s.b.bas); olay.push({ ne: "bitti" }); }
  return { d: y, olay };
}
/* günün özeti kalıcı kayda geçer; fiş kapatılana kadar program durur */
export function ozetKur(d, e) { const D = e.blok.filter((b) => b.tip === "ders"); return { n: D.length, ok: D.filter((b) => b.durum === "kayit").length, dk: yazilanDk(e), plan: e.acik ? yazilanDk(e) : e.plan || dersDakika(e.blok), mola: e.blok.filter((b) => b.tip === "mola" || b.tip === "ogle").length, bas: e.bas, bit: e.bitti || e.bit || Date.now(), rit: `${e.ders}-${e.mola}` }; }
function gunYaz(d, e) { const o = ozetKur(d, e), g = { ...y84Al(d).gun }; const l = dizi(g[e.t]).filter((x) => x.id !== e.id); g[e.t] = [...l, { id: e.id, ...o }]; const an = Object.keys(g).sort(); for (const t of an.slice(0, Math.max(0, an.length - 200))) delete g[t]; return y84Yaz(d, { gun: g }); }
function gunKapat(d, now) { const y = etutYaz(d, { bitti: now }); return gunYaz(y, etutAl(y)); }
/* fiş kapanınca program masadan kalkar; onay bekleyenler kalır */
export const fisKapat = (d) => y84Yaz(d, { etut: null });

/* ══ ONAY ══ "masadaydım": dk 0 ise yoktum. Yazılan dakika seansın kendi dakikasını aşamaz */
export function onayla(d, id, dk, Y) {
  const y0 = y84Al(d), k = y0.bek.find((b) => b.id === id); if (!k) return { d, dk: 0 }; let y = bekYaz(d, y0.bek.filter((b) => b.id !== id)); const n = kis(Math.round(Number(dk) || 0), 0, k.s.dakika); let s = null;
  if (n > 0) { s = { ...k.s, dakika: n, ...(k.s.odak ? { odak: { ...k.s.odak, kombo: Math.min(k.s.odak.kombo || 0, Math.floor(n / 25)), altinDk: Math.min(k.s.odak.altinDk || 0, n) } } : {}) }; y = Y.ekle(y, k.t, s); }
  const e = etutAl(y); if (e && e.id === k.e) { const i = e.blok.findIndex((b) => b.id === k.b); if (i >= 0) y = blokYaz(y, i, n > 0 ? { durum: "kayit", kayit: s.id, dk: n } : { durum: "yok" }); if (e.bitti) y = gunYaz(y, etutAl(y)); } else if (n > 0) { const g = { ...y84Al(y).gun }; for (const t in g) if (dizi(g[t]).some((x) => x.id === k.e)) { g[t] = g[t].map((x) => (x.id === k.e ? { ...x, dk: (x.dk || 0) + n, ok: (x.ok || 0) + 1 } : x)); y = y84Yaz(y, { gun: g }); } }
  return { d: y, dk: n, seans: s };
}
/* ders başladığında uygulama kapalıysa: "baştan beri masadaydım" */
export function bastanBeri(d, now) { const e = etutAl(d), as = etutSeansi(d); if (!as) return d; const b = e.blok.find((q) => q.id === as.etut.b); if (!b || as.bas - b.bas < 60 * 1000 || now < b.bas) return d; return { ...d, oyun: { ...d.oyun, aktifSeans: { ...as, bas: b.bas } } }; }
export const gecBasladi = (d) => { const e = etutAl(d), as = etutSeansi(d); if (!as) return 0; const b = e.blok.find((q) => q.id === as.etut.b); return b ? Math.max(0, as.bas - b.bas) : 0; };
/* bilgisayar uyurken ya da uygulama kapalıyken geçen süre hangi derslerin içinde kaldı: { blokId: ms } */
export function boslukHesap(e, a, b, eski = {}) { const y = { ...eski }; for (const q of e.blok) if (q.tip === "ders" && !q.durum) { const o = Math.min(b, q.bit == null ? b : q.bit) - Math.max(a, q.bas); if (o > 0) y[q.id] = (y[q.id] || 0) + o; } return y; }
/* bir haftadan eski onaylar düşer */
export function bekTemizle(d, now) { const b = y84Al(d).bek; const k = b.filter((q) => now - (q.s && q.s.ts) < BEK_GUN * GUN_MS); return k.length === b.length ? d : bekYaz(d, k); }

/* ══ ELLE ══ akış elde de olur: erken mola, derse erken dönüş, uzatma, ders değiştirme. Saatler yeniden kurulur, günün bitişi aynı kalır */
/* i'den sonrası t0'dan başlayarak yeniden dizilir; ilk: "ders" ya da "mola". Kalan derslerin sırası korunur */
export function kalaniKur(e, i, t0, ilk = "ders", molaDk = null) {
  const once = e.blok.slice(0, i), geri = e.blok.slice(i), D = geri.filter((b) => b.tip === "ders" && !b.durum); let t = t0, sayac = e.sayac || e.blok.length; const yeni = [];
  const ogleGecti = once.some((b) => b.tip === "ogle"); const ogle = e.ogle && !ogleGecti && e.bit > e.ogle.saat + 100 * DK ? e.ogle : null; const no0 = once.filter((b) => b.tip === "ders").length;
  if (ilk !== "ders") { const u = e.uzun && no0 && no0 % e.uzun[0] === 0 ? e.uzun[1] : e.mola; const dk = molaDk || (ilk === "ogle" && e.ogle ? e.ogle.dk : u); yeni.push({ tip: ilk, bas: t, bit: t + dk * DK }); t += dk * DK; }
  const L = takvim({ bas: t, bit: e.bit, ders: e.ders, mola: e.mola, uzun: e.uzun || null, ogle: ilk === "ogle" ? null : ogle, kapanis: e.kapanis !== 0, no0 }); let j = 0; for (const b of L) { if (b.tip !== "ders") { yeni.push(b); continue; } const k = D[j++] || D[D.length - 1] || e.blok.filter((q) => q.tip === "ders").pop() || {}; yeni.push({ ...b, pid: k.pid, tur: k.tur, ...(k.konuId ? { konuId: k.konuId } : {}), ...(k.niyet && j <= D.length ? { niyet: k.niyet } : {}) }); }
  if (!L.length && ilk !== "ders") yeni.pop(); if (!L.length && e.kapanis !== 0 && e.bit - t0 >= 5 * DK) yeni.push({ tip: "kapanis", bas: t0, bit: Math.min(e.bit, t0 + 20 * DK) }); return { ...e, blok: [...once, ...yeni.map((b) => ({ id: "b" + (sayac++).toString(36), ...b }))], sayac };
}
const kur = (d, e) => y84Yaz(d, { etut: e });
/* dersi burada bitir, molaya geç */
export function molaVer(d, now, C, molaDk = null) {
  const e = etutAl(d); if (!e || e.bitti) return { d, olay: [] }; const s = simdi(e, now); if (s.faz !== "ders") return { d, olay: [] };
  const kisa = { ...e, blok: e.blok.map((b, j) => (j === s.i ? { ...b, bit: now } : b)) }; let y = kur(d, kisa); const r = dersKapat(y, s.i, now, C); y = r.d; let e2 = etutAl(y);
  if (e.acik) e2 = { ...e2, blok: [...e2.blok, { id: "b" + e2.sayac.toString(36), tip: "mola", bas: now, bit: now + (molaDk || e.mola) * DK }], sayac: e2.sayac + 1 }; else e2 = kalaniKur(e2, s.i + 1, now, !molaDk && e.blok[s.i + 1] && e.blok[s.i + 1].tip === "ogle" ? "ogle" : "mola", molaDk);
  return { d: kur(y, e2), olay: [{ ne: "dersBitti", i: s.i, b: s.b, dk: r.dk, seans: r.seans || null, bekliyor: r.bekliyor || 0 }] };
}
/* molayı kısa kes, derse dön */
export function derseDon(d, now) {
  const e = etutAl(d); if (!e || e.bitti) return d; const s = simdi(e, now); if (s.faz === "cagri" || (e.acik && s.faz !== "ders")) { const son = [...e.blok].reverse().find((b) => b.tip === "ders") || {}; const L = e.blok.map((b, j) => (j === s.i && b.bit > now ? { ...b, bit: now } : b)); return kur(d, { ...e, blok: [...L, { id: "b" + e.sayac.toString(36), tip: "ders", bas: now, bit: null, pid: son.pid, tur: son.tur, ...(son.konuId ? { konuId: son.konuId } : {}) }], sayac: e.sayac + 1 }); }
  if (s.faz === "once") return kur(d, kalaniKur({ ...e, bas: now, ogle: e.ogle }, 0, now)); if (!["mola", "ogle"].includes(s.faz)) return d;
  const e1 = { ...e, blok: e.blok.map((b, j) => (j === s.i ? { ...b, bit: now } : b)) }; return kur(d, kalaniKur(e1, s.i + 1, now));
}
/* dersi ya da molayı uzat; arkası kayar, günün bitişi aynı kalır */
export function uzat(d, dk, now) {
  const e = etutAl(d); if (!e || e.bitti) return d; const s = simdi(e, now); if (s.faz === "ders" && s.b.bit != null) { const yb = Math.min(s.b.bit + dk * DK, s.b.bas + ACIK_TAVAN * DK, Math.max(e.bit, s.b.bit)); if (yb <= s.b.bit) return d; let y = kur(d, kalaniKur({ ...e, blok: e.blok.map((b, j) => (j === s.i ? { ...b, bit: yb } : b)) }, s.i + 1, yb, yb >= e.bit ? "ders" : e.blok[s.i + 1] && e.blok[s.i + 1].tip === "ogle" ? "ogle" : "mola")); const as = etutSeansi(y); if (as) y = { ...y, oyun: { ...y.oyun, aktifSeans: { ...as, hedef: Math.round((yb - s.b.bas) / DK) } } }; return y; }
  if (["mola", "ogle"].includes(s.faz)) { const yb = s.b.bit + dk * DK; const e1 = { ...e, blok: e.blok.map((b, j) => (j === s.i ? { ...b, bit: yb } : b)) }; if (e.acik) return kur(d, e1); if (e.bit - yb < EN_AZ_DERS * DK) return d; return kur(d, kalaniKur(e1, s.i + 1, yb)); }
  return d;
}
/* bir dersin konusunu ya da dersini değiştir. Süren dersin ilk beş dakikasıysa kayıt da değişir; sonrasında ders ikiye bölünür */
export function dersDegis(d, id, ek, now, C) {
  const e = etutAl(d); if (!e || e.bitti) return d; const i = e.blok.findIndex((b) => b.id === id), b = e.blok[i]; if (!b || b.tip !== "ders" || b.durum) return d; const as = etutSeansi(d); const suren = as && as.etut.b === id;
  const y1 = blokYaz(d, i, { ...ek, ...(ek.pid && ek.pid !== b.pid && ek.konuId === undefined ? { konuId: null } : {}) }); if (!suren || (ek.pid === undefined && ek.konuId === undefined && ek.tur === undefined)) return y1;
  if (!ek.pid || ek.pid === b.pid || now - as.bas < 5 * DK) { const n = etutAl(y1).blok[i]; return { ...y1, oyun: { ...y1.oyun, aktifSeans: { ...as, pid: n.pid, konuId: n.konuId || null, tur: n.tur } } }; }
  /* böl: geçen kısım eski derse yazılır, kalanı yeni ders */
  const B = [...e.blok.slice(0, i), { ...b, bit: now }, { id: "b" + e.sayac.toString(36), tip: "ders", bas: now, bit: b.bit, pid: ek.pid, tur: ek.tur || b.tur, ...(ek.konuId ? { konuId: ek.konuId } : {}) }, ...e.blok.slice(i + 1)]; return dersKapat(kur(d, { ...e, blok: B, sayac: e.sayac + 1 }), i, now, C).d;
}
/* gelecekteki bir dersi programdan çıkar: yeri dinlenme olur */
export function dersAtla(d, id, now) { const e = etutAl(d); if (!e || e.bitti) return d; const i = e.blok.findIndex((b) => b.id === id); const b = e.blok[i]; if (!b || b.tip !== "ders" || b.bas <= now || b.durum) return d; const B = e.blok.map((q, j) => (j === i ? { ...q, tip: "mola", pid: undefined, tur: undefined, konuId: undefined, niyet: undefined } : q)); const L = []; for (const q of B) { const s = L[L.length - 1]; if (s && s.tip === "mola" && q.tip === "mola" && !s.durum) L[L.length - 1] = { ...s, bit: q.bit }; else L.push(q); } return kur(d, { ...e, blok: L }); }
/* günü burada bitir */
export function gunuBitir(d, now, C) {
  const e = etutAl(d); if (!e || e.bitti) return { d, olay: [] }; const s = simdi(e, now); let y = d; const olay = []; const plan = e.acik ? 0 : e.plan || dersDakika(e.blok);
  if (s.faz === "ders" && etutSeansi(d)) { y = kur(d, { ...e, blok: e.blok.map((b, j) => (j === s.i ? { ...b, bit: now } : b)) }); const r = dersKapat(y, s.i, now, C); y = r.d; olay.push({ ne: "dersBitti", i: s.i, b: s.b, dk: r.dk, seans: r.seans || null, bekliyor: r.bekliyor || 0 }); }
  const e2 = etutAl(y), L = e2.blok.filter((b) => b.bas < now).map((b) => (b.bit == null || b.bit > now ? { ...b, bit: now } : b)); if (!L.length) return { d: y84Yaz(y, { etut: null }), olay: [{ ne: "iptal" }] };
  y = gunKapat(kur(y, { ...e2, blok: L, ...(plan ? { plan } : {}) }), now); olay.push({ ne: "bitti" }); return { d: y, olay };
}
/* başka cihazda süren programı buraya al */
export const devral = (d, cihaz) => etutYaz(d, { cihaz });
/* seansı duran program (kayıt dışarıdan silindiyse) kilitlenmesin */
export const yetim = (d) => { const as = oyunAs(d), e = etutAl(d); return !!(as && as.etut && (!e || e.bitti || as.etut.e !== e.id)); };

/* ══ GEÇMİŞ ══ biten günlerden kısa istatistik */
export function gecmisOzet(d, bugun) { const g = y84Al(d).gun; let gun = 0, dk = 0, ders = 0, en = 0; for (const t in g) { let n = 0; for (const x of dizi(g[t])) { n += x.dk || 0; ders += x.ok || 0; } if (n > 0) gun++; dk += n; en = Math.max(en, n); } return { gun, dk, ders, en, bugun: dizi(g[bugun]).reduce((a, x) => a + (x.dk || 0), 0) }; }

/* ══ KORUMA ══ programın yazdığını yalnız program değiştirir. Başka bir ekran elindeki eski kayıtla yazarsa ya da "geri al" eskiye dönerse
   süren program, süren ders ve programın yazdığı dakikalar yerinde kalır. Yedekten yükleme gibi bütünüyle başka bir kayda dokunmaz. */
const TAZE = new Map(); export const tazele = (id) => { TAZE.set(id, Date.now()); if (TAZE.size > 40) TAZE.delete(TAZE.keys().next().value); };
const akraba = (a, b) => { for (const k in b) if (k !== "y84" && k !== "y86" && b[k] && typeof b[k] === "object" && b[k] === a[k]) return true; return false; };
export function etutKoru(cur, yeni, geri = false) {
  if (!cur || !yeni || cur === yeni || !akraba(cur, yeni)) return yeni; let y = yeni; if (cur.y84 && y.y84 !== cur.y84) y = { ...y, y84: cur.y84 }; /* oyun odası da yalnız kendi katmanından yazılır */ if (cur.y86 && y.y86 !== cur.y86) y = { ...y, y86: cur.y86 };
  const a = oyunAs(cur), b = oyunAs(y); if (a && a.etut) { if (b !== a) y = { ...y, oyun: { ...(y.oyun || {}), aktifSeans: a } }; } else if (b && b.etut) y = { ...y, oyun: { ...y.oyun, aktifSeans: null } };
  if (cur.antrenman !== y.antrenman) { const now = Date.now(); let A = null; for (const t in cur.antrenman || {}) { const L = cur.antrenman[t], M = dizi((y.antrenman || {})[t]); if (!Array.isArray(L) || L === M) continue; const eksik = L.filter((s) => s && s.etut && (geri ? now - (s.ts || 0) < 3 * GUN_MS : now - (TAZE.get(s.id) || 0) < 15000) && !M.some((q) => q && q.id === s.id)); if (eksik.length) (A = A || { ...(y.antrenman || {}) })[t] = [...M, ...eksik]; } if (A) y = { ...y, antrenman: A }; }
  return y;
}

/* ══ CÜMLEDEN SAAT ══ "9-17 çalışacağım" · "yarın 9.30'dan 16'ya" · "akşam 7-10" · "3 saat çalışacağım" · "17'ye kadar" → { gun, bas, bit } ya da { simdi, bit | sure } */
const SAYI = { bir: 1, iki: 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, yedi: 7, sekiz: 8, dokuz: 9, on: 10, "yarım": 0.5, "bir buçuk": 1.5, "iki buçuk": 2.5, "üç buçuk": 3.5 };
export function saatAraligi(metin) {
  const m = ` ${String(metin || "").toLocaleLowerCase("tr").replace(/[’`´]/g, "'").replace(/[–—]/g, "-")} `; const gun = /\byar[ıi]n/.test(m) ? 1 : 0, ak = /akşam|gece|öğleden sonra/.test(m), sb = /sabah/.test(m);
  const S = "(\\d{1,2})(?:[.:](\\d{2}))?", EK = "(?:'?\\s*(?:dan|den|tan|ten))?"; let r = new RegExp(`(?:^|[^\\d.,:])${S}${EK}\\s*(?:-|ile|ila|ve|\\s)\\s*(?:saat\\s*)?${S}(?![\\d.,:]*\\s*(?:saat|dk|dakika|soru|sayfa|test))(?=[^\\d]|$)`).exec(m);
  if (r) { let a = Number(r[1]) + (Number(r[2]) || 0) / 60, b = Number(r[3]) + (Number(r[4]) || 0) / 60; if (a <= 24 && b <= 24) { if (ak && a < 12) a += 12; else if (a < 7 && !sb) a += 12; if (b <= a && b + 12 <= 24) b += 12; if (b > a + 0.2 && b <= 24) return { gun, bas: a, bit: b }; } return null; }
  r = new RegExp(`${S}\\s*'?\\s*(?:e|a|ye|ya)\\s+kadar`).exec(m); if (r) { let b = Number(r[1]) + (Number(r[2]) || 0) / 60; if (b <= 24) { if (ak && b < 12) b += 12; return { gun: 0, simdi: 1, bit: b }; } }
  r = /(\d{1,2}(?:[.,]\d)?|bir buçuk|iki buçuk|üç buçuk|yarım|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on)\s*saat/.exec(m); if (r) { const n = SAYI[r[1]] || Number(r[1].replace(",", ".")); if (n >= 0.5 && n <= 14) return { gun, simdi: gun ? 0 : 1, sure: n }; }
  r = /(\d{2,3})\s*(?:dk|dakika)/.exec(m); if (r && Number(r[1]) >= EN_AZ_DERS && Number(r[1]) <= 600) return { gun, simdi: gun ? 0 : 1, sure: Number(r[1]) / 60 };
  return null;
}
