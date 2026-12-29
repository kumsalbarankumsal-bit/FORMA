/* ROTA · Gece Treni'nin yolu. Her hafta geçen haftanın şehrinden bu haftanın şehrine bir hat kurulur; tren yalnız çalışınca ilerler.
   Haftalık hedefin dakikası yolun uzunluğudur: hedef dolunca şehre varılır. Elli dakikada bir gerçek bir durak, on dakikada bir nadir bir manzara ihtimali.
   Hesap saf ve tohumludur: aynı çalışma hep aynı yolu verir. Kayda geçen (d.y83): damga, görülenler, günün vagonları, öykünün yeri. Uyku penceresindeki dakika yol almaz. */
import { kayitOrani } from "./zincir.js";
import ARAZI from "./veri/arazi.json";
import { DURAKLAR, durakAl } from "./icerik/duraklar.js";
import { SEHIRLER } from "./icerik/sehirler.js";
import { sehirHava } from "./iklim.js";
import { tohumla, gunEkle } from "./turnuva.js";
import { OYKU_SAY } from "./icerik/yolcular.js";
const nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {}), dizi = (x) => (Array.isArray(x) ? x : []), kis = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const pzt = (t) => { const g = (new Date(t + "T12:00:00Z").getUTCDay() + 6) % 7; return gunEkle(t, -g); };
export const DURAK_DK = 50, VAGON_DK = 40, VAGON_EN = 4, OYKU_DK = 50, NADIR_DK = 10, NADIR_OLASI = 0.22;

/* ══ KAYIT ══ bilinmeyen alan silinmez */
export function y83Al(d) { const y = nes(d && d.y83); return { bas: y.bas || null, damga: nes(y.damga), altin: nes(y.altin), gor: nes(y.gor), islenen: nes(y.islenen), kosu: nes(y.kosu), oyku: { n: 0, gun: null, gunN: 0, okunan: 0, ...nes(y.oyku) }, km: Number(y.km) || 0, varis: dizi(y.varis), yatak: dizi(y.yatak), pazar: nes(y.pazar), telDk: Number(y.telDk) || 0, son: y.son || null, tamKatar: Number(y.tamKatar) || 0 }; }
export const y83Yaz = (d, ek) => ({ ...d, y83: { ...nes(d.y83), ...ek } });

/* ══ ARAZİ ══ bir derecelik ızgara (arac/oda/harita.py) */
let IZ = null; const izgara = () => (IZ = IZ || ARAZI.s.map((s) => s.replace(/(\d+)(\D)/g, (_, n, c) => c.repeat(Number(n)))));
export const araziAl = (x, y) => { const g = izgara(), j = kis(Math.floor(90 - y), 0, 179), i = ((Math.floor(x + 180) % 360) + 360) % 360; return (g[j] || "")[i] || "d"; };
const kiyi = (x, y) => araziAl(x, y) !== "d" && [[1.2, 0], [-1.2, 0], [0, 1.2], [0, -1.2]].some(([a, b]) => araziAl(x + a, y + b) === "d");
const R_ = Math.PI / 180; const v3 = ([x, y]) => [Math.cos(y * R_) * Math.cos(x * R_), Math.cos(y * R_) * Math.sin(x * R_), Math.sin(y * R_)]; const acisi = (a, b) => Math.acos(kis(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1));
export const uzaklik = (a, b) => 6371 * acisi(v3(a), v3(b));
/* büyük çember üstünde ara nokta */
export function araNokta(a, b, t) { const p = v3(a), q = v3(b), w = acisi(p, q); if (w < 1e-6) return a; const s = Math.sin(w), k = Math.sin((1 - t) * w) / s, l = Math.sin(t * w) / s; const r = [0, 1, 2].map((i) => p[i] * k + q[i] * l); return [Math.atan2(r[1], r[0]) / R_, Math.asin(kis(r[2] / Math.hypot(...r), -1, 1)) / R_]; }

