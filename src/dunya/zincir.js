/* ÇALIŞMA KASMASI · zincir, günün seferi, rekorlar, kilometre taşları.
   Saf hesap: tek kaynağı kayıtlı çalışmalardır (d.antrenman); saat, tarih ve uyku penceresi dışarıdan gelir. Kayıtlar hangi sırayla gelirse gelsin sonuç aynıdır, bu yüzden iki cihaz aynı zinciri görür.
   Zincir hiçbir kaydı, dakikayı, notu ya da itibarı değiştirmez: yalnız telgraf dakikasına ve manzara ihtimaline küçük, açık bir pay ekler.
   Kural: en az 25 dakikalık çalışma bir halka; 5 ile 60 dakika arası mola kanca. Beş dakikadan kısa ara yeni halka açmaz (molayı atlamak güçlendirmez), bir saatten uzun ara zinciri kapatır; rekor kalır. */
export const HALKA_DK = 25, HALKA_EN = 4, MOLA_AZ = 5, MOLA_COK = 60, ADIM = 0.1, ORAN_EN = 0.3, GUN_EN = 360, DINLEN_DK = 240, KUCUK_DK = 10;
const MS = 6e4, GUN = 864e5; const kis = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), z2 = (n) => String(n).padStart(2, "0"), nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {}), dizi = (x) => (Array.isArray(x) ? x : []);
export const gunAdi = (ms) => { const x = new Date(ms); return `${x.getFullYear()}-${z2(x.getMonth() + 1)}-${z2(x.getDate())}`; };
const ogle = (t) => new Date(`${t}T12:00:00`); export const gunEkle = (t, n) => { const x = ogle(t); x.setDate(x.getDate() + n); return gunAdi(x.getTime()); }; export const haftaBasi = (t) => gunEkle(t, -((ogle(t).getDay() + 6) % 7));
const TARIH = /^\d{4}-\d{2}-\d{2}$/;

/* ══ KAYDI ZAMANA YERLEŞTİR ══ */
export const kayitId = (s, no) => String((s && s.id) || no);
function bitisMs(s) { if (typeof s.ts === "number" && isFinite(s.ts)) return s.ts; const id = String(s.id || ""); let m = /^sv?(\d{13})$/.exec(id); if (m) return Number(m[1]); m = /^(?:anl|asg)([0-9a-z]{7,9})$/.exec(id); if (m) { const v = parseInt(m[1], 36); if (v > 1.4e12 && v < 4.2e12) return v; } return null; }
/* bir kaydın parçaları: beş dakikayı geçen molalarda bölünür. Saati bilinmeyen kayıt [] döner: toplamlara girer, zincire girmez */
export function parcala(s, t, ort = ogle(t).getTime()) {
  const dk = Number(s && s.dakika); if (!(dk > 0)) return []; const son = bitisMs(s); if (son == null || Math.abs(son - ort) > 1.5 * GUN) return [];
  const bas = typeof s.bas === "number" && s.bas < son && son - s.bas < 14 * 36e5 ? s.bas : son - dk * MS; const mola = dizi(s.mola).filter((m) => Array.isArray(m) && m[1] > m[0]).sort((a, b) => a[0] - b[0]); const molaMs = mola.reduce((a, m) => a + m[1] - m[0], 0);
  const bit = Math.min(son, bas + dk * MS + molaMs + 10 * MS); /* açık unutulup kısaltılan kayıtta çalışma başta sayılır */
  const P = []; let x = bas; for (const [m0, m1] of mola) { if (m1 - m0 < MOLA_AZ * MS || m0 <= x || m1 >= bit) continue; P.push([x, m0]); x = m1; } P.push([x, bit]); const top = P.reduce((a, q) => a + q[1] - q[0], 0) || 1; return P.map(([b, e]) => ({ b, e, dk: (dk * (e - b)) / top }));
}
/* günün sağlıklı sınırı: uyanık geçen saatlerin üçte biri, en çok altı saat */
export function gunTavan(z) { const uy = z && isFinite(z.u0) && isFinite(z.u1) ? (z.u1 - z.u0 + 24) % 24 : 6; return Math.round(Math.min(GUN_EN, ((24 - uy) * 60) / 3) / 10) * 10; }
export const oranAl = (no, devir = 0) => kis(ADIM * (no - 1 + devir), 0, ORAN_EN);

