/* TİFO · hesap katmanı. Hepsi saf işlev: aynı kayıt, aynı sonuç.
   Kaynaklar: IB motoru (H = ibHesap) ve FORMA seansları. Bu dosya hiçbir ödül vermez, yalnız durumu okur. */
import { DERSLER, DERS_SIRA } from "../ib/veri.js";
import { notHesap } from "../ib/motor.js";
import { gunEkle, gunFarki, haftaBasi, tarihNesne, tarihKisa } from "../ib/ortak.jsx";

export const ond = (v) => (Math.round(v * 10) / 10).toLocaleString("tr-TR");
export const kis = (v, a, b) => Math.max(a, Math.min(b, v));
const nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {});
/* sahada okunan ders renkleri: IB paletinin gece karşılığı */
export const DR = { tr: "#e27d50", bio: "#4bb898", mat: "#e6a840", en: "#db7499", fr: "#93c067", gp: "#9f95e2" };
export const DM = { tr: "#ad4a24", bio: "#1d7460", mat: "#a56f10", en: "#a33c63", fr: "#56772a", gp: "#51469b" }; /* aynı altı ders, kâğıda basılmış mürekkep */
export const DERS_KOD = { tr: "TÜR", bio: "BİY", mat: "MAT", en: "İNG", fr: "FRA", gp: "SİY" };
export const EK_AD = { tok: "TOK", ee: "Uzun Makale", ia: "İç değerlendirme", cas: "CAS", deneme: "Deneme sınavı", yks: "YKS" };
export const GUN_AD = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"];
export const GUN_KISA = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"];
export const BLOK = [{ id: "S", ad: "Sabah", bas: 10, bit: 11.5, dk: 90 }, { id: "O", ad: "Öğlen", bas: 13, bit: 14.5, dk: 90 }, { id: "E", ad: "Akşam", bas: 17, bit: 18.5, dk: 90 }];
const gunNo = (t) => (tarihNesne(t).getDay() + 6) % 7; /* 0 = Pazartesi */
const jsGun = (i) => (i + 1) % 7;                     /* FORMA şablonu 0 = Pazar tutar */