/* ══ HAT ══ bir haftanın yolu: çıkış, duraklar, varış. Durak seçimi yolun yakınındaki gerçek yerlerden; son iki hattın durakları en sona kalır */
const HAT = new Map();
export function hatKur({ kimden, kime, hedef, bas, kacin = [] }) {
  const an = [kimden.id, kime.id, Math.round(hedef), bas, kacin.length].join("|"); if (HAT.has(an)) return HAT.get(an); const A = kimden.yer, B = kime.yer, km0 = Math.max(60, uzaklik(A, B)); const n = Math.max(0, Math.ceil(hedef / DURAK_DK) - 1); const r = tohumla("hat|" + bas + kime.id);
  const say = 24, nok = Array.from({ length: say + 1 }, (_, i) => araNokta(A, B, i / say)); const aday = DURAKLAR.map((q) => { let en = 1e9, t = 0; nok.forEach((p, i) => { const u = uzaklik(p, q.yer); if (u < en) { en = u; t = i / say; } }); const uc = Math.min(uzaklik(q.yer, A), uzaklik(q.yer, B)); return { q, t, en, uc, puan: en * (0.75 + 0.5 * r()) + (kacin.includes(q.id) ? 2600 : 0) + (uc < 45 ? 1e6 : 0) }; }).sort((a, b) => a.puan - b.puan);
  /* aynı çizgide kalan duraklar arasında yol geri dönmesin: ilerlemeye göre dizilir, uçtakiler kendi aralarında uzaklığa göre */
  const sec = aday.slice(0, n).map((a) => ({ ...a, d: a.t <= 0.001 ? -1 + uzaklik(a.q.yer, B) / -1e5 : a.t >= 0.999 ? 2 - uzaklik(a.q.yer, B) / 1e5 : a.t })).sort((a, b) => a.d - b.d); const duraklar = sec.map((a, i) => ({ ...a.q, i: i + 1, dk: (i + 1) * DURAK_DK })); const nokta = [{ yer: A, dk: 0 }, ...duraklar.map((q) => ({ yer: q.yer, dk: q.dk })), { yer: B, dk: Math.max(hedef, n * DURAK_DK + 1) }];
  /* hedef dolduktan sonraki ek sefer: varış şehrinin çevresinden */
  const ek = [...aday].filter((a) => !sec.includes(a) && !sec.some((s) => s.q === a.q)).sort((a, b) => uzaklik(a.q.yer, B) - uzaklik(b.q.yer, B)).slice(0, 26).map((a, i) => ({ ...a.q, i: n + 1 + i, dk: Math.ceil(hedef / DURAK_DK) * DURAK_DK + (i + 1) * DURAK_DK, ek: 1 })); let km = 0; for (let i = 1; i < nokta.length; i++) km += uzaklik(nokta[i - 1].yer, nokta[i].yer);
  const H = { an, kimden, kime, bas, hedef, km: Math.round(Math.min(km, km0 * 2.4)), duraklar, ek, nokta: [...nokta, ...ek.map((q) => ({ yer: q.yer, dk: q.dk }))] }; if (HAT.size > 80) HAT.clear(); HAT.set(an, H); return H;
}
/* haftanın hattı: tur listesinden geçen hafta → bu hafta */
export function haftaHatti({ sehirAl, bas, hedef }) { const kime = sehirAl(bas); if (!kime) return null; let kimden = sehirAl(gunEkle(bas, -7)); if (!kimden || kimden.id === kime.id) kimden = SEHIRLER.find((q) => q.id === "istanbul") || SEHIRLER[0]; if (kimden.id === kime.id) kimden = SEHIRLER.find((q) => q.id !== kime.id); let kacin = []; const k1 = sehirAl(gunEkle(bas, -14)); if (k1 && k1.id !== kimden.id) kacin = hatKur({ kimden: k1, kime: kimden, hedef, bas: gunEkle(bas, -7) }).duraklar.map((q) => q.id); return hatKur({ kimden, kime, hedef, bas, kacin }); }
/* yolun bir dakikasında neredeyiz */
export function yerinde(hat, dk) { const N = hat.nokta; let i = 1; while (i < N.length - 1 && dk >= N[i].dk) i++; const a = N[i - 1], b = N[i], t = kis((dk - a.dk) / Math.max(1, b.dk - a.dk)); return araNokta(a.yer, b.yer, t); }

