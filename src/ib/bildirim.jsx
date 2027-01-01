/* v74, v84 · FORMA bildirim motoru.
   Dört kaynak: (1) odak seansının canlı izi (saniyede bir), (2) ödül durumundaki değişimler (yarım dakikada bir; başka cihazdan
   senkronla gelen değişimler dahil), (3) saate bağlı hatırlatmalar,
   (4) haberci: uygulamanın kendi seçtiği haber (dunya/haberci.js). Etüt zillerini de etüt katmanı buradan duyurur (etutBildir). Hepsi aynı kapıdan geçer: izin, kategori ayarı, uyku penceresi,
   "uygulama öndeyse ödül bildirimi yok", odak sırasında biriktirme, saatlik sınır, günlük tekrar engeli.
   Ayrıca canlı gösterge: sekme başlığı; Mac uygulamasında menü çubuğu sayacı, Dock ilerleme çubuğu ve rozet. */
import React, { useEffect, useState } from "react";
import { ibAl, takvimHesap } from "./motor.js";
import { etutAl, y84Al, simdi as etutSimdi, saatAdi, sayacYaz } from "../dunya/etut.js";
import { pidBilgi } from "../dunya/beyin.js";
import { macAl as oyunAl, satir as oyunSatir, hafta as oyunHafta } from "../dunya/konsol.js";
import { muzikDurum, ISTASYON } from "../dunya/ses/calisma.js";
import { CentikPaneli, MacAyar } from "../dunya/arayuz/centik.jsx";
import { HGRUP, SIKLIK, adaylar, sec as haberSec, islendi, ogren } from "../dunya/haberci.js";

const ANAHTAR = "forma:bildirim", GIDEN = "forma:bildirim:giden", IZ = "forma:bildirim:iz", ODAK = "forma:bildirim:odak", KUYRUK = "forma:bildirim:kuyruk", GECMIS = "forma:bildirim:gecmis", SAAT = "forma:bildirim:saat", AKIL = "forma:bildirim:akil";

/* kategori listesi: panel bundan çizilir */
export const BKAT = [
  { grup: "Etüt", ac: "Program sürerken zilleri başka pencerede de duyurur. Her zil bir öncekinin yerine geçer." },
  { id: "etutDers", ad: "Ders başlayınca", alt: "Kaçıncı ders, hangi konu, mola kaçta", v: true, odak: 1 },
  { id: "etutMola", ad: "Mola başlayınca", alt: "Kaç dakika yazıldı, sırada ne var", v: true, odak: 1 },
  { id: "etutCagri", ad: "Derse çağrı", alt: "Mola bitmeden bir dakika önce, ilk zilden beş dakika önce", v: true, odak: 1 },
  { id: "etutBitti", ad: "Etüt bitince", alt: "Günün toplamı ve onay bekleyen dersler", v: true, odak: 1 },
  { grup: "Oyun pomodorosu", ac: "Oyun süresi tutulurken düdükleri başka pencerede de duyurur." },
  { id: "oyunDuduk", ad: "Yarılar ve son beş dakika", alt: "Devre arası, yeni yarı, yeni maça başlamama uyarısı", v: true, odak: 1 },
  { id: "oyunSon", ad: "Son düdük", alt: "Süre dolunca, bırakmadıysan on dakikada bir", v: true, odak: 1 },
  { id: "oyunPlansiz", ad: "Plansız oyun", alt: "Mac bir oyunu önde görünce ve ders sürerken oyun açılınca", v: true, odak: 1 },
  { grup: "Odak seansı", ac: "Seans sürerken, ekranın başka yerdeyken de haber verir." },
  { id: "odakHedef", ad: "Hedef süre dolunca", alt: "Seçtiğin süre tamamlanınca; istersen devam edersin", v: true, odak: 1 },
  { id: "odakOdul", ad: "Kaydedince ödül kazanacaksan", alt: "Seans, bir paket ya da sandık eşiğini geçince", v: true, odak: 1 },
  { id: "odakMola", ad: "Mola uzayınca", alt: "Duraklatma şu süreyi geçince; yarım saatte bir kez daha", v: true, odak: 1, mola: 1 },
  { id: "odakTavan", ad: "Sayılmayan süreye yaklaşınca", alt: "Tavandan 5 dk önce ve tavanda", v: true, odak: 1 },
  { id: "odakUyku", ad: "Yatış saatinde seans açıksa", alt: "Uyku saatindeki dakikalar ödül vermez", v: true, odak: 1 },
  { id: "odakBlok", ad: "Her 25 dakikada", alt: "Kombo bloğu tamamlanınca kısa bir not", v: false, odak: 1 },
  { grup: "Ödüller", ac: "Uygulama arka plandayken ya da başka cihazda çalışınca." },
  { id: "sandik", ad: "Sandıklar", alt: "Açılmaya hazır olunca ve yeni sandık düşünce", v: true },
  { id: "paket", ad: "Paketler ve çark", alt: "Yeni paket kazanınca, çark hakkı açılınca", v: true },
  { id: "gorev", ad: "Görevler ve etkinlikler", alt: "Ödülü toplanmayı bekleyen görev, etkinlik, sürpriz", v: true },
  { id: "sezon", ad: "Sezon bileti ve Boğaziçi Yolu", alt: "Yeni kademe ya da istasyon açılınca", v: true },
  { grup: "Gün", ac: "Saate bağlı hatırlatmalar. Uygulama o saatte kapalıysa açtığında gelir." },
  { id: "sabah", ad: "Sabah brifingi", alt: "Tekrar kartları, bekleyen ödüller, seri, sınava kalan gün", v: true, saat: "sabahSaat" },
  { id: "tarih", ad: "Yaklaşan tarihler", alt: "Sınav ve teslimlerden 7, 3, 1 gün önce ve o gün", v: true, saat: "tarihSaat" },
  { id: "calisma", ad: "Çalışma hatırlatıcısı", alt: "Bu saate kadar hiç çalışma yoksa", v: true, saat: "calismaSaat" },
  { id: "seri", ad: "Seri tehlikede", alt: "Bugün kayıt yoksa, yatıştan 2 saat önce", v: true },
  { id: "checkin", ad: "Günün kaydı", alt: "IB Zihin kaydı girilmediyse", v: true, saat: "checkinSaat" },
  { id: "yatis", ad: "Yatış saati", alt: "Yatıştan 15 dakika önce", v: true },
  { id: "hafta", ad: "Haftanın özeti", alt: "Pazar, yatıştan bir saat önce", v: true },
];
const VARS = { acik: false, ses: true, onde: false, biriktir: true, molaDk: 5, sabahSaat: "", tarihSaat: "05:00", calismaSaat: "06:00", checkinSaat: "19:00", akil: true, akilSik: "kararinda", ...Object.fromEntries(HGRUP.map(([id]) => ["h_" + id, true])), menuSayac: true, menuSkor: true, rozet: true, ilerleme: true, baslik: true,
  ...Object.fromEntries(BKAT.filter((k) => k.id).map((k) => [k.id, k.v])) };
