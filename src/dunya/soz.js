/* SÖZ, KONUK, KART · terzihaneye uğrayanlar ve hafta hafta biriken kâğıtlar. Hepsi kayıttan çıkar; saf hesap, hiçbir şey yazmaz.
   Söz: muhabir haftada bir soru sorar, seçilen cevap o haftanın sözü olur (d.y81.soz[pazartesi]). Ödül vermez; tutulup tutulmadığını yalnız gerçek kayıt söyler. */
import { DERSLER, DERS_SIRA } from "../ib/veri.js";
import { haftaBasi, gunEkle, gunFarki, haftaHedef, tohumlu, ond, tarihKisa, gunNo } from "./beyin.js";
import { FORMA_AD, haftaSehir, y81Al } from "./evrenVeri.js";

const nes = (x) => (x && typeof x === "object" && !Array.isArray(x) ? x : {});
const saat = (dk) => `${ond(Math.round(dk / 30) / 2)} saat`;
export const KONUK = {
  muhabir: { ad: "Muhabir", is: "Manşet gazetesi. Haftada bir soru sorar, cevabını yazar.", etiket: "bir sorusu var" },
  koordinator: { ad: "Koordinatör", is: "Diploma işleri. Elinde takvimle gelir, tarihi yakın olanı söyler.", etiket: "takvimle geldi" },
  gozlemci: { ad: "Gözlemci", is: "Gözlem ekibi. Ölçüm sorar: kimin raporu yok, kimin raporu eskidi.", etiket: "ölçüm soruyor" },
};