/* ══ PENCEREDEN GÖRÜNEN ══ sekiz dakikada bir arazi değişir; o noktanın gerçek arazisine göre seçilir */
const GOR = { d: [["deniz", 72], ["kasaba", 10], ["tropik", 0], ["ova", 6], ["zeytin", 6], ["orman", 6]], o: [["ova", 40], ["kasaba", 14], ["orman", 16], ["sehir", 8], ["vadi", 10], ["zeytin", 0]], r: [["orman", 44], ["vadi", 22], ["ova", 22], ["kasaba", 12]], v: [["vadi", 54], ["kasaba", 16], ["bozkir", 15], ["orman", 15]], c: [["col", 64], ["bozkir", 20], ["kasaba", 16]], b: [["bozkir", 52], ["kasaba", 16], ["ova", 18], ["col", 0]], t: [["tropik", 66], ["ova", 10], ["sehir", 10], ["orman", 14]], k: [["orman", 52], ["bozkir", 26], ["vadi", 22]] };
export const DILIM_DK = 8;
const bol = (hat, k) => { const dk = k * DILIM_DK + 1, p = yerinde(hat, dk), har = araziAl(p[0], p[1]); const uc = Math.min(dk, Math.abs(hat.hedef - dk)); if (uc < DILIM_DK) return { ad: "sehir", p }; let l = GOR[har].map((q) => [...q]); const en = Math.abs(p[1]); const ek = (ad, v) => { const q = l.find((x) => x[0] === ad); if (q) q[1] = v; else l.push([ad, v]); }; if (en > 29 && en < 44 && (har === "o" || har === "r")) ek("zeytin", 20); if (har === "d" && en < 24) { ek("tropik", 20); ek("orman", 0); } if (har === "b" && en < 36) ek("col", 16); if (har !== "d" && kiyi(p[0], p[1])) ek("deniz", 34); return { l, p }; };
export function gorunum(hat, dk) {
  const k = Math.max(0, Math.floor(dk / DILIM_DK)); let once = null, son = null; /* art arda aynı manzara gelmesin: bir öncekine bakılır */ for (let i = Math.max(0, k - 3); i <= k; i++) { const b = bol(hat, i); let ad = b.ad; if (!ad) { const r = tohumla(`gor|${hat.bas}|${hat.kime.id}|${i}`); let l = b.l.filter((q) => q[1] > 0); if (l.length > 1 && once) l = l.map((q) => [q[0], q[0] === once ? q[1] * 0.18 : q[1]]); const t = l.reduce((a, q) => a + q[1], 0); let x = r() * t; ad = l[l.length - 1][0]; for (const q of l) { x -= q[1]; if (x <= 0) { ad = q[0]; break; } } } once = ad; son = b; }
  const [x, y] = son.p; return { yer: once, k, konum: son.p, enlem: y, sicak: Math.abs(y) < 36, cami: camiMi(x, y), tohum: (k * 7919 + hat.bas.split("-").reduce((a, n) => a * 31 + Number(n), 7)) % 100003 };
}
const camiMi = (x, y) => (y > 10 && y < 42.3 && x > -17.5 && x < 78 && !(x < 26.2 && y > 36.2) && !(x > 34 && x < 48 && y < 15) && !(x > 41.5 && x < 47 && y > 39.4) && !(x > 74 && y < 31)) || (x > 95 && x < 120 && y > -9.5 && y < 7);
/* o noktaya en yakın şehrin bugünkü havası */
export function yolHava(p, gun) { let en = 1e9, s = SEHIRLER[0]; for (const q of SEHIRLER) { const u = uzaklik(p, q.yer); if (u < en) { en = u; s = q; } } const h = sehirHava(s, gun); return { ...h, bulut: { acik: 0.16, bulut: 0.78, cise: 0.8, yagmur: 0.92, saganak: 1, kar: 0.9, sis: 0.7, toz: 0.4 }[h.id] ?? 0.4 }; }

