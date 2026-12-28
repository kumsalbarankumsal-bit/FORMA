/* KARİYER PAZARI · iyi hocalık yapanın telefonu çalar. Tribünde her zaman birkaç gözlemci oturur: yakın bir kulüp, bir basamak yukarısı, bir hayal ve bir millî takım.
   Her biri seni gerçek çalışman boyunca izler; süresi dolunca kararını verir ve arar. Uygulamada geçirilen süre hiçbir gözlemciyi ilerletmez, uyku saatindeki çalışma da sayılmaz.
   Hangi kulübün gelebileceğini iki şey belirler: itibar (bütün geçmişin) ve hoca karnesi (son on dört günün). Hesap saf ve tohumludur; durum d.y83.pazar'da durur. */
import { tohumla, gunEkle } from "./turnuva.js";
import { y83Al, y83Yaz, bugunKatar } from "./rota.js";
import { y82Al, y82Yaz, buyukKat } from "./kariyerVeri.js";
import { ULKE, ulkeAl } from "./icerik/ulkeler.js";
import { kulupYer } from "./icerik/kulupYer.js";
import { DERS_SIRA } from "../ib/veri.js";
const nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {}), dizi = (x) => (Array.isArray(x) ? x : []), kis = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), on = (n) => Math.max(10, Math.round(n / 10) * 10);
export const TEKLIF_GUN = 14, RED_GUN = 42, GECTI_GUN = 21, KULUP_EN = 3, MILLI_EN = 2;
/* [en az, en çok] dakika: gözlemcinin karar vermek için izlediği gerçek çalışma */
export const SURE = { yakin: [240, 330], basamak: [480, 660], hayal: [900, 1200], milli: [420, 660] };
export const TUR_AD = { yakin: "Yakın", basamak: "Bir basamak yukarısı", hayal: "Hayal", milli: "Millî takım" };

/* ══ KAYIT ══ */
export function pazarAl(d) { const p = nes(y83Al(d).pazar); return { bas: p.bas || null, n: Number(p.n) || 0, izle: dizi(p.izle).filter((q) => q && q.ad && q.gerek > 0), teklif: dizi(p.teklif).filter((q) => q && q.ad), gecmis: dizi(p.gecmis), hayal: p.hayal || null, milliler: dizi(p.milliler), yurt: p.yurt || null, kurye: p.kurye || null, gecis: Number(p.gecis) || 0, dosya: nes(p.dosya) }; }
export const pazarYaz = (d, ek) => y83Yaz(d, { pazar: { ...nes(y83Al(d).pazar), ...ek } });

const gunDk = (d, t, uykuda) => ((d.antrenman || {})[t] || []).reduce((n, s) => n + (s && Number(s.dakika) > 0 && !(uykuda && uykuda(s, t)) ? Number(s.dakika) : 0), 0);
/* gözlemci geldiğinden beri kaç dakika: geldiği günün önceki çalışması düşülür; telgraf vagonu dörtte bir hız katar */
export function izlenenDk(d, q, bugun, uykuda) { let n = 0; for (let t = q.t, i = 0; t <= bugun && i < 400; t = gunEkle(t, 1), i++) n += gunDk(d, t, uykuda); return Math.max(0, n - (q.dk0 || 0)) + Math.max(0, y83Al(d).telDk - (q.tel0 || 0)); }

