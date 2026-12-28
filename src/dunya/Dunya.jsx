/* DÜNYA KABUĞU · hocanın masası, dünya, soyunma odası, zirve salonu, kupa koridoru, final gecesi. Hepsi aynı stadın içinde; aralarında yürünür.
   Eski ekranların hepsi kulüp dolabından açılır ve aynı üst şeridin altında çalışır. */
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import "./yazi.css";
import "@fontsource-variable/atkinson-hyperlegible-next/index.css";
import "@fontsource-variable/shantell-sans/index.css";
import { ibAl, ibHesap } from "../ib/motor.js";
import { azMi } from "../ib/hareket.js";
import { DERSLER, DERS_SIRA } from "../ib/veri.js";
import { sezonHesap, gelenKutusu, gunOzet, haftaBasi, planAl, planYaz, pidBilgi, dersPid, pidDers, yAl, yYaz, BLOK, gunEkle, tarihKisa, evreBul } from "./beyin.js";
import { evrenVeri, turKur, haftaSehir, y81Al, y81Yaz } from "./evrenVeri.js";
import { evrenAl, evrenBirak, zoomTam } from "./arayuz/evrenTek.js";
import { perdeBitir, perdeOran } from "./arayuz/perdeTek.js";
import { MasaEkran, MASA_CSS, KAGIT_SEK } from "./arayuz/masaEkran.jsx";
import { KAGIT_CSS } from "./arayuz/masaKagit.jsx";
import { ARSIV_CSS } from "./arayuz/masaArsiv.jsx";
import { CALISMA_CSS } from "./arayuz/masaCalisma.jsx";
import { UST_CSS, UstBar, AltYol, useTost, Ic } from "./arayuz/ust.jsx";
import { YER_CSS, zirveYak, zirveYaz, Soyunma, Zirve, Koridor, FinalGecesi } from "./arayuz/yerler.jsx";
import { KURE_CSS, Kure } from "./arayuz/kurePano.jsx";
import { sahneSaati } from "./gunes.js";
import { geceler, NADIR } from "./geceler.js";
import { FILM_CSS as HAFTA_CSS } from "./arayuz/haftaFilm.jsx";
import { ustalikKur } from "./ustalik.js";
import { odakAgaci, odakDalYaz, basinToplantisi, basinManset, basinYaz, album, ucGuc, gunSerisi, kampKalan, vetoAl, vetoYaz, sozDurum, sozYaz, odulIsigi, haftaBolum, filmHafta, filmYaz, gazete } from "./yolculuk.js";
import { YOL_CSS } from "./arayuz/yolGecis.jsx";
import { SEANS } from "./arayuz/seansEkran.jsx";
import { kariyerHesap, kariyerIsle, imzala as sozImza, teklifler, y82Al, y82Yaz, cevapla, kararVer, doktrinYaz } from "./kariyerVeri.js";
import { olayBaglam, gununOlayi } from "./insanlar.js";
import { cal, ortam, ayarla, uyandir, sahne, hal as sesHal, _ic } from "./ses.js";
import { FORM_CSS, OlcumFormu, MektupFormu, BlokFormu, olcumKaydet } from "./arayuz/formlar.jsx";
import { FILM_CSS, Film } from "./arayuz/film.jsx";
import { Acilis, ACILIS_CSS } from "./arayuz/acilis.jsx";
import { kartlar, ekHaber, sozAl, sozSec, sozYazi, sozTirnak, sozDurum as haftaSozDurum, sozGecmis, sozHafta } from "./soz.js";
import { ESKI_CSS } from "./arayuz/eskiKabuk.js";
import { useYer, useGiz } from "./piksel.js";