/* ══ NADİR MANZARALAR ══ [ad, ağırlık, koşul, not]. Olasılık açık: her on dakikada yüzde yirmi iki; hangisi olduğu ağırlığa göre */
const gece = (h) => h.saat < 6.5 || h.saat > 19.5, gunduz = (h) => h.saat > 7.5 && h.saat < 18;
export const GORULEN = {
  tilki: ["Tilki", 13, (h) => ["ova", "orman", "kasaba", "zeytin", "vadi"].includes(h.yer), "Rayın kıyısında durdu. Trene değil, lambana baktı."],
  geyik: ["Üç geyik", 15, (h) => ["orman", "vadi", "ova"].includes(h.yer), "Biri başını kaldırdı, öbürleri otlamaya devam etti. Nöbet sırası ondaydı."],
  leylek: ["Leylekler", 12, (h) => ["ova", "kasaba", "zeytin", "tropik"].includes(h.yer) && !gece(h), "Islak çayırda iki leylek. Her yıl aynı yuvaya dönmeyi kimse onlara öğretmedi."],
  at: ["Serbest atlar", 12, (h) => ["ova", "bozkir", "vadi"].includes(h.yer), "Bir süre trenle yan yana koştular, sonra sıkılıp durdular."],
  kalesaha: ["Köy sahası", 14, (h) => ["ova", "kasaba", "bozkir", "tropik", "col", "zeytin"].includes(h.yer), "Tek kale, tek lamba. Birileri ışığı yakık bırakmış."],
  kale: ["Tepedeki kale", 11, (h) => ["kasaba", "zeytin", "vadi", "ova"].includes(h.yer), "Bin yıldır yolu izliyor. Artık vergi istemiyor."],
  deve: ["Kervan", 11, (h) => ["col", "bozkir"].includes(h.yer), "Altı deve, tek sıra. En yavaşın hızında gidiyorlar, bu yüzden varıyorlar."],
  stat: ["Işıkları yanan stat", 10, (h) => ["ova", "kasaba"].includes(h.yer) && gece(h), "Uzakta bir maç var. Skoru bilmiyorsun ama sesini hayal edebiliyorsun."],
  balon: ["Balonlar", 8, (h) => ["ova", "kasaba", "bozkir", "zeytin", "vadi"].includes(h.yer) && h.saat > 6 && h.saat < 20 && !h.kotu, "Üç balon, hiç ses yok. Rüzgâr nereye derse oraya."],
  denizfeneri: ["Deniz feneri", 12, (h) => h.yer === "deniz" && !gunduz(h), "Dört saniyede bir döndü. Kimse görmese de dönecekti."],
  balina: ["Balina kuyruğu", 5, (h) => h.yer === "deniz", "Bir an su yarıldı, bir kuyruk göründü, sonra deniz hiçbir şey olmamış gibi yaptı."],
  meteor: ["Kayan yıldız", 7, (h) => gece(h) && !h.kotu, "Dilek tutacak kadar sürmedi. Sen yine de tuttun."],
  kutup: ["Kuzey ışıkları", 6, (h) => gece(h) && Math.abs(h.enlem) > 50 && !h.kotu, "Gök yeşile döndü. Kondüktör bile koridorda durdu."],
};
export const GORULEN_ID = Object.keys(GORULEN);
/* k. on dakikada ne var: { id, dk } ya da null. h: { yer, saat, enlem, kotu } */
export function nadirCek(tohum, k, h, kat = 1) { const r = tohumla(`nadir|${tohum}|${k}`); if (r() > NADIR_OLASI * kat) return null; const l = GORULEN_ID.filter((id) => GORULEN[id][2](h)); if (!l.length) return null; const t = l.reduce((a, id) => a + GORULEN[id][1], 0); let x = r() * t, id = l[l.length - 1]; for (const q of l) { x -= GORULEN[q][1]; if (x <= 0) { id = q; break; } } return { id, dk: k * NADIR_DK + 3 + r() * 5 }; }
/* bir seansın manzaraları: canlı ekran da kayıt da bunu kullanır */
export function seansGoruleni({ hat, tohum, basMs, dk0, dk, gun, kat = 1 }) { const out = []; for (let k = 0; k * NADIR_DK < dk && k < 30; k++) { const g = gorunum(hat, dk0 + k * NADIR_DK + 5), t = new Date(basMs + (k * NADIR_DK + 5) * 6e4); const hv = yolHava(g.konum, gun); const n = nadirCek(tohum, k, { yer: g.yer, saat: t.getHours() + t.getMinutes() / 60, enlem: g.enlem, kotu: ["yagmur", "saganak", "kar", "sis"].includes(hv.id) }, kat); if (n && n.dk <= dk) out.push({ ...n, k, konum: g.konum, yer: g.yer }); } return out; }