/* ── SÖZ ── */
export const sozAl = (d) => nes(nes(d && d.y81).soz);
/* bir sözün kısa adı, gazeteye yazılan cümlesi */
export function sozYazi(s) { if (!s) return ""; if (s.tur === "ders") return `${FORMA_AD[s.did]} için ${saat(s.dk)}`; if (s.tur === "saat") return `Toplam ${saat(s.dk)} çalışmak`; if (s.tur === "alti") return "Altı dersin altısına da dokunmak"; if (s.tur === "gun") return `${s.n} ayrı gün iğneye dokunmak`; if (s.tur === "olcum") return "Bir ölçüm yapmak"; return "Bu hafta söz yok"; }
export function sozTirnak(s) { if (s.tur === "ders") return `${FORMA_AD[s.did]} için ${saat(s.dk)} ayırdım.`; if (s.tur === "saat") return `Haftayı ${saat(s.dk)} ile kapatacağım.`; if (s.tur === "alti") return "Altı dersin hiçbirini kulübede bırakmam."; if (s.tur === "gun") return `Haftanın ${s.n} günü masadayım.`; if (s.tur === "olcum") return "Bir sınav çözüp kendimi ölçeceğim."; return ""; }
/* söz ne durumda: yalnız o haftanın kaydına bakar */
export function sozDurum(H, bas, s) {
  if (!s || s.tur === "yok") return null; const gun = []; for (let i = 0; i < 7; i++) { const t = gunEkle(bas, i); if (t <= H.bugun) gun.push(t); } const bitti = gunEkle(bas, 6) < H.bugun; let v = 0, h = 1, yaz = "";
  if (s.tur === "ders") { h = s.dk; v = gun.reduce((a, t) => a + (H.kopru.dersDk(s.did, t) || 0), 0); yaz = `${Math.round(v)} / ${h} ilmek`; }
  else if (s.tur === "saat") { h = s.dk; v = gun.reduce((a, t) => a + (H.kopru.toplamGun(t) || 0), 0); yaz = `${ond(v / 60)} / ${ond(h / 60)} saat`; }
  else if (s.tur === "alti") { h = 6; v = DERS_SIRA.filter((q) => gun.some((t) => H.kopru.dersDk(q, t) > 0)).length; yaz = `${v} / 6 ders`; }
  else if (s.tur === "gun") { h = s.n; v = gun.filter((t) => H.kopru.toplamGun(t) > 0).length; yaz = `${v} / ${h} gün`; }
  else if (s.tur === "olcum") { h = 1; v = H.ib.olcum.filter((o) => o.tarih >= bas && o.tarih <= gunEkle(bas, 6)).length; yaz = v ? `${v} ölçüm girildi` : "henüz ölçüm yok"; }
  return { v, h, oran: Math.max(0, Math.min(1, v / h)), tamam: v >= h - 0.01, bitti, yaz };
}
/* söz hangi haftaya verilir: hafta sonunda verilmemişse artık gelecek haftaya */
export function sozHafta(H, d) { const bu = haftaBasi(H.bugun); return !sozAl(d)[bu] && gunNo(H.bugun) >= 5 ? gunEkle(bu, 7) : bu; }
/* muhabirin önerdiği üç söz: hepsi son haftaların gerçek kaydından çıkar, uzanılabilir olsun diye geçmişe göre ölçülür */
export function sozSec(H, bas) {
  const l = []; const olmus = (s) => { const u = sozDurum(H, bas, s); return u && u.tamam; }; const r = tohumlu("soz" + bas); const son4 = [1, 2, 3, 4].map((k) => { let s = 0; for (let i = 0; i < 7; i++) s += H.kopru.toplamGun(gunEkle(bas, i - 7 * k)) || 0; return s; }); const ort = son4.reduce((a, b) => a + b, 0) / 4; const hedef = haftaHedef(H);
  const dg = [...H.koc.dagitim].map((x) => { let v = 0; for (let i = 1; i <= 14; i++) v += H.kopru.dersDk(x.id, gunEkle(bas, -i)) || 0; return { x, v, acik: x.plan * 2 - v }; }).sort((a, b) => b.acik - a.acik).map((q) => ({ ...q, dk: Math.max(90, Math.min(270, Math.round(Math.min(q.x.plan, Math.max(90, (q.v / 2) * 1.5)) / 45) * 45)) })).find((q) => !olmus({ tur: "ders", did: q.x.id, dk: q.dk }));
  if (dg) { l.push({ s: { tur: "ders", did: dg.x.id, dk: dg.dk }, neden: dg.v < 1 ? "Son iki haftada hiç açılmadı." : `Son iki haftada ${ond(dg.v / 60)} saat gördü; payı ${ond((dg.x.plan * 2) / 60)} saatti.` }); }
  const tam = ort >= hedef * 0.75 || ort < 30; const dk = tam ? hedef : Math.round((ort * 1.2) / 30) * 30; if (!olmus({ tur: "saat", dk })) l.push({ s: { tur: "saat", dk }, neden: tam ? "Haftalık hedefin bu." : `Son dört haftanın ortalaması ${ond(ort / 60)} saatti. Bu, bir adım fazlası.` });
  const u = []; const olc = H.dersler.filter((x) => x.kaynak !== "olcum").length; if (olc) u.push({ s: { tur: "olcum" }, neden: `${olc} dersin henüz raporu yok. Bir quiz ya da deneme yeter.` }); u.push({ s: { tur: "alti" }, neden: "Haftanın sonunda kulübede kimse kalmaz, bu bir gol eder." }); const gs = [1, 2, 3, 4].map((k) => { let n = 0; for (let i = 0; i < 7; i++) if (H.kopru.toplamGun(gunEkle(bas, i - 7 * k)) > 0) n++; return n; }); const gn = Math.max(3, Math.min(6, Math.round(gs.reduce((a, b) => a + b, 0) / 4) + 1)); u.push({ s: { tur: "gun", n: gn }, neden: "Kısa olsun ama aksamasın. Yirmi dakika da sayılır." });
  const kal = u.filter((q) => !olmus(q.s)); while (l.length < 3 && kal.length) l.push(kal.splice(Math.floor(r() * kal.length), 1)[0]); return l;
}
export function sozGecmis(H, d, n = 8) { const bu = haftaBasi(H.bugun); return Object.entries(sozAl(d)).filter(([b, s]) => b < bu && s && s.tur !== "yok").sort((a, b) => (a[0] < b[0] ? 1 : -1)).slice(0, n).map(([bas, s]) => ({ bas, s, du: sozDurum(H, bas, s) })); }

