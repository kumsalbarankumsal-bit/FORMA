/* EVREN VERİSİ · kayıttaki gerçek çalışmayı dünyadaki eşyaların diline çevirir. Saf hesap; hiçbir şey yazmaz.
   Stat sezonun toplam saatiyle, dersler ölçülen notla, konular güvenle dolar. */
import { kureVeri } from "./kureVeri.js";
import { DERSLER, DERS_SIRA } from "../ib/veri.js";
import { DR, BLOK, kis, planAl, gunDurum, haftaBasi, gunEkle, gunNo, gunFarki, haftaHedef, pidDers, tribun, tarihKisa } from "./beyin.js";
import { SEHIRLER, rotaKur, sehirAl, pazartesi, EV } from "./icerik/sehirler.js";

const nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {});
export const FORMA_KOD = { tr: "TÜR", bio: "BİY", mat: "MAT", en: "İNG", fr: "FRA", gp: "SİY" };
export const FORMA_AD = { tr: "Türkçe", bio: "Biyoloji", mat: "Matematik", en: "İngilizce", fr: "Fransızca", gp: "Siyaset" };
export const FORMA_NO = { tr: 8, bio: 7, mat: 9, en: 6, fr: 3, gp: 11 };
export const FORMA_DESEN = { tr: "duz", bio: "zikzak", mat: "cubuk", en: "kusak", fr: "enine", gp: "yari" };
export const DIGER_RENK = "#8f97a8";

/* ── bu sürümün kaydı: d.y81 ── tur bir kez kurulur ve değişmez; defter, gardırop ve izlenenler kullanıcının malıdır */
export function y81Al(d) { const y = nes(d && d.y81); return { tur: y.tur && Array.isArray(y.tur.liste) ? y.tur : null, not: nes(y.not), gardrop: nes(y.gardrop), izlenen: nes(y.izlenen), acilis: y.acilis || 0, acilis2: y.acilis2 || 0, ipucu: nes(y.ipucu), sehir: nes(y.sehir) }; }
export const y81Yaz = (d, ek) => ({ ...d, y81: { ...nes(d.y81), ...ek } });

/* ── deplasman turu ── ilk açılışta kurulur; hafta sonuysa ilk düdük pazartesi */
export function turKur(bugun, ilkSinav) { const bas = gunNo(bugun) >= 5 ? pazartesi(bugun, 1) : haftaBasi(bugun); const son = pazartesi(ilkSinav) > bas ? pazartesi(ilkSinav) : gunEkle(bas, 7); const r = rotaKur(bas, son); return { bas: r.bas, son, liste: r.liste }; }
export function haftaSehir(tur, bas, ilkSinav) {
  if (!tur) return null; const ev = pazartesi(ilkSinav || tur.son); if (bas >= ev) { const k = Math.round(gunFarki(bas, ev) / 7) - 3; if (k < 0) return { ...EV, i: -1, ev: true }; /* sınavlardan sonra yolculuk sürer */ return { ...SEHIRLER[(k * 7 + 3) % SEHIRLER.length], i: tur.liste.length + k }; } const i = Math.round(gunFarki(bas, tur.bas) / 7); if (i < 0) return null;
  let id = tur.liste[i]; if (!id) { const bos = SEHIRLER.filter((s) => !tur.liste.includes(s.id)); id = (bos.length ? bos : SEHIRLER)[Math.max(0, i - tur.liste.length) % (bos.length || SEHIRLER.length)].id; } const s = sehirAl(id); return s ? { ...s, i } : null;
}
/* yıl dönümü gerçekten o haftaya düşüyorsa gün adıyla söylenir */
export function yildonumu(s, bas) { if (!s || !s.gun) return null; for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); if (+t.slice(5, 7) === s.gun[0] && +t.slice(8, 10) === s.gun[1]) return { t, yas: +t.slice(0, 4) - s.yil }; } return null; }

/* ── sezonun ölçüsü ── */
export function sezonOlcu(H, sz) { const bas = sz.haftalar.length ? sz.haftalar[0].bas : haftaBasi(H.bugun); const son = haftaBasi(H.ib.oturum.sonSinav || H.ib.oturum.ilkSinav); const hafta = Math.max(1, Math.round(gunFarki(son, bas) / 7) + 1); const hedef = haftaHedef(H) * hafta; let dk = 0; for (const t in H.kopru.gun) if (t >= bas && t <= H.bugun) dk += H.kopru.toplamGun(t); return { bas, son, hafta, hedef, dk, oran: kis(dk / hedef, 0, 1) }; }

export const EK_ETIKET = { tok: ["TOK", "#3f6fb5"], ee: ["EE", "#7a4fb0"], ia: ["IA", "#2c8a86"], cas: ["CAS", "#c96a2b"], deneme: ["DNM", "#8a2c3c"] };
const renkB = (d, gruplar, pid) => { const k = pidDers(gruplar, pid); return k ? DR[k] : EK_ETIKET[pid] ? EK_ETIKET[pid][1] : DIGER_RENK; };
export function planRenk(H, d, gruplar, bas) { const { g } = planAl(d, bas); return { plan: g.map((x) => BLOK.map((B) => (x[B.id] ? renkB(d, gruplar, x[B.id]) : null))), durum: g.map((x, i) => gunDurum(H, d, gruplar, gunEkle(bas, i), x).map((q) => (q.durum === "tamam" ? "tamam" : q.durum === "kacti" ? "kacti" : ""))) }; }

