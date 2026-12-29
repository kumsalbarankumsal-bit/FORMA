/* ETÜT KATMANI · programı yürüten el. Saniyede bir saate bakar: zili çalar, dersi açar, dakikayı yazar, molayı verir, derse geri çağırır.
   Uygulamanın her yerinde çalışır; ekran küçükken köşedeki tabela sayar. Hesap etut.js'te, ekran etutEkran.jsx'te, dış kapı etutHat.js'te.
   Yazma yolu (yaz) yalnız burada: başka ekranların eski kayıtla yazması programı bozamaz (etut.js: etutKoru).
   Bu cihazda kalanlar: forma:etut (salonun ışığı, ekran açık kalsın, öne gel, müzik) · forma:etut:iz (masada olduğunun izi, uyku boşlukları, günün kazancı) */
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import * as E from "../etut.js";
import { cal, etut as sesEtut } from "../ses.js";
import { muzikCal, muzikDur, muzikDurum, muzikFaz, muzikKis, disCalar } from "../ses/calisma.js";
import { SEANS, golSay } from "./seansOrtak.jsx";
import { bugunDk } from "../siradaki.js";
import { pidBilgi, pidDers, dersPid } from "../beyin.js";
import { konuSirasi } from "../kureVeri.js";
import { DERS_SIRA } from "../../ib/veri.js";
import { y82Al } from "../kariyerVeri.js";
import { sozYaz } from "../yolculuk.js";
import { etutKapisi, canliYaz } from "../etutHat.js";
import { etutBildir } from "../../ib/bildirim.jsx";
import { EtutEkran, sayac, TUR_AD } from "./etutEkran.jsx";
import { EtutKurulum } from "./etutKurulum.jsx";
import { ETUT_CSS } from "./etutStil.js";
const { DK } = E; const LS = (k, v) => { try { if (v === undefined) { const x = window.localStorage.getItem(k); return x == null ? null : JSON.parse(x); } if (v === null) window.localStorage.removeItem(k); else window.localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} return null; };
const cihazAl = () => { try { return window.localStorage.getItem("forma:cihaz") || "bu"; } catch (e) { return "bu"; } }; const mac = () => (typeof window !== "undefined" && window.formaMac) || null;
const IZ = "forma:etut:iz", AYAR = "forma:etut", BOSLUK = 150 * 1000; const izYeni = (id, now) => ({ e: id, son: now, kay: 0, b: {}, bos: {}, kaz: {} });
/* günün kazancı ders ders toplanır; fişte tek satır olur */
const kazTopla = (K, l) => { for (const q of l) { const o = K[q.id], say = (x) => Number(String(x).replace(/[^\d]/g, "")) || 0; if (!o) K[q.id] = { ...q, n: say(q.sayi) }; else { const n = ["xp", "paket", "kupa", "gorev"].includes(q.id) ? o.n + say(q.sayi) : say(q.sayi); K[q.id] = { ...q, n, sayi: q.id === "xp" ? `+${n.toLocaleString("tr-TR")}` : /\./.test(String(q.sayi)) ? `${n}.` : n }; } } return K; };