/* ══ HOCA KARNESİ ══ son on dört gün, beş not, her biri yirmi üzerinden. Bugün henüz çalışılmadıysa pencere dünden başlar: sabah kimsenin notu düşmez */
export function hocaKarnesi({ d, H, hedefDk = 1200, bugun, uykuda }) {
  const din = Number((d.ayarlar || {}).dinlenmeGunu), bas = gunDk(d, bugun, uykuda) > 0 ? 0 : 1; const g = Array.from({ length: 14 }, (_, i) => gunEkle(bugun, -(i + bas))); let gun = 0, dk = 0, uzun = 0, acik = 0; const ds = new Set();
  for (const t of g) { const n = gunDk(d, t, uykuda); dk += n; const dinlen = new Date(t + "T12:00:00Z").getUTCDay() === din; if (n >= 25) gun++; if (!dinlen) acik++; for (const s of (d.antrenman || {})[t] || []) if (s && Number(s.dakika) >= 40 && !(uykuda && uykuda(s, t))) uzun += Number(s.dakika); for (const id of DERS_SIRA) if ((H.kopru.dersDk(id, t) || 0) >= 20) ds.add(id); }
  const ol = H.ib.olcum.filter((o) => o.max > 0 && o.tarih >= gunEkle(bugun, -120)).sort((a, b) => (a.tarih < b.tarih ? 1 : -1)).slice(0, 6), ort = ol.length ? ol.reduce((a, o) => a + o.puan / o.max, 0) / ol.length : null;
  const P = (x) => Math.round(kis(x) * 20); const gHedef = Math.max(1, acik - 1), dersSay = DERS_SIRA.length, saat = (n) => (Math.round((n / 60) * 10) / 10).toLocaleString("tr-TR"); const eksikGun = Math.max(0, gHedef - gun);
  const kalem = [
    { id: "devam", ad: "Devamlılık", puan: P(gun / gHedef), soz: `Son on dört günün ${gun} gününde masadaydın.`, yol: eksikGun ? "Bugün yirmi beş dakika bir gün daha sayılır." : "Bundan iyisi yok." },
    { id: "hedef", ad: "Hedef", puan: P(dk / Math.max(60, hedefDk * 2)), soz: `İki haftada ${saat(dk)} saat, hedefin ${saat(hedefDk * 2)} saatti.`, yol: dk >= hedefDk * 2 ? "Hedefinin üstündesin." : "Her saat bu notu yükseltir." },
    { id: "denge", ad: "Denge", puan: P(ds.size / dersSay), soz: `${dersSay} dersin ${ds.size} tanesine uğradın.`, yol: ds.size >= dersSay ? "Hiçbir dersi unutmadın." : "Uğramadığın bir derse yirmi dakika yeter." },
    { id: "odak", ad: "Odak", puan: P(uzun / Math.max(60, hedefDk * 1.4)), soz: uzun ? `Kırk dakikayı geçen çalışmalarla ${saat(uzun)} saat topladın.` : "Kırk dakikayı geçen çalışma yok.", yol: uzun >= hedefDk * 1.4 ? "Dalıp gidebiliyorsun." : "Kırk dakikayı geçen her çalışma bu notu yükseltir." },
    { id: "sonuc", ad: "Sonuç", puan: ort == null ? 8 : P((ort - 0.35) / 0.5), soz: ort == null ? "Son dört ayda girilmiş bir sınav sonucu yok." : `Son ${ol.length} sonucunun ortalaması yüzde ${Math.round(ort * 100)}.`, yol: ort == null ? "Bir deneme sonucu gir, not gerçek olsun." : "Yeni bir sonuç bu notu günceller." },
  ];
  return { puan: kalem.reduce((a, k) => a + k.puan, 0), kalem, gun, dk, ders: ds.size };
}
export const karneAd = (p) => (p >= 85 ? "Herkesin istediği hoca" : p >= 68 ? "Formda" : p >= 48 ? "Yolunda" : p >= 28 ? "Toparlanıyor" : "Sessiz dönem");

/* ══ ERİŞİM ══ hangi güçteki takım seni arayabilir. İtibar yavaş yükselir ve hiç düşmez; karne hızlıdır, iki haftada değişir */
export const erisim = (itibar, karne, tuttu = 0) => 50 + itibar * 0.42 + karne * 0.07 + Math.min(5, tuttu * 1.25);
export const milliErisim = (itibar, karne, tuttu = 0) => 42 + itibar * 0.55 + karne * 0.06 + Math.min(4, tuttu);
/* hayal kulübü en çok bu kadar yukarıdan gelir; kimse itibarının sekiz puan üstüne çıkamaz */ const HAYAL_UST = 8, YAN = 0.035;
/* hayalindeki kulüp için gereken itibar ve yaklaşık çalışma saati: itibarın çalışma payı eğrisinden, maç ve sonuç payı saatle birlikte yavaşça artar diye */
export function hayalYolu({ ad, havuz, K, karne, tuttu = 0 }) { const q = havuz.find((k) => k.ad === ad); if (!q) return null; const it = K.un.puan, simdi = erisim(it, karne.puan, tuttu) + HAYAL_UST; const gerek = kis((q.guc - HAYAL_UST - 50 - karne.puan * 0.07 - Math.min(5, tuttu * 1.25)) / 0.42, 0, 100); if (simdi >= q.guc) return { ...q, gerek, oran: 1, saat: 0, hazir: 1 }; const s0 = K.toplamDk / 60, pay = (s) => 62 * (1 - Math.exp(-s / 420)), yan = Math.max(0, it - pay(s0)); let saat = null; for (let s = 5; s <= 2400; s += 5) if (pay(s0 + s) + Math.min(44, yan + YAN * s) >= gerek) { saat = s; break; } return { ...q, gerek: Math.round(gerek * 10) / 10, oran: kis(it / Math.max(1, gerek)), saat, hazir: 0 }; }