/* günlük ders dakikaları: atkının sıraları */
export function atkiGun(H, bas, son) { const l = []; for (let t = bas; t <= son; t = gunEkle(t, 1)) { const q = H.kopru.gun[t]; const r = []; if (q) { let s = 0; for (const did of DERS_SIRA) { const v = Math.round((q.ders && q.ders[did]) || 0); if (v > 0) { r.push([DR[did], v]); s += v; } } const top = Math.round(H.kopru.toplamGun(t)); if (top - s > 4) r.push([DIGER_RENK, top - s]); } l.push(r); } return l; }

/* konular: her ders beş raf gözü */
export function konuRaf(kh) { return DERS_SIRA.map((did) => { const D = ((kh && kh.dersler) || []).find((x) => (x.m && x.m.pid) === DERSLER[did].kh); const u = D ? D.uniteler.filter((q) => q.oz.alt) : []; const g = (q) => (q.oz.r[1] + 2 * q.oz.r[2] + 3 * q.oz.r[3]) / (q.oz.alt * 3); const r = [0, 0, 0, 0, 0]; if (!u.length) return r; for (let k = 0; k < 5; k++) { const a = Math.floor((k * u.length) / 5), b = Math.max(a + 1, Math.floor(((k + 1) * u.length) / 5)); const dl = u.slice(a, b); r[k] = dl.reduce((s, q) => s + g(q), 0) / dl.length; } return r.map((q) => Math.round(q * 100) / 100); }); }

/* gazetenin manşeti: sahadaki en taze haber */
export function manset(H, sz, kutu, gun) { const t = new Date(H.bugun + "T12:00:00"); const tarih = t.toLocaleDateString("tr-TR", { day: "numeric", month: "long", year: "numeric", weekday: "long" }).toLocaleUpperCase("tr"); const m = sz.bu && sz.bu.mac; const gec = [...sz.haftalar].reverse().find((h) => h.mac && h.mac.durum === "gecti" && !h.mac.tatil); const k = (kutu || []).find((q) => !q.okundu); let baslik, skor = m && !m.tatil ? `${m.biz}–${m.onlar}` : "ARA", renk = m && !m.tatil ? m.rakip.renk : "#1d4fa0";
  if (gunNo(H.bugun) <= 1 && gec) { baslik = gec.mac.sonuc === "G" ? `${gec.mac.rakip.ad} yenildi` : gec.mac.sonuc === "B" ? `${gec.mac.rakip.ad} ile denge bozulmadı` : `${gec.mac.rakip.ad} bu hafta öndeydi`; skor = `${gec.mac.biz}–${gec.mac.onlar}`; renk = gec.mac.rakip.renk; } else if (gun && gun.dk >= 180) baslik = `Bugün ${Math.round(gun.dk)} dakika çalışıldı`; else if (k) baslik = k.konu; else baslik = m && m.biz > m.onlar ? "Maç elimizde" : "Sıra sende"; return { tarih, baslik, skor, renk }; }

/* bütün oda tek nesnede */
export function evrenVeri({ H, sz, d, kutu, gun, gruplar, kh, renk, bas: bakBas }) {
  const y = y81Al(d); const bu = haftaBasi(H.bugun); const bas = bakBas || bu; const ilk = H.ib.oturum.ilkSinav; const tur = y.tur || turKur(H.bugun, ilk); const ol = sezonOlcu(H, sz); const { plan, durum } = planRenk(H, d, gruplar, bas); const tr = tribun(H);
  const ti = Math.round(gunFarki(bu, tur.bas) / 7); const cek = H.cek && H.cek.puan ? H.cek.puan : 0; const top = H.dersler.reduce((s, x) => s + (x.notTam || 0), 0) + cek;
  const sh = haftaSehir(tur, bas, ilk) || haftaSehir(tur, tur.bas, ilk), oncekiS = haftaSehir(tur, gunEkle(bas, -7), ilk); const kure = kureVeri({ kh, dersRenk: DERS_SIRA.map((q) => DR[q]), renk, sehir: sh, onceki: oncekiS });
  return { kure, y, turK: tur, olcu: ol, bakBas: bas, sehir: haftaSehir(tur, bas, ilk) || haftaSehir(tur, tur.bas, ilk), hazirlik: bas < tur.bas,
    v: { renk, dersRenk: DERS_SIRA.map((q) => DR[q]), kalanGun: Math.max(0, H.kalanGun), hafta: Math.max(0, ti), ilerleme: Math.max(0.015, ol.oran),
      kadro: H.dersler.map((x) => ({ ad: FORMA_AD[x.id], kod: FORMA_KOD[x.id], no: FORMA_NO[x.id], desen: FORMA_DESEN[x.id], iki: x.id === "mat" ? "#10182c" : "#ffffff", dolu: x.not == null ? 0.14 : Math.round(kis(x.not / 7, 0.12, 1) * 50) / 50, ter: Math.round(kis((x.dk7 || 0) / 360, 0, 1) * 10) / 10 })),
      tur: tur.liste.map((id) => sehirAl(id)).filter(Boolean).map((s) => ({ id: s.id, yer: s.yer, renk: s.renk, tip: s.tip || 0 })), kilim: { toplam: top, cek, ders: H.dersler.map((x) => ({ renk: DR[x.id], not: x.notTam || 0 })) }, plan, planDurum: durum,
      atki: { gun: atkiGun(H, ol.bas, H.bugun), top: Math.max(60, gunFarki(gunEkle(ol.son, 6), ol.bas)) }, manset: manset(H, sz, kutu, gun), konu: konuRaf(kh), kupa: kis(sz.tablo.G, 0, 9) }, doluluk: tr.map((q) => Math.round(q.oran * 100) / 100), tribun: tr };
}
export { tarihKisa };