const oku = (k, v) => { try { const x = JSON.parse(window.localStorage.getItem(k)); return x == null ? v : x; } catch (e) { return v; } };
const yaz = (k, v) => { try { window.localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
/* Mac uygulamasında ayara hiç dokunulmadıysa açık gelir; bir kez kapatılırsa kapalı kalır */
export const bildirimAyar = () => ({ ...VARS, ...(mac() ? { acik: true } : {}), ...oku(ANAHTAR, {}) });
const ayarYaz = (A) => { yaz(ANAHTAR, A); try { window.dispatchEvent(new Event("forma-bildirim-ayar")); } catch (e) {} };
const destek = () => typeof window !== "undefined" && "Notification" in window;
const izinVar = () => destek() && Notification.permission === "granted";
const dk = (t) => { const [h, m] = String(t || "0:0").split(":").map(Number); return (h || 0) * 60 + (m || 0); };
const ymd = (x) => `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`;
const gunEkle = (t, n) => { const x = new Date(t + "T12:00:00"); x.setDate(x.getDate() + n); return ymd(x); };
const sureYazi = (m) => { m = Math.round(m); return m >= 60 ? `${Math.floor(m / 60)} sa${m % 60 ? ` ${m % 60} dk` : ""}` : `${m} dk`; };
const sayac = (ms) => { const s = Math.max(0, Math.floor(ms / 1000)); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60; return h ? `${h}:${String(m).padStart(2, "0")}:${String(x).padStart(2, "0")}` : `${m}:${String(x).padStart(2, "0")}`; };
const mac = () => (typeof window !== "undefined" && window.formaMac) || null;
const onde = () => { try { return document.visibilityState === "visible" && document.hasFocus(); } catch (e) { return false; } };

/* ── gönderim ── */
const HABER = new Map(); let haberNo = 0; export const haberTikla = (id) => { const f = HABER.get(id); if (f) { HABER.delete(id); f(); } };
async function gonderHam({ baslik, govde, etiket, hedef, kalici, haber }, A) {
  if (!izinVar()) return false;
  const ops = { body: govde || "", tag: etiket || "forma", renotify: true, silent: !A.ses, requireInteraction: !!kalici, icon: "./icons/icon-192.png", badge: "./icons/icon-192.png", lang: "tr", data: { hedef: hedef || null } };
  const git = () => { if (haber) yaz(AKIL, ogren(oku(AKIL, null), haber, "tik")); try { const M = mac(); if (M && M.goster) M.goster(); else window.focus(); } catch (e) {} try { window.dispatchEvent(new CustomEvent("forma-bildirim-git", { detail: hedef || null })); } catch (e) {} };
  /* Mac: aynı haber FORMA'nın çentiğinde de açılır; macOS izni istemez */
  try { const M = mac(); if (M && M.haber) { const id = "h" + Date.now().toString(36) + (haberNo++); HABER.set(id, git); if (HABER.size > 40) HABER.delete(HABER.keys().next().value); M.haber({ id, baslik, govde: govde || "", kalici: !!kalici, etiket: etiket || "", ac: !!hedef }); } } catch (e) {}
  /* masaüstünde (Mac uygulaması, tarayıcı) doğrudan; Android'de servis çalışanı gerekir */
  const android = /Android/i.test(navigator.userAgent || "");
  if (!android || mac()) { try { const n = new Notification(baslik, ops); n.onclick = () => { git(); n.close(); }; return true; } catch (e) {} }
  try { const r = navigator.serviceWorker && (await navigator.serviceWorker.getRegistration()); if (r && r.showNotification) { await r.showNotification(baslik, ops); return true; } } catch (e) {}
  return false;
}
function gecmiseYaz(b, kat) { const l = oku(GECMIS, []); l.unshift({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 5), t: Date.now(), baslik: b.baslik, govde: b.govde, hedef: b.hedef || null, kat }); yaz(GECMIS, l.slice(0, 80)); try { window.dispatchEvent(new Event("forma-bildirim-gecmis")); } catch (e) {} }
const SAATLIK = 8;
function gonder(b, kat, A, { odak = false } = {}) {
  if (!odak) { const t = oku(SAAT, []).filter((x) => Date.now() - x < 3600000); if (t.length >= SAATLIK) return false; t.push(Date.now()); yaz(SAAT, t); }
  gecmiseYaz(b, kat); gonderHam(b, A); return true;
}

/* ── motor ── */
export function bildirimMotoru({ al, y }) {
  /* al() → { d, bugun } en güncel kayıt; y: App'ten gelen hesap yardımcıları */
  let sonTam = 0, eskiBaslik = null, sonOdakId = null, sonMac = "";
  const birKez = (k, gun) => { const g = oku(GIDEN, {}); if (g[k] === gun) return false; g[k] = gun; yaz(GIDEN, g); return true; };

  function kapi(A, kat, ctx) {
    if (!A.acik || !izinVar() || !A[kat]) return "yok";
    const K = BKAT.find((x) => x.id === kat) || {};
    if (ctx.uykuda && !(K.odak && ctx.as)) return "yok";
    if (!K.odak && ctx.as && !ctx.durakli && A.biriktir) return "kuyruk";
    return "gonder";
  }
  function bildir(A, kat, b, ctx) {
    const k = kapi(A, kat, ctx); if (k === "yok") return;
    if (k === "kuyruk") { const q = oku(KUYRUK, []); q.push({ ...b, kat }); yaz(KUYRUK, q.slice(-12)); return; }
    gonder(b, kat, A, { odak: !!(BKAT.find((x) => x.id === kat) || {}).odak });
  }

  function odakIzle(A, d, bugun, od, ctx, now) {
    const as = ctx.as && ctx.as.etut ? null : ctx.as; const st0 = oku(ODAK, {});
    if (!as) {
      if (sonOdakId || st0.id) { /* seans bitti: biriken bildirimleri tek özet hâlinde ver */
        const q = oku(KUYRUK, []); yaz(KUYRUK, []); yaz(ODAK, {}); sonOdakId = null;
        if (q.length && A.acik && izinVar() && !ctx.uykuda) gonder({ baslik: q.length === 1 ? q[0].baslik : `Odaktayken ${q.length} haber birikti`, govde: q.length === 1 ? q[0].govde : q.map((x) => "· " + x.baslik).slice(0, 5).join("\n"), etiket: "forma-ozet", hedef: q.length === 1 ? q[0].hedef : null }, "ozet", A);
      }
      return;
    }
    const st = st0.id === as.id ? st0 : { id: as.id, blok: 0 }; sonOdakId = as.id;
    const aktif = y.odakAktifMs(as, now) / 60000, hedef = Number(as.hedef) || 50, tavan = Math.min(240, Math.max(hedef * 1.5, hedef + 30));
    const ad = ctx.ders; const yon = { odak: 1 };
    if (aktif >= hedef && !st.hedef) { st.hedef = 1; bildir(A, "odakHedef", { baslik: `Hedef tamam · ${sureYazi(hedef)}`, govde: `${ad} için hedefine ulaştın. İstersen devam et; en çok ${sureYazi(tavan)} sayılır.`, etiket: "forma-odak", hedef: yon }, ctx); }
    const n = Math.floor(aktif / 25); if (n > (st.blok || 0)) { if (n >= 1 && Math.abs(aktif - hedef) > 2) bildir(A, "odakBlok", { baslik: `${n * 25}. dakika`, govde: `${ad}: ${n}. blok tamam. Kısa bir mola istersen duraklat.`, etiket: "forma-odak", hedef: yon }, ctx); st.blok = n; }
    if (aktif >= tavan - 5 && aktif < tavan && !st.tavan5) { st.tavan5 = 1; bildir(A, "odakTavan", { baslik: "5 dakika sonra süre sayılmayacak", govde: `${ad} seansı ${sureYazi(tavan)} tavanına yaklaşıyor. Bitirip kaydetmeyi düşün.`, etiket: "forma-odak", hedef: yon }, ctx); }
    if (aktif >= tavan && !st.tavan) { st.tavan = st.tavan5 = 1; bildir(A, "odakTavan", { baslik: "Seans tavanına ulaştın", govde: `Bundan sonraki dakikalar sayılmıyor. ${ad} seansını bitirip kaydet.`, etiket: "forma-odak", hedef: yon, kalici: true }, ctx); }
    if (ctx.durakli) {
      const pb = as.duraklar[as.duraklar.length - 1][0]; const m = (now - pb) / 60000; const molaDk = Number(A.molaDk) || 5;
      if (m >= molaDk && st.mola !== pb) { st.mola = pb; bildir(A, "odakMola", { baslik: `Mola ${Math.round(m)} dakikayı doldurdu`, govde: `${ad}: kaldığın yerden sürdürmek için dokun. Duraklatılan süre sayılmaz.`, etiket: "forma-odak", hedef: yon }, ctx); }
      const u = Math.floor(m / 30); if (u >= 1 && st.molaU !== `${pb}:${u}`) { st.molaU = `${pb}:${u}`; bildir(A, "odakMola", { baslik: `Seans ${u * 30} dakikadır duraklatılmış`, govde: `${ad} seansını bitirip kaydetmek ister misin? Buraya kadarki ${sureYazi(aktif)} korunur.`, etiket: "forma-odak", hedef: yon, kalici: true }, ctx); }
    }
    if (ctx.r && ctx.r.yatis) { const s = ctx.s, yt = dk(ctx.r.yatis); const icinde = s >= yt && s < yt + 30;
      if (icinde && st.uyku !== bugun) { st.uyku = bugun; bildir(A, "odakUyku", { baslik: "Yatış saati geldi, seans hâlâ açık", govde: `Şimdi bitirirsen ${sureYazi(aktif)} sayılır. Uyku saatindeki dakikalar ödül vermez.`, etiket: "forma-odak", hedef: yon, kalici: true }, ctx); } }
    if (od) {
      const sp = od.sonrakiPaket; if (sp && (od.bugunDk || 0) + aktif >= sp.hedef && st.paket !== `${bugun}:${sp.hedef}`) { st.paket = `${bugun}:${sp.hedef}`; bildir(A, "odakOdul", { baslik: "Kaydedince paket senin", govde: `${sp.ad}: bu seansı bitirip kaydettiğinde açılır.`, etiket: "forma-odak-odul", hedef: yon }, ctx); }
      const ac = od.sandik && od.sandik.acilis; if (ac && !ac.hazir && aktif >= ac.gerek - ac.ilerleme && st.sandik !== ac.x.id) { st.sandik = ac.x.id; const T = (y.SANDIK_TUR || {})[ac.x.tur] || { ad: "Sandık" }; bildir(A, "odakOdul", { baslik: `Kaydedince ${T.ad} açılır`, govde: "Sandığın açılmak için gereken çalışma dakikasına ulaştın.", etiket: "forma-odak-odul", hedef: yon }, ctx); }
    }
    yaz(ODAK, st);
  }

  function farkIzle(A, d, bugun, od, ctx) {
    if (!od) return;
    const B = od.bildirim || {}; const sb = (od.sandik && od.sandik.bekleyen) || []; const ac = od.sandik && od.sandik.acilis;
    const simdi = { paket: B.paket || 0, hazir: ac && ac.hazir ? ac.x.id : null, sandik: sb.map((x) => x.id), cark: B.cark || 0, gorev: B.gorev || 0, etk: B.etk || 0, surpriz: B.surpriz || 0, sezon: B.sezon || 0, yol: B.yol2 || 0 };
    const once = oku(IZ, null); yaz(IZ, simdi); if (!once) return;
    if (ctx.etut) return;                     /* etüt sürerken kazanç mola ekranında ve fişte yazar */
    if (onde() && !A.onde) return;            /* uygulamaya bakıyorsan ekranda zaten görüyorsun */
    const l = []; const T = (t) => ((y.SANDIK_TUR || {})[t] || { ad: "Sandık", dk: 30 });
    if (simdi.hazir && simdi.hazir !== once.hazir) { const x = sb.find((q) => q.id === simdi.hazir); l.push(["sandik", { baslik: `${T(x && x.tur).ad} açılmaya hazır`, govde: "Aç ve içinden çıkanları gör.", hedef: { s: "sandik" } }]); }
    const yeni = simdi.sandik.filter((id) => !(once.sandik || []).includes(id));
    if (yeni.length) { const x = sb.find((q) => q.id === yeni[0]); const t = T(x && x.tur); l.push(["sandik", { baslik: yeni.length > 1 ? `${yeni.length} yeni sandık` : `Yeni sandık: ${t.ad}`, govde: ac ? "Sandık odasında sırasını bekliyor." : `Açmak için ${t.dk} dakika çalışman yeterli. Açılışı başlatmayı unutma.`, hedef: { s: "sandik" } }]); }
    if (simdi.paket > once.paket) l.push(["paket", { baslik: simdi.paket - once.paket > 1 ? `${simdi.paket - once.paket} yeni paket` : "Yeni paket kazandın", govde: "Paketler bölümünde açılmayı bekliyor.", hedef: { s: "paket" } }]);
    if (simdi.cark > once.cark) l.push(["paket", { baslik: "Çark hakkın açıldı", govde: "Günün çarkını çevirebilirsin.", hedef: { s: "sandik" } }]);
    if (simdi.gorev > once.gorev) l.push(["gorev", { baslik: simdi.gorev - once.gorev > 1 ? `${simdi.gorev - once.gorev} görev tamamlandı` : "Görev tamamlandı", govde: "Ödülünü toplamak için dokun.", hedef: { s: "gorevler" } }]);
    if (simdi.etk > once.etk) l.push(["gorev", { baslik: "Etkinlik ödülü hazır", govde: "Etkinlikler bölümünde seni bekliyor.", hedef: { s: "etkinlik" } }]);
    if (simdi.surpriz > once.surpriz) l.push(["gorev", { baslik: "Sürpriz ödül", govde: "Lobide bir sürpriz seni bekliyor.", hedef: { s: "ana" } }]);
    if (simdi.sezon > once.sezon) l.push(["sezon", { baslik: "Sezon biletinde yeni ödül", govde: "Toplanmayı bekleyen kademe var.", hedef: { s: "sezon" } }]);
    if (simdi.yol > once.yol) l.push(["sezon", { baslik: "Boğaziçi Yolu'nda yeni istasyon", govde: "İstasyon ödülünü al.", hedef: { s: "yol" } }]);
    const izinli = l.filter(([k]) => kapi(A, k, ctx) !== "yok");
    if (izinli.length > 2) bildir(A, izinli[0][0], { baslik: `${izinli.length} yeni ödül hazır`, govde: izinli.map(([, b]) => "· " + b.baslik).join("\n"), etiket: "forma-odul", hedef: izinli[0][1].hedef }, ctx);
    else for (const [k, b] of izinli) bildir(A, k, { ...b, etiket: "forma-odul-" + k }, ctx);
  }

  function saatIzle(A, d, bugun, od, ctx, now) {
    const s = ctx.s, r = ctx.r || {}; const yt = r.yatis ? dk(r.yatis) : null, kk = r.kalkis ? dk(r.kalkis) : 210;
    const gunDk = od ? od.bugunDkTop || od.bugunDk || 0 : ((d.antrenman || {})[bugun] || []).reduce((t, x) => t + (Number(x.dakika) || 0), 0);
    const b = (kat, kos, f) => { if (!A[kat] || !kos) return; if (kapi(A, kat, ctx) === "yok") return; if (!birKez(kat, bugun)) return; const x = f(); if (x) bildir(A, kat, x, ctx); };
    const sabah = A.sabahSaat ? dk(A.sabahSaat) : kk + 30;
    /* günaydın öğleden sonra denmez; sıradan hatırlatma başka bir haberin üstüne binmez */ const ferah = () => { const g = oku(GECMIS, [])[0]; return !g || now - g.t >= 35 * 60000; };
    b("sabah", s >= sabah && s < Math.max(720, sabah + 240), () => {
      const l = []; const B = (od && od.bildirim) || {};
      if (B.vade) l.push(`${B.vade} konunun tekrar günü geldi`);
      const odul = (B.paket || 0) + (B.sezon || 0) + (B.sandik || 0) + (B.cark || 0) + (B.gorev || 0) + (B.etk || 0); if (odul) l.push(`${odul} ödül toplanmayı bekliyor`);
      if (od && od.seri) l.push(`Seri ${od.seri} gün${od.seriSonraki ? ` · ${od.seriSonraki - od.seri} gün sonra ${od.seriSonraki}` : ""}`);
      try { const ib = ibAl(d); const k = Math.round((new Date(ib.oturum.ilkSinav + "T12:00:00") - new Date(bugun + "T12:00:00")) / 864e5); if ([365, 300, 250, 200, 150, 120, 100, 90, 75, 60, 50, 45, 40, 30, 25, 21, 14, 10, 7, 6, 5, 4, 3, 2, 1].includes(k)) l.unshift(`İlk sınava ${k} gün`); } catch (e) {}
      const uy = (d.uyku || []).some((u) => u && (u.tarih === bugun || u.tarih === gunEkle(bugun, -1))); if (!uy && (d.uyku || []).length) l.push("Dün geceki uykunu yazmadın");
      const gun = new Date(now).toLocaleDateString("tr-TR", { weekday: "long" });
      return { baslik: `Günaydın · ${gun}`, govde: l.length ? l.slice(0, 4).join("\n") : "Temiz bir sayfa. İlk seansı erken açarsan gün senin.", etiket: "forma-sabah", hedef: { s: "ana" } };
    });
    b("tarih", s >= dk(A.tarihSaat), () => {
      let l = []; try { l = takvimHesap(ibAl(d), bugun).acik.filter((x) => x.tur !== "diger" && [0, 1, 3, 7].includes(x.kalan)); } catch (e) {}
      if (!l.length) return null;
      return { baslik: l.some((x) => x.kalan === 0) ? "Bugün: " + l.find((x) => x.kalan === 0).ad : l.length === 1 ? "Yaklaşan tarih" : `${l.length} yaklaşan tarih`,
        govde: l.slice(0, 4).map((x) => `${x.ad}: ${x.kalan === 0 ? "bugün" : x.kalan === 1 ? "yarın" : x.kalan + " gün kaldı"}`).join("\n"), etiket: "forma-tarih", hedef: { ib: "takvim" }, kalici: l.some((x) => x.kalan <= 1) };
    });
    b("calisma", s >= dk(A.calismaSaat) && gunDk === 0 && !ctx.as && !ctx.etut && !y84Al(d).bek.length && ferah(), () => ({ baslik: "Bugün henüz çalışma yok", govde: "Kısa bir seansla başla ya da yaptığın çalışmayı yaz.", etiket: "forma-calisma", hedef: { elle: 1 } }));
    b("seri", yt != null && s >= yt - 120 && s < yt && od && od.seri > 0 && !od.bugunYapildi && !ctx.as, () => ({ baslik: `${od.seri} günlük serin tehlikede`, govde: "Bugün tek bir kayıt seriyi korur. Yirmi beş dakika yeter.", etiket: "forma-seri", hedef: { odak: 1 }, kalici: true }));
    b("checkin", s >= dk(A.checkinSaat) && ferah(), () => { let ib; try { ib = ibAl(d); } catch (e) { return null; } if (ib.zihin.gun[bugun]) return null; return { baslik: "Bugün nasıldın?", govde: "IB panosunda tek dokunuşla günün kaydını gir.", etiket: "forma-checkin", hedef: { ib: "zihin" } }; });
    b("yatis", yt != null && s >= yt - 15 && s < yt && !ctx.as, () => ({ baslik: "Yatış saatine 15 dakika", govde: `Bugünü kapatma zamanı. Yarın ${r.kalkis || "sabah"} taze başlarsın.${gunDk ? ` Bugün ${sureYazi(gunDk)} çalıştın.` : ""}`, etiket: "forma-yatis" }));
    b("hafta", yt != null && new Date(now).getDay() === 0 && s >= yt - 60 && s < yt, () => {
      const g = (od && od.sa && od.sa.gun) || {}; let bu = 0, gecen = 0; for (let i = 0; i < 7; i++) { bu += (g[gunEkle(bugun, -i)] || {}).dkG || 0; gecen += (g[gunEkle(bugun, -i - 7)] || {}).dkG || 0; }
      const ders = {}; for (let i = 0; i < 7; i++) for (const x of (d.antrenman || {})[gunEkle(bugun, -i)] || []) ders[x.pid] = (ders[x.pid] || 0) + (Number(x.dakika) || 0);
      const en = Object.entries(ders).sort((a, c) => c[1] - a[1])[0]; const enAd = en ? ((d.oyuncular || []).find((p) => p.id === en[0]) || {}).ad || en[0] : null;
      let ileri = 0; try { ileri = takvimHesap(ibAl(d), bugun).acik.filter((x) => x.kalan >= 1 && x.kalan <= 7 && x.tur !== "diger").length; } catch (e) {}
      const fark = gecen ? Math.round(((bu - gecen) / gecen) * 100) : null;
      return { baslik: "Haftanın özeti", govde: [`${sureYazi(bu)} çalıştın${fark != null ? ` (geçen haftaya göre ${fark >= 0 ? "+" : ""}%${fark})` : ""}`, enAd ? `En çok: ${enAd}` : null, (() => { try { const q = new Date(now), p = new Date(q.getFullYear(), q.getMonth(), q.getDate() - ((q.getDay() + 6) % 7), 12), w = oyunHafta(d, `${p.getFullYear()}-${String(p.getMonth() + 1).padStart(2, "0")}-${String(p.getDate()).padStart(2, "0")}`, () => 0, now); return w.oyun > 0 ? `Oyun: ${sureYazi(w.oyun)}${w.y ? `, ${w.y} yeşil kart` : ""}` : null; } catch (e) { return null; } })(), ileri ? `Önümüzdeki 7 günde ${ileri} sınav ya da teslim` : "Önümüzdeki hafta takvim boş", "Yeni haftanın planını Koç ekranında yaz"].filter(Boolean).join("\n"), etiket: "forma-hafta", hedef: { ib: "koc" } };
    });
  }

  /* ── haberci: uygulama kendisi seçer ── günde birkaç kez, işine yarayacaksa; yoksa susar */
  let akilBak = 0;
  function akilIzle(A, x, ctx, now) {
    const st0 = oku(AKIL, null) || { son: 0, gun: "", n: 0, tur: {} }; const son30 = ctx.as && st0.sonId && !st0.sonIs && ctx.as.bas - st0.son > 0 && ctx.as.bas - st0.son < 30 * 60000; if (son30) { yaz(AKIL, ogren(st0, st0.sonId, "is")); return; }
    if (!A.acik || !A.akil || !izinVar() || ctx.uykuda || ctx.as || ctx.oyun || onde() || now - akilBak < 240000) return; akilBak = now; const K = SIKLIK[A.akilSik] || SIKLIK.kararinda; const g = oku(GECMIS, [])[0];
    if (now - (st0.son || 0) < K.ara * 60000 || (st0.gun === x.bugun && st0.n >= K.gun) || (g && now - g.t < 35 * 60000)) return;
    let l = adaylar({ ...x, now }); if (ctx.etut) l = l.filter((q) => q.id === "onay"); const h = haberSec(l, st0, { now, bugun: x.bugun, esik: K.esik, grup: (id) => A["h_" + id] !== false }); if (!h) return;
    if (gonder({ baslik: h.baslik, govde: h.govde, etiket: "forma-haber", hedef: h.hedef, haber: h.id }, "akil", A)) yaz(AKIL, islendi(st0, h, { now, bugun: x.bugun }));
  }

  const x9g = () => { const x = al(); return x && x.gruplar; };
  /* menü çubuğundan tek dokunuşla: son kurduğun saatler, gün geçmediyse */ const etutOneri = (d, now) => { const a = y84Al(d).ayar, t = new Date(now), h = t.getHours() + t.getMinutes() / 60; if (a.bas == null || !(a.bit - h > 0.75)) return null; const bas = Math.max(a.bas, Math.ceil(h * 12) / 12), y = (v) => `${String(Math.floor(v + 1e-6)).padStart(2, "0")}.${String(Math.round((v % 1) * 60) % 60).padStart(2, "0")}`; return { bas, bit: a.bit, ad: `${y(bas)}–${y(a.bit)}` }; };
  /* canlı gösterge: sekme başlığı + Mac menü çubuğu, Dock ilerlemesi, rozet */
  function canli(A, d, bugun, od, ctx, now, x9) {
    const as = ctx.as; let metin = null, oran = -1, kisa = "", ek = null; const pAd = (pid) => { try { return pidBilgi(d, x9g(), pid).ad; } catch (q) { return "Ders"; } };
    const e = ctx.etut && !ctx.etut.bitti ? ctx.etut : null; if (e) { /* etüt: ders de mola da sayılır, sıradaki de yazar */
      const s = etutSimdi(e, now), ders = s.faz === "ders", sd = s.sonrakiDers || (s.faz === "once" ? e.blok[0] : null); const AD = { once: "İlk zil", mola: "Mola", ogle: "Öğle arası", kapanis: "Gün kapanışı", cagri: "Mola bitti" }; const ad = ders ? pAd(s.b.pid) : AD[s.faz] || "Etüt";
      metin = s.faz === "cagri" ? "hazır" : s.kalan == null ? sayacYaz(s.gecen) : sayacYaz(s.kalan); oran = s.kalan == null ? -1 : Math.max(0, Math.min(1, s.oran || 0)); kisa = ders ? ad.split(" ")[0].slice(0, 8) : s.faz === "once" ? "İlk zil" : s.faz === "ogle" ? "Öğle" : "Mola"; ek = { faz: s.faz, ad, sonra: sd ? `${saatAdi(sd.bas)} ${pAd(sd.pid)}` : "", bit: s.b && s.b.bit ? saatAdi(s.b.bit) : "", renk: ders ? (() => { try { return pidBilgi(d, x9g(), s.b.pid).renk; } catch (q) { return "#ffb24d"; } })() : "#8dffac" };
    } else if (!as && ctx.oyun) { /* oyun pomodorosu: aynı sayaç, kendi düğmeleri */
      const q = ctx.oyun; metin = q.sayi; oran = q.oran; kisa = q.faz === "ara" ? "Devre arası" : q.ad.split(" ")[0].slice(0, 8); ek = { oyun: 1, faz: q.faz, ad: q.ad, sonra: "", bit: "", alt: q.alt, ana: q.ana, uz: q.uz, mola: q.mola, renk: q.faz === "duduk" || q.faz === "gec" ? "#ffb24d" : "#5fe0d5" };
    } else if (as) {
      const aktif = y.odakAktifMs(as, now), hedefMs = (Number(as.hedef) || 50) * 60000; const p = (d.oyuncular || []).find((x) => x.id === as.pid) || {};
      kisa = pAd(p.id).split(" ")[0].slice(0, 8);
      if (ctx.durakli) { const pb = as.duraklar[as.duraklar.length - 1][0]; metin = `❚❚ ${sayac(now - pb)}`; }
      else metin = aktif < hedefMs ? sayac(hedefMs - aktif) : `+${sayac(aktif - hedefMs)}`;
      oran = Math.min(1, aktif / hedefMs);
    }
    if (typeof document !== "undefined") {
      if (eskiBaslik == null) eskiBaslik = document.title;
      const t = ek && A.baslik ? `${ek.faz === "ders" ? "◉ " : ek.oyun ? "▣ " : ""}${metin} · ${ek.ad}${ek.faz !== "ders" && ek.sonra ? `, sonra ${ek.sonra}` : ""} — FORMA` : as && A.baslik ? `${ctx.durakli ? "" : "◉ "}${metin} · ${ctx.ders} — FORMA` : eskiBaslik; if (document.title !== t) document.title = t;
    }
    const M = mac(); if (!M || !M.durum) return;
    const B = (od && od.bildirim) || {}; const odul = (B.paket || 0) + (B.sezon || 0) + (B.sandik || 0) + (B.cark || 0) + (B.gorev || 0) + (B.etk || 0);
    let sonraki = null; try { const x = takvimHesap(ibAl(d), bugun).acik.find((q) => q.tur !== "diger"); if (x) sonraki = `${x.ad} · ${x.kalan === 0 ? "bugün" : x.kalan === 1 ? "yarın" : x.kalan + " gün"}`; } catch (e) {}
    const paket = { mac: A.menuSkor !== false && x9 ? x9 : null, odak: ek ? { metin: A.menuSayac ? `${kisa} ${metin}` : "", oran: A.ilerleme ? oran : -1, durakli: false, ders: ek.ad, ...(ek.oyun ? { oyun: 1, alt: ek.alt, ana: ek.ana, uz: ek.uz, mola: ek.mola } : { etut: 1 }), faz: ek.faz, sonra: ek.sonra, bit: ek.bit, sayi: metin, renk: ek.renk } : as ? { metin: A.menuSayac ? `${kisa} ${metin}` : "", oran: A.ilerleme ? oran : -1, durakli: !!ctx.durakli, ders: ctx.ders, sayi: metin, renk: "#ffb24d" } : null, muzik: (() => { const m = muzikDurum(); return { calan: !!m.calan, id: m.id, ad: m.ist ? m.ist.ad : "", parca: m.calan && m.parca ? m.parca.ad : "" }; })(), ist: ISTASYON.map((q) => [q.id, q.ad]), oneri: !ek && !as ? etutOneri(d, now) : null, rozet: A.rozet && odul ? String(odul) : "",
      bilgi: [`Bugün ${sureYazi(od ? od.bugunDkTop || od.bugunDk || 0 : 0)}${od && od.seri ? ` · seri ${od.seri} gün` : ""}`, odul ? `${odul} ödül bekliyor` : null, sonraki ? `Sıradaki: ${sonraki}` : null].filter(Boolean) };
    const j = JSON.stringify(paket); if (j !== sonMac) { sonMac = j; try { M.durum(paket); } catch (e) {} }
  }

  function tik(tam) {
    let x; try { x = al(); } catch (e) { return; } if (!x || !x.d) return;
    const { d, bugun } = x; const A = bildirimAyar(); const now = Date.now(); const t = new Date(now);
    let r = {}; try { r = y.ritimAl(d); } catch (e) {}
    const as = d.oyun && d.oyun.aktifSeans; const durakli = as ? y.odakDurakli(as) : false;
    let uykuda = false; try { uykuda = y.gecSaatMi(t.getHours(), r); } catch (e) {}
    const p = as ? (d.oyuncular || []).find((q) => q.id === as.pid) : null;
    const e0 = etutAl(d), etut = e0 && !e0.bitti && now < (e0.bit || now + 1) + 600000 ? e0 : null; const ctx = { as, durakli, uykuda, r, etut, oyun: etut ? null : oyunSatir(d, now), s: t.getHours() * 60 + t.getMinutes(), ders: p ? (() => { try { return pidBilgi(d, x.gruplar, p.id).ad; } catch (e) { return p.ad; } })() : "Odak" };
    let od = null; if (as || tam || mac()) { try { od = y.oyunDurum(d, bugun); } catch (e) {} }
    try { odakIzle(A, d, bugun, od, ctx, now); } catch (e) {}
    if (tam) { try { farkIzle(A, d, bugun, od, ctx); } catch (e) {} try { saatIzle(A, d, bugun, od, ctx, now); } catch (e) {} try { akilIzle(A, x, ctx, now); } catch (e) { console.error("haberci", e); } }
    try { canli(A, d, bugun, od, ctx, now, x.mac || null); } catch (e) {}
  }
  let iv = null, n = 0;
  return {
    basla() { if (iv) return; setTimeout(() => { sonTam = Date.now(); tik(true); }, 6000); iv = setInterval(() => { let as = null; try { const x = al(); as = x && x.d && ((x.d.oyun && x.d.oyun.aktifSeans) || (etutAl(x.d) && !etutAl(x.d).bitti) || oyunAl(x.d)); } catch (e) {} n++; const tam = Date.now() - sonTam > 30000; if (tam) sonTam = Date.now(); if (as || tam || n % 5 === 0) tik(tam); }, 1000); },
    dur() { clearInterval(iv); iv = null; },
    simdi() { sonTam = Date.now(); tik(true); },
  };
}

/* etüt zilleri: uygulama arkadaysa haber verir; hepsi aynı etiketi taşır, yenisi eskisinin yerine geçer */
const ZIL = {
  etutIlk: ["etutCagri", (o) => ["Beş dakika sonra ilk zil", `${o.ders}, ${o.saat}. Suyunu al, masana geç.`]],
  etutDers: ["etutDers", (o) => [o.n > 1 ? `${o.no}. ders: ${o.ders}` : `Ders başladı: ${o.ders}`, [o.konu ? `Konu: ${o.konu}` : null, o.saat ? `Mola ${o.saat}` : "Süren kaydediliyor"].filter(Boolean).join(". ") + "."]],
  etutMola: ["etutMola", (o) => [`Mola: ${o.dk} dakika`, [o.yazilan ? `${o.ders}: ${o.yazilan} dakika yazıldı` : o.soru ? `${o.ders} onayını bekliyor: masada mıydın?` : null, o.sonra ? `${o.saat} ${o.sonra}` : null].filter(Boolean).join(". ").replace(/\?\. /, "? ")]],
  etutOgle: ["etutMola", (o) => [`Öğle arası: ${o.dk} dakika`, [o.yazilan ? `${o.ders}: ${o.yazilan} dakika yazıldı` : null, o.sonra ? `${o.saat} ${o.sonra}` : null].filter(Boolean).join(". ")]],
  etutCagri: ["etutCagri", (o) => (o.kendi ? ["Mola bitti", "Defterin açık. Oturunca dersi başlat."] : [`Bir dakika sonra ${o.sonra}`, `${o.konu ? `${o.konu}. ` : ""}Masana dön, zil ${o.saat} çalacak.`])],
  etutKapanis: ["etutMola", (o) => ["Dersler bitti", `${o.dk ? `Bugün ${sureYazi(o.dk)} yazıldı. ` : ""}Yarının ilk işini yaz, defteri kapat.`]],
  etutBitti: ["etutBitti", (o) => [o.dk ? `Etüt bitti: ${sureYazi(o.dk)}` : "Etüt bitti", `${o.n > 1 && o.ok ? (o.ok >= o.n ? `${o.n} dersin hepsi yazıldı. ` : `${o.n} dersin ${o.ok} tanesi yazıldı. `) : ""}${o.bek ? `${o.bek} ders onayını bekliyor.` : "Fişin masada."}`]],
};
/* oyun pomodorosu: düdükler uygulama arkadayken de duyulur; süren oyunla ilgili oldukları için gece de gelir */
const OYUN = {
  yari: ["oyunDuduk", (o) => [`${o.no}. yarı başladı`, `${o.ad}. ${o.son ? "Son düdük" : "Devre arası"} ${o.bit}.`]],
  ara: ["oyunDuduk", (o) => [`Devre arası: ${o.dk} dakika`, `Kalk, uzağa bak, su iç. Oyun ${o.bit} olunca sürer.`]],
  son5: ["oyunDuduk", (o) => ["Son beş dakika", `${o.ad} ${o.son} olunca biter. Yeni maça başlama, kaydını al.`]],
  duduk: ["oyunSon", (o) => ["Son düdük", `${o.dk} dakika doldu. ${o.kart ? "Üç dakika içinde bırakırsan yeşil kart senin." : o.kalan < 0 ? `Bugünkü hakkını ${sureYazi(-o.kalan)} aştın.` : "Kaydını al ve bırak."}`, 1]],
  gec: ["oyunSon", (o) => [`Düdük ${o.dk} dakika önce çaldı`, `${o.ad} ${o.son} saatinde bitecekti. Hâlâ oynuyorsan dakikalar yazılıyor.`, 1]],
  cevapsiz: ["oyunSon", (o) => ["Ne zaman bıraktın?", `${o.ad} için düdük cevapsız kaldı. Tek dokunuşla yaz.`]],
  donus: ["oyunSon", () => ["Sandığın gümüşe döndü", "Oyundan kalkıp derse oturdun. Yeşil kartın ödülü büyüdü."]],
  plansiz: ["oyunPlansiz", (o) => [`${o.ad}: ${o.dk} dakika oldu`, o.kalan > 0 ? `Süre kurmadın. Bugün ${sureYazi(o.kalan)} hakkın var; düdüğü ben çalayım mı?` : "Bugünkü oyun hakkın doldu. Burada bırakmak iyi olur."]],
  dersteyken: ["oyunPlansiz", (o) => ["Ders sürüyor", `${o.ad} önde görünüyor. Oyun hakkın yerinde duruyor, ders bitince açarsın.`]],
};
export function oyunBildir(ne, o) { const A = bildirimAyar(), z = OYUN[ne]; if (!z || !A.acik || !A[z[0]] || !izinVar() || (onde() && !A.onde)) return false; const [baslik, govde, kalici] = z[1](o); return gonder({ baslik, govde, etiket: "forma-oyun", kalici: !!kalici, hedef: { oyun: 1 } }, z[0], A, { odak: true }); }
export function etutBildir(ne, o) { const A = bildirimAyar(), z = ZIL[ne]; if (!z || !A.acik || !A[z[0]] || !izinVar() || (onde() && !A.onde)) return false; const [baslik, govde] = z[1](o); return gonder({ baslik, govde, etiket: "forma-etut", hedef: { etut: 1 } }, z[0], A, { odak: true }); }
/* kurulum ekranı: zil başka penceredeyken de duyulsun mu */
export const bildirimAcik = () => { const A = bildirimAyar(); return !destek() ? null : A.acik && izinVar(); };
export async function bildirimAc() { if (!destek()) return false; let p = Notification.permission; if (p !== "granted") { try { p = await Notification.requestPermission(); } catch (e) {} } if (p !== "granted") return false; ayarYaz({ ...bildirimAyar(), acik: true }); return true; }
/* mola bitti: uygulama arkadaysa bir kez haber verilir */ export const molaBildir = (govde) => { const A = bildirimAyar(); if (!A.acik || onde()) return; gonderHam({ baslik: "Tren peronda bekliyor", govde, etiket: "forma-mola" }, A); };
export const bildirimDene = () => gonder({ baslik: "Deneme bildirimi", govde: "Bunu görüyorsan her şey çalışıyor.", etiket: "forma-deneme" }, "deneme", bildirimAyar());

/* ── panel ── */
export function BildirimPaneli({ kapat, git, al }) {
  const [A, setA] = useState(bildirimAyar); const [izin, setIzin] = useState(destek() ? Notification.permission : "yok"); const [sek, setSek] = useState("ayar");
  const [gecmis, setGecmis] = useState(() => oku(GECMIS, [])); const [ne, setNe] = useState(null);
  /* şu an elinde olan bütün haberler, puan sırasıyla: neyi neden söylediği açık olsun */ const neDer = () => { if (ne) { setNe(null); return; } const x = al && al(); if (!x) { setNe([]); return; } const now = Date.now(); const l = adaylar({ ...x, now }).filter((q) => A["h_" + q.grup] !== false).sort((a, b) => b.puan - a.puan); setNe(l.map((q) => ({ id: q.id + (q.alt || ""), h: haberSec([{ ...q, sogu: 0, alt: null }], null, { now, bugun: x.bugun }) })).filter((q) => q.h)); };
  useEffect(() => { const f = () => setGecmis(oku(GECMIS, [])); window.addEventListener("forma-bildirim-gecmis", f); return () => window.removeEventListener("forma-bildirim-gecmis", f); }, []);
  const u = (p) => { const y = { ...A, ...p }; setA(y); ayarYaz(y); };
  useEffect(() => { const f = (e) => { if (e.key === "Escape") kapat(); }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [kapat]);
  const ac = async () => { if (!destek()) return; let p = Notification.permission; if (p !== "granted") { try { p = await Notification.requestPermission(); } catch (e) {} } setIzin(p); if (p === "granted") { const y = { ...A, acik: true }; setA(y); ayarYaz(y); gonder({ baslik: "Bildirimler açık", govde: "FORMA sana buradan haber verecek.", etiket: "forma-deneme" }, "deneme", y); } };
  const aktif = A.acik && izin === "granted"; const M = mac();
  const Anahtar = ({ k, ad, alt, ek }) => <div className="el-satir" style={{ alignItems: "center", flexWrap: "wrap" }}>
    <button type="button" className="el-cip" role="switch" aria-checked={!!A[k]} aria-pressed={!!A[k]} aria-label={ad} onClick={() => u({ [k]: !A[k] })} style={{ minWidth: 86 }}>{A[k] ? "Açık" : "Kapalı"}</button>
    <span style={{ flex: "1 1 180px" }}><b style={{ fontWeight: 700 }}>{ad}</b><br /><small>{alt}</small></span>{ek}</div>;
  const saatGirdi = (k) => <input type="time" className="el-girdi" style={{ width: 136, minHeight: 46 }} value={A[k] || ""} aria-label="Saat" onChange={(e) => u({ [k]: e.target.value })} />;
  const zaman = (t) => { const x = new Date(t); const bug = new Date(); return (x.toDateString() === bug.toDateString() ? "" : x.toLocaleDateString("tr-TR", { day: "numeric", month: "short" }) + " ") + x.toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" }); };
  return <div className="el-perde" onPointerDown={(e) => { if (e.target === e.currentTarget) kapat(); }}>
    <div className="el-kutu" role="dialog" aria-modal="true" aria-labelledby="bl-b" >
      <div className="el-bas"><div><h2 id="bl-b">Bildirimler</h2><p>{M ? "FORMA kapalıyken de gelir: pencereyi kapatsan, Cmd+Q'ya bassan, Mac'i yeniden başlatsan da." : "Uygulama açıkken çalışır."} Uyku pencerende yalnız açık bir odak seansıyla ilgili haber gelir.</p></div><button type="button" className="el-x" onClick={kapat} aria-label="Kapat">Kapat</button></div>
      {izin === "yok" ? <div className="el-not">Bu tarayıcı bildirim desteklemiyor.</div>
        : izin === "denied" ? <div className="el-not">Bildirim izni kapalı. Sistem Ayarları › Bildirimler'den FORMA'ya (ya da tarayıcına) izin ver, sonra bu pencereyi yeniden aç.</div>
        : !aktif ? <button type="button" className="el-kaydet" onClick={ac}>Bildirimleri aç</button>
        : <div className="el-alt" style={{ borderTop: "none", paddingTop: 0 }}><span className="el-not el-iyi">Bildirimler açık</span><span style={{ display: "flex", gap: 8 }}><button type="button" className="el-cip" onClick={bildirimDene}>Deneme gönder</button><button type="button" className="el-cip" onClick={() => u({ acik: false })}>Hepsini kapat</button></span></div>}
      <div className="el-cipler" role="tablist"><button type="button" role="tab" className="el-cip" aria-pressed={sek === "ayar"} aria-selected={sek === "ayar"} onClick={() => setSek("ayar")}>Ayarlar</button><button type="button" role="tab" className="el-cip" aria-pressed={sek === "centik"} aria-selected={sek === "centik"} onClick={() => setSek("centik")}>Çentik ve menü çubuğu</button><button type="button" role="tab" className="el-cip" aria-pressed={sek === "gecmis"} aria-selected={sek === "gecmis"} onClick={() => setSek("gecmis")}>Geçmiş{gecmis.length ? ` (${gecmis.length})` : ""}</button></div>
      {sek === "ayar" && <div style={{ display: "grid", gap: 0 }}>
        {M && M.haber && <MacAyar />}
        <div><span className="el-etk" style={{ marginBottom: 2, fontSize: 22, marginTop: 14 }}>Dilediğince</span><small style={{ color: "#454b58" }}>FORMA günün gidişine bakar, işine yarayacak bir şey bulursa yazar, bulamazsa susar. Bastığın ve ardından çalıştığın türleri daha çok gönderir. Ders sürerken yazmaz.</small></div>
        <Anahtar k="akil" ad="FORMA kendi seçsin" alt="Ders önerisi, yaklaşan gol, hatırlama sorusu, rekor, unutulan ders" />
        {A.akil && <><div className="el-cipler" role="radiogroup" aria-label="Ne sıklıkta" style={{ margin: "4px 0 2px" }}>{Object.entries(SIKLIK).map(([id, q]) => <button key={id} type="button" role="radio" className="el-cip" aria-checked={A.akilSik === id} aria-pressed={A.akilSik === id} onClick={() => u({ akilSik: id })}>{q.ad}</button>)}</div><small style={{ color: "#454b58" }}>{(SIKLIK[A.akilSik] || SIKLIK.kararinda).not}.</small>
          {HGRUP.map(([id, ad, alt]) => <Anahtar key={id} k={"h_" + id} ad={ad} alt={alt} />)}
          <div style={{ marginTop: 10 }}><button type="button" className="el-cip" aria-expanded={!!ne} onClick={neDer}>{ne ? "Listeyi kapat" : "Şu an ne derdi?"}</button></div>
          {ne && <div className="el-liste" data-haber="1">{ne.length ? ne.map(({ id, h }) => <button key={id} type="button" className="el-satir" data-id={h.id} style={{ border: "none", textAlign: "left", cursor: h.hedef ? "pointer" : "default", color: "inherit", font: "inherit" }} onClick={() => { if (h.hedef && git) { kapat(); git(h.hedef); } }}><span><b style={{ fontWeight: 700 }}>{h.baslik}</b><br /><small>{h.govde}</small></span></button>) : <div className="el-not" style={{ color: "#454b58" }}>Şu an söyleyecek yararlı bir şeyi yok, susardı.</div>}</div>}</>}
        {BKAT.map((k, i) => k.grup ? <div key={"g" + i} style={{ marginTop: i ? 8 : 0 }}><span className="el-etk" style={{ marginBottom: 2, fontSize: 22, marginTop: 14 }}>{k.grup}</span><small style={{ color: "#454b58" }}>{k.ac}</small></div>
          : <Anahtar key={k.id} k={k.id} ad={k.ad} alt={k.alt} ek={k.saat ? saatGirdi(k.saat) : k.mola ? <select className="el-girdi" style={{ width: 110, minHeight: 46 }} value={A.molaDk} aria-label="Mola süresi" onChange={(e) => u({ molaDk: Number(e.target.value) })}>{[3, 5, 10, 15, 20].map((m) => <option key={m} value={m}>{m} dk</option>)}</select> : null} />)}
        {!A.sabahSaat && <small style={{ color: "#454b58" }}>Sabah brifingi saati boşsa kalkış saatinden 30 dakika sonra gelir.</small>}
        <div style={{ marginTop: 8 }}><span className="el-etk" style={{ fontSize: 22, marginTop: 14 }}>Davranış</span></div>
        <Anahtar k="ses" ad="Ses" alt="Kapalıyken bildirimler sessiz gelir; görsel uyarı hep var" />
        <Anahtar k="biriktir" ad="Odaktayken biriktir" alt="Seans sürerken ödül ve gün bildirimleri bekler, seans bitince tek özet gelir" />
        <Anahtar k="onde" ad="Uygulama öndeyken de ödül bildirimi" alt="Kapalıyken yalnız uygulama arka plandayken gelir" />
        <Anahtar k="baslik" ad="Sekme başlığında canlı sayaç" alt="Odak sırasında kalan süre pencere ya da sekme adında görünür" />
        {M && <><div style={{ marginTop: 8 }}><span className="el-etk" style={{ fontSize: 22, marginTop: 14 }}>Mac</span></div>
          <Anahtar k="menuSkor" ad="Menü çubuğunda haftanın skoru" alt="Pencere kapalıyken de durur: 2–1 gibi" /><Anahtar k="menuSayac" ad="Menü çubuğunda canlı sayaç" alt="Çalışırken skorun yerini alır: MATH 18:42" />
          <Anahtar k="ilerleme" ad="Dock simgesinde ilerleme çubuğu" alt="Seans hedefe yaklaştıkça dolar" />
          <Anahtar k="rozet" ad="Dock rozeti" alt="Toplanmayı bekleyen ödül sayısı" /></>}
      </div>}
      {sek === "centik" && <CentikPaneli />}
      {sek === "gecmis" && <div className="el-liste">{gecmis.length ? gecmis.map((g) => <button key={g.id} type="button" className="el-satir" style={{ border: "none", textAlign: "left", cursor: g.hedef ? "pointer" : "default", color: "inherit", font: "inherit" }} onClick={() => { if (g.hedef && git) { git(g.hedef); kapat(); } }}>
          <span><b style={{ fontWeight: 700 }}>{g.baslik}</b><br /><small style={{ whiteSpace: "pre-line" }}>{g.govde}</small></span><small style={{ whiteSpace: "nowrap" }}>{zaman(g.t)}</small></button>)
        : <div className="el-not" style={{ color: "#454b58" }}>Henüz bildirim gönderilmedi.</div>}
        {gecmis.length > 0 && <button type="button" className="el-cip" style={{ justifySelf: "start" }} onClick={() => { yaz(GECMIS, []); setGecmis([]); }}>Geçmişi temizle</button>}</div>}
    </div></div>;
}