/* ══ GÖZLEMCİ BUL ══ */
function kulupBul({ tur, havuz, su, eris, haric, ulkeler, tohum, hayal }) {
  const B = tur === "yakin" ? [su.guc + 0.6, Math.min(su.guc + 5, eris)] : tur === "basamak" ? [Math.max(su.guc + 1.5, eris - 1), eris + 3.5] : [Math.max(su.guc + 1.5, eris + 3), eris + HAYAL_UST];
  if (tur === "hayal" && hayal) { const h = havuz.find((q) => q.ad === hayal); if (h && !haric.has(h.ad) && h.guc <= B[1] && h.guc > su.guc) return h; }
  const r = tohumla(tohum); let l = havuz.filter((q) => !haric.has(q.ad) && q.guc >= B[0] && q.guc <= B[1]); /* kulübün zaten itibarının üstündeyse: aynı ayarda, başka ülkeden bir macera */ if (!l.length) l = havuz.filter((q) => !haric.has(q.ad) && q.guc >= su.guc - 3 && q.guc <= Math.max(su.guc + 0.6, eris + HAYAL_UST) && q.ulke !== su.ulke); if (!l.length) return null;
  return l.map((q) => [r() + (q.ulke === su.ulke ? 0.35 : 0) + (ulkeler.has(q.ulke) ? 0.6 : 0), q]).sort((a, b) => a[0] - b[0])[0][1];
}
function milliBul({ eris, simdi, haric, tohum }) { const r = tohumla(tohum), taban = simdi ? simdi.guc + 1 : 0; let l = ULKE.filter((q) => !haric.has(q.ad) && q.guc <= eris && q.guc >= Math.max(taban, eris - 11)); if (!l.length && simdi) l = ULKE.filter((q) => !haric.has(q.ad) && Math.abs(q.guc - simdi.guc) <= 3 && q.ad !== simdi.ad && q.kita !== simdi.kita); if (!l.length) return null; return l[Math.floor(r() * l.length)]; }

/* yeni gözlemciler: boş koltuklar dolar. Açık teklif çoksa kimse sıraya girmez */
function doldur({ d, p, K, havuz, bugun, uykuda, karne }) {
  const y = y82Al(d), tut = y.gecmis.filter((s) => s.sonuc === "tuttu").length, it = K.un.puan; const ad = nes(d.kulup).ad, su = havuz.find((q) => q.ad === ad) || { ad, guc: 56, ulke: "tr" }; const eris = erisim(it, karne.puan, tut), mE = milliErisim(it, karne.puan, tut);
  const soguk = new Set(p.gecmis.filter((g) => (g.sonuc === "red" && g.t > gunEkle(bugun, -RED_GUN)) || (g.sonuc !== "red" && g.sonuc !== "kabul" && g.t > gunEkle(bugun, -GECTI_GUN))).map((g) => g.ad)); const izle = [...p.izle]; let n = p.n; const kS = p.teklif.filter((q) => q.tur === "kulup").length, mS = p.teklif.filter((q) => q.tur === "milli").length; const dk0 = gunDk(d, bugun, uykuda), tel0 = y83Al(d).telDk; const kat = Math.min(1, 0.55 + 0.15 * p.gecis) * (karne.puan >= 68 ? 0.88 : 1);
  const koy = (tur, q, t) => { n++; const r = tohumla(`sure|${n}|${q.ad}`), [a, b] = SURE[tur]; izle.push({ id: `iz${n}`, tur: t, sinif: tur, ad: q.ad, t: bugun, dk0, tel0, gerek: on((a + (b - a) * r()) * kat) }); };
  const haric = () => new Set([ad, ...soguk, ...izle.map((q) => q.ad), ...p.teklif.map((q) => q.ad)]), ulk = () => new Set([...izle, ...p.teklif].map((q) => (havuz.find((k) => k.ad === q.ad) || {}).ulke));
  for (const tur of ["yakin", "basamak", "hayal"]) if (!izle.some((q) => q.sinif === tur) && (kS < KULUP_EN || tur === "hayal")) { const q = kulupBul({ tur, havuz, su, eris, haric: haric(), ulkeler: ulk(), tohum: `pazar|${n}|${tur}|${ad}`, hayal: p.hayal }); if (q) koy(tur, q, "kulup"); }
  if (!izle.some((q) => q.sinif === "milli") && mS < MILLI_EN) { const sm = y.milli ? ulkeAl(y.milli.takim) || { ad: y.milli.takim, guc: 60 } : null; const h = haric(); if (sm) h.add(sm.ad); const q = milliBul({ eris: mE, simdi: sm, haric: h, tohum: `milli|${n}|${ad}` }); if (q) koy("milli", q, "milli"); }
  return { izle, n };
}
const teklifKur = (tur, ad, bugun, ek = {}) => ({ id: `${tur}|${ad}|${bugun}`, tur, ad, t: bugun, son: gunEkle(bugun, TEKLIF_GUN), hal: "yeni", ...ek });