/* ── KONUK ── bugün kapıda kim var; "sonra gel" denen o gün bir daha gelmez */
export function konuklar(H, d) {
  const y = nes(nes(d.y81).konuk), bu = haftaBasi(H.bugun); const l = []; const T = H.takvim; const yakin = T.acik.filter((t) => t.tur !== "diger"); const en = yakin[0];
  const olc = H.dersler.filter((x) => { const s = H.ib.olcum.filter((o) => o.did === x.id).slice(-1)[0]; return !s || gunFarki(H.bugun, s.tarih) > 42; });
  const koor = T.geciken.length || (en && en.kalan <= 10); if (T.geciken.length || (en && en.kalan <= 3)) l.push("koordinator"); if (!sozAl(d)[sozHafta(H, d)]) l.push("muhabir"); if (koor && !l.includes("koordinator")) l.push("koordinator"); if (olc.length) l.push("gozlemci");
  return l.filter((k) => y[k] !== H.bugun);
}

/* ── KARTPOSTAL ── Nate'in yazdığı arka yüz: o haftanın gerçek sayıları */
const EK = ["Çayı burada da bulduk.", "Bavulun kilidi takılıyor, dönünce yağlarım.", "Otobüsün arkası şarkı söyledi, ben ördüm.", "Yağmur yedik ama iplik çekmedi.", "Pulu seçmek on dakikamı aldı.", "Stadın bir sıra daha yükseldi, dönünce bak.", "Duvarda bu kart için yer açtım.", "Bir terzi vitrini gördüm. Bizimki daha dolu.", "Flamayı katlamadan getirdim.", "Rakibin formasında bir dikiş atmıştı, söylemedim.", "Trende yanıma oturan da örgü örüyordu.", "Buranın iğneleri ince, ikisini cebime koydum."];
export function kartYazi(H, s, h) {
  const m = h && h.mac; if (!m || (m.durum !== "gecti" && !m.tatil)) return null; const r = tohumlu("kart" + s.id + h.bas); const say = {}; let gun = 0; for (let i = 0; i < 7; i++) { const t = gunEkle(h.bas, i); if (H.kopru.toplamGun(t) > 0) gun++; for (const did of DERS_SIRA) say[did] = (say[did] || 0) + (H.kopru.dersDk(did, t) || 0); } const en = DERS_SIRA.slice().sort((a, b) => say[b] - say[a])[0]; const dk = Math.round(m.dk || 0); const ek = EK[Math.floor(r() * EK.length)]; const l = [];
  if (m.tatil) l.push("Kaptan, milli arada dinlendik.", "Kartı yine de aldım, dizide boşluk kalmasın."); else if (!dk) l.push("Kaptan, bu hafta sahaya çıkmadık.", "Kartı yine de aldım. Yol uzun, sıradaki şehir bekliyor."); else { l.push(m.sonuc === "G" ? `Kaptan, ${m.biz}–${m.onlar} kazandık. Üç puan bavulda.` : m.sonuc === "B" ? `Kaptan, ${m.biz}–${m.onlar}. Bir puan da puandır.` : `Kaptan, ${m.biz}–${m.onlar} kaybettik. Dönüş yolunda kimse susmadı.`); l.push(`${say2(dk)} diktin, ${gun} gün iğneye dokundun.${say[en] > 0 ? ` En çok ${FORMA_AD[en]}.` : ""}`); }
  l.push(ek); return l;
}
const say2 = (dk) => (dk >= 60 ? `${Math.floor(dk / 60)} saat${dk % 60 ? ` ${dk % 60} dakika` : ""}` : `${dk} dakika`);
/* varılmış şehirler, en yenisi önde */
export function kartlar(H, d, sz) { const tur = y81Al(d).tur; if (!tur) return []; const ilk = H.ib.oturum.ilkSinav; return sz.haftalar.filter((h) => h.bas >= tur.bas && h.bas <= H.bugun).map((h) => ({ h, bas: h.bas, s: haftaSehir(tur, h.bas, ilk) })).filter((q) => q.s).reverse(); }