/* ══ GÜNÜN KATARI ══ kırk dakikayı dolduran her çalışma trene bir vagon bağlatır; günde en çok dört. Gece yarısı katar dağılır */
export const VAGON = {
  gozlem: ["Gözlem vagonu", "Camı büyük, lambası kısık.", "Bugün nadir manzara ihtimali iki katı"],
  telgraf: ["Telgraf vagonu", "Haber senden önce varır.", "Bugün gözlemciler dörtte bir daha hızlı karar verir"],
  posta: ["Posta vagonu", "Bir çuval mektup, biri sana.", "Bugün yolcunun öyküsünden bir parça daha"],
  kitap: ["Kitaplık vagonu", "Raflar boydan boya, haritalar tavanda.", "Bugün geçtiğin durakların damgası altın"],
  yatak: ["Yataklı vagon", "Perdeleri kalın, sesi yok.", "Yarın hiç çalışmasan da serin bozulmaz"],
  kurye: ["Kurye vagonu", "Kapısı mühürlü, kuryesi suskun.", "Beğenmediğin bir gözlemcinin yerine yenisi gelir"],
};
export const VAGON_ID = Object.keys(VAGON);
export const bugunKatar = (d, gun) => dizi(y83Al(d).kosu[gun]).filter((id) => VAGON[id]);
/* kaç vagon hakkı kaldı ve hangi üçü sunuluyor */
export function vagonHak(d, gun, uykuda) { const l = ((d.antrenman || {})[gun] || []).filter((s) => s && Number(s.dakika) >= VAGON_DK && !(uykuda && uykuda(s, gun))); const var_ = bugunKatar(d, gun), hak = Math.max(0, Math.min(VAGON_EN, l.length) - var_.length); const r = tohumla(`katar|${gun}|${var_.length}`); const kal = VAGON_ID.filter((id) => !var_.includes(id)).map((id) => [r(), id]).sort((a, b) => a[0] - b[0]).map((q) => q[1]); return { hak, blok: l.length, katar: var_, secenek: hak ? kal.slice(0, 3) : [], dolu: var_.length >= VAGON_EN }; }
export function vagonBagla(d, gun, id) { const y = y83Al(d); const l = dizi(y.kosu[gun]); if (!VAGON[id] || l.includes(id) || l.length >= VAGON_EN) return d; const ks = { ...y.kosu }; const g0 = gunEkle(gun, -40); for (const t in ks) if (t < g0) delete ks[t]; ks[gun] = [...l, id]; const ek = { kosu: ks }; if (id === "yatak") ek.yatak = [...y.yatak, gunEkle(gun, 1)].slice(-120); if (l.length + 1 === VAGON_EN) ek.tamKatar = y.tamKatar + 1; return y83Yaz(d, ek); }

/* ══ HAFTANIN YOLU ══ ekDk: şu an süren çalışmanın dakikası */
export function haftaDk(d, bas, uykuda, bugun) { let n = 0; for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); if (bugun && t > bugun) break; for (const s of (d.antrenman || {})[t] || []) if (s && Number(s.dakika) > 0 && !(uykuda && uykuda(s, t))) n += Number(s.dakika); } return n; }
export function yolDurum({ d, hat, uykuda, bugun, ekDk = 0 }) { const dk = haftaDk(d, hat.bas, uykuda, bugun) + ekDk; return { ...yolBak(hat, dk) }; }
export function yolBak(hat, dk) { const hep = [...hat.duraklar, ...hat.ek]; const gecti = hep.filter((q) => q.dk <= dk + 1e-6), sonraki = hep.find((q) => q.dk > dk + 1e-6) || null; const oran = kis(dk / hat.hedef), vardi = dk >= hat.hedef - 1e-6; const once = gecti[gecti.length - 1] || null; const varisOnce = !vardi && (!sonraki || hat.hedef < sonraki.dk); return { hat, dk, oran, vardi, km: Math.round(hat.km * (dk / hat.hedef)), kalanKm: Math.max(0, Math.round(hat.km * (1 - dk / hat.hedef))), varisDk: Math.max(0, hat.hedef - dk), gecti, once, sonraki: varisOnce ? { ...hat.kime, varis: 1, dk: hat.hedef } : sonraki, sonrakiDk: varisOnce ? hat.hedef - dk : sonraki ? sonraki.dk - dk : null }; }

/* geçen haftaki sen: aynı gün ve saate kadar kaç dakika çalışmıştın */
export function gecenHaftaDk(d, bugun, simdiMs, uykuda) { const g = gunEkle(pzt(bugun), -7), an = d.antrenman || {}, kay = simdiMs - 7 * 864e5; let n = 0; for (let i = 0; i < 7; i++) { const t = gunEkle(g, i); for (const s of an[t] || []) { const dk = s && Number(s.dakika); if (!(dk > 0) || (uykuda && uykuda(s, t))) continue; const b = typeof s.bas === "number" ? s.bas : typeof s.ts === "number" ? s.ts - dk * 6e4 : new Date(`${t}T${String(Number(s.saat) || 16).padStart(2, "0")}:00:00`).getTime(); n += kis((kay - b) / 6e4, 0, dk); } } return n; }
/* ══ İŞLE ══ kaydedilmiş her çalışma bir kez yola işlenir: damga, manzara, kilometre, öykü. Değişecek bir şey yoksa null.
   Elle girilen çalışma da, başka cihazdan gelen de buradan geçer. İlk açılışta eski çalışmalar işlenmiş sayılır, bu haftanın yolu verilir. */