/* tohumlu rastgele: aynı tohum her cihazda aynı diziyi verir */
export function tohumlu(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return () => { h |= 0; h = (h + 0x6d2b79f5) | 0; let t = Math.imul(h ^ (h >>> 15), 1 | h); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/* ── d.y27: bu sürümün kendi kaydı. Yoksa boş sayılır; eski alanların hiçbirine dokunmaz. ── */
export function yAl(d) { const y = nes(d && d.y27); return { plan: nes(y.plan), tatil: nes(y.tatil), okundu: nes(y.okundu), gun: nes(y.gun), mektup: y.mektup && typeof y.mektup === "object" ? y.mektup : null, sim: nes(y.sim), tanitim: !!y.tanitim }; }
export const yYaz = (d, ek) => ({ ...d, y27: { ...nes(d.y27), ...ek } });

/* pid (FORMA oyuncusu) ↔ ders kimliği */
export function pidDers(gruplar, pid) { for (const did of DERS_SIRA) if (((gruplar || {})[DERSLER[did].forma] || []).includes(pid)) return did; return null; }
export const dersPid = (gruplar, did) => ((gruplar || {})[DERSLER[did] ? DERSLER[did].forma : did] || [])[0] || null;
export function pidBilgi(d, gruplar, pid) { const did = pidDers(gruplar, pid); if (did) return { did, ad: DERSLER[did].kisa, kod: DERS_KOD[did], renk: DR[did] };
  const o = ((d && d.oyuncular) || []).find((x) => x.id === pid); return { did: null, ad: EK_AD[pid] || (o && o.ad) || pid, kod: (EK_AD[pid] || (o && o.ad) || pid).slice(0, 3).toLocaleUpperCase("tr"), renk: "#DDE7D6" }; }

/* ══ HAFTANIN MAÇI ══
   Pazartesi 0', Pazar gece 90'. Kurallar açık ve sabit:
   biz: haftalık hedefin her çeyreği 1 gol (hedefin üstü gol getirmez), hedef notu gören her ölçüm 1 gol, altı dersin altısına da dokunmak 1 gol.
   onlar: dinlenme günü dışında boş geçen her gün 1 gol (en çok 5), hafta sonunda hiç açılmamış ders iki ya da fazlaysa 1 gol.
   Kötü bir ölçüm sonucu gol yedirmez: ölçmek hiçbir zaman ceza değildir. */
export const MAC_KURAL = [["Haftalık hedefinin her çeyreği", "bize 1 gol"], ["Hedef notunu gören bir ölçüm", "bize 1 gol"], ["Altı dersin altısına da dokunmak", "bize 1 gol"], ["Dinlenme günü dışında boş geçen gün", "rakibe 1 gol, en çok 5"], ["Hafta sonunda hiç açılmamış iki ya da daha çok ders", "rakibe 1 gol"]];
const RAKIP = {
  sinav: { ad: "Kasım Karması", hoca: "Mira Aksel", oyun: "Hata bekler. Bildiğini sakin oynayan takıma çare bulamaz.", kod: "KAS", renk: "#F2F5EC", neden: "Sınavlar bir ay içinde", oner: "Yeni konu açma. Süreli kâğıt ve tekrar yap." },
  soniki: { ad: "Son Dakika Spor", hoca: "Kerem Son", oyun: "İlk yarı hiç görünmez, son on dakikada bastırır. Erken gol atarsan oyunu dağılır.", kod: "SDS", renk: "#FF8A3D", neden: "Önünde bu haftaya sıkışan bir teslim var", oner: "Teslimi haftanın ilk yarısına çek." },
  erteleme: { ad: "Erteleme SK", hoca: "Bora Yarınki", oyun: "Takımını sahaya geç çıkarır ve senin de beklemeni ister. İlk düdüğü sen çal, oyunu biter.", kod: "ERT", renk: "#D9B8FF", neden: "Geçen hafta planın yarısı sahaya çıkmadı", oner: "İlk golü pazartesi at: tek kısa seans yeter." },
  unutma: { ad: "Unutma FC", hoca: "Lena Sisli", oyun: "Dün yaptığını bugün silmeye oynar. Kısa ama sık pas yapan takımı yakalayamaz.", kod: "UNT", renk: "#9FC3D9", neden: "Bir derse iki haftadan uzun süredir dokunulmadı", oner: "Aralıklı tekrar: unuttuğun derse kısa ama iki kez uğra." },
  dikkat: { ad: "Dikkatsizlik Gücü", hoca: "Oskar Kayık", oyun: "Kolay topu bekler. Son beş dakikada iki kez bakan takıma gol atamaz.", kod: "DİK", renk: "#FF6B6B", neden: "Son ölçümlerde en çok puan dikkatsizlikten gitti", oner: "Her kâğıdın son beş dakikasını kontrole ayır." },
  zaman: { ad: "Süre Bitti SK", hoca: "Ada Tok", oyun: "Oyunu hızlandırır, seni telaşa düşürür. Saatini bilen takım onu yener.", kod: "SÜR", renk: "#F7D04A", neden: "Son ölçümlerde süre yetmedi", oner: "Bu hafta bir bölümü süre tutarak yaz." },
  tek: { ad: "Tek Ders City", hoca: "Rui Tekyön", oyun: "Bütün takımı tek kanada yığar. Oyunu öbür kanada çevirince boşluk kalır.", kod: "TEK", renk: "#8FD3FF", neden: "Sürenin yarısından çoğu tek bir derse gitti", oner: "Blokları karıştır: aynı dersi arka arkaya koyma." },
  belirsiz: { ad: "Belirsizlik FC", hoca: "İsimsiz hoca", oyun: "Kadrosunu maç saatine kadar açıklamaz. Bir ölçüm, bütün planını ortaya çıkarır.", kod: "BEL", renk: "#C9D2C2", neden: "Üç haftadır hiçbir ders ölçülmedi", oner: "Bir ölçüm gir: nerede durduğunu bilmek planı değiştirir." },
  yedi: { ad: "Yedi FC", hoca: "Teo Yedinci", oyun: "Senden hiçbir şey istemez, yalnız en iyi hâlinle çıkmanı bekler.", kod: "YDİ", renk: "#FFE066", neden: "Büyük bir risk görünmüyor; rakip artık hedefin kendisi", oner: "7'ye en yakın derse bir blok daha ver." },
};
for (const k in RAKIP) RAKIP[k].id = k;
const gunDk = (H, t) => (H.kopru.gun[t] ? H.kopru.gun[t].dkG || 0 : 0);
export function rakipBul(H, bas) {
  const { ib, kopru } = H; const once = (n) => gunEkle(bas, -n);
  if (gunFarki(ib.oturum.ilkSinav, bas) <= 30 && gunFarki(ib.oturum.sonSinav || ib.oturum.ilkSinav, bas) >= 0) return RAKIP.sinav;
  if (H.takvim.hepsi.some((t) => t.tur === "teslim" && !t.tahmini && !(t.bitti && t.tarih < H.bugun) && gunFarki(t.tarih, bas) >= 0 && gunFarki(t.tarih, bas) <= 9)) return RAKIP.soniki;
  const son = ib.olcum.filter((o) => o.tarih < bas).slice(-5); const say = {}; for (const o of son) for (const k of Array.isArray(o.kayip) ? o.kayip : []) say[k] = (say[k] || 0) + 1;
  let gecen = 0; for (let i = 1; i <= 7; i++) gecen += gunDk(H, once(i));
  const hedef = haftaHedef(H); let once14 = 0; const d14 = {}; for (const did of DERS_SIRA) { let s = 0; for (let i = 1; i <= 14; i++) s += kopru.dersDk(did, once(i)); d14[did] = s; once14 += s; }
  if (gecen > 0 && gecen < hedef * 0.5) return RAKIP.erteleme;
  if (once14 > 240 && DERS_SIRA.some((x) => d14[x] === 0)) return RAKIP.unutma;
  if ((say["Dikkatsizlik"] || 0) >= 2) return RAKIP.dikkat;
  if ((say["Zaman yetmedi"] || 0) >= 2) return RAKIP.zaman;
  if (once14 > 240 && DERS_SIRA.some((x) => d14[x] > once14 * 0.5)) return RAKIP.tek;
  if (!ib.olcum.some((o) => o.tarih < bas && gunFarki(bas, o.tarih) <= 21)) return RAKIP.belirsiz;
  return RAKIP.yedi;
}
export const haftaHedef = (H) => kis(Number(H.ib.plan.haftaSaat) || 20, 1, 80) * 60;
/* büyük bir risk yoksa ve arada en az dört hafta geçtiyse rakip, eski kulüplerinden biri olur (39) */
function eskiRakip(r, d, bas) { if (r !== RAKIP.yedi) return r; const l = (Array.isArray(nes(d.y82).kulupler) ? d.y82.kulupler : []).filter((k) => k && k.ad && k.bit && k.ad !== nes(d.kulup).ad && gunFarki(bas, k.bit) >= 28); if (!l.length) return r; const e = l[Math.floor(gunNo(bas) / 7) % l.length]; const rk = nes(e.kulup).renk || nes(e.kulup).ana || nes(e.kulup).renk1; return { ...r, ad: e.ad, kod: e.ad.replace(/[^A-Za-zÇĞİÖŞÜçğıöşü]/g, "").slice(0, 3).toLocaleUpperCase("tr"), renk: typeof rk === "string" && /^#/.test(rk) ? rk : r.renk, hoca: "Senin yerine gelen hoca", oyun: "Defterinden kalanlarla çalışıyor. Seni herkesten iyi tanıyor.", neden: "Eski kulübün seni ağırlıyor, tribünde adın yazılı", eski: 1 }; }
export function haftaMaci(H, d, bas) {
  const bugun = H.bugun; const hedef = haftaHedef(H); const y = yAl(d); const din = Number((d.ayarlar || {}).dinlenmeGunu); const dinIdx = isFinite(din) ? (din + 6) % 7 : 6;
  const bit = gunEkle(bas, 6); const durum = bit < bugun ? "gecti" : bas > bugun ? "gelecek" : "canli"; const rakip = eskiRakip(rakipBul(H, bas), d, bas); const olay = [];
  let dk = 0, ceyrek = 0, bosGol = 0; const gunler = []; const dokunan = new Set(); let altiAt = null;
  for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); const m = t <= bugun ? gunDk(H, t) : 0; gunler.push({ t, i, dk: m, dinlenme: i === dinIdx, gelecek: t > bugun, bugun: t === bugun }); const b0 = (i / 7) * 90, once = dk; dk += m;
    while (ceyrek < 4 && dk >= (hedef * (ceyrek + 1)) / 4 - 0.01) { ceyrek++; const o = m ? ((hedef * ceyrek) / 4 - once) / m : 0.5; olay.push({ dk: b0 + kis(o, 0.05, 0.95) * (90 / 7), taraf: "biz", tur: "ceyrek", ad: ceyrek === 4 ? "Haftalık hedef tamam" : `Hedefin %${ceyrek * 25}'i`, alt: `${ond(((hedef * ceyrek) / 4) / 60)} saat`, gun: i }); }
    if (t <= bugun) for (const did of DERS_SIRA) if (H.kopru.dersDk(did, t) > 0) { dokunan.add(did); if (dokunan.size === 6 && altiAt == null) { altiAt = i; olay.push({ dk: b0 + 11, taraf: "biz", tur: "alti", ad: "Altı ders de sahada", alt: "Hiçbiri kulübede kalmadı", gun: i }); } }
    let kac = 0; for (const o of H.ib.olcum) if (o.tarih === t) { const an = b0 + 3 + ((kac++ * 2.3) % 9); const X = H.dersler.find((x) => x.id === o.did); const n = Math.floor(notHesap((o.puan / o.max) * 100, X.sinir) + 1e-9); if (n >= X.hedef) olay.push({ dk: an, taraf: "biz", tur: "olcum", did: o.did, ad: `${X.kisa} ${n}`, alt: o.ad || "Hedef notunu gördü", gun: i }); else olay.push({ dk: an, taraf: "not", tur: "olcum", did: o.did, ad: `${X.kisa} ${n}`, alt: "Ölçüldü; gol yok, bilgi var", gun: i }); }
    if (t < bugun && m === 0 && i !== dinIdx && bosGol < 5) { bosGol++; olay.push({ dk: b0 + 12.4, taraf: "onlar", tur: "bos", ad: `${GUN_AD[i]} boş geçti`, alt: "Kayıtlı çalışma yok", gun: i }); } }
  if (durum === "gecti" && 6 - dokunan.size >= 2) olay.push({ dk: 90, taraf: "onlar", tur: "kulube", ad: `${6 - dokunan.size} ders hiç açılmadı`, alt: DERS_SIRA.filter((x) => !dokunan.has(x)).map((x) => DERSLER[x].kisa).join(", "), gun: 6 });
  olay.sort((a, b) => a.dk - b.dk); let b = 0, o = 0; for (const x of olay) { if (x.taraf === "biz") b++; else if (x.taraf === "onlar") o++; x.skor = `${b}–${o}`; }
  const tatil = !!y.tatil[bas]; const saat = new Date(); const dakika = durum === "gecti" ? 90 : durum === "gelecek" ? 0 : ((gunNo(bugun) + (saat.getHours() + saat.getMinutes() / 60) / 24) / 7) * 90;
  return { bas, bit, durum, tatil, rakip, biz: b, onlar: o, olay, dk, hedef, oran: kis(dk / hedef, 0, 1), dakika, gunler, dokunan: [...dokunan], sonuc: tatil ? "T" : b > o ? "G" : b < o ? "M" : "B", dinIdx,
    siradaki: ceyrek < 4 ? Math.max(1, Math.round((hedef * (ceyrek + 1)) / 4 - dk)) : 0 };
}

/* ══ SEZON ══ ilk kayıttan sonuç gününe kadar haftalar */
export function sezonHesap(H, d) {
  const buH = haftaBasi(H.bugun); let ilk = null; for (const t in H.kopru.gun) if (gunDk(H, t) > 0 && t <= H.bugun && (!ilk || t < ilk)) ilk = t; for (const o of H.ib.olcum) if (!ilk || o.tarih < ilk) ilk = o.tarih;
  const enErken = gunEkle(buH, -7 * 25); let bas = haftaBasi(ilk && ilk < H.bugun ? ilk : H.bugun); if (bas < enErken) bas = enErken; const sinavSon = haftaBasi(H.ib.oturum.sonSinav || H.ib.oturum.ilkSinav); /* sınavlar bitince lig durmaz: içinde bulunulan hafta hep listede */ const son = sinavSon > buH ? sinavSon : buH;
  const haftalar = []; const tablo = { G: 0, B: 0, M: 0, A: 0, Y: 0, P: 0 };
  for (let t = bas, i = 0; t <= son && i < 160; t = gunEkle(t, 7), i++) { const olaylar = H.takvim.hepsi.filter((x) => x.tarih >= t && x.tarih <= gunEkle(t, 6) && x.tur !== "diger");
    if (t <= buH) { const m = haftaMaci(H, d, t); haftalar.push({ bas: t, mac: m, olaylar, bu: t === buH }); if (m.durum === "gecti" && !m.tatil) { tablo[m.sonuc]++; tablo.A += m.biz; tablo.Y += m.onlar; tablo.P += m.sonuc === "G" ? 3 : m.sonuc === "B" ? 1 : 0; } }
    else haftalar.push({ bas: t, mac: null, olaylar, bu: false }); }
  const form = haftalar.filter((h) => h.mac && h.mac.durum === "gecti").slice(-5).map((h) => h.mac.sonuc); const kalan = haftalar.filter((h) => !h.mac || h.bu).length;
  let seri = 0; for (let i = haftalar.length - 1; i >= 0; i--) { const m = haftalar[i].mac; if (!m || m.durum !== "gecti" || m.tatil) continue; if (m.sonuc === "M") break; seri++; }
  return { haftalar, tablo, form, kalan, seri, bu: haftalar.find((h) => h.bu) || null };
}
/* sezonun evreleri: kalan haftaya göre ne yapılır */
export const EVRE = [{ id: "kur", ad: "Kurulum", ust: 999, alt: 30, renk: "#7DD94A", ac: "Konuları bitir, iç değerlendirmelerin temelini at." }, { id: "pek", ad: "Pekiştirme", ust: 30, alt: 14, renk: "#1FD0A8", ac: "Teslimler kapanır, ayda bir ölçüm gelir." }, { id: "kag", ad: "Kâğıt dönemi", ust: 14, alt: 4, renk: "#FFB52E", ac: "Süreli kâğıtlar, hata defteri, tekrar." }, { id: "son", ad: "Son düzlük", ust: 4, alt: 0, renk: "#FF7A45", ac: "Yeni konu yok. Uyku, kısa tekrar, güven." }];
export const evreBul = (hafta) => EVRE.find((e) => hafta > e.alt) || EVRE[3];

/* ══ TRİBÜN DOLULUĞU ══ koltuk = kanıt. Süre tek başına koltuk doldurmaz; ölçüm doldurur. */
export const KAPASITE = 45000;
export function tribun(H) {
  return H.dersler.map((x) => { const kanit = x.kaynak === "olcum" ? 0.45 + 0.55 * kis(x.bilinen / 100, 0, 1) : x.kaynak === "tahmin" ? 0.4 : 0; const o = x.not == null ? 0.03 + 0.05 * kis(x.dkToplam / 3000, 0, 1) : kis((x.not - 0.6) / 6.4, 0.06, 1) * (0.35 + 0.65 * kanit);
    return { did: x.id, oran: kis(o, 0.02, 1), kisi: Math.round((kis(o, 0.02, 1) * KAPASITE) / 6), not: x.notTam, hedef: x.hedef }; });
}

/* ══ KASIM SİMÜLATÖRÜ ══ aynı 10.000 rastgele sayı her hesapta kullanılır; böylece kaydırağı oynatınca oynayan yalnız senin kararın olur */
export const SIM_N = 10000; let Z = null;
function normaller() { if (Z) return Z; const r = tohumlu("kasim-2027"); const n = SIM_N * 32; Z = new Float32Array(n); for (let i = 0; i < n; i += 2) { const u = Math.max(1e-9, r()), v = r(); const m = Math.sqrt(-2 * Math.log(u)); Z[i] = m * Math.cos(6.283185307 * v); Z[i + 1] = m * Math.sin(6.283185307 * v); } return Z; }
export const HIZ = [{ id: "temkinli", ad: "Temkinli", k: 0.65 }, { id: "orta", ad: "Orta", k: 1 }, { id: "iyimser", ad: "İyimser", k: 1.4 }];
/* her bileşen için: bugünkü tahmin, belirsizlik ve kaynağı */
export function simGirdi(H) {
  return H.dersler.map((x) => { const D = H.ib.dersler[x.id]; const ortaNot = D.tahmin != null ? ((D.tahmin <= 1 ? 0 : x.sinir[D.tahmin - 2]) + (D.tahmin >= 7 ? 96 : x.sinir[D.tahmin - 1])) / 2 : null;
    const bil = x.bilesenler.filter((b) => !b.muaf).map((b) => { let m, s; const yas = b.son ? Math.max(0, gunFarki(H.bugun, b.son.tarih)) : 0;
      if (b.yuzde != null && b.kaynak === "olcum") { m = b.yuzde; s = [0, 9.5, 7.8, 6.6, 6][Math.min(4, b.n)] + Math.min(5, yas / 45); } else if (b.yuzde != null) { m = b.yuzde; s = b.kaynak === "odev" ? 5 : 9; } else if (x.genel != null) { m = x.genel; s = 12; } else if (x.yuzde != null) { m = x.yuzde; s = 13; } else if (ortaNot != null) { m = ortaNot; s = 11; } else { m = 58; s = 17; }
      return { id: b.id, w: b.agirlikN / 100, m, s, tur: b.tur }; });
    /* kendi eğilimin: en az dört ölçüm ve dört hafta varsa öğrenme hızı ona yaklaştırılır */
    let kendi = null; const tr = x.trend; if (tr.length >= 4 && tr[tr.length - 1].t - tr[0].t > 28 * 864e5) { const n = tr.length, xs = tr.map((q) => (q.t - tr[0].t) / 6048e5), ys = tr.map((q) => q.y); const mx = xs.reduce((a, b) => a + b, 0) / n, my = ys.reduce((a, b) => a + b, 0) / n; let a = 0, b = 0; for (let i = 0; i < n; i++) { a += (xs[i] - mx) * (ys[i] - my); b += (xs[i] - mx) ** 2; } kendi = b ? a / b : null; }
    const kanit = x.kaynak === "olcum" ? (x.bilinen > 60 ? "iyi" : "az") : x.kaynak === "tahmin" ? "tahmin" : "yok";
    return { id: x.id, ad: x.kisa, duzey: x.duzey, sinir: x.sinir, hedef: x.hedef, bil, kendi, kanit, sa28: x.dk28 / 60 / 4 }; });
}
export function simule(H, saatler, { hiz = "orta", n = SIM_N, girdi = null, ornek = 0 } = {}) {
  const G = girdi || simGirdi(H); const z = normaller(); const hafta = Math.max(0, gunFarki(H.ib.oturum.ilkSinav, H.bugun) / 7); const kH = (HIZ.find((h) => h.id === hiz) || HIZ[1]).k; const toplam = new Uint8Array(n); const ders = {}; let zi = 0; const orn = ornek ? { not: new Uint8Array(ornek * G.length), top: new Uint8Array(ornek) } : null;
  for (const g of G) { const sa = Math.max(0, saatler[g.id] || 0); const tavan = 96; const yari = g.duzey === "HL" ? 330 : 220; let k = kH / yari;
    const ort = g.bil.reduce((s, b) => s + b.m * b.w, 0); if (g.kendi != null && g.sa28 > 0.7 && ort < 92) { const kk = g.kendi / ((tavan - ort) * g.sa28); k = 0.5 * k + 0.5 * kis(kk, k * 0.35, k * 2.2) * kH; }
    const kazanc = 1 - Math.exp(-k * sa * hafta); const nb = g.bil.length; const mu = g.bil.map((b) => (b.m >= tavan ? b.m : b.m + (tavan - b.m) * kazanc * (b.tur === "sinav" ? 1 : 0.7))); const sg = g.bil.map((b, i) => Math.sqrt(b.s * b.s * (1 - 0.35 * kazanc) + ((mu[i] - b.m) * 0.3) ** 2 + 16));
    const say = new Uint32Array(8); const b0 = zi * SIM_N; let top = 0; const S = g.sinir; const gz = 0.32 * mu.reduce((q, m, i) => q + (m - g.bil[i].m) * g.bil[i].w, 0); /* öğrenme hızın altı derste birlikte iyi ya da kötü gidebilir */
    for (let j = 0; j < n; j++) { const ort2 = z[b0 + j] * 0.62; let y = 0; for (let i = 0; i < nb; i++) { const q = mu[i] + sg[i] * (ort2 + 0.785 * z[((zi + 1 + (i % 3)) * SIM_N + j + (i > 2 ? 37 : 0)) % z.length]); y += (q < 0 ? 0 : q > 100 ? 100 : q) * g.bil[i].w; }
      y += gz * z[27 * SIM_N + j] - 1.8 * z[(28 * SIM_N + j + zi * 11) % z.length]; let no = 1; for (let i = 0; i < 6; i++) if (y >= S[i]) no = i + 2; say[no]++; toplam[j] += no; top += no; if (orn && j < ornek) orn.not[j * G.length + zi / 4] = no; }
    ders[g.id] = { p: Array.from(say, (v) => v / n), p7: say[7] / n, pHedef: Array.from(say).slice(g.hedef).reduce((a, b) => a + b, 0) / n, ort: top / n, bek: mu.reduce((s, m, i) => s + m * g.bil[i].w, 0), simdi: ort, kazanc }; zi += 4; }
  /* çekirdek: harfler belliyse sabit, değilse 0–3 arası açık bir dağılım */
  const c = H.cek.puan; const r0 = 24 * SIM_N; const hist = new Uint32Array(46); let top = 0;
  for (let j = 0; j < n; j++) { let e = c; if (c == null) { const q = z[r0 + j]; e = q < -1.28 ? 0 : q < -0.25 ? 1 : q < 0.84 ? 2 : 3; } const t = toplam[j] + e; hist[t]++; top += t; if (orn && j < ornek) orn.top[j] = t; }
  const yuzdelik = (p) => { let s = 0; for (let i = 0; i < 46; i++) { s += hist[i]; if (s >= p * n) return i; } return 45; };
  const pEn = (t) => { let s = 0; for (let i = Math.max(0, t); i < 46; i++) s += hist[i]; return s / n; };
  return { n, hist: Array.from(hist), ders, ort: top / n, p10: yuzdelik(0.1), p50: yuzdelik(0.5), p90: yuzdelik(0.9), pEn, hafta, ornek: orn };
}
/* haftaya bir saat daha verilse en çok hangi derste karşılığı var? */
export function enDegerli(H, saatler, ayar = {}) { const girdi = simGirdi(H); const a = simule(H, saatler, { ...ayar, girdi }); return H.dersler.map((x) => { const b = simule(H, { ...saatler, [x.id]: (saatler[x.id] || 0) + 1 }, { ...ayar, girdi }); return { id: x.id, ad: x.kisa, puan: b.ort - a.ort, p7: b.ders[x.id].p7 - a.ders[x.id].p7 }; }).sort((p, q) => q.puan - p.puan); }
export const varsSaat = (H) => Object.fromEntries(H.koc.dagitim.map((x) => [x.id, Math.round((x.plan / 60) * 2) / 2]));

/* ══ OYUNCU ÖZELLİKLERİ ══ FM'deki gibi 1–20. Kanıt azsa aralık, hiç yoksa çizgi. 20 = 7'nin rahat içinde. */
const y20 = (o) => kis(Math.round(1 + kis(o, 0, 1) * 19), 1, 20);
export function ozellikler(H, d, did, gruplar) {
  const x = H.dersler.find((q) => q.id === did); const oz = (ad, oran, guven, ac) => { if (oran == null) return { ad, v: null, ac }; const v = y20(oran); const pay = Math.round((1 - guven) * 5); return { ad, v, alt: Math.max(1, v - pay), ust: Math.min(20, v + pay), kesin: pay === 0, ac }; };
  const nOran = (y) => (notHesap(y, x.sinir) - 1) / 6.99; const teknik = [];
  for (const b of x.bilesenler) if (!b.muaf) teknik.push({ ...oz(b.ad.replace(/^Paper (\d)\w* · /, ""), b.yuzde == null ? null : nOran(b.yuzde), b.kaynak === "olcum" ? kis(b.n / 3, 0.2, 1) : 0.5, b.yuzde == null ? "Henüz ölçülmedi" : `${b.kisa}: %${Math.round(b.yuzde)}${b.n ? `, ${b.n} ölçüm` : ""}`), bid: b.id });
  const kay = {}; let kn = 0; for (const o of H.ib.olcum) if (o.did === did && Array.isArray(o.kayip)) { kn++; for (const k of o.kayip) kay[k] = (kay[k] || 0) + 1; }
  const kOran = (k) => (kn < 2 ? null : 1 - (kay[k] || 0) / kn); const kg = kis(kn / 5, 0.2, 1);
  let gun = 0, soru = 0, dogru = 0; for (let i = 0; i < 28; i++) if (H.kopru.dersDk(did, gunEkle(H.bugun, -i)) > 0) gun++;
  const pids = new Set((gruplar || {})[DERSLER[did].forma] || []); const an = nes(d.antrenman); for (const t in an) if (t <= H.bugun && gunFarki(H.bugun, t) <= 60) for (const s of an[t]) if (pids.has(s.pid) && Number(s.soru) > 0 && s.dogruluk != null) { soru += Number(s.soru); dogru += Number(s.soru) * (Number(s.dogruluk) > 1 ? Number(s.dogruluk) / 100 : Number(s.dogruluk)); }
  const kal = H.kalibre.l.filter((q) => q.did === did); const ideal = x.duzey === "HL" ? 14 : 10; const plan = (H.koc.dagitim.find((q) => q.id === did) || {}).plan || 180; const varMi = x.dkToplam > 0;
  const zihin = [oz("Süreklilik", varMi ? gun / ideal : null, 1, `Son 28 günün ${gun} gününde sahada; ideal ${ideal}`), oz("Kalıcılık", x.guven == null ? null : x.guven > 1 ? x.guven / 100 : x.guven, 0.8, x.guven == null ? "Konu haritası kurulunca görünür" : "Konu haritasındaki tekrar kayıtlarından"), oz("Dikkat", kOran("Dikkatsizlik"), kg, kn < 2 ? "Ölçüme kayıp nedeni yazınca görünür" : `${kn} ölçümün ${kay["Dikkatsizlik"] || 0} tanesinde dikkatsizlik`), oz("Süre yönetimi", kOran("Zaman yetmedi"), kg, kn < 2 ? "Ölçüme kayıp nedeni yazınca görünür" : `${kn} ölçümün ${kay["Zaman yetmedi"] || 0} tanesinde süre yetmedi`), oz("Öngörü", kal.length ? 1 - kis(kal.reduce((s, q) => s + Math.abs(q.fark), 0) / kal.length / 25, 0, 1) : null, kis(kal.length / 4, 0.2, 1), kal.length ? "Tahminin ile sonucun ne kadar yakın" : "Ölçümden önce tahminini yazınca görünür")];
  const fizik = [oz("Yük", varMi ? x.dk28 / (plan * 4) : null, 1, `Son dört haftada ${ond(x.dk28 / 60)} saat`), oz("Kapsama", x.kapsama == null ? null : x.kapsama > 1 ? x.kapsama / 100 : x.kapsama, 0.9, x.kapsama == null ? "Konu haritası kurulunca görünür" : "Müfredatın ne kadarına dokunuldu"), oz("Soru isabeti", soru >= 10 ? dogru / soru : null, kis(soru / 120, 0.2, 1), soru >= 10 ? `Son 60 günde ${soru} soru` : "Seansına soru sayısı yazınca görünür")];
  const hepsi = [...teknik, ...zihin, ...fizik].filter((q) => q.v != null); return { teknik, zihin, fizik, genel: hepsi.length ? Math.round((hepsi.reduce((s, q) => s + q.v, 0) / hepsi.length) * 5) : null, x };
}

/* ══ HAFTA PLANI ══ */
export function planAl(d, bas) { const y = yAl(d); const oz = y.plan[bas]; const sab = nes(d.haftalikPlan); const g = []; for (let i = 0; i < 7; i++) { const s = nes(sab[jsGun(i)]); const o = oz ? nes(oz[i]) : null; g.push({ S: o ? o.S || null : s.S || null, O: o ? o.O || null : s.O || null, E: o ? o.E || null : s.E || null }); } return { g, ozel: !!oz }; }
export const planYaz = (d, bas, g) => yYaz(d, { plan: { ...yAl(d).plan, [bas]: Object.fromEntries(g.map((x, i) => [i, { ...x }])) } });
export function sablonYap(d, bas) { const { g } = planAl(d, bas); const h = {}; g.forEach((x, i) => { h[jsGun(i)] = { S: x.S || "", O: x.O || "", E: x.E || "" }; }); const eski = nes(d.haftalikPlan); const y = {}; for (let k = 0; k < 7; k++) y[k] = { ...nes(eski[k]), ...h[k] }; return { ...d, haftalikPlan: y }; }
/* gerçekleşme: o gün o dersin dakikası bloklara sırayla dağıtılır; 45 dakika bloğu tamamlar */
export function gunDurum(H, d, gruplar, t, bloklar) { const kalan = {}; const pg = H.kopru.gun[t] ? nes(H.kopru.gun[t].ders) : {}; return BLOK.map((B) => { const pid = bloklar[B.id]; if (!pid) return { ...B, pid: null, dk: 0, durum: "bos" }; const did = pidDers(gruplar, pid); const key = did || pid; if (kalan[key] == null) kalan[key] = did ? H.kopru.dersDk(did, t) : pg[pid] || 0; const al = Math.min(B.dk, kalan[key]); kalan[key] -= al; return { ...B, pid, yapilan: al, durum: al >= 45 ? "tamam" : al > 0 ? "yarim" : t < H.bugun ? "kacti" : "bekliyor" }; }); }
/* öneri: koçun haftalık dağıtımı → bloklar. Aynı ders aynı gün iki kez gelmez, HL sabaha, çekirdek işleri akşama. */
/* doktrin (12) bu haftanın kalanını gerçekten değiştirir: realist blokların yarısını en zayıf derse verir, liberal altı dersi eşitler, inşacı her güne en az bir blok koyar ve uzun süredir dokunulmayanı öne alır */
export function planOner(H, d, gruplar, bas, dok = null) {
  dok = bas === haftaBasi(H.bugun) ? dok : null;
  const din = Number((d.ayarlar || {}).dinlenmeGunu); const dinIdx = isFinite(din) ? (din + 6) % 7 : 6; const { g: eski } = planAl(d, bas); const kalan = {}; for (const x of H.koc.dagitim) { kalan[x.id] = x.plan; if (bas === haftaBasi(H.bugun)) for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); if (t < H.bugun) kalan[x.id] -= H.kopru.dersDk(x.id, t); } }
  const cek = []; if (H.cek.eeAsama < 9 && dersPid(gruplar, "ee")) cek.push("ee"); const iaVar = H.odevler.some((o) => !o.bitti); if (iaVar && dersPid(gruplar, "ia")) cek.push("ia"); if (!H.cek.tokHarf && dersPid(gruplar, "tok")) cek.push("tok"); let ci = 0; const son = {}; const out = [];
  const hed = haftaHedef(H); const blokSay = kis(Math.round(hed / 90) + 2, 6, 18); let dolu = 0;
  const L = H.koc.dagitim, yapildi = (id) => { let n = 0; for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); if (t <= H.bugun) n += H.kopru.dersDk(id, t) || 0; } return n; }; const zayif = dok === "realist" && L.length ? [...L].sort((a, b) => b.plan - a.plan)[0].id : null; const eskiGun = {};
  if (dok === "realist") for (const x of L) kalan[x.id] = x.id === zayif ? hed * 0.5 - yapildi(x.id) + 400 : kalan[x.id] * 0.75;
  if (dok === "liberal") for (const x of L) kalan[x.id] = hed / Math.max(1, L.length) - yapildi(x.id);
  if (dok === "insaci") for (const x of L) { let n = 30; for (let i = 0; i < 30; i++) if ((H.kopru.dersDk(x.id, gunEkle(H.bugun, -i)) || 0) > 0) { n = i; break; } eskiGun[x.id] = n; kalan[x.id] = hed / Math.max(1, L.length) - yapildi(x.id) + Math.min(n, 10) * 12; } let zN = 0; for (let i = 0; i < 7; i++) if (gunEkle(bas, i) < H.bugun) for (const b of BLOK) if (eski[i][b.id] && pidDers(gruplar, eski[i][b.id]) === zayif) zN++;
  for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); if (t < H.bugun) { out.push(eski[i]); for (const b of BLOK) if (eski[i][b.id]) dolu++; continue; } const g = { S: null, O: null, E: null }; if (i === dinIdx) { out.push(g); continue; } const bugunku = new Set(); let kalanGun = 0; for (let q = i; q < 7; q++) if (q !== dinIdx) kalanGun++; const pay = dok === "insaci" ? Math.max(1, Math.round((blokSay - dolu) / kalanGun)) : Math.ceil((blokSay - dolu) / kalanGun); let bugunN = 0;
    for (const B of BLOK) { if (dolu >= blokSay || bugunN >= pay) break; bugunN++; if (B.id === "E" && cek.length && (i === 1 || i === 4 || i === 6)) { g.E = dersPid(gruplar, cek[ci++ % cek.length]); dolu++; continue; }
      let en = null, ep = -1e9; for (const x of H.koc.dagitim) { if (bugunku.has(x.id) && !(x.id === zayif && zN < Math.ceil(blokSay / 2) && g.S !== null && B.id !== "O")) continue; const pid = dersPid(gruplar, x.id); if (!pid) continue; const ara = son[x.id] == null ? 3 : i - son[x.id]; if (x.id === zayif && zN >= Math.ceil(blokSay / 2)) continue; const p = kalan[x.id] + Math.min(ara, 3) * (x.id === zayif ? 0 : 25) + (B.id === "S" && x.duzey === "HL" ? 20 : 0) + (ara === 1 && x.id !== zayif ? -18 : 0); if (p > ep) { ep = p; en = x; } }
      if (en) { g[B.id] = dersPid(gruplar, en.id); if (en.id === zayif) zN++; kalan[en.id] -= 90; son[en.id] = i; bugunku.add(en.id); dolu++; } } out.push(g); }
  return out;
}
export function planOzet(H, d, gruplar, g) { const s = {}; let n = 0; for (const x of g) for (const B of BLOK) if (x[B.id]) { n++; const k = pidDers(gruplar, x[B.id]) || x[B.id]; s[k] = (s[k] || 0) + 90; } return { blok: n, dk: n * 90, ders: H.koc.dagitim.map((x) => ({ id: x.id, ad: x.ad, plan: s[x.id] || 0, ideal: x.plan })), eksik: DERS_SIRA.filter((x) => !s[x]) }; }