/* sekme adı ve görünen ad. İlk dokuzu rakam tuşlarındadır. */
export const ODA = [["ana", "Masa"], ["kure", "Dünya"], ["oyuncular", "Soyunma odası"], ["plan", "Hafta planı"], ["kupa", "Kupa"], ["dokuma", "Zirve salonu"], ["simulator", "Final gecesi"], ["vitrinoda", "Kupa koridoru"], ["kulupoda", "Kulüp dolabı"], ["sezonyolu", "Sezon yolu"], ["bavul", "Haftanın şehri"], ["kayitmasa", "Çalışma kaydı"], ["atkiduvar", "Sezon"], ["manset", "Haberler"], ["kasnak", "Sezonun sayıları"], ["yunraf", "Konular"], ["natemasa", "Ekin"], ["konuk", "Basın odası"]];
export const ODA_ID = new Set(ODA.map((x) => x[0]));
/* hangi sekme hangi mekânda */
const YERI = { kure: "kure", sezonyolu: "kure", bavul: "kure", oyuncular: "soyunma", simulator: "gece", dokuma: "zirve", vitrinoda: "koridor" }; /* eski odalar da aynı stadın içinde: her grubun arkasında kendi mekânı durur */ const ARKA = { portal: "masa", oduller: "koridor", rekabet: "gece", calisma: "zirve", ajanda: "masa", rutin: "soyunma", kadro: "soyunma", macgunu: "gece", kulup: "koridor", kariyer: "koridor", ib: "zirve" }; const yerAl = (s) => YERI[s] || "masa"; const DOKUN = { ana: "ana", kure: "kure", soyunma: "oyuncular", zirve: "dokuma", koridor: "vitrinoda", gece: "simulator" };
const CSS = MASA_CSS + HAFTA_CSS + KAGIT_CSS + CALISMA_CSS + ARSIV_CSS + UST_CSS + YOL_CSS + YER_CSS + KURE_CSS + FORM_CSS + FILM_CSS + ACILIS_CSS + ESKI_CSS;
/* yeni dünyanın ortak hesabı: aynı kayıt nesnesi için bir kez yapılır */
export function useDunya(d, bugun, api, simdi) {
  const H = useMemo(() => (d ? ustalikKur(ibHesap(ibAl(d), bugun, api), d, api.uykuda, api.gruplar, api.uykuHedef) : null), [d, bugun]); const sz = useMemo(() => (H ? sezonHesap(H, d) : null), [H]);
  const gun = useMemo(() => (H ? gunOzet(H, d, api.gruplar, simdi) : null), [H, simdi]); const kutu = useMemo(() => (H ? ekHaber(H, d, sz, gelenKutusu(H, d, api.gruplar, sz)) : []), [H, sz]); return { H, sz, gun, kutu };
}
const HEX = /^#[0-9a-f]{6}$/i; const YED = ["#c81f34", "#f6edd9", "#ffd21f"];
const renkBul = (api, ad) => { let r = null; try { r = (api.kulupRenk && api.kulupRenk(ad)) || null; if (!r && api.armaKimlik) { const k = api.armaKimlik(ad); r = [k.ana, k.ikinci, k.vurgu]; } } catch (e) {} return YED.map((y, i) => (r && HEX.test(r[i] || "") ? r[i] : i === 2 && r && HEX.test(r[1] || "") ? r[1] : y)); };