export function yolIsle({ d, bugun, hatAl, uykuda, ritim }) {
  const y = y83Al(d); const an = d.antrenman || {}; const basla = !y.bas; const alt = gunEkle(pzt(bugun), -7); const isl = {}; for (const t in y.islenen) if (t >= alt) isl[t] = y.islenen[t]; let deg = basla; const damga = { ...y.damga }, altin = { ...y.altin }, gor = { ...y.gor }; let km = y.km, oyku = { ...y.oyku }, telDk = y.telDk, varis = [...y.varis]; const yeni = { damga: [], gor: [], oyku: 0, varis: null, km: 0, dk: 0, seans: null };
  for (const bas of [alt, pzt(bugun)]) { const hat = hatAl(bas); if (!hat) continue; let dk = 0; for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); if (t > bugun) break; const katar = dizi(y.kosu[t]); let gunDk = 0; for (const [no, s] of (an[t] || []).entries()) { const n = s && Number(s.dakika) > 0 && !(uykuda && uykuda(s, t)) ? Number(s.dakika) : 0; const id = String((s && s.id) || `${no}`); const once = dk; dk += n; gunDk += n; if (dizi(isl[t]).includes(id)) continue; isl[t] = [...dizi(isl[t]), id]; deg = true; if (!n) continue;
        /* ilk kurulumda yalnız bu haftanın yolu işlenir, manzara verilmez: pencereden bakılmadı */ if (basla && bas === alt) continue; const kmE = Math.round((hat.km * n) / hat.hedef); km += kmE; yeni.km += kmE; yeni.dk += n; for (const q of [...hat.duraklar, ...hat.ek]) if (q.dk > once + 1e-6 && q.dk <= dk + 1e-6) { if (!damga[q.id]) { damga[q.id] = t; yeni.damga.push(q.id); } if (katar.includes("kitap") && !altin[q.id]) { altin[q.id] = t; yeni.altin = 1; } }
        if (once < hat.hedef && dk >= hat.hedef && !varis.some((v) => v.bas === bas)) { varis.push({ bas, id: hat.kime.id, t }); yeni.varis = hat.kime.id; } if (basla) continue; /* çalışma zinciri: telgrafa ve manzaraya küçük pay */ const pay = kayitOrani(d, t, id, { uykuda, ritim }); telDk += n * ((katar.includes("telgraf") ? 0.25 : 0) + pay.ort); const basMs = typeof s.bas === "number" ? s.bas : typeof s.ts === "number" ? s.ts - n * 6e4 : new Date(`${t}T${String(Number(s.saat) || 16).padStart(2, "0")}:00:00`).getTime(); yeni.seans = id; for (const g of seansGoruleni({ hat, tohum: s.bas || id, basMs, dk0: once, dk: n, gun: t, kat: (katar.includes("gozlem") ? 2 : 1) * (1 + pay.ilk) })) { const o = nes(gor[g.id]); gor[g.id] = { n: (o.n || 0) + 1, ilk: o.ilk || t, son: t, kx: Math.round(g.konum[0]), ky: Math.round(g.konum[1]), y: g.yer, an: Math.round(basMs + g.dk * 6e4) }; yeni.gor.push({ ...g, ilk: !o.n }); } }
      /* öykü: günün ilk elli dakikası bir parça, posta vagonu bir parça daha */ if (t === bugun && !basla) { const hak = (gunDk >= OYKU_DK ? 1 : 0) + (gunDk >= OYKU_DK && katar.includes("posta") ? 1 : 0); const al = oyku.gun === t ? oyku.gunN : 0; const ver = Math.min(hak - al, OYKU_SAY - oyku.n); if (ver > 0) { oyku = { ...oyku, n: oyku.n + ver, gun: t, gunN: al + ver }; yeni.oyku = ver; deg = true; } } } }
  if (!deg) return null; const ek = { islenen: isl, damga, altin, gor, km, oyku, telDk, varis: varis.slice(-80) }; if (basla) { ek.bas = bugun; ek.oyku = { ...oyku, n: Math.max(1, oyku.n) }; } return { d: y83Yaz(d, ek), yeni: basla ? null : yeni };
}
export { durakAl, DURAKLAR };
/* yolcunun kartı: toplam kilometre; dünyanın çevresi 40.075 km */
export const CEVRE = 40075; export const yolcuKarti = (km) => ({ km, tur: Math.floor(km / CEVRE), oran: (km % CEVRE) / CEVRE, kalan: CEVRE - (km % CEVRE) });