/* ══ GELEN KUTUSU ══ kayıttan çıkan iletiler; her birinin sonunda verilecek gerçek bir karar var */
export function gelenKutusu(H, d, gruplar, sz) {
  const l = []; const ekle = (o) => l.push({ oncelik: 1, eylem: [], ...o }); const bu = haftaBasi(H.bugun); const hafta = Math.floor(H.kalanGun / 7);
  ekle({ id: "v82", tur: "yesil", kim: "Menajerin", konu: "Yeni masan hazır, hocam", govde: "Buradan yalnız çalışarak çıkılır: her dakika haftanın maçında gole, kariyerinde itibara döner. İyi haftalar geçirdikçe daha büyük kulüpler ve milli takımlar arar. Paketlerin, kartların ve bütün eski kayıtların yerinde.", oncelik: 10, eylem: [{ ad: "Haftayı kur", is: "plan" }] });
  const lm = d.devreBekleyen && ((d.sezon || {}).fikstur || []).find((f) => f.no === d.devreBekleyen.no && !f.oynandi); if (lm) ekle({ id: `lig-${lm.no}-${d.devreBekleyen.tarih}`, tur: "yesil", kim: "Deniz Karay", konu: d.devreBekleyen.tarih < H.bugun ? `${lm.rakip} maçı seni bekledi` : `${lm.rakip} maçı başlıyor`, govde: `Lig, ${lm.no}. hafta, ${lm.evSahibi ? "kendi sahandasın" : "deplasmandasın"}. İzlemek zorunda değilsin: ${d.devreBekleyen.tarih < H.bugun ? "bu akşamki" : "yarın akşamki"} maça kadar seni bekler, sonra kendi oynanır.`, oncelik: 8.6, eylem: [{ ad: "Maça çık", is: "eski:mac" }] });
  for (const t of H.takvim.geciken.slice(0, 3)) ekle({ id: `gec-${t.id}`, tur: "kirmizi", kim: "Koordinatör", konu: `${t.ad} gecikti`, govde: `Tarihi ${tarihKisa(t.tarih)} idi, ${-t.kalan} gün geçti. Bitirdiysen işaretle; bitmediyse bu haftaya bir blok aç ya da tarihi değiştir.`, oncelik: 9, eylem: [{ ad: "Takvimi aç", is: "ib:takvim" }, { ad: "Planı aç", is: "plan" }] });
  for (const t of H.takvim.acik.filter((x) => (x.tur === "teslim" || x.tur === "mock" || x.tur === "sinav") && x.kalan <= 14).slice(0, 3)) ekle({ id: `yak-${t.id}-${t.kalan <= 3 ? "3" : t.kalan <= 7 ? "7" : "14"}`, tur: t.kalan <= 3 ? "kirmizi" : "sari", kim: "Takvim", konu: `${t.ad}: ${t.kalan === 0 ? "bugün" : `${t.kalan} gün kaldı`}`, govde: `${tarihKisa(t.tarih)} tarihli${t.tahmini ? " (tahminî tarih)" : ""}. Plana en az ${t.kalan <= 7 ? "iki" : "bir"} blok koymak son geceyi kurtarır.`, oncelik: 8 - t.kalan / 7, did: t.did, eylem: [t.did ? { ad: "Bu haftaya blok ekle", is: "blok", did: t.did } : null, { ad: "Planı aç", is: "plan" }].filter(Boolean) });
  const gecen = sz && [...sz.haftalar].reverse().find((h) => h.mac && h.mac.durum === "gecti"); if (gecen && gunFarki(H.bugun, gecen.mac.bit) <= 5 && !gecen.mac.tatil) { const m = gecen.mac; ekle({ id: `mac-${m.bas}`, tur: m.sonuc === "G" ? "yesil" : "beyaz", kim: "Yardımcı antrenör", konu: `${m.rakip.ad} maçı ${m.biz}–${m.onlar} bitti`, govde: `${ond(m.dk / 60)} saat çalıştın, hedefin ${m.hedef / 60} saatti. ${m.sonuc === "G" ? "Kazandık." : m.sonuc === "B" ? "Berabere kaldık." : "Kaybettik; bir hafta sezonu bitirmez."} ${m.onlar ? "Yediğimiz goller: " + m.olay.filter((o) => o.taraf === "onlar").map((o) => o.ad.toLocaleLowerCase("tr")).join(", ") + "." : "Kalemizi gole kapattık."}`, oncelik: 6, eylem: [{ ad: "Maç raporu", is: "sezon", h: m.bas }, { ad: "Bu haftayı planla", is: "plan" }] }); }
  for (const x of H.koc.ihmal.slice(0, 2)) ekle({ id: `ihm-${x.id}-${bu}`, tur: "sari", kim: DERSLER[x.id].kisa, konu: "Yedek kulübesinde kaldım", govde: `Son yedi günde ${Math.round(x.gercek)} dakika, payıma düşen ${ond(x.plan / 60)} saat. ${((n) => n.charAt(0).toLocaleUpperCase("tr") + n.slice(1))(x.neden.join(", "))}. Bu haftaya bir blok yeter.`, oncelik: 5, did: x.id, eylem: [{ ad: "Blok ekle", is: "blok", did: x.id }, { ad: "Çalıştığımı yaz", is: "elle", did: x.id }] });
  const olcumsuz = H.dersler.filter((x) => x.kaynak !== "olcum"); if (olcumsuz.length) ekle({ id: `olc-yok-${olcumsuz.map((x) => x.id).join("")}`, tur: "beyaz", kim: "Gözlem ekibi", konu: olcumsuz.length === 6 ? "Kadroyu hiç izlemedik" : `${olcumsuz.map((x) => x.kisa).join(", ")} için rapor yok`, govde: `Ölçümü olmayan derste tribün boş kalır, simülatör de geniş aralıkla tahmin eder. Okuldan aldığın son sınavı ya da öğretmeninin tahmin notunu girmen yeter.`, oncelik: olcumsuz.length === 6 ? 7 : 3.5, did: olcumsuz[0].id, eylem: [{ ad: "Ölçüm gir", is: "olcum", did: olcumsuz[0].id }] });
  for (const x of H.dersler) { const s = H.ib.olcum.filter((o) => o.did === x.id).slice(-1)[0]; if (s && gunFarki(H.bugun, s.tarih) > 42) { ekle({ id: `esk-${x.id}-${s.tarih}`, tur: "beyaz", kim: "Gözlem ekibi", konu: `${x.kisa} raporu eskidi`, govde: `Son ölçüm ${gunFarki(H.bugun, s.tarih)} gün önceydi. Bugünkü not tahmini o güne dayanıyor.`, oncelik: 3, did: x.id, eylem: [{ ad: "Ölçüm gir", is: "olcum", did: x.id }] }); break; } }
  const u = H.koc.ucuz.find((q) => q.kalan < 6); if (u) ekle({ id: `ucuz-${u.id}-${u.hedefNot}`, tur: "yesil", kim: "Analiz odası", konu: `${u.ad}: ${u.hedefNot} için ${Math.max(1, Math.round(u.kalan))} puan`, govde: `En yakın sınır burada. ${u.bilesen ? `En çok kazandıracak yer: ${u.bilesen}.` : ""} Aynı saat burada daha hızlı nota döner.`, oncelik: 4.5, did: u.id, eylem: [{ ad: "Simülatörde dene", is: "sim" }, { ad: "Blok ekle", is: "blok", did: u.id }] });
  const rs = H.koc.risk[0]; if (rs) ekle({ id: `risk-${rs.id}-${rs.notTam}`, tur: "sari", kim: "Analiz odası", konu: `${rs.ad}: ${rs.notTam} sınırda`, govde: `Alt sınırın yalnız ${String(Math.max(0.5, Math.round(rs.pay * 10) / 10)).replace(".", ",")} puan üstündesin. Sınırlar her oturumda 1–3 puan oynar.`, oncelik: 4, did: rs.id, eylem: [{ ad: "Dersi aç", is: "kadro", did: rs.id }] });
  if (H.kalibre.l.length >= 3 && H.kalibre.yon === "yuksek") ekle({ id: `kal-${H.kalibre.l.length}`, tur: "beyaz", kim: "Psikolog", konu: "Tahminlerin sonuçtan yüksek", govde: `Ortalama ${Math.round(-H.kalibre.ort)} puan fazla bekliyorsun. Bitti dediğin konuya bir kez daha bakmak iyi olur.`, oncelik: 2.5, eylem: [{ ad: "Ölçümleri aç", is: "ib:olcum" }] });
  if (H.zihin.isaret === "yuk") ekle({ id: `yuk-${bu}`, tur: "sari", kim: "Kondisyoner", konu: "Kadro yoruldu", govde: `Son yedi gün, önceki haftaların ${ond(H.zihin.yukOran)} katı. Dinlenme günü maça zarar vermez, kurallarda yazıyor.`, oncelik: 5.5, eylem: [{ ad: "Planı hafiflet", is: "plan" }] });
  if (H.zihin.isaret === "uyku") ekle({ id: `uyku-${bu}`, tur: "sari", kim: "Kondisyoner", konu: `Uyku ortalaması ${ond(H.zihin.uOrt)} saat`, govde: "Öğrendiğin şey uykuda yerleşir. Akşam bloğunu kısaltıp yatış saatini korumak bu hafta daha kârlı.", oncelik: 5.5, eylem: [{ ad: "Uyku kaydı", is: "eski:uyku" }] });
  if (!H.ib.sinav.some((s) => s.did === "fr") && !H.ib.dersler.fr.muaf.p1) ekle({ id: "fr-tarih", tur: "beyaz", kim: "Koordinatör", konu: "Fransızca sınav tarihi eksik", govde: "Takvimde Fransızca için kâğıt tarihi yok; öteki tarihler de tahminî. Okuldan öğrenince tek seferde düzelt.", oncelik: 2, eylem: [{ ad: "Takvimi aç", is: "ib:takvim" }] });
  if (!yAl(d).mektup) ekle({ id: "mektup", tur: "beyaz", kim: "Sen", konu: "Kasım'daki sana bir mektup", govde: `Bugün yazarsın, zarfı kapanır, ${tarihKisa(H.ib.oturum.ilkSinav)} sabahı açılır. ${hafta} hafta sonra nerede olmak istediğini şimdi anlat.`, oncelik: 1.5, eylem: [{ ad: "Mektubu yaz", is: "mektup" }] });
  if (!l.length) ekle({ id: `sakin-${H.bugun}`, tur: "yesil", kim: "Yardımcı antrenör", konu: "Bugün bekleyen karar yok", govde: "Plan yerinde, tarihler yakın değil. Sıradaki bloğa çıkman yeter." });
  const ok = yAl(d).okundu; return l.sort((a, b) => b.oncelik - a.oncelik).map((x) => ({ ...x, okundu: !!ok[x.id] }));
}

/* ══ BUGÜN ══ */
export function gunOzet(H, d, gruplar, simdiDk) { const bas = haftaBasi(H.bugun); const i = gunNo(H.bugun); const { g } = planAl(d, bas); const bl = gunDurum(H, d, gruplar, H.bugun, g[i]); const s = simdiDk / 60; const dolu = bl.filter((b) => b.pid); const sira = dolu.find((b) => b.durum !== "tamam" && b.bit > s) || dolu.find((b) => b.durum !== "tamam") || null; const simdiki = dolu.find((b) => s >= b.bas && s < b.bit) || null;
  return { gun: i, bloklar: bl, sira, simdiki, biten: dolu.filter((b) => b.durum === "tamam").length, toplam: dolu.length, dk: H.kopru.toplamGun(H.bugun) }; }
export { gunEkle, gunFarki, haftaBasi, tarihKisa, gunNo, jsGun };