/* ══ ZİNCİR ══ parçalar zaman sırasıyla işlenir. S: Z zincirler, z sonuncusu, e son çalışmanın bittiği an, tam: tavanın dolduğu gün */
const bosS = () => ({ Z: [], z: null, e: 0, tam: null, devir: 0, gun: {}, oran: {}, hic: 0 });
function adim(S, p, tavan) {
  const g = S.gun[p.t] || (S.gun[p.t] = { dk: 0 }); const net = p.b < S.e ? (p.dk * Math.max(0, p.e - S.e)) / Math.max(1, p.e - p.b) : p.dk; /* üst üste binen dakika bir kez */ const ara = S.e ? (p.b - S.e) / MS : Infinity;
  const yaz = (no, oran) => { const o = S.oran[p.id] || (S.oran[p.id] = { no, ilk: oran, dk: 0, top: 0 }); o.son = no; o.dk += p.dk; o.top += p.dk * oran; };
  if (S.tam && !(p.t > S.tam && ara >= DINLEN_DK)) { yaz(0, 0); g.dk += net; g.sonra = (g.sonra || 0) + net; S.e = Math.max(S.e, p.e); return; } /* bugünlük tamam: kayıt sayılır, artış yok */
  S.tam = null; let z = S.z; if (!z || z.kapali || ara > MOLA_COK) { z = S.z = { b: p.b, e: p.e, t: p.t, dk: 0, h: [{ b: p.b, e: p.e, dk: 0 }], devir: S.devir, kapali: 0, tamam: 0 }; S.Z.push(z); S.devir = 0; } else if (ara >= MOLA_AZ && z.h[z.h.length - 1].dk >= HALKA_DK - 1e-6) { z.h[z.h.length - 1].mola = ara; z.h.push({ b: p.b, e: p.e, dk: 0 }); }
  const h = z.h[z.h.length - 1], no = z.h.length; h.dk += net; h.e = Math.max(h.e, p.e); z.dk += net; z.e = Math.max(z.e, p.e); S.e = Math.max(S.e, p.e); g.dk += net; yaz(no, oranAl(no, z.devir));
  const dort = no >= HALKA_EN && h.dk >= HALKA_DK - 1e-6; if (dort || g.dk >= tavan(p.t) - 1e-6) { z.kapali = 1; z.tamam = dort ? 1 : 0; S.tam = p.t; if (dort || no > 1) S.devir = 1; }
}
/* zincirin kapanmış (25 dakikayı doldurmuş) halkaları */
export const halkaSay = (z) => (z ? z.h.filter((q) => q.dk >= HALKA_DK - 1e-6).length : 0);
let ZB = null; /* aynı kayıt için bir kez hesaplanır */
export function zincirKur(d, { uykuda, ritim } = {}) {
  const an = nes(d && d.antrenman), ay = d && d.ayarlar && d.ayarlar.ritim, ge = d && d.oyun && d.oyun.ritimGecmis; if (ZB && ZB.an === an && ZB.ay === ay && ZB.ge === ge && !!ZB.uy === !!uykuda) return ZB.S;
  const P = []; for (const t in an) { if (!TARIH.test(t) || !dizi(an[t]).length) continue; const ort = ogle(t).getTime(); an[t].forEach((s, no) => { if (!s || !(Number(s.dakika) > 0) || (uykuda && uykuda(s, t))) return; const id = `${t}|${kayitId(s, no)}`; for (const q of parcala(s, t, ort)) { q.t = t; q.id = id; P.push(q); } }); }
  P.sort((a, b) => a.b - b.b || a.e - b.e || (a.id < b.id ? -1 : 1)); const S = bosS(), T = {}, tavan = (t) => T[t] || (T[t] = gunTavan(ritim && ritim(t))); for (const p of P) adim(S, p, tavan); S.tavan = tavan; ZB = { an, ay, ge, uy: uykuda, S }; return S;
}
const kopya = (S) => { const z = S.z ? { ...S.z, h: S.z.h.map((q) => ({ ...q })) } : null; return { ...S, z, Z: [], oran: {}, gun: Object.fromEntries(Object.entries(S.gun).slice(-3).map(([k, v]) => [k, { ...v }])) }; };
/* kayıtlı bir çalışmanın payı: { no, ilk, ort } · ilk: trene binerken belli olan oran (manzara), ort: molalarla bölünen seansın ortalaması (telgraf) */
export function kayitOrani(d, t, id, S_) { const o = zincirKur(d, S_).oran[`${t}|${id}`]; return o ? { no: o.no, son: o.son, ilk: o.ilk, ort: o.dk ? o.top / o.dk : 0 } : { no: 0, son: 0, ilk: 0, ort: 0 }; }

