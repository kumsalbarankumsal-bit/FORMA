/* OYUN KATMANI · oyunun saatini tutan el. Saniyede bir bakar: yarıları ayırır, devre arasını verir, son düdüğü çalar, kartı ve sandığı yazar.
   Uygulamanın her yerinde çalışır; oda küçükken köşedeki tabela sayar. Hesap konsol.js'te, ekran oyunEkran.jsx ve oyunKurulum.jsx'te, dış kapı etutHat.js'te.
   Ders her zaman önce gelir: ders başlarsa oyun olduğu yerde yazılıp kapanır, etüt sürerken oyun kurulmaz. */
import React, { useEffect, useMemo, useRef, useState } from "react";
import * as K from "../konsol.js";
import { DK, GUN_MS, gunAdi, saatMs, saatAdi, etutAl, simdi as etutSimdi } from "../etut.js";
import { cal } from "../ses.js";
import { SEANS } from "./seansOrtak.jsx";
import { bugunDk } from "../siradaki.js";
import { etutAc, etutKapisi, oyunKapisi, oyunCanliYaz } from "../etutHat.js";
import { oyunBildir } from "../../ib/bildirim.jsx";
import { OyunEkran, OyunMini } from "./oyunEkran.jsx";
import { OyunKurulum, HaftaPano } from "./oyunKurulum.jsx";
import { OYUN_CSS } from "./oyunStil.js";
const cihazAl = () => { try { return window.localStorage.getItem("forma:cihaz") || "bu"; } catch (e) { return "bu"; } }, macK = () => (typeof window !== "undefined" && window.formaMac) || null, acikKal = () => { try { return (JSON.parse(window.localStorage.getItem("forma:etut")) || {}).acikKal !== false; } catch (e) { return true; } };