/* ── GAZETEYE DÜŞENLER ── gelen kutusunun üstüne eklenir */
export function ekHaber(H, d, sz, kutu) {
  const bu = haftaBasi(H.bugun), gec = gunEkle(bu, -7), S = sozAl(d), ok = nes(nes(d.y27).okundu), l = []; const ekle = (o) => l.push({ tur: "beyaz", kim: "Muhabir", eylem: [], oncelik: 1, ...o, okundu: !!ok[o.id] }); const g = gunNo(H.bugun);
  if (S[bu] && S[bu].tur !== "yok") { const u = sozDurum(H, bu, S[bu]); ekle({ id: `soz-${bu}${u.tamam ? "-t" : ""}`, tur: u.tamam ? "yesil" : "beyaz", konu: u.tamam ? "Kaptan sözünü tuttu" : `Kaptan söz verdi: ${sozYazi(S[bu]).toLocaleLowerCase("tr").replace(/^bu hafta /, "")}`, govde: `“${sozTirnak(S[bu])}” ${u.tamam ? "Hafta bitmeden tamamlandı" : "Şu ana kadar"}: ${u.yaz}.`, oncelik: u.tamam ? 5 : 3.2, did: S[bu].did, eylem: u.tamam ? [] : S[bu].tur === "olcum" ? [{ ad: "Ölçüm gir", is: "olcum" }] : S[bu].did ? [{ ad: "Bu haftaya blok ekle", is: "blok", did: S[bu].did }, { ad: "Çalıştığımı yaz", is: "elle", did: S[bu].did }] : [{ ad: "Planı aç", is: "plan" }] }); }
  else if (!S[sozHafta(H, d)]) ekle({ id: `soru-${sozHafta(H, d)}`, tur: "sari", konu: sozHafta(H, d) === bu ? "Bu haftanın sözü ne?" : "Gelecek haftanın sözü ne?", govde: "Muhabir kapıda bekliyor. Tek soru soracak, cevabını manşete yazacak. Hafta sonunda da gelip bakacak.", oncelik: 4.6, eylem: [{ ad: "Muhabiri dinle", is: "konuk", kim: "muhabir" }] });
  if (S[gec] && S[gec].tur !== "yok" && g <= 4) { const u = sozDurum(H, gec, S[gec]); ekle({ id: `sozs-${gec}`, tur: u.tamam ? "yesil" : "beyaz", konu: u.tamam ? "Söz tutuldu" : "Söz sökük kaldı", govde: `Geçen hafta “${sozTirnak(S[gec])}” dedin. Hafta ${u.yaz} ile kapandı. ${u.tamam ? "Gazete bunu yazdı." : "Olur; sökülen yer yeniden örülür. Bu hafta daha küçük bir söz de olur."}`, oncelik: 5.6, eylem: S[bu] ? [] : [{ ad: "Bu haftanın sözü", is: "konuk", kim: "muhabir" }] }); }
  const k = kartlar(H, d, sz).find((q) => q.bas === gec); if (k && g <= 4) ekle({ id: `kart-${gec}`, tur: "yesil", kim: "Postacı", konu: `${k.s.ad}: kartın geldi`, govde: "Nate geçen haftanın kartpostalının arkasını yazdı. Vitrindeki diziye eklendi.", oncelik: 4.2, eylem: [{ ad: "Kartı çevir", is: "kart", h: gec }] });
  return [...kutu, ...l].sort((a, b) => b.oncelik - a.oncelik);
}

/* ── AY FORMASI ── o ayın kumaşı: şeritler dersin payı kadar kalın */
export function ayFormalari(H, n = 12) { const ay = {}; for (const t in H.kopru.gun) { if (t > H.bugun) continue; const k = t.slice(0, 7); const q = (ay[k] = ay[k] || { ay: k, dk: 0, ders: {} }); q.dk += H.kopru.toplamGun(t) || 0; for (const did of DERS_SIRA) { const v = H.kopru.dersDk(did, t) || 0; if (v) q.ders[did] = (q.ders[did] || 0) + v; } } return Object.values(ay).filter((q) => q.dk >= 60).sort((a, b) => (a.ay < b.ay ? 1 : -1)).slice(0, n).map((q) => ({ ...q, ad: new Date(q.ay + "-15T12:00:00").toLocaleDateString("tr-TR", { month: "long" }), yil: q.ay.slice(0, 4), pay: DERS_SIRA.filter((x) => q.ders[x] > 0).map((x) => [x, q.ders[x]]).sort((a, b) => b[1] - a[1]) })); }
export { tarihKisa, DERSLER };