/* ══ ŞU AN ══ durum: tamam (bugünlük) · acik (yarım halka, dolunca kapanır) · kisa (mola henüz kısa) · hazir (kanca hazır) · yeni (yeni zincir)
   no, oran: şimdi binersen kaçıncı halka ve payı · sonra: iyi bir moladan sonraki pay */
export function zincirSimdi(d, { now, bugun, uykuda, ritim }) {
  const S = zincirKur(d, { uykuda, ritim }), z = S.z, tavan = S.tavan(bugun), g = S.gun[bugun] || { dk: 0 }; const ara = S.e ? Math.max(0, (now - S.e) / MS) : Infinity; const taban = { gunDk: Math.round(g.dk), tavan, ara, son: z, say: halkaSay(z), bagli: 0 };
  if (S.tam && !(bugun > S.tam && ara >= DINLEN_DK)) return { ...taban, durum: "tamam", no: 0, oran: 0, sonra: 0, bagli: halkaSay(z), devir: S.devir };
  if (!z || z.kapali || ara > MOLA_COK) return { ...taban, durum: "yeni", no: 1, oran: oranAl(1, S.devir), sonra: oranAl(2, S.devir), devir: S.devir, say: 0 };
  const n = z.h.length, h = z.h[n - 1], dolu = h.dk >= HALKA_DK - 1e-6, ort = { ...taban, bagli: halkaSay(z), devir: z.devir, kadar: S.e + MOLA_COK * MS, hazir: S.e + MOLA_AZ * MS };
  if (!dolu) return { ...ort, durum: "acik", no: n, oran: oranAl(n, z.devir), sonra: oranAl(n + 1, z.devir), kalan: HALKA_DK - h.dk };
  if (ara < MOLA_AZ) return { ...ort, durum: "kisa", no: n, oran: oranAl(n, z.devir), sonra: oranAl(n + 1, z.devir) };
  return { ...ort, durum: "hazir", no: n + 1, oran: oranAl(n + 1, z.devir), sonra: oranAl(n + 2, z.devir) };
}
/* süren çalışma da sayılınca zincir: as { bas, duraklar }, aktifDk sayılan dakika. Ekranla kayıt aynı kuralı kullanır */
export function zincirCanli(d, as, aktifDk, { now, bugun, uykuda, ritim }) {
  const S0 = zincirKur(d, { uykuda, ritim }), S = kopya(S0); const canli = { id: "canli", dakika: Math.max(0.01, aktifDk), bas: as.bas, ts: Math.max(as.bas + 1, now), saat: new Date(as.bas).getHours(), mola: dizi(as.duraklar).filter((q) => q && q[1]) }; const uy = !!(uykuda && uykuda(canli, bugun));
  if (!uy) for (const p of parcala(canli, bugun)) adim(S, { ...p, t: bugun, id: "canli" }, S0.tavan); const z = S.z, o = S.oran.canli, no = o ? o.son : 0, h = z && z.h[z.h.length - 1]; const dk = h && no ? h.dk : 0;
  return { uyku: uy, no, oran: o ? o.ilk : 0, simdiOran: no ? oranAl(no, z.devir) : 0, dk, kalan: no ? Math.max(0, HALKA_DK - dk) : 0, halkalar: no ? z.h.map((q) => q.dk) : [], tamam: !!S.tam, devir: no ? z.devir : 0, sonra: no ? oranAl(no + 1, z.devir) : 0 };
}
/* mola önerisi: kısa on, iki halkada bir (ya da uzun bir çalışmadan sonra) uzun yirmi beş dakika */
export function molaOner({ say = 1, sonDk = 50 }) { const uzun = sonDk >= 90 || (say > 0 && say % 2 === 0); return uzun ? { dk: 25, tur: "uzun" } : sonDk < HALKA_DK ? { dk: 5, tur: "kisa" } : { dk: 10, tur: "kisa" }; }