export function OyunKatmani({ d, yaz, bugun, yard, api, acikYaz }) {
  const [acik, setAcik] = useState(false), [kur, setKur] = useState(null), [sonuc, setSonuc] = useState(null), [now, setNow] = useState(() => Date.now()), [hal, setHal] = useState({ haber: null, baslik: null }), [tos, setTos] = useState(null), [sorAc, setSorAc] = useState(true);
  const cihaz = useMemo(cihazAl, []), kontrol = useRef(null), tR = useRef({}), R = useRef({}); const m = K.macAl(d), s = m ? K.simdi(m, now) : null, oto = K.y86Al(d).oto;
  const dersDk = useMemo(() => { const c = {}; return (t) => (c[t] == null ? (c[t] = bugunDk(d, t, api.uykuda)) : c[t]); }, [d.antrenman, d.ritim, bugun]); const hakAl = (q, n) => K.hakHesap(q, bugun, bugunDk(q, bugun, api.uykuda), n), hak = K.hakHesap(d, bugun, dersDk(bugun), now);
  /* uyku penceresi: o saatten sonra kart çıkmaz */ const geceler = () => [-1, 0].map((i) => { const t = gunAdi(saatMs(bugun, 12) + i * GUN_MS); try { const z = api.ritim(t); return [saatMs(t, z.u0 > 12 ? z.u0 : z.u0 + 24), saatMs(t, 24 + z.u1)]; } catch (e) { return [Infinity, Infinity]; } });
  const yatisAl = (bas) => { let y = Infinity; for (const [a, b] of geceler()) { if (bas >= a && bas < b) return bas; if (a > bas) y = Math.min(y, a); } return y === Infinity ? null : y; }, yatis = yatisAl(now), geceMi = yatis != null && now > yatis - 30 * DK;
  R.current = { bugun, acik, kur };
  const haber = (t) => { clearTimeout(tR.current.h); setHal((h) => ({ ...h, haber: { t, n: Date.now() } })); tR.current.h = setTimeout(() => setHal((h) => ({ ...h, haber: null })), 5200); }, tost = (t) => { clearTimeout(tR.current.t); setTos({ t, n: Date.now() }); tR.current.t = setTimeout(() => setTos(null), 7000); };
  const baslik = (b) => { clearTimeout(tR.current.b); setHal((h) => ({ ...h, baslik: { ...b, n: Date.now() } })); tR.current.b = setTimeout(() => setHal((h) => ({ ...h, baslik: null })), 4700); };

  /* ══ OLAYLAR ══ düdük + yazı + (uygulama arkadaysa) bildirim */
  const olayIs = (o, d1) => {
    const m1 = K.macAl(d1); if (o.ne === "cevapsiz") { setSorAc(true); setAcik(false); oyunBildir("cevapsiz", { id: o.k.id, ad: o.k.ad || "Oyun" }); return; } if (!m1 || o.gecikti) return; const ad = m1.ad || "Oyun", son = saatAdi(K.sonDuduk(m1)), n = m1.blok.filter((b) => b.tip === "yari").length;
    if (o.ne === "yari") { cal("dudukBas"); baslik({ ust: o.ilk ? "Oyun başladı" : "Oyun sürüyor", ad: o.ilk ? ad : `${o.b.no}. yarı`, alt: `${n > 1 && o.ilk ? "1. yarı, son" : "Son"} düdük ${son}` }); if (!o.ilk) oyunBildir("yari", { no: o.b.no, ad, bit: saatAdi(o.b.bit), son: o.b.no === n }); return; }
    if (o.ne === "ara") { cal("oyunAra"); setAcik(true); oyunBildir("ara", { dk: Math.round((o.b.bit - o.b.bas) / DK), bit: saatAdi(o.b.bit) }); return; }
    if (o.ne === "son5") { cal("zilCagri"); haber("Son beş dakika. Yeni maça başlama, kaydını al."); oyunBildir("son5", { ad, son }); return; }
    if (o.ne === "duduk") { cal("oyunSon"); setAcik(true); const h = hakAl(d1, Date.now()); oyunBildir("duduk", { ad, dk: m1.dk + (m1.uz || 0), uz: !!m1.uz, kart: m1.hak == null || m1.dk <= m1.hak + K.TOLERANS, kalan: h.kalan }); return; }
    if (o.ne === "gec") { cal("dudukSon"); setAcik(true); oyunBildir("gec", { ad, dk: o.s.gecDk, son }); }
  };
  const tik = () => { const d0 = yard.dAl(); if (!d0) return; const n = Date.now(); setNow(n); const m0 = K.macAl(d0); if (!m0 || (m0.cihaz && m0.cihaz !== cihaz && n - K.sonDuduk(m0) < 60 * DK)) return; const r = K.adim(d0, n); if (r.d !== d0) yaz(r.d); for (const o of r.olay) { try { olayIs(o, r.d); } catch (e) { console.error("oyun olayı", e); } } }; const tikR = useRef(tik); tikR.current = tik;
  const calisiyor = !!(m || kur || oto || sonuc); useEffect(() => { if (!calisiyor) return; let t = 0; const f = () => { t = setTimeout(f, 1000 - (Date.now() % 1000) + 14); tikR.current(); }; f(); return () => clearTimeout(t); }, [calisiyor]);

  /* ══ BİTİŞ ══ */
  const bitirYap = (an, sessiz) => { const d0 = yard.dAl(), n = Date.now(), m0 = K.macAl(d0); if (!m0) return null; const r = K.bitir(d0, n, { an: an == null ? n : an, yatis: yatisAl(m0.bas) }); let y = r.d, ol = []; if (r.k) { const q = K.odulIsle(y, n); y = q.d; ol = q.olay; } yaz(y); if (!r.k) { setAcik(false); tost("Üç dakikadan kısa sürdü, yazılmadı."); return null; } const k = K.gunListe(y, gunAdi(m0.bas)).find((q) => q.id === r.k.id) || r.k; if (!sessiz) { setSonuc({ k, olay: ol, n: K.kartSay(y) }); setAcik(true); cal(k.k === "y" ? "yesilKart" : "kagit"); } return k; };
  /* ders başladıysa oyun biter */ const as = d.oyun && d.oyun.aktifSeans, asId = as ? as.id || as.bas : null; useEffect(() => { if (!asId || !K.macAl(yard.dAl())) return; const k = bitirYap(undefined, true); setAcik(false); setKur(null); if (k) tost(`Oyun ${k.dk} dakikada yazıldı, ders başladı.`); }, [asId]); useEffect(() => { if (asId) { setSonuc(null); setAcik(false); } }, [asId]);
  /* oyundan sonra derse oturulduysa sandık gümüşe döner */ const ant = ((d.antrenman || {})[bugun] || []).length; useEffect(() => { const d0 = yard.dAl(); if (!d0 || !d0.y86) return; const r = K.odulIsle(d0, Date.now()); if (r.d === d0) return; yaz(r.d); const o = r.olay.find((q) => q.ne === "donus"); if (o) { tost("Oyundan derse döndün: yeşil kartın sandığı gümüşe döndü."); oyunBildir("donus", { id: o.k.id }); } }, [ant]);

  /* ══ ELLE ══ */
  const yap = (f) => { const d0 = yard.dAl(), y = f(d0, Date.now()); if (y !== d0) { yaz(y); cal("tik"); tikR.current(); } return y !== d0; };
  const basla = ({ dk, ad, ara }) => { const n = Date.now(); let d0 = yard.dAl(); const a0 = d0.oyun && d0.oyun.aktifSeans; if (a0 && a0.etut) return; if (a0) { const r = yard.odakBitir(d0, bugun, n, {}); yard.arena.rapor = n; d0 = r.d; if (r.seans) tost(`Trendeki ${r.seans.dakika} dakikan yazıldı.`); } if (K.y86Al(d0).oto) d0 = K.otoKapat(d0, n).d; const h = hakAl(d0, n); let y = K.baslat(d0, K.macKur({ dk, ad, ara, hak: Math.max(0, h.kalan), cihaz }, n)); y = K.y86Yaz(y, { ayar: { ...K.y86Al(y).ayar, sure: dk, ara } }); yaz(y); setKur(null); setSonuc(null); setAcik(true); tikR.current(); };
  const eylem = { basla, duraklat: () => yap(K.duraklat), surdur: () => yap(K.surdur), araGec: () => yap(K.araGec), biraktim: () => bitirYap(), duduktu: () => { const q = K.macAl(yard.dAl()); q && bitirYap(K.sonDuduk(q)); }, uzat: () => { if (yap(K.uzat)) { const q = K.macAl(yard.dAl()); haber(`Son düdük ${saatAdi(K.sonDuduk(q))}. Uzatma bir kez verilir.`); } },
    kapat: () => { setSonuc(null); setAcik(false); }, derse: () => { setSonuc(null); setAcik(false); etutAc({}); }, cevapla: (t, id, g) => { const d0 = yard.dAl(), r = K.cevapla(d0, t, id, g), q = K.odulIsle(r.d, Date.now()); yaz(q.d); cal(r.k && r.k.k === "y" ? "kart" : "tik"); if (r.k) tost(r.k.k === "y" ? `Yeşil kart${q.olay.some((o) => o.ne === "sandik") ? ", bir de tahta sandık" : ""}.` : `${r.k.dk} dakika yazıldı.`); },
    hakYaz: (h) => yap((q) => K.y86Yaz(q, { ayar: { ...K.y86Al(q).ayar, hak: h } })), otoYaz: (v) => yap((q) => K.y86Yaz(q, { ayar: { ...K.y86Al(q).ayar, oto: v } })), elleYaz: (q) => { const r = K.elleYaz(yard.dAl(), q, Date.now()); yaz(r.d); cal("kagit"); tost(`${r.k.ad || "Oyun"}, ${r.k.dk} dakika yazıldı.`); }, duzelt: (t, id, ek) => yap((q) => K.duzelt(q, t, id, ek)), sil: (t, id) => yap((q) => K.sil(q, t, id)), geriKoy: (t, k) => yap((q) => K.y86Yaz(q, { gun: { ...K.y86Al(q).gun, [t]: [...K.gunListe(q, t), k] } })) };
  const eR = useRef(eylem); eR.current = eylem; const kucult = () => setAcik(false);
  /* uzaktan tek düğme: çentik, menü çubuğu, forma://oyun */ const dugme = () => { const q = K.macAl(yard.dAl()); if (!q) { setKur({}); return; } const f = K.simdi(q, Date.now()).faz; if (f === "duduk" || f === "gec") eR.current.biraktim(); else if (f === "dur") eR.current.surdur(); else if (f === "ara") eR.current.araGec(); else eR.current.duraklat(); };

  /* ══ KAPI ══ */
  const kapi = useRef(null); kapi.current = (a) => { const d0 = yard.dAl(), m0 = K.macAl(d0), e = etutAl(d0); if (a.eylem) { if (a.eylem === "dugme") dugme(); else if (m0 && eR.current[a.eylem]) eR.current[a.eylem](); return; } if (m0) { setSonuc(null); setKur(null); setAcik(true); return; } if (e && !e.bitti && etutSimdi(e, Date.now()).faz !== "once") { etutAc({ haber: "Etüt sürüyor. Oyun için önce günü bitir; kazandığın hak bekler." }); return; } setSonuc(null); if (a.hemen) { const h = hakAl(d0, Date.now()); basla({ dk: a.dk || Math.max(K.EN_AZ, Math.min(K.y86Al(d0).ayar.sure, h.kalan || 25)), ad: a.ad || (K.y86Al(d0).oyunlar[0] || {}).ad || "", ara: K.y86Al(d0).ayar.ara !== false }); return; } setKur({ dk: a.dk, ad: a.ad }); };
  useEffect(() => oyunKapisi((a) => kapi.current(a)), []); useEffect(() => etutKapisi((a) => { if (!a.eylem) { setKur(null); setAcik(false); setSonuc(null); } }), []);
  const gorunur = !!kur || (acik && !!(m || sonuc)); useEffect(() => { acikYaz && acikYaz(gorunur); }, [gorunur]); useEffect(() => { if (m) setAcik(true); }, []);
  useEffect(() => { if (!(gorunur && m) || !acikKal()) return; let k = null, bit = false; const al = async () => { try { if (!bit && document.visibilityState === "visible" && navigator.wakeLock) { k = await navigator.wakeLock.request("screen"); if (bit) k.release(); } } catch (x) {} }; al(); document.addEventListener("visibilitychange", al); return () => { bit = true; document.removeEventListener("visibilitychange", al); try { k && k.release(); } catch (x) {} }; }, [gorunur, !!m]);
  useEffect(() => { const dk = s ? Math.max(0, Math.ceil((s.faz === "gec" ? s.gecen : s.kalan) / DK - 0.02)) : oto ? Math.floor((now - oto.bas) / DK) : 0; oyunCanliYaz({ on: s ? s.faz : oto ? "oto" : "", ad: m ? m.ad || "Oyun" : oto ? oto.ad : "", dk }); });

  /* ══ MAC ══ öndeki oyun kendiliğinden ölçülür; maç kuruluysa yalnız bitişi doğrular */
  const otoR = useRef(null); otoR.current = (o) => { const d0 = yard.dAl(), n = Date.now(); if (!d0) return; const m0 = K.macAl(d0); if (m0) { const f = K.simdi(m0, n).faz; if (o) tR.current.oyunda = n; else if ((f === "duduk" || f === "gec") && tR.current.oyunda && tR.current.oyunda > m0.bas) { const an = Math.max(K.sonDuduk(m0), tR.current.oyunda); tR.current.oyunda = 0; bitirYap(an); } return; }
    const a0 = d0.oyun && d0.oyun.aktifSeans; if (o && a0) { if (!tR.current.ders || n - tR.current.ders > 10 * DK) { tR.current.ders = n; oyunBildir("dersteyken", { ad: o.ad }); } return; } const r = K.otoAdim(d0, o, n); if (r.d !== d0) yaz(r.d); for (const q of r.olay) { if (q.ne === "plansiz") oyunBildir("plansiz", { ad: q.ad, dk: q.dk, kalan: hakAl(r.d, n).kalan }); else if (q.ne === "otoBitti") tost(`${q.k.ad}, ${q.k.dk} dakika ölçüldü ve yazıldı.`); } };
  useEffect(() => { const M = macK(); if (!M || !M.oyun) return; return M.oyun((o) => { const y = K.y86Al(yard.dAl()); if (y.ayar.oto === false) { if (y.oto) otoR.current(null); return; } const kim = o && (o.kim || o.ad), ne = kim ? y.kim[kim] : null; if (o && ne === 0) return otoR.current(null); if (o && !o.kesin && ne !== 1) { if (!tR.current.sordu || tR.current.sordu !== kim) { tR.current.sordu = kim; setTos(null); setSoru({ kim, ad: o.ad }); } return otoR.current(null); } otoR.current(o ? { ad: o.ad, kim } : null); }); }, []); const [soru, setSoru] = useState(null);

  const B = SEANS.v, sor = K.sorular(d, now), e0 = etutAl(d), haftaEl = <HaftaPano {...{ d, bugun, now, dersDk, eylem }} />, gec = (q) => { if (q === "ders") { setKur(null); etutAc({}); } };
  return <><style>{OYUN_CSS}</style>
    {gorunur && <OyunEkran {...{ m, s, now, B, hak, hal, sonuc, eylem, kontrol, kucult, geceMi }} hafta={haftaEl} kurulum={kur ? <OyunKurulum {...{ d, now, bugun, hak, dersDk, yatis, eylem, gec }} sorular={sor} kapat={() => setKur(null)} ilk={kur} mac={!!(macK() && macK().oyun)} /> : null} />}
    {!gorunur && m && <OyunMini m={m} s={s} ust={!!(e0 && !e0.bitti)} ac={() => { if (s.faz === "duduk" || s.faz === "gec") eylem.biraktim(); else setAcik(true); }} />}
    {!gorunur && !m && oto && <div className="et-mini" style={{ "--r": "#5fe0d5" }} data-ust={e0 && !e0.bitti ? 1 : 0}><button type="button" onClick={() => setKur({ ad: oto.ad })}><i />{oto.ad}<b role="timer">{Math.max(1, Math.floor((now - oto.bas) / DK))} dk</b><u /><em>Süre kur</em></button></div>}
    {!gorunur && !m && !oto && !as && sorAc && sor.length > 0 && <div className="et-mini" data-c="1" data-ust={e0 && !e0.bitti ? 1 : 0}><button type="button" onClick={() => setKur({})}><i />{sor[0].k.ad || "Oyun"} ne zaman bitti?<u /><em>Cevapla</em></button></div>}
    {soru && <div className="oy-tos" role="alertdialog" aria-label="Oyun mu?">{soru.ad} bir oyun mu? Oyunsa süresini kendim ölçerim. <span className="oy-td"><button type="button" onClick={() => { yap((q) => K.y86Yaz(q, { kim: { ...K.y86Al(q).kim, [soru.kim]: 1 } })); setSoru(null); }}>Oyun</button><button type="button" onClick={() => { yap((q) => K.y86Yaz(q, { kim: { ...K.y86Al(q).kim, [soru.kim]: 0 } })); setSoru(null); }}>Değil</button></span></div>}
    {tos && !soru && <div className="oy-tos" role="status" key={tos.n}>{tos.t}</div>}
  </>;
}