/* ══ İŞLE ══ her kayıttan sonra bakılır; değişecek bir şey yoksa null. İlk açılışta birikmiş telefonlar çalar: geçmişteki çalışma zaten izlenmişti */
export function pazarIsle({ d, K, H, havuz, bugun, uykuda, hedefDk }) {
  if (!K || !H || !havuz.length || !nes(d.kulup).ad) return null; const p = pazarAl(d), karne = hocaKarnesi({ d, H, hedefDk, bugun, uykuda }); const yeni = { arayan: [], giden: [] }; let deg = false; const y = y82Al(d), kAd = d.kulup.ad;
  if (!p.bas) { p.bas = bugun; deg = true; const tut = y.gecmis.filter((s) => s.sonuc === "tuttu").length, su = havuz.find((q) => q.ad === kAd) || { ad: kAd, guc: 56, ulke: "tr" }, eris = erisim(K.un.puan, karne.puan, tut);
    /* hiç çalışması olmayan yeni hocayı kimse aramaz, önce tribün dolar */
    if (K.toplamDk >= 300) { const h = new Set([kAd]), u = new Set(); for (const [i, tur] of ["yakin", "yakin", "basamak"].entries()) { const q = kulupBul({ tur, havuz, su, eris, haric: h, ulkeler: u, tohum: `ilk|${i}|${kAd}`, hayal: null }); if (q) { h.add(q.ad); u.add(q.ulke); if (i < 2 || K.toplamDk >= 3000) p.teklif.push(teklifKur("kulup", q.ad, bugun, { ilk: 1 })); } } const sm = y.milli ? ulkeAl(y.milli.takim) : null, m = milliBul({ eris: milliErisim(K.un.puan, karne.puan, tut), simdi: sm, haric: new Set(sm ? [sm.ad] : []), tohum: `ilkmilli|${kAd}` }); if (m) p.teklif.push(teklifKur("milli", m.ad, bugun, { ilk: 1 })); yeni.arayan.push(...p.teklif); } }
  /* itibarı kırkı geçen hocayı kendi ülkesi de arar; bu davet beklemez, kapanmaz */
  if (K.un.milli && !p.yurt && !(y.milli && y.milli.takim === "Türkiye")) { p.yurt = bugun; deg = true; if (!p.teklif.some((q) => q.ad === "Türkiye")) { const t = teklifKur("milli", "Türkiye", bugun, { son: null }); p.teklif = [...p.teklif, t]; yeni.arayan.push(t); } p.izle = p.izle.filter((q) => q.ad !== "Türkiye"); }
  /* süresi geçen teklif geri çekilir; kulüp değiştiyse ya da takım büyüdüyse küçük kalan gözlemci kalkar */
  const gec = p.teklif.filter((q) => (q.son && q.son < bugun) || q.ad === kAd || (y.milli && q.ad === y.milli.takim)); if (gec.length) { deg = true; p.teklif = p.teklif.filter((q) => !gec.includes(q)); p.gecmis = [...p.gecmis, ...gec.map((q) => ({ tur: q.tur, ad: q.ad, t: bugun, sonuc: "gecti" }))]; yeni.giden.push(...gec); }
  const izle0 = p.izle.length; p.izle = p.izle.filter((q) => q.ad !== kAd && (!y.milli || q.ad !== y.milli.takim) && (q.tur === "milli" ? ulkeAl(q.ad) : havuz.some((k) => k.ad === q.ad))); if (p.izle.length !== izle0) deg = true;
  /* kararını verenler */
  for (const q of [...p.izle]) if (izlenenDk(d, q, bugun, uykuda) >= q.gerek - 0.01) { deg = true; p.izle = p.izle.filter((k) => k !== q); if (p.teklif.some((k) => k.ad === q.ad)) continue; const t = teklifKur(q.tur, q.ad, bugun, { sinif: q.sinif, izlenen: q.gerek }); p.teklif = [...p.teklif, t]; yeni.arayan.push(t); }
  const D = doldur({ d, p, K, havuz, bugun, uykuda, karne }); if (D.izle.length !== p.izle.length) { deg = true; p.izle = D.izle; p.n = D.n; }
  if (!deg) return null; return { d: pazarYaz(d, { bas: p.bas, n: p.n, izle: p.izle, teklif: p.teklif, gecmis: p.gecmis.slice(-80), yurt: p.yurt }), yeni };
}