/* ══ GÜNÜN SEFERİ ══ y83.sefer[gün] = { id, dk, t, n (kaç kez değişti), bit } */
export const kasmaAl = (d) => { const y = nes(d && d.y83); return { sefer: nes(y.sefer), tas: nes(y.tas), tasBas: y.tasBas || null }; };
const y83Ek = (d, ek) => ({ ...d, y83: { ...nes(d.y83), ...ek } }); const yuv = (n) => (n < 60 ? Math.round(n / 5) * 5 : Math.round(n / 10) * 10);
export const gunDk = (d, t, uykuda) => dizi(nes(d && d.antrenman)[t]).reduce((n, s) => n + (s && Number(s.dakika) > 0 && !(uykuda && uykuda(s, t)) ? Number(s.dakika) : 0), 0);
/* son iki haftanın ortalaması: çalışılan günlerin. Üç günden az veri varsa sade bir başlangıç */
export function tarife(d, bugun, { uykuda, ritim } = {}) {
  const tv = gunTavan(ritim && ritim(bugun)); const l = []; for (let i = 1; i <= 14; i++) { const n = gunDk(d, gunEkle(bugun, -i), uykuda); if (n >= KUCUK_DK) l.push(n); } const veri = l.length >= 3; const ort = veri ? l.reduce((a, n) => a + n, 0) / l.length : 50; const normal = kis(yuv(ort), 30, Math.min(300, tv - 40)); const kisa = kis(yuv(normal * 0.5), 15, normal - 10), uzun = veri ? kis(yuv(Math.max(normal * 1.35, normal + 20)), normal + 15, tv) : 100;
  return { veri, gun: l.length, ort: Math.round(ort), tavan: tv, liste: [["kisa", "Kısa sefer", kisa], ["normal", "Normal sefer", normal], ["uzun", "Uzun sefer", uzun]].map(([id, ad, dk]) => ({ id, ad, dk, ...seferPlan(dk) })) };
}
/* bir tarifenin seansları ve molaları: elli dakika dolayında eşit halkalar, aralarda on, ikide bir yirmi beş */
export function seferPlan(dk) { const n = Math.max(1, Math.ceil((dk - 10) / 50)), l = []; let kal = dk; for (let i = 0; i < n; i++) { const q = i === n - 1 ? kal : Math.round(kal / (n - i) / 5) * 5; l.push(q); kal -= q; } const mola = l.slice(1).map((_, i) => ((i + 1) % 2 === 0 ? 25 : 10)); return { halka: l, mola, sure: dk + mola.reduce((a, n) => a + n, 0) }; }
export function seferDurum(d, bugun, { uykuda } = {}) { const s = kasmaAl(d).sefer[bugun]; const yap = gunDk(d, bugun, uykuda); if (!s || !(s.dk > 0)) return { sec: null, yap, kalan: 0, oran: 0, bitti: false, degisir: true }; return { sec: s, yap, kalan: Math.max(0, s.dk - yap), oran: kis(yap / s.dk), bitti: !!s.bit || yap >= s.dk, kapandi: !!s.bit, degisir: !s.bit && yap < s.dk && !(s.n > 0) }; }
export function seferSec(d, bugun, q, now) { const k = kasmaAl(d), s = k.sefer[bugun]; if (s && (s.bit || s.n > 0)) return d; if (s && s.id === q.id) return d; const g0 = gunEkle(bugun, -420), y = {}; for (const t in k.sefer) if (t >= g0) y[t] = k.sefer[t]; return y83Ek(d, { sefer: { ...y, [bugun]: { ...nes(s), id: q.id, dk: q.dk, t: now, n: s ? 1 : 0 } } }); }
export function seferBitir(d, bugun, now, o) { const s = seferDurum(d, bugun, o); if (!s.sec || s.sec.bit || s.yap < s.sec.dk) return null; return y83Ek(d, { sefer: { ...kasmaAl(d).sefer, [bugun]: { ...s.sec, bit: now, yap: s.yap } } }); }
export const seferSay = (d) => Object.values(kasmaAl(d).sefer).filter((s) => s && s.bit).length;