export function Dunya(p) {
  const { d, bugun, simdi, od, sekme, altSekme, git: git0, api, modDegis, nav, navGrup, grupBildirim, kalite, eylem, acikKatman, kilit, children } = p; const { H, sz, gun, kutu } = p.dunya; const gruplar = api.gruplar; const kh = api.kh;
  const az = useMemo(() => azMi() || (d.ayarlar && d.ayarlar.hareket === false), [d.ayarlar && d.ayarlar.hareket]); const olc = api.olcek || 0.85; const net = olc * 1.176; const ses = cal; const yer = useYer(net);
  const yuva = useRef(null), kat = useRef(null); const [ev, setEv] = useState(null), [yok, setYok] = useState(false), [sah, setSah] = useState(null);
  const bu = haftaBasi(bugun); const [bas, setBas] = useState(bu), [did, setDid] = useState(null), [konuDid, setKonuDid] = useState(null), [masaIstek, setMasaIstek] = useState(null), [film, setFilm] = useState(null), [acl, setAcl] = useState(false), [afisAc, setAfisAc] = useState(null);
  const [olcum, setOlcum] = useState(null), [mektup, setMektup] = useState(false), [blok, setBlok] = useState(null); const [tost, tostEl] = useTost(); const dR = useRef(d); dR.current = d; const eylemR = useRef(eylem); eylemR.current = eylem; const sekmeR = useRef(sekme); sekmeR.current = sekme;
  /* aynı tıklamada art arda iki yazım birbirini ezmesin: en güncel kayıt hemen elde tutulur */
  const kaydet = useMemo(() => { const f = (y) => { dR.current = y; p.kaydet(y); }; f.sessiz = (y) => { dR.current = y; (p.kaydet.sessiz || p.kaydet)(y); }; return f; }, [p.kaydet]); const sessiz = kaydet.sessiz;
  /* kariyer: itibar, sözleşme ve kupalar gerçek çalışmadan hesaplanır; biten sonuç bir kez kayda geçer */
  const K = useMemo(() => { try { return H && sz ? kariyerHesap({ d, H, sz, havuz: api.havuz || [], hedefDk: (sz.bu && sz.bu.mac && sz.bu.mac.hedef) || 1200 }) : null; } catch (e) { console.error("kariyer", e); return null; } }, [H, sz, d.y82, d.kulup]); const gece = useMemo(() => { try { return geceler(d, bugun, simdi, api.uykuda); } catch (e) { return { bu: null, acilan: {} }; } }, [d.antrenman, d.y82 && d.y82.geceBas, bugun, simdi < 720]); const Y = useMemo(() => { if (!H || !K) return null; try { const u = api.uykuda; return { agac: odakAgaci({ d, H, kh: api.kh }), basin: basinToplantisi({ d, H, bugun, simdi }), manset: basinManset(d, bugun, simdi), gazete: gazete({ d, H, sz, ad: (d.kulup && d.kulup.ad) || "FORMA", seri: gunSerisi(d, H, simdi, u) }), atesk: (() => { const z = api.ritim ? api.ritim(bugun) : null; if (!z) return null; const h = simdi / 60; return (z.u0 <= z.u1 ? h >= z.u0 && h < z.u1 : h >= z.u0 || h < z.u1) ? `${String(Math.floor(z.s0)).padStart(2, "0")}.${String(Math.round((z.s0 % 1) * 60)).padStart(2, "0")}` : null; })(), album: album({ d, H, gece, uykuda: u }), guc: ucGuc(H, (sz.bu && sz.bu.mac && sz.bu.mac.hedef) || 1200), seri: gunSerisi(d, H, simdi, u), kamp: kampKalan(d, bugun, u), veto: vetoAl(d, haftaBasi(bugun)), soz: sozDurum(d, H, simdi, api.ritim), odul: odulIsigi(d, H, u, pidDers, api.gruplar), film: (() => { const h = filmHafta(bugun, simdi); if (!h) return null; const w = sz.haftalar.find((q) => q.bas === h); const g = Object.entries((gece && gece.acilan) || {}).find(([, q]) => q.ilk >= h && q.ilk <= gunEkle(h, 6)); const n = g && NADIR.find((q) => q[0] === g[0]); const B = haftaBolum({ d, H, hafta: h, ad: (d.kulup && d.kulup.ad) || "FORMA", mac: w && w.mac, gece: n ? `${n[1]} yaşadın` : null }); return B ? { ...B, hafta: h, yeni: !K.y.izlenen.includes(h) } : null; })() }; } catch (e) { console.error("yolculuk", e); return null; } }, [H, K, gece, d.y82, Math.floor(simdi / 30)]); const aramalar = useMemo(() => { if (!K) return []; try { return teklifler({ d, un: K.un, havuz: api.havuz || [], bugun, gecmis: K.y.gecmis }); } catch (e) { return []; } }, [K, bugun]);
  /* günün mesajı güne bir kez seçilir; gün içinde değişmez */ const olayR = useRef({}); const olay = useMemo(() => { if (!K) return null; const c = K.y.cevap.find((q) => q.tarih === bugun); if (c) return { id: c.id, kim: c.kim, tarih: bugun, metin: c.metin, cevap: [] }; if (olayR.current.t === bugun) return olayR.current.o; try { olayR.current = { t: bugun, o: gununOlayi(olayBaglam({ d, H, K, sz, bugun, simdi, pidDers, gruplar }), bugun, K.y.cevap) }; } catch (e) { console.error("olay", e); olayR.current = { t: bugun, o: null }; } return olayR.current.o; }, [K, bugun]);
  useEffect(() => { if (!K) return; const y = kariyerIsle(dR.current, K, bugun); if (y) sessiz(y); }, [K, bugun]);
  const ad = (d.kulup && d.kulup.ad) || "FORMA"; const renk = useMemo(() => renkBul(api, ad), [ad]); const ilkSinav = H.ib.oturum.ilkSinav;
  const evv = useMemo(() => evrenVeri({ H, sz, d, kutu, gun, gruplar, kh, renk, bas }), [H, sz, kutu, gun, renk, bas]); const evvR = useRef(evv); evvR.current = evv; const mac = sz.bu.mac; SEANS.v = { H, K, mac, ad, renk };
  const yeni = ODA_ID.has(sekme) && !kilit; const mek = yeni ? yerAl(sekme) : null; const arka = yeni ? null : ARKA[navGrup(sekme, altSekme)] || "masa"; const mekR = useRef(mek); mekR.current = mek; const evR = useRef(null); evR.current = ev;

  /* ── gezinme ── */
  const kagitAc = (ne, ek) => { setMasaIstek({ ne, k: Date.now(), ...ek }); if (sekmeR.current !== "ana") git0("ana"); };
  const git = useCallback((s, a) => { const o = a && typeof a === "object" ? a : {}; if (!ODA_ID.has(s)) { ses("cekmece"); git0(s, typeof a === "string" ? a : undefined); return; } if (yerAl(s) !== mekR.current) ses("yuru"); else if (KAGIT_SEK[s]) ses("kagit"); if (s !== "oyuncular") setDid(null); if (s === "yunraf") setKonuDid(o.did || null); if (o.kagit) { kagitAc(o.kagit); return; } git0(s); }, [git0]);
  const sec = useCallback((id) => gitR.current(id), []);
  const okundu = useCallback((id) => { const y = yAl(dR.current); if (!y.okundu[id]) sessiz(yYaz(dR.current, { okundu: Object.fromEntries([...Object.entries(y.okundu).slice(-160), [id, 1]]) })); }, [sessiz]);
  const filmAc = useCallback((b) => { const h = sz.haftalar.find((q) => q.bas === (typeof b === "string" ? b : bu)); const m = h && h.mac; if (!m || m.tatil) { tost(m ? "Milli arada maç yok" : "Bu haftanın maçı yok"); return; } setFilm(m); }, [sz, bu]);
  useEffect(() => { if (p.istek && p.istek.mac) filmAc(); }, [p.istek]); /* menü çubuğundan: haftanın maçını aç */
  const ibAc = useCallback(() => modDegis("ib", { x: window.innerWidth / 2, y: window.innerHeight / 2 }), [modDegis]);
  const is = useCallback((ne, q = {}) => { const cur = dR.current; const pid = q.pid || (q.did ? dersPid(api.gruplar, q.did) : null);
    if (ne.startsWith("ib:")) { eylem({ ib: ne.slice(3) }); return; } if (ne.startsWith("eski:")) { git(ne.slice(5), q.a); return; }
    if (ne === "elle") { kagitAc("kayit", { pid, dk: q.dk, tarih: q.tarih, konu: q.konu }); return; } if (ne === "odak") { api.odakAc(pid ? { pid, hemen: !!q.hemen, konuId: q.konuId } : {}); return; } if (ne === "olcum") { setOlcum({ did: q.did }); return; } if (ne === "mektup") { setMektup(true); return; }
    if (ne === "kadro") { git("oyuncular"); setDid(q.did || null); return; } if (ne === "sezon") { if (q.h) setBas(q.h); git("sezonyolu"); return; } if (ne === "sehir") { if (q.h) setBas(q.h); git("bavul"); return; } if (ne === "sim") { git("simulator"); return; } if (ne === "konuk") { if (q.kim === "gozlemci") git("oyuncular"); else if (q.kim === "koordinator") git("manset"); else git("konuk"); return; } if (ne === "kart") { setAfisAc(q.h || null); kagitAc("afis"); return; } if (ne === "muzakere") { kagitAc("muzakere"); return; } if (ne === "kulup") { git("kulupoda"); return; } if (ne === "plan") { setBas(bu); git("plan"); return; } if (ne === "devam") { git("ana"); return; } if (ne === "film") { filmAc(q.h); return; } if (ne === "acilis") { git("ana"); setAcl(true); return; } if (ODA_ID.has(ne)) { git(ne); return; }
    if (ne === "blok" && pid) { /* bu haftada bugünden sonraki ilk boş yer */ let b0 = haftaBasi(bugun); const s = new Date().getHours() + new Date().getMinutes() / 60; for (let h = 0; h < 2; h++, b0 = gunEkle(b0, 7)) { const { g } = planAl(cur, b0); for (let i = 0; i < 7; i++) { const t = gunEkle(b0, i); if (t < bugun) continue; for (const b of BLOK) { if (g[i][b.id] || (t === bugun && b.bas < s)) continue; const y = g.map((e) => ({ ...e })); y[i][b.id] = pid; kaydet(planYaz(cur, b0, y)); ses("tik"); tost(`${pidBilgi(cur, api.gruplar, pid).ad}: ${tarihKisa(t)}, ${b.ad.toLocaleLowerCase("tr")} bloğu`, () => kaydet(cur)); return; } } } tost("Bu iki haftada boş blok kalmadı"); } }, [git, eylem, api, bugun, bu, kaydet, filmAc]);
  const isR = useRef(is); isR.current = is; const gitR = useRef(git); gitR.current = git;

  useEffect(() => { try { window.localStorage.setItem("forma:perde", JSON.stringify(renk)); } catch (e) {} }, [renk]);
  /* bulut düğmesi sinemada saklanır */
  useEffect(() => { document.documentElement.dataset.dunya = film || acl ? "2" : "1"; return () => { delete document.documentElement.dataset.dunya; }; }, [film, acl]);
  useEffect(() => { ayarla(d.ayarlar.ses !== false, d.ayarlar.sesSeviye, d.ayarlar.ortamSes, d.ayarlar.muzikSes, d.ayarlar.efektSes); }, [d.ayarlar.ses, d.ayarlar.sesSeviye, d.ayarlar.ortamSes, d.ayarlar.muzikSes, d.ayarlar.efektSes]); /* üç gün içinde sınav varsa açılışta gerilim müziği */ const sinavYakin = ((H.takvim && H.takvim.acik) || []).some((t) => t.tur === "sinav" && !t.bitti && t.kalan >= 0 && t.kalan <= 3); useEffect(() => { sesHal({ gerilim: sinavYakin ? 1 : 0 }); }, [sinavYakin]); useEffect(() => { const f = () => uyandir(); window.addEventListener("pointerdown", f); window.addEventListener("keydown", f); return () => { window.removeEventListener("pointerdown", f); window.removeEventListener("keydown", f); }; }, []);
  /* sezon yolu bir kez kurulur, sonra değişmez */
  useEffect(() => { if (!y81Al(dR.current).tur) sessiz(y81Yaz(dR.current, { tur: turKur(bugun, ilkSinav) })); }, []);

  /* ── mekânlar ── */
  const kal = kalite === "pil" ? 0 : kalite === "yuksek" ? (yer.tel ? 1 : 2) : yer.tel ? 0 : 1;
  useEffect(() => { let bit = false; const y = yuva.current; if (!y) return; evrenAl(y, { kalite: kal, az, v: evvR.current, ses: (a, g) => cal(a, g), oran: perdeOran }).then(async (e) => { if (!e || bit) return; e.dinle = (s) => setSah(s); e.saat(sahneSaati(bugun, simdi / 60)); setSah(e.sahneAd); setEv(e); window.__evren = e; e.sesIc = _ic; e.git0 = (s, a) => gitR.current(s, a); e.is0 = (n, q) => isR.current(n, q); e.eylem = (h) => eylemR.current(h); if (mekR.current && mekR.current !== e.sahneAd) e.git(mekR.current, { hemen: true }); const m = e.masa; if (m && m.hazir && e.sahneAd === "masa") await Promise.race([m.hazir(), new Promise((r) => setTimeout(r, 6000))]); setTimeout(perdeBitir, 60); }).catch((e) => { console.error(e); if (!bit) { setYok(true); perdeBitir(); } }); return () => { bit = true; setEv(null); setSah(null); evrenBirak(); }; }, [kal]);
  useEffect(() => { if (ev) ev.hareket(az); }, [ev, az]); useEffect(() => { if (ev) ev.saat(sahneSaati(bugun, simdi / 60)); }, [ev, bugun, Math.floor(simdi / 5)]);
  useEffect(() => { if (!ev) return; const p = yeni && yer.dar && yer.yan && mek !== "masa" ? Math.min(600 / yer.uW, 0.58) : 0; if (ev.m.yanPay === p) return; ev.m.yanPay = p; const S = ev.yer[sah]; if (S && S.yerles) S.yerles(); ev.m.uyan(900); }, [ev, yeni, yer.dar, yer.yan, yer.uW, mek, sah]);
  useEffect(() => { if (!ev) return; const f = () => ev.boyut(); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, [ev]);
  useEffect(() => { if (ev && !film && (mek || arka)) ev.git(mek || arka); }, [ev, mek, arka, film]);
  /* eski odanın arkasındaki mekân: ışığı yanar, bir kez çizilir, sonra durur */
  useEffect(() => { if (!ev) return; ev.durdur(false); if (yeni) return; const S = ev.yer[sah]; if (S && sah === arka && S.yak) { if (S.renk) S.renk(Array(6).fill([renk[0], renk[1] || "#ffffff"])); if (arka === "zirve") { zirveYak(S, H); zirveYaz(S, H); } else S.yak(() => (arka === "gece" ? 0.5 : 0.75), { sure: 0.6 }); if (S.bakis) S.bakis(arka === "gece" ? { mx: 0.5, my: 0.33, b: 0.66 } : null, 0); } const s0 = ev.m.say || 0, t0 = Date.now(); const t = setInterval(() => { if (Date.now() - t0 > 2500 && sah === arka && (ev.m.say || 0) - s0 > 24) { clearInterval(t); ev.durdur(true); } }, 400); return () => { clearInterval(t); if (S && S.bakis) S.bakis(null, 0); }; }, [ev, yeni, sah, arka, renk[0]]); useEffect(() => { if (ev) ev.yaz(evv); }, [ev, evv]);
  useEffect(() => { if (film) { sahne("mac", null); return; } if (!yeni) { sahne("eski", null); return; } sahne("oda", mek === "masa" ? "ana" : mek); }, [film, yeni, mek]); useEffect(() => () => sahne("eski", null), []);

  /* ── açılış: yeni dünyaya ilk girişte bir kez ── */
  useEffect(() => { if (ev && yeni && sekme === "ana" && !acikKatman && !y82Al(dR.current).acilis) setAcl(true); }, [ev]); const aclBit = useCallback(() => { setAcl(false); if (!y82Al(dR.current).acilis) sessiz(y82Yaz(dR.current, { acilis: Date.now() })); }, [sessiz]);
  const afisL = useMemo(() => kartlar(H, d, sz), [H, d.y81 && d.y81.tur, sz]);
  /* haftanın sözü: muhabire verilen tek cümle */
  const haftaSoz = useMemo(() => { const b = sozHafta(H, d), s = sozAl(d)[b] || null; return { bas: b, ileri: b > bugun, simdiki: s, du: s && s.tur !== "yok" ? haftaSozDurum(H, b, s) : null, sec: s ? [] : sozSec(H, b), gec: sozGecmis(H, d), yazi: sozYazi, tirnak: sozTirnak, ver: (q) => { const once = dR.current; kaydet(y81Yaz(once, { soz: { ...sozAl(once), [b]: { ...q, t: bugun } } })); if (q.tur !== "yok") { ses("flas"); tost(`Sözün gazetede: ${sozYazi(q)}`, () => kaydet(once)); } } }; }, [H, d.y81]);

  /* ── klavye ── */
  const duzR = useRef(null); const duzKur = useCallback((f) => { duzR.current = f; return () => { if (duzR.current === f) duzR.current = null; }; }, []);
  useEffect(() => { const f = (e) => { const t = e.target && e.target.tagName; if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.repeat || /^(INPUT|TEXTAREA|SELECT)$/.test(t || "") || (e.target && e.target.isContentEditable)) return; if (blok || olcum || mektup || acikKatman || film || acl || !yeni) return; if (/^[1-9]$/.test(e.key)) { e.preventDefault(); git(ODA[Number(e.key) - 1][0]); } else if ((e.key === "t" || e.key === "T") && mek !== "masa" && duzR.current) { e.preventDefault(); duzR.current(); } else if (e.key === "s" || e.key === "S") { e.preventDefault(); sesDegis(); } else if (e.key === "Escape") { if (did) setDid(null); else if (sekme !== "ana") git(sekme === "sezonyolu" || sekme === "bavul" ? "kure" : "ana"); } }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [blok, olcum, mektup, acikKatman, film, acl, yeni, sekme, git, did, mek]);
  const sesDegis = () => { const ac = dR.current.ayarlar.ses === false; sessiz({ ...dR.current, ayarlar: { ...dR.current.ayarlar, ses: ac } }); if (ac) setTimeout(() => ses("isik"), 60); tost(ac ? "Ses açıldı" : "Ses kapandı"); };

  /* ── içerik ── */
  const okunmaz = kutu.filter((k) => !k.okundu).length; const pk = od ? od.paketler.length + od.bildirim.sandik + od.bildirim.cark : 0;
  const hedefYaz = (v) => { const o = dR.current; const ib = ibAl(o); kaydet({ ...o, ib: { ...ib, plan: { ...ib.plan, haftaSaat: v } } }); tost(`Haftalık hedefin ${v} saat oldu`, () => kaydet(o)); };
  const kariyer = { api, kaydet, tost, filmIzlendi: (h) => kaydet.sessiz(filmYaz(dR.current, h)), sozVer: (t, s) => { kaydet.sessiz(sozYaz(dR.current, t, s)); ses("kart"); tost("Söz verildi. Sabah defterin bununla açılacak."); }, odakSec: (id) => { kaydet.sessiz(odakDalYaz(dR.current, id, bugun)); ses("kart"); }, basinVer: (h, c) => { kaydet.sessiz(basinYaz(dR.current, h, c)); ses("kart"); }, vetoVer: (did) => { const once = dR.current; kaydet(vetoYaz(once, bugun, did)); tost("Bir blok iptal. Sözleşmenden bir buçuk saat düştü.", () => kaydet(once)); }, doktrinSec: (id) => kaydet.sessiz(doktrinYaz(dR.current, id, bugun)), kararVer: (id, i) => { kaydet.sessiz(kararVer(dR.current, id, i)); ses("kart"); }, cevapla: (o, i) => { kaydet.sessiz(cevapla(dR.current, o, i)); ses("kart"); }, imzala: (o) => { const once = dR.current; kaydet(sozImza(once, o, bugun, ad)); ses("odul"); tost(`${ad} ile anlaştın`, () => kaydet(once)); }, gec: (t) => { const once = dR.current; if (!api.kulupGec) return; kaydet(api.kulupGec(once, t.ad, bugun)); ses("odul"); tost(`Yeni kulübün ${t.ad}`, () => kaydet(once)); }, milliKabul: () => { const once = dR.current; kaydet(y82Yaz(once, { milli: { takim: "Türkiye", kita: "avrupa", bas: bugun } })); ses("odul"); tost("Milli takımın başındasın", () => kaydet(once)); } };
  const ust = { m: mac, ad, renk, filmAc: () => filmAc(), geriAl: () => p.geriAl(), geriSayi: p.geriSayi, pk, zilAc: p.zilAc, okunmaz, paletAc: p.paletAc, sesDegis, sesAcik: d.ayarlar.ses !== false };
  const x = { d, H, sz, K, Y, evv, ev, kat: kat.current, kaydet, gruplar, bugun, simdi, bas, setBas, az, yer, ses, is, git, sec, tost, filmAc, ibAc, od, api, kh, gun, kutu, okundu, renk, ad, ust, nav, grupBildirim, blokAc: setBlok, hedefYaz, haftaSoz, konuDid, afisL, afisAc, sehir: evv.sehir, kararVer: kariyer.kararVer, doktrinSec: kariyer.doktrinSec, ayarAc: () => eylem({ coz: 1 }), duzKur, oyKaydet: (v) => { kaydet(y82Yaz(dR.current, { oylama: { ...v, t: bugun } })); }, muzImza: (b) => { const once = dR.current; kaydet(y82Yaz(once, { muzakere: { ...y82Al(once).muzakere, [b.id]: bugun } })); ses("odul"); tost(`${b.no}. başlık imzalandı: ${b.ad}`, () => kaydet(once)); } };
  const S = ev && sah === mek ? (mek === "kure" ? ev.kure : ev.yer[mek]) : null; const sinema = !!(film || acl); const giz = useGiz(!yeni && yer.kis, sekme); const grup = !yeni ? (nav.find((g) => g.id === navGrup(sekme, altSekme)) || null) : null; const hal = "ms" + (yer.dar ? " dar" : "") + (yer.yan ? " yan" : "") + (yer.kis ? " kis" : "") + (yer.mini ? " mini" : "");
  return <><style>{CSS}</style>
    <div className={"dk" + (yok ? " bos" : "")} ref={yuva} data-eski={yeni ? 0 : 1} />
    {!yeni && <><div className={hal + " dk-ust" + (giz ? " giz" : "")}><UstBar {...ust} yer={yer} sec={sec} secili={sekme === "ib" ? "dokuma" : "kulupoda"} />{grup && (!yer.dar || sekme === "ib") && <AltMenu grup={grup} sekme={sekme} altSekme={altSekme} git={git} />}</div><div className={"dk-esk" + (sekme === "ib" ? " ib" : "") + (yer.dar ? " dar" : "") + (yer.kis ? " kis" : "")} data-eski-ekran="1"><EskiBas yuva={yuva} grup={grup} sekme={sekme} altSekme={altSekme} yer={yer} />{children}</div>{yer.dar && <div className={hal + " dk-alt"}><AltYol secili={sekme === "ib" ? "dokuma" : "kulupoda"} sec={sec} /></div>}</>}
    <div className="dk-kat" ref={kat} id="oda">
      {!sinema && mek === "masa" && <MasaEkran {...{ d, H, sz, K, aramalar, olay, gece, Y, masaIstek, od, ad, renk, kutu, git, is, yer, pk, gun, kh, gruplar, simdi, bugun, kariyer, okunmaz, sekme, x, ibAc, sesDegis }} ev={ev && sah === "masa" ? ev : null} dersRenk={evv.v.dersRenk} m={mac} sehir={evv.sehir} filmAc={() => filmAc()} paletAc={p.paletAc} zilAc={p.zilAc} geriAl={p.geriAl} geriSayi={p.geriSayi} sesAcik={d.ayarlar.ses !== false} />}
      {!sinema && mek === "kure" && <Kure x={{ ...x, S }} mod={sekme} />}
      {!sinema && mek === "soyunma" && <Soyunma x={{ ...x, S }} did={did} setDid={setDid} />}
      {!sinema && mek === "zirve" && <Zirve x={{ ...x, S }} />}
      {!sinema && mek === "koridor" && <Koridor x={{ ...x, S }} />}
      {!sinema && mek === "gece" && <FinalGecesi x={{ ...x, S }} />}
      {film && <Film {...{ H, d, evv, kaydet, ev, az, ses, ortam, yer }} m={film} kulup={ad} kapat={() => setFilm(null)} />}
      {acl && ev && <Acilis {...{ ev, az, ses, ad }} bitti={aclBit} />}
      {yok && yeni && <p className="dk-yok">Bu cihazda üç boyutlu görüntü açılamadı. Bütün bilgiler kâğıtlarda ve düz yazıda duruyor.</p>}
    </div>
    {olcum && <OlcumFormu ib={H.ib} bugun={bugun} did={olcum.did} kapat={() => setOlcum(null)} kaydet={(o, n) => { const once = dR.current; kaydet(olcumKaydet(once, o)); ses("odul"); tost(`${DERSLER[o.did].kisa}: yaklaşık ${n} olarak kaydedildi`, () => kaydet(once)); }} />}
    {mektup && <MektupFormu mektup={yAl(d).mektup} bugun={bugun} acilis={ilkSinav} acilisYazi={new Date(ilkSinav + "T12:00:00").toLocaleDateString("tr-TR", { day: "numeric", month: "long", year: "numeric" })} kapat={() => setMektup(false)} kaydet={(m) => { kaydet(yYaz(dR.current, { mektup: m })); ses("odul"); tost("Zarf kapandı"); }} />}
    {blok && <BlokFormu q={blok} {...{ d, H, gruplar, kaydet, is }} kapat={() => setBlok(null)} />}{tostEl}</>;
}
/* eski odanın girişi: mekân önce keskin görünür, aşağı indikçe yazıların arkasında yumuşar */
const YER_AD = { portal: "Hocanın masası", oduller: "Kupa koridoru", rekabet: "Stat, final gecesi", calisma: "Zirve salonu", ajanda: "Hocanın masası", rutin: "Soyunma odası", kadro: "Soyunma odası", macgunu: "Stat, final gecesi", kulup: "Kupa koridoru", kariyer: "Kupa koridoru", ib: "Zirve salonu" };
function EskiBas({ yuva, grup, sekme, altSekme, yer }) { useEffect(() => { let r = 0; const f = () => { if (r) return; r = requestAnimationFrame(() => { r = 0; const y = yuva.current; if (y) y.style.setProperty("--kay", Math.min(1, Math.max(0, window.scrollY / 260)).toFixed(3)); }); }; f(); window.addEventListener("scroll", f, { passive: true }); return () => { window.removeEventListener("scroll", f); cancelAnimationFrame(r); }; }, [sekme, altSekme]); const o = grup && (grup.alt.find((a) => a.s === sekme && (a.a || null) === (altSekme || null)) || grup.alt.find((a) => a.s === sekme)); const baslik = o ? o.ad.replace(/Nate/g, "Ekin") : ""; useEffect(() => { /* odanın kendi başlığı kapıdakiyle aynıysa ikinci kez yazılmaz */ const f = () => { const y = yuva.current; if (!y) return; const sade = (t) => t.trim().toLocaleLowerCase("tr"); for (const e of [...y.querySelectorAll(".arb")].slice(0, 2)) { const b = e.lastElementChild; if (b && !b.children.length && sade(b.textContent) === sade(baslik)) e.style.visibility = "hidden"; } }; const t = [0, 400, 1500].map((m) => setTimeout(f, m)); return () => t.forEach(clearTimeout); }, [baslik]); if (!o) return null; return <header className="dk-bas"><p>{YER_AD[grup.id]}</p><h1>{baslik}</h1></header>; }
/* eski odaların ikinci sırası */
function AltMenu({ grup, sekme, altSekme, git }) { const r = useRef(null); useEffect(() => { const b = r.current && r.current.querySelector("[aria-current]"); if (b && r.current.scrollWidth > r.current.clientWidth) r.current.scrollLeft = b.offsetLeft - r.current.clientWidth / 2 + b.offsetWidth / 2; }, [sekme, altSekme]); return <nav ref={r} className="dk-m" aria-label={`${grup.ad} odaları`}><button type="button" onClick={() => git(grup.id === "ib" ? "dokuma" : "kulupoda")}><Ic d="sol" b={18} />{grup.id === "ib" ? "Salon" : "Dolap"}</button>{grup.alt.map((a) => <button key={a.ad} type="button" aria-current={a.s === sekme && (a.a || null) === (altSekme || null) ? "page" : undefined} onClick={() => { if (a.s === "ib") window.dispatchEvent(new Event("forma-ib-ust")); git(a.s, a.a); }}>{a.ad.replace(/Nate/g, "Ekin")}</button>)}</nav>; }
export { evreBul, pidDers, zoomTam, DERS_SIRA, haftaSehir, DOKUN };