/* ══ KARARLAR ══ */
export const teklifAcildi = (d, id) => { const p = pazarAl(d); return p.teklif.some((q) => q.id === id && q.hal === "yeni") ? pazarYaz(d, { teklif: p.teklif.map((q) => (q.id === id ? { ...q, hal: "acildi" } : q)) }) : d; };
export const teklifRed = (d, id, bugun) => { const p = pazarAl(d), q = p.teklif.find((k) => k.id === id); if (q && !q.son) return pazarYaz(d, { teklif: p.teklif.map((k) => (k === q ? { ...k, hal: "acildi", bekle: bugun } : k)) }); return q ? pazarYaz(d, { teklif: p.teklif.filter((k) => k !== q), gecmis: [...p.gecmis, { tur: q.tur, ad: q.ad, t: bugun, sonuc: "red" }].slice(-80) }) : d; };
/* kulüp değişince öbür kulüplerin teklifleri düşer, tribüne yeni gözlemciler gelir; millî takım görüşmeleri sürer */
export function kulupKabul(d, q, bugun, kimden) { const p = pazarAl(d); return pazarYaz(d, { teklif: p.teklif.filter((k) => k.tur !== "kulup"), izle: p.izle.filter((k) => k.tur !== "kulup"), gecis: p.gecis + 1, gecmis: [...p.gecmis, { tur: "kulup", ad: q.ad, t: bugun, sonuc: "kabul", kimden }].slice(-80) }); }
export function milliKabul(d, q, bugun) { const y = y82Al(d), u = ulkeAl(q.ad); if (!u) return d; const p = pazarAl(d), e = y.milli; const d2 = pazarYaz(d, { teklif: p.teklif.filter((k) => k.tur !== "milli"), izle: p.izle.filter((k) => k.tur !== "milli"), dosya: { ...p.dosya, [q.ad]: bugun }, milliler: e ? [...p.milliler, { takim: e.takim, kita: e.kita, bas: e.bas, bit: bugun }].slice(-30) : p.milliler, gecmis: [...p.gecmis, { tur: "milli", ad: q.ad, t: bugun, sonuc: "kabul", kimden: e ? e.takim : null }].slice(-80) }); return y82Yaz(d2, { milli: { takim: u.ad, kita: u.kita, bas: bugun } }); }
/* kurye vagonu: günde bir gözlemcinin yerine yenisi gelir */
export const kuryeHak = (d, bugun) => bugunKatar(d, bugun).includes("kurye") && pazarAl(d).kurye !== bugun;
export const izleDegis = (d, id, bugun) => { const p = pazarAl(d), q = p.izle.find((k) => k.id === id); if (!q || !kuryeHak(d, bugun)) return d; return pazarYaz(d, { izle: p.izle.filter((k) => k !== q), kurye: bugun, n: p.n + 1, gecmis: [...p.gecmis, { tur: q.tur, ad: q.ad, t: bugun, sonuc: "yolla" }].slice(-80) }); };
export const hayalSec = (d, ad) => pazarYaz(d, { hayal: ad || null });