/* ══ REKORLAR ══ pidDers: oyuncu kimliği → ders kimliği */
let RB = null;
export function rekorlar(d, { uykuda, ritim, pidDers = (p) => p } = {}) {
  const S = zincirKur(d, { uykuda, ritim }); const sf = nes(d && d.y83).sefer; if (RB && RB.S === S && RB.sf === sf) return RB.r; const an = nes(d && d.antrenman); const G = Object.keys(an).filter((t) => TARIH.test(t)).sort(); const r = { toplam: 0, gun: null, hafta: null, zincir: null, tam: 0, ders: {}, haftalar: {}, gunler: 0, kucuk: 0, olay: [], sefer: 0 };
  for (const t of G) { let g = 0; const L = dizi(an[t]).map((s, no) => [s, no]).filter(([s]) => s && Number(s.dakika) > 0 && !(uykuda && uykuda(s, t))); if (!L.length) continue; L.sort((a, b) => (bitisMs(a[0]) || 0) - (bitisMs(b[0]) || 0) || a[1] - b[1]);
    for (const [s] of L) { const n = Number(s.dakika), did = pidDers(s.pid) || null; g += n; r.toplam += n; if (did) { r.ders[did] = (r.ders[did] || 0) + n; } if (s.odak && s.odak.kucuk) r.kucuk++; r.olay.push([t, r.toplam, did, did ? r.ders[did] : 0, r.kucuk]); }
    r.gunler++; const b = haftaBasi(t); r.haftalar[b] = (r.haftalar[b] || 0) + g; r.olay[r.olay.length - 1].push(r.haftalar[b]); if (!r.gun || g > r.gun.dk) r.gun = { dk: g, t }; if (!r.hafta || r.haftalar[b] > r.hafta.dk) r.hafta = { dk: r.haftalar[b], bas: b }; }
  r.tamGun = []; for (const z of S.Z) { const n = halkaSay(z); if (z.tamam) { r.tam++; r.tamGun.push(z.t); } if (n && (!r.zincir || n > r.zincir.say || (n === r.zincir.say && z.dk > r.zincir.dk + 0.5))) r.zincir = { say: n, dk: Math.round(z.dk), t: z.t }; }
  r.seferGun = Object.entries(kasmaAl(d).sefer).filter(([, s]) => s && s.bit).map(([t]) => t).sort(); r.sefer = r.seferGun.length; RB = { S, sf, r }; return r;
}

/* ══ KİLOMETRE TAŞLARI ══ her taş bir kez dikilir ve kalır: y83.tas[id] = tarih. Kayıt sonradan silinse de taş yerinde durur */
export const TAS = { s: [5, 10, 25, 50, 75, 100, 150, 200, 250, 300, 400, 500, 600, 700, 800, 900, 1000, 1250, 1500, 1750, 2000, 2500, 3000], d: [10, 25, 50, 100, 150, 200, 300, 400], z: [1, 5, 10, 25, 50, 100, 200], h: [10, 15, 20, 25], f: [1, 7, 30, 60, 100, 200, 300], k: [1, 10, 25, 50, 100] };
/* id: s-100 · d-mat-50 · z-5 · h-20 · f-30 · k-10 */
export function tasAl(id) { const p = String(id).split("-"), tur = p[0], sayi = Number(p[p.length - 1]); return TAS[tur] && sayi > 0 ? { id, tur, sayi, did: tur === "d" ? p.slice(1, -1).join("-") : null } : null; }
export function taslar(d, o = {}) {
  const r = rekorlar(d, o), T = {}; const koy = (id, t) => { if (!T[id]) T[id] = t; }; let s = 0; const di = {}, hi = {}; let k = 0;
  for (const [t, top, did, dt, ku, hf] of r.olay) { while (s < TAS.s.length && top >= TAS.s[s] * 60) koy(`s-${TAS.s[s++]}`, t); if (did) { di[did] = di[did] || 0; while (di[did] < TAS.d.length && dt >= TAS.d[di[did]] * 60) koy(`d-${did}-${TAS.d[di[did]++]}`, t); } while (k < TAS.k.length && ku >= TAS.k[k]) koy(`k-${TAS.k[k++]}`, t); if (hf) for (const n of TAS.h) if (hf >= n * 60 && !hi[n]) { hi[n] = 1; koy(`h-${n}`, t); } }
  TAS.z.forEach((n) => { if (r.tamGun.length >= n) koy(`z-${n}`, r.tamGun[n - 1]); }); TAS.f.forEach((n) => { if (r.seferGun.length >= n) koy(`f-${n}`, r.seferGun[n - 1]); }); return T;
}
export const tasListe = (d) => { const t = kasmaAl(d).tas; return Object.keys(t).map((id) => ({ ...tasAl(id), t: t[id] })).filter((q) => q.id).sort((a, b) => (a.t < b.t ? -1 : a.t > b.t ? 1 : a.sayi - b.sayi)); };
/* yeni taşları dik. İlk çalıştırmada geçmişin taşları sessizce dizilir (yeni sayılmaz) */
export function tasIsle(d, bugun, o) { const k = kasmaAl(d), T = taslar(d, o); const yeni = Object.keys(T).filter((id) => !k.tas[id]); if (!yeni.length && k.tasBas) return null; const tas = { ...k.tas }; for (const id of yeni) tas[id] = T[id]; return { d: y83Ek(d, { tas, tasBas: k.tasBas || bugun }), yeni: k.tasBas ? yeni.map((id) => ({ ...tasAl(id), t: T[id] })) : [], gecmis: k.tasBas ? 0 : yeni.length }; }
/* sıradaki taş: çalışma dakikasıyla ölçülenlerin en yakını */
export function siradakiTas(d, o = {}, { did = null, ekDk = 0 } = {}) { const r = rekorlar(d, o), l = []; const s = TAS.s.find((n) => n * 60 > r.toplam + ekDk + 1e-6); if (s) { const i = TAS.s.indexOf(s), a = i ? TAS.s[i - 1] * 60 : 0; l.push({ ...tasAl(`s-${s}`), kalan: s * 60 - r.toplam - ekDk, oran: (r.toplam + ekDk - a) / (s * 60 - a) }); } for (const q of did ? [did] : Object.keys(r.ders)) { const v = (r.ders[q] || 0) + (did ? ekDk : 0), n = TAS.d.find((m) => m * 60 > v + 1e-6); if (n) { const i = TAS.d.indexOf(n), a = i ? TAS.d[i - 1] * 60 : 0; l.push({ ...tasAl(`d-${q}-${n}`), kalan: n * 60 - v, oran: (v - a) / (n * 60 - a) }); } } return l.sort((a, b) => a.kalan - b.kalan)[0] || null; }