export function EtutKatmani({ d, yaz, bugun, yard, api, H, git, acikYaz }) {
  const [acik, setAcik] = useState(false), [kur, setKur] = useState(null), [now, setNow] = useState(() => Date.now()), [hal, setHal] = useState({ son: null, haber: null, baslik: null, gol: null }), [ay, setAy] = useState(() => ({ isik: "oto", acikKal: true, oneGel: true, muzik: true, ...(LS(AYAR) || {}) }));
  const cihaz = useMemo(cihazAl, []), kontrol = useRef(null), iz = useRef(null), dok = useRef(0), uyR = useRef(""), golR = useRef({ b: null, n: 0 }), R = useRef({}); const e = E.etutAl(d), burada = !!e && e.cihaz === cihaz, suruyor = burada && !e.bitti;
  /* ders ve konu adları */
  const konuAd = useMemo(() => new Map((d.konular || []).filter(Boolean).map((k) => [k.id, k.ad])), [d.konular]); const bilgi = (b) => { const k = pidBilgi(d, api.gruplar, b.pid); return { ad: k.ad, renk: k.renk, konu: b.konuId ? konuAd.get(b.konuId) || "" : "", did: k.did }; };
  const dersler = useMemo(() => { const l = [], g = new Set(); for (const p of d.oyuncular || []) { if (!p || (p.kol !== "lig" && p.kol !== "milli")) continue; const k = pidBilgi(d, api.gruplar, p.id); if (g.has(k.ad)) continue; g.add(k.ad); l.push({ pid: p.id, ad: k.ad, renk: k.renk, s: k.did ? DERS_SIRA.indexOf(k.did) : 99 }); } return l.sort((a, b) => a.s - b.s); }, [d.oyuncular, api.gruplar]);
  const konuAl = useMemo(() => { const m = {}; return (pid) => { if (!pid) return []; if (!m[pid]) { let l = []; try { const did = pidDers(api.gruplar, pid); l = did ? konuSirasi(api.kh, did, 14) : []; } catch (x) {} m[pid] = l; } return m[pid]; }; }, [api.kh, api.gruplar]);
  const Y = useMemo(() => ({ baslat: (q, a, ms) => yard.odakBaslat(q, a, ms), bitir: (q, gun, ms) => { const r = yard.odakBitir(q, gun, ms, {}); if (r.seans) E.tazele(r.seans.id); return r; }, vazgec: (q) => yard.odakVazgec(q), ekle: (q, gun, s) => { E.tazele(s.id); const y = { ...q, antrenman: { ...(q.antrenman || {}), [gun]: [...((q.antrenman || {})[gun] || []), s] } }; return s.konuId ? yard.konuUygula(y, s.konuId, gun) : y; } }), []);
  const izAl = (id, n) => { if (iz.current && iz.current.e === id) return iz.current; const k = LS(IZ); return (iz.current = k && k.e === id ? { ...izYeni(id, n), ...k } : izYeni(id, n)); }; const izKay = () => { iz.current.kay = Date.now(); LS(IZ, iz.current); };
  const halYaz = (y) => setHal((h) => ({ ...h, ...y })); const hbT = useRef(0), bsT = useRef(0), glT = useRef(0); const haber = (t) => { clearTimeout(hbT.current); halYaz({ haber: { t, n: Date.now() } }); hbT.current = setTimeout(() => halYaz({ haber: null }), 5200); };
  const zil = (ad) => { muzikKis(2.8); cal(ad); }; const onde = () => { try { return document.visibilityState === "visible" && document.hasFocus(); } catch (x) { return false; } };
  /* kazançlar bir arada gelsin: ders yazılırken seviye ekranı araya girmez, etüt kapanınca gelir */ const birak = () => setTimeout(() => { const a = yard.arena; if (a.bekle) { const f = a.bekle; a.bekle = null; f(); } }, 500);
  R.current = { d, bugun, api, ay, acik, bilgi, e, git, konuAl, dersler, H };

  /* ══ OLAYLAR ══ zil + yazı + (uygulama arkadaysa) bildirim */
  const olayIs = (o, once, sonra) => {
    const { bilgi: bg, ay: A } = R.current, e1 = E.etutAl(sonra) || E.etutAl(once), n = Date.now(); if (!e1) return;
    if (o.ne === "dersBitti") { const k = bg(o.b); let kz = []; if (o.seans) { try { kz = yard.raporKazanc({ once: yard.oyunDurum(once, R.current.bugun), sonraD: sonra, seans: o.seans }, R.current.bugun); } catch (x) {} kazTopla(izAl(e1.id, n).kaz, kz); izKay(); } halYaz({ son: { id: o.b.id, ad: k.ad, dk: o.dk, renk: k.renk, kazanc: kz } }); return; }
    const s = E.simdi(e1, n), sd = s.sonrakiDers, sk = sd ? bg(sd) : null;
    if (o.ne === "ders") {
      const k = bg(o.b), no = E.dersNo(e1, o.i); muzikFaz("ders"); golR.current = { b: null, n: 0 }; if (!o.gec) zil("zilDers"); clearTimeout(bsT.current); halYaz({ son: null, baslik: { ust: e1.acik && no === 1 ? "Süre başladı" : `${no}. ders`, ad: k.ad, alt: o.b.niyet || k.konu || TUR_AD[o.b.tur] || "", n } }); bsT.current = setTimeout(() => halYaz({ baslik: null }), 4700);
      if (A.oneGel && !o.gec) { if (!onde()) { const M = mac(); if (M && M.goster) M.goster(); } setAcik(true); }
      if (!o.gec) etutBildir("etutDers", { id: o.b.id, ders: k.ad, konu: o.b.niyet || k.konu, no, n: E.dersSayisi(e1.blok), saat: o.b.bit ? E.saatAdi(o.b.bit) : null, dk: o.b.bit ? Math.round((o.b.bit - o.b.bas) / DK) : null }); return;
    }
    if (o.ne === "mola" || o.ne === "ogle") { muzikFaz("mola"); if (!o.gec) { zil("zilMola"); const L = E.y84Al(sonra).bek.filter((q) => q.e === e1.id), b0 = e1.blok[o.i - 1]; etutBildir(o.ne === "ogle" ? "etutOgle" : "etutMola", { id: o.b.id, dk: Math.round((o.b.bit - o.b.bas) / DK), ders: b0 && b0.pid ? bg(b0).ad : "", yazilan: b0 && b0.durum === "kayit" ? b0.dk : 0, soru: b0 && L.some((q) => q.b === b0.id), sonra: sk ? sk.ad : "", saat: sd ? E.saatAdi(sd.bas) : "" }); } return; }
    if (o.ne === "kapanis") { muzikFaz("mola"); if (!o.gec) { zil("zilSon"); etutBildir("etutKapanis", { id: o.b.id, dk: E.yazilanDk(e1) }); } return; }
    if (o.ne === "cagri") { if (!o.gec) { zil("zilCagri"); etutBildir("etutCagri", { id: o.b.id, sonra: "", kendi: 1 }); } return; }
    if (o.ne === "bitti") { muzikFaz("mola"); const z = E.ozetKur(sonra, e1); if (!o.gec && n - (e1.bitti || n) < 100 * 1000 && !e1.blok.some((b) => b.tip === "kapanis")) zil("zilSon"); setAcik(true); etutBildir("etutBitti", { id: e1.id, dk: z.dk, ok: z.ok, n: z.n, bek: E.y84Al(sonra).bek.filter((q) => q.e === e1.id).length }); return; }
    if (o.ne === "iptal") { setAcik(false); muzikDur(); }
  };
  const isle = (r, d0) => { if (r.d === d0 && !r.olay.length) return; if (r.olay.some((o) => o.seans)) yard.arena.rapor = Date.now(); if (r.d !== d0) yaz(r.d); for (const o of r.olay) { try { olayIs(o, d0, r.d); } catch (x) { console.error("etüt olayı", x); } } };
  const C = () => ({ cihaz, Y, iz: iz.current ? iz.current.b : {}, bosluk: iz.current ? iz.current.bos : {} });

  /* ══ SANİYE ══ */
  const tik = useCallback(() => {
    const d0 = yard.dAl(); if (!d0) return; const n = Date.now(); setNow(n); if (E.yetim(d0)) { const { etut: _, ...as } = d0.oyun.aktifSeans; yaz({ ...d0, oyun: { ...d0.oyun, aktifSeans: as } }); return; }
    const e0 = E.etutAl(d0); if (!e0 || e0.bitti || e0.cihaz !== cihaz) return; const I = izAl(e0.id, n); if (n - I.son > BOSLUK) { I.bos = E.boslukHesap(e0, I.son, n, I.bos); I.son = n; izKay(); } I.son = n; if (n - I.kay > 20000) izKay(); isle(E.adim(d0, n, C()), d0);
    /* uyarılar: mola bitmeden bir dakika önce çağrı, ilk zilden beş dakika önce haber */
    const e1 = E.etutAl(yard.dAl()); if (!e1 || e1.bitti) return; const s = E.simdi(e1, n), bg = R.current.bilgi; if ((s.faz === "mola" || s.faz === "ogle") && s.kalan <= 60000 && s.kalan > 8000 && s.b.bit - s.b.bas > 100 * 1000 && uyR.current !== s.b.id) { uyR.current = s.b.id; const k = s.sonrakiDers ? bg(s.sonrakiDers) : null; zil("zilCagri"); haber(k ? `Bir dakika sonra ${k.ad}. Yerine dön.` : "Mola bitiyor. Yerine dön."); if (R.current.ay.oneGel) setAcik(true); etutBildir("etutCagri", { id: s.b.id, sonra: k ? k.ad : "", konu: s.sonrakiDers ? s.sonrakiDers.niyet || k.konu : "", saat: E.saatAdi(s.b.bit) }); }
    if (s.faz === "once" && s.kalan <= 5 * DK && s.kalan > 4 * DK && uyR.current !== "once" + e1.id) { uyR.current = "once" + e1.id; const k = bg(e1.blok[0]); zil("zilCagri"); haber(`Beş dakika sonra ilk zil: ${k.ad}`); etutBildir("etutIlk", { id: e1.id, ders: k.ad, saat: E.saatAdi(e1.blok[0].bas) }); }
    /* haftalık hedefin çeyreği bu derste doldu: tabelada gol, camın dışında uğultu */
    const as = E.etutSeansi(yard.dAl()), m = SEANS.v && SEANS.v.mac; if (as && m && !m.tatil) { const g = golSay(m, yard.odakAktifMs(as, n) / DK), G = golR.current; if (G.b !== as.id) golR.current = { b: as.id, n: g }; else if (g > G.n) { G.n = g; clearTimeout(glT.current); sesEtut({ gol: 1 }); halYaz({ gol: { biz: m.biz + g, onlar: m.onlar } }); glT.current = setTimeout(() => { sesEtut({ gol: 0 }); halYaz({ gol: null }); }, 9500); } }
  }, []);
  /* duvar saatinin saniyesine kilitli sayaç: hiçbir saniye atlanmaz */
  const calisiyor = !!(e || (d.oyun && d.oyun.aktifSeans) || kur); useEffect(() => { if (!calisiyor) return; let t = 0; const f = () => { t = setTimeout(f, 1000 - (Date.now() % 1000) + 12); tik(); }; f(); return () => clearTimeout(t); }, [calisiyor]);
  useEffect(() => { const d0 = E.bekTemizle(d, Date.now()); if (d0 !== d) yaz(d0); }, []);

  /* ══ MASADA OLDUĞUNUN İZİ ══ */
  const izVar = (n) => { const d0 = yard.dAl(), e0 = E.etutAl(d0); if (!e0 || e0.cihaz !== cihaz) return; const I = izAl(e0.id, n), s = E.simdi(e0, n); if (!e0.bitti && s.faz === "ders" && !I.b[s.b.id]) { I.b[s.b.id] = 1; izKay(); }
    /* zilden sonraki üç dakikada el değdi: ders boyunca masadaydın, soru sormaya gerek yok */ const k = E.y84Al(d0).bek.find((q) => q.e === e0.id && !q.kapali && !q.bos && n - q.s.ts < 180000); if (k) onayYap(k.id, k.oner, true); };
  const izR = useRef(null); izR.current = izVar; useEffect(() => { if (!burada) return; const f = () => { const n = Date.now(); if (n - dok.current < 1200) return; dok.current = n; izR.current(n); }; const l = ["pointermove", "pointerdown", "keydown", "wheel", "touchstart"]; l.forEach((o) => window.addEventListener(o, f, { passive: true, capture: true })); const M = mac(); const iv = M && M.bosta ? setInterval(() => { M.bosta().then((sn) => { if (sn < 60) izR.current(Date.now()); }).catch(() => {}); }, 20000) : 0; return () => { l.forEach((o) => window.removeEventListener(o, f, { capture: true })); clearInterval(iv); }; }, [burada]);
  const onayYap = (id, dk, sessiz) => { const d0 = yard.dAl(), k = E.y84Al(d0).bek.find((q) => q.id === id), r = E.onayla(d0, id, dk, Y); if (r.d === d0) return; if (r.seans) yard.arena.rapor = Date.now(); yaz(r.d); if (r.seans && k) { let kz = []; try { kz = yard.raporKazanc({ once: yard.oyunDurum(d0, R.current.bugun), sonraD: r.d, seans: r.seans }, R.current.bugun); } catch (x) {} if (iz.current && iz.current.e === k.e) { kazTopla(iz.current.kaz, kz); izKay(); } const b = R.current.bilgi({ pid: k.s.pid }); halYaz({ son: { id: k.b, ad: b.ad, dk: r.dk, renk: b.renk, kazanc: kz } }); if (!sessiz) cal("kart"); } else if (!sessiz) cal("tik"); };

  /* ══ ELLE ══ */
  const yap = (f) => { const d0 = yard.dAl(), e0 = E.etutAl(d0); if (e0) izAl(e0.id, Date.now()); const r = f(d0, Date.now()); isle(r.d ? r : { d: r, olay: [] }, d0); const ayni = (r.d || r) === d0; tik(); return !ayni; };
  const basla = (prog, ayar) => { const n = Date.now(); let d0 = yard.dAl(); if (!prog) return; const as = d0.oyun && d0.oyun.aktifSeans; /* süren bir tren yolculuğu varsa olduğu yerde yazılır */ if (as && !as.etut) { const r = yard.odakBitir(d0, R.current.bugun, n, {}); yard.arena.rapor = n; d0 = r.d; if (r.seans) setTimeout(() => haber(`Trendeki ${r.seans.dakika} dakikan yazıldı`), 5200); }
    let y = E.etutBaslat(d0, { ...prog, cihaz }); if (ayar) y = E.y84Yaz(y, { ayar: { ...E.y84Al(y).ayar, ...ayar } }); iz.current = izYeni(prog.id, n); LS(IZ, iz.current); uyR.current = ""; yaz(y); oniz.current = false; setKur(null); setAcik(true); if (ay.muzik && !muzikDurum().calan && !(disCalar() && disCalar().calan())) muzikCal(); tik(); izR.current(Date.now()); };
  const sureTut = (pid) => { const p = pid || (dersler[0] || {}).pid; if (!p) return; const n = Date.now(), y = E.y84Al(yard.dAl()).ayar; basla(E.programKur({ bas: n, pidler: [p], ders: y.ders || 50, mola: y.mola || 10, konuId: (konuAl(p)[0] || {}).id || null }, n), null); };
  const ayYaz = (q) => { const y = { ...ay, ...q }; setAy(y); LS(AYAR, y); };
  const eylem = { ...ay, isikSec: (v) => ayYaz({ isik: v }), acikKalSec: (v) => ayYaz({ acikKal: v }), oneGelSec: (v) => ayYaz({ oneGel: v }),
    mola: () => yap((q, n) => E.molaVer(q, n, C())), don: () => { yap((q, n) => E.derseDon(q, n)); izR.current(Date.now()); },
    uzat: (dk) => { if (yap((q, n) => E.uzat(q, dk, n))) { const s = E.simdi(E.etutAl(yard.dAl()), Date.now()); if (s.b && s.b.bit) haber(s.faz === "ders" ? `Ders ${E.saatAdi(s.b.bit)} saatine uzadı` : `Mola ${E.saatAdi(s.b.bit)} saatine uzadı`); cal("tik"); } else haber("Günün sonuna geldin, daha fazla uzamıyor"); },
    degis: (id, ek) => { yap((q, n) => E.dersDegis(q, id, ek, n, C())); cal("tik"); }, atla: (id) => { yap((q, n) => E.dersAtla(q, id, n)); cal("tik"); }, gunuBitir: () => { yap((q, n) => E.gunuBitir(q, n, C())); },
    onay: (id, dk) => onayYap(id, dk), onayHepsi: (l) => l.forEach((id) => { const k = E.y84Al(yard.dAl()).bek.find((q) => q.id === id); if (k) onayYap(id, k.oner); }), bastan: () => { yap((q, n) => E.bastanBeri(q, n)); haber("Sayaç dersin başına alındı"); },
    kapat: () => { const d0 = yard.dAl(); yaz(E.fisKapat(d0)); setAcik(false); muzikDur(); LS(IZ, null); iz.current = null; halYaz({ son: null }); birak(); }, yarinKur: () => { const d0 = yard.dAl(), a = E.y84Al(d0).ayar; yaz(E.fisKapat(d0)); setKur({ gun: 1, bas: a.bas ?? 9, bit: a.bit ?? 17 }); },
    yarin: (m) => { if (!m) return; const d0 = yard.dAl(), t = E.gunAdi(E.saatMs(R.current.bugun, 12) + E.GUN_MS), eski = y82Al(d0).sozler[t]; if (eski && eski.metin === m) return; const did = (eski && eski.did) || ((H && H.koc.dagitim[0]) || {}).id || "mat"; yaz(sozYaz(d0, t, { did, metin: m })); haber("Yarın defterin bununla açılacak"); }, kazancAc: (q) => { eylem.kapat(); git(q.git, q.a); } };
  /* kurulumda seçilen müzik hemen duyulur; kurmadan çıkarsan susar */ const oniz = useRef(false); const muzikSec = (id) => { cal("tik"); if (!id) { ayYaz({ muzik: false }); muzikDur(); oniz.current = false; return; } if (!muzikDurum().calan) oniz.current = true; ayYaz({ muzik: true }); muzikCal(id); };
  const eylemR = useRef(eylem); eylemR.current = eylem; const kucult = () => { setAcik(false); birak(); };

  /* ══ KAPI ══ uygulamanın her yerinden açılır */
  const kapi = useRef(null); kapi.current = (a) => { const d0 = yard.dAl(), e0 = E.etutAl(d0); if (e0 && e0.cihaz === cihaz) { if (a.eylem) { const f = eylemR.current[a.eylem]; f && f(); return; } setKur(null); setAcik(true); return; } if (a.eylem) return; if (a.sure === 1) { sureTut(a.pid); return; } let q = { ...a }; if (a.saat) { const x = new Date(), h = x.getHours() + x.getMinutes() / 60; q = { ...a, ...a.saat, ...(a.saat.simdi ? { bas: h, bit: Math.min(24, a.saat.bit || h + a.saat.sure) } : {}) }; } setKur(q); };
  useEffect(() => etutKapisi((a) => kapi.current(a)), []); useEffect(() => { acikYaz && acikYaz(acik || !!kur); }, [acik, !!kur]);
  /* uygulama açıldığında program sürüyorsa salon kendiliğinden gelir */ useEffect(() => { if (burada) setAcik(true); }, []);
  /* salonun sesi, ekranın açık kalması */ const gorunur = !!kur || (acik && burada); useEffect(() => { if (!gorunur) return; sesEtut({ gol: 0 }); return () => sesEtut(null); }, [gorunur]);
  useEffect(() => { if (!(acik && suruyor && ay.acikKal)) return; let k = null, bit = false; const al = async () => { try { if (!bit && document.visibilityState === "visible" && navigator.wakeLock) { k = await navigator.wakeLock.request("screen"); if (bit) k.release(); } } catch (x) {} }; al(); document.addEventListener("visibilitychange", al); const M = mac(); M && M.uyanik && M.uyanik(true); return () => { bit = true; document.removeEventListener("visibilitychange", al); try { k && k.release(); } catch (x) {} M && M.uyanik && M.uyanik(false); }; }, [acik, suruyor, ay.acikKal]);
  /* üst çubuktaki canlı süre */ const asQ = d.oyun && d.oyun.aktifSeans, asDk = asQ ? yard.odakAktifMs(asQ, now) / DK : 0, topDk = useMemo(() => bugunDk(d, bugun, api.uykuda), [d.antrenman, bugun]) + asDk; const s = e ? E.simdi(e, now) : null; const cAd = asQ ? bilgi(asQ) : null; useEffect(() => { canliYaz({ dk: Math.floor(topDk), on: asQ ? "ders" : suruyor && s && s.faz !== "once" ? "mola" : "", ad: cAd ? cAd.ad : "", renk: cAd ? cAd.renk : "#8dffac" }); });

  const halQ = { ...hal, bugunDk: topDk, yarin: (y82Al(d).sozler[E.gunAdi(E.saatMs(bugun, 12) + E.GUN_MS)] || {}).metin || "", gunKazanc: iz.current && e && iz.current.e === e.id ? Object.values(iz.current.kaz) : [] };
  const B = SEANS.v; const ort = { d, now, bugun, bilgi, dersler, konuAl, B, hal: halQ, eylem, kontrol, kucult };
  return <><style>{ETUT_CSS}</style>
    {gorunur && <EtutEkran {...ort} e={burada ? e : null} s={burada ? s : null} kurulum={kur ? <EtutKurulum {...{ d, now, bugun, H, B, bilgi, dersler, konuAl }} muzikIste={ay.muzik} muzikSec={muzikSec} onay={eylem.onay} pidler={(did) => dersPid(api.gruplar, did)} ritim={(t) => { try { return api.ritim(t); } catch (x) { return null; } }} basla={basla} sureTut={sureTut} kapat={() => { setKur(null); if (oniz.current) muzikDur(); oniz.current = false; }} ilk={kur.bas != null || kur.gun ? kur : null} /> : null} />}
    {!gorunur && suruyor && <Mini s={s} e={e} bilgi={bilgi} ac={() => setAcik(true)} />}
    {!gorunur && e && !burada && !e.bitti && now < (e.bit || e.bas + 6 * E.SA) && <div className="et-mini"><button type="button" onClick={() => { yaz(E.devral(yard.dAl(), cihaz)); setAcik(true); }}><i style={{ "--r": "#dfe4ee" }} />Etüt başka cihazında sürüyor<u />Buradan devam et</button></div>}
  </>;
}
/* küçültülmüş etüt: köşedeki tabela */
function Mini({ s, e, bilgi, ac }) { const ders = s.faz === "ders", k = ders ? bilgi(s.b) : null, sk = s.sonrakiDers ? bilgi(s.sonrakiDers) : s.faz === "once" ? bilgi(e.blok[0]) : null; const ad = ders ? k.ad : s.faz === "once" ? `İlk zil: ${sk.ad}` : s.faz === "ogle" ? "Öğle arası" : s.faz === "kapanis" ? "Gün kapanışı" : s.faz === "cagri" ? "Mola bitti" : "Mola"; const t = s.faz === "cagri" ? "Hazır" : s.kalan == null ? sayac(s.gecen) : sayac(s.kalan); const cagri = s.faz === "cagri" || ((s.faz === "mola" || s.faz === "ogle") && s.kalan <= 60000);
  return <div className="et-mini" data-c={cagri ? 1 : 0} style={{ "--r": k ? k.renk : s.faz === "once" ? "#ffb24d" : "#8dffac" }}><button type="button" onClick={ac} aria-label={`${ad}, ${t}. Salona dön`}><i />{ad}<b role="timer">{t}</b><u />{cagri && sk ? `${sk.ad} için dön` : "Salona dön"}</button></div>; }