/* ══ BAK ══ ekranların okuduğu hâl */
export function pazarBak({ d, K, H, havuz, bugun, uykuda, hedefDk, ekDk = 0 }) {
  if (!K || !H) return null; const p = pazarAl(d), karne = hocaKarnesi({ d, H, hedefDk, bugun, uykuda }), y = y82Al(d), tut = y.gecmis.filter((s) => s.sonuc === "tuttu").length; const kim = (q) => { if (q.tur === "milli") { const u = ulkeAl(q.ad) || {}; return { ...u, ad: q.ad, renk: u.renk, sehir: u.baskent, altAd: "Millî takım" }; } const k = havuz.find((x) => x.ad === q.ad) || { ad: q.ad, guc: 60 }, yr = kulupYer(q.ad) || {}; return { ...k, yer: yr.yer, sehir: yr.sehir, altAd: k.ligAd }; };
  const izle = p.izle.map((q) => { const dk = izlenenDk(d, q, bugun, uykuda) + ekDk; return { ...q, k: kim(q), dk, kalan: Math.max(0, Math.ceil(q.gerek - dk)), oran: kis(dk / q.gerek) }; }).sort((a, b) => a.kalan - b.kalan); const teklif = p.teklif.map((q) => ({ ...q, k: kim(q), gunKaldi: q.son ? Math.max(0, Math.round((new Date(q.son) - new Date(bugun)) / 864e5)) : null })).sort((a, b) => (a.hal === "yeni" ? 0 : 1) - (b.hal === "yeni" ? 0 : 1) || b.k.guc - a.k.guc);
  return { p, karne, tut, izle, teklif, arayan: teklif.filter((q) => q.hal === "yeni"), eris: erisim(K.un.puan, karne.puan, tut), hayal: p.hayal ? hayalYolu({ ad: p.hayal, havuz, K, karne, tuttu: tut }) : null, kurye: kuryeHak(d, bugun) };
}
/* sözleşme koşulu: üç seçenek, kişinin kendi ortalamasından; büyük kulüp biraz fazlasını ister */
export const kosullar = (K, guc) => K.oneri.map((o) => ({ ...o, saat: Math.max(3, Math.round((o.saat * buyukKat(guc) * 2) / (K.buyuk || 1)) / 2) }));

/* imzadan sonraki iki gün gazetenin başlığı */
export function pazarManset(d, bugun) { const l = pazarAl(d).gecmis.filter((g) => g.sonuc === "kabul"); const g = l[l.length - 1]; if (!g || bugun < g.t || bugun > gunEkle(g.t, 2)) return null; if (g.tur === "milli") return { baslik: `${g.ad} hocasını buldu`, yazi: g.kimden ? `Yeni görev, yeni bayrak. Önceki takımı ${g.kimden}.` : "Kulüpteki görevi sürüyor, millî takım da artık onun masasında." }; return { baslik: `${g.ad} yeni hocasını buldu`, yazi: g.kimden ? `İmza dün gece atıldı. Önceki kulübü ${g.kimden}, tribün onu ayakta uğurladı.` : "İmza dün gece atıldı." }; }
/* kariyer yolu: sırayla oturulan kulüp masaları ve millî görevler */
export function kariyerYolu(d, havuz) { const y = y82Al(d), p = pazarAl(d), l = []; for (const k of y.kulupler) if (k && k.ad) l.push({ tur: "kulup", ad: k.ad, bit: k.bit, ...(kulupYer(k.ad) || {}) }); if (d.kulup && d.kulup.ad) l.push({ tur: "kulup", ad: d.kulup.ad, simdi: 1, ...(kulupYer(d.kulup.ad) || {}) }); const m = [...p.milliler, ...(y.milli ? [{ ...y.milli, simdi: 1 }] : [])].map((q) => { const u = ulkeAl(q.takim) || {}; return { tur: "milli", ad: q.takim, bas: q.bas, bit: q.bit, simdi: q.simdi, yer: u.yer, sehir: u.baskent }; }); return { kulup: l.filter((q) => q.yer), milli: m.filter((q) => q.yer) }; }