/* ══ YAZI ══ */
export const sureYaz = (dk) => { const n = Math.round(dk), h = Math.floor(n / 60), m = n % 60; return h ? `${h} saat${m ? ` ${m} dakika` : ""}` : `${m} dakika`; };
export const yuzde = (o) => `yüzde ${Math.round(o * 100)}`;
export function tasAd(q, dersAd = (x) => x) { return { s: `${q.sayi} saat`, d: `${dersAd(q.did)}, ${q.sayi} saat`, z: q.sayi === 1 ? "İlk tam zincir" : `${q.sayi} tam zincir`, h: `${q.sayi} saatlik hafta`, f: q.sayi === 1 ? "Tamamlanan ilk sefer" : `${q.sayi} tamamlanan sefer`, k: q.sayi === 1 ? "İlk küçük adım" : `${q.sayi} küçük adım` }[q.tur]; }
/* sıradaki şeyler listesine eklenenler */
export function kasmaSiradaki({ d, gun, uykuda, ritim, pidDers, ekDk = 0, did = null, canli = null, now = 0, dersAd }) {
  const l = [], o = { uykuda, ritim, pidDers }; const c = canli || (now ? zincirSimdi(d, { now, bugun: gun, uykuda, ritim }) : null); if (c && !c.uyku) { const kal = canli ? c.kalan : c.durum === "acik" ? c.kalan : c.durum === "tamam" ? 0 : HALKA_DK; const no = c.no; if (no && kal > 0) l.push(["zincir", kal, no === 1 ? "Zincirin ilk halkası" : `Zincirin ${no}. halkası`, no < HALKA_EN ? `Moladan sonra pay ${yuzde(c.sonra)}` : "Dört halka: bugünlük tamam", 1 - kal / HALKA_DK]); }
  const s = seferDurum(d, gun, o); if (s.sec && !s.bitti && s.kalan - ekDk > 0) l.push(["sefer", s.kalan - ekDk, "Günün seferi tamam", "Bugün kendine söylediğin kadar", (s.yap + ekDk) / s.sec.dk]);
  const t = siradakiTas(d, o, { did, ekDk }); if (t && t.kalan < 600) l.push(["tas", t.kalan, tasAd(t, dersAd), "Kilometre taşı, yol defterinde izi kalır", t.oran]); return l;
}
