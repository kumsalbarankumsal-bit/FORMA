/* İLMEK · kabuk. Tek kesintisiz dünya: Nate'in statın altındaki terzihanesi. Üstte ince bir ip, altta mezura; geri kalan her şey odadaki eşyalar.
   Eski ekranların hepsi çekmeceden açılır ve aynı ipin altında çalışır. */
import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import "./yazi.css";
import "@fontsource-variable/atkinson-hyperlegible-next/index.css";
import "@fontsource-variable/besley/index.css";
import "@fontsource-variable/shantell-sans/index.css";
import { ibAl, ibHesap } from "../ib/motor.js";
import { azMi } from "../ib/hareket.js";
import { DERSLER, DERS_SIRA } from "../ib/veri.js";
import { sezonHesap, gelenKutusu, gunOzet, haftaBasi, planAl, planYaz, pidBilgi, dersPid, pidDers, yAl, yYaz, BLOK, gunEkle, gunFarki, tarihKisa, evreBul } from "./beyin.js";
import { evrenVeri, turKur, haftaSehir, y81Al, y81Yaz, FORMA_AD, DIGER_RENK } from "./evrenVeri.js";
import { evrenAl, evrenBirak, zoomTam } from "./arayuz/evrenTek.js";
import { perdeBitir, perdeOran } from "./arayuz/perdeTek.js";
import { MasaEkran, MASA_CSS } from "./arayuz/masaEkran.jsx";
import { AnaEkran, ANA_CSS, DunyaAcilis } from "./arayuz/anaEkran.jsx";
import { cal, ortam, ayarla, uyandir, sahne, kulak, natEl, hal as sesHal, _ic } from "./ses.js";
import { kumasKur } from "./arayuz/kumas.js";
import { E_CSS } from "./arayuz/stil.js";
import { PANO_CSS, saatYaz, say } from "./arayuz/pano.jsx";
import { useTost, Ikon } from "./arayuz/parca.jsx";
import { IP_CSS, IpMenu } from "./arayuz/Ip.jsx";
import { MEZ_CSS, Mezura, mezuraHafta } from "./arayuz/Mezura.jsx";
import { KAYIT_CSS, KayitPano } from "./arayuz/kayit.jsx";
import { PLAN_CSS, PlanPano } from "./arayuz/planPano.jsx";
import { KADRO_CSS, KadroPano } from "./arayuz/kadroPano.jsx";
import { TUR_CSS, TurPano, SehirPano } from "./arayuz/turPano.jsx";
import { FORM_CSS, OlcumFormu, MektupFormu, BlokFormu, olcumKaydet } from "./arayuz/formlar.jsx";
import { GAZ_CSS, MansetPano } from "./arayuz/manset.jsx";
import { ATKI_CSS, AtkiPano, StatPano } from "./arayuz/atki.jsx";
import { RAF_CSS, RafPano } from "./arayuz/raf.jsx";
import { ODA_CSS, TezgahPano, VitrinPano, CekmecePano, NatePano } from "./arayuz/oda.jsx";
import { IPLIK_CSS, IplikPano } from "./arayuz/iplikPano.jsx";
import { FILM_CSS, Film } from "./arayuz/film.jsx";
import { DEVAM_CSS, Serit, Fermuar, siradaYazi } from "./arayuz/devam.jsx";
import { KART_CSS, KartPencere } from "./arayuz/kart.jsx";
import { KONUK_CSS, KonukPano } from "./arayuz/konuk.jsx";
import { KONUK, konuklar, kartlar, ekHaber } from "./soz.js";
import { KABUK_CSS, Kulup, MacKarti, Araclar, Etiketler, Imlec, Gosteri, AltCubuk } from "./arayuz/kabuk.jsx";
import { useYer, useGiz } from "./piksel.js";

/* sekme adı, görünen ad, dünyadaki durak. İlk dokuzu ipte asılıdır. */
export const ODA = [["ana", "Masa", "ana"], ["kayitmasa", "Kayıt", "kayit"], ["plan", "Plan", "plan"], ["oyuncular", "Kadro", "kadro"], ["sezonyolu", "Tur", "tur"], ["simulator", "Bin İplik", "tunel"], ["atkiduvar", "Atkı", "atki"], ["dokuma", "Diploma", "tezgah"], ["kulupoda", "Çekmece", "cekmece"], ["manset", "Manşet", "manset"], ["kasnak", "Stat", "stat"], ["bavul", "Bavul", "bavul"], ["yunraf", "Konular", "raf"], ["vitrinoda", "Vitrin", "vitrin"], ["natemasa", "Nate", "nate"], ["konuk", "Konuk", "konuk"], ["dunya", "Dünya", "dunya"]];
export const ODA_ID = new Set(ODA.map((x) => x[0])); const DUR = Object.fromEntries(ODA.map((x) => [x[0], x[2]])); const SEK = Object.fromEntries(ODA.map((x) => [x[2], x[0]])); const IPTE = ODA.slice(0, 9);
const CSS = MASA_CSS + ANA_CSS + E_CSS + PANO_CSS + IP_CSS + MEZ_CSS + KAYIT_CSS + PLAN_CSS + KADRO_CSS + TUR_CSS + FORM_CSS + GAZ_CSS + ATKI_CSS + RAF_CSS + ODA_CSS + IPLIK_CSS + FILM_CSS + KART_CSS + KONUK_CSS + DEVAM_CSS + KABUK_CSS + `
.e-tam { position: absolute; inset: 0; pointer-events: none; z-index: 4; } .e-kat > .e-mezk { z-index: 5; } .e-kat > .e-serit, .e-kat > .e-film { z-index: 7; } .e-et[data-gor="0"]::after { opacity: 0; } .e-et::after { transition: opacity .16s; } .e-tam > .e-yan { transition: transform .45s cubic-bezier(.5,.05,.3,1), opacity .3s; } .e-tam[data-sakla="1"] > .e-yan { transform: translateX(108%); opacity: 0; } .e.dar .e-tam[data-sakla="1"] > .e-yan { transform: translateY(108%); }
.e-tepe { position: absolute; left: 0; right: 0; top: 0; transition: transform .55s cubic-bezier(.4,.1,.2,1); } .e-tam[data-sinema="1"] .e-tepe { transform: translateY(-360px); } .e-tam[data-sinema="1"] .e-nt, .e-tam[data-sinema="1"] .e-kisa { opacity: 0; pointer-events: none; } .e-nt, .e-kisa { transition: opacity .3s; } .e-tam[data-sinema="1"] .e-nt button { pointer-events: none; }
.e.kis .e-bant { height: 66px; } .e.kis .e-esk { padding-top: 88px; padding-bottom: 72px; } .e.kis.giz .e-tepe { transform: translateY(-120px); } .e.kis.giz .e-gk { transform: translateY(80px); } .e.kis .e-gk { transition: transform .3s cubic-bezier(.3,.8,.3,1); }
.e-bant { position: absolute; left: 0; right: 0; top: 0; height: 116px; background-color: #131d33; background-image: linear-gradient(180deg, rgba(0,0,0,.35), transparent 60%), var(--k-orgu); box-shadow: 0 10px 26px rgba(0,0,0,.55); } .e-bant::after { content: ""; position: absolute; left: 0; right: 0; bottom: 7px; height: 2.6px; background: repeating-linear-gradient(90deg, #ffd21f 0 10px, transparent 10px 16px); }
.e-dunya[data-eski="1"] canvas.uc { filter: blur(9px) brightness(.30) saturate(.8); } .e-dunya[data-eski="1"]::after { content: ""; position: absolute; inset: 0; background: rgba(8,13,25,.52); }
.e-yok { position: absolute; left: 50%; top: 46%; transform: translate(-50%,-50%); max-width: 520px; text-align: center; color: #f6edd9; } .e-dunya.bos { background-color: #131d33; background-image: radial-gradient(80% 70% at 50% 40%, transparent, rgba(0,0,0,.6)), var(--k-orgu); }
`;
/* yeni dünyanın ortak hesabı: aynı kayıt nesnesi için bir kez yapılır */
export function useDunya(d, bugun, api, simdi) {
  const H = useMemo(() => (d ? ibHesap(ibAl(d), bugun, api) : null), [d, bugun]); const sz = useMemo(() => (H ? sezonHesap(H, d) : null), [H]);
  const gun = useMemo(() => (H ? gunOzet(H, d, api.gruplar, simdi) : null), [H, simdi]); const kutu = useMemo(() => (H ? ekHaber(H, d, sz, gelenKutusu(H, d, api.gruplar, sz)) : []), [H, sz]); return { H, sz, gun, kutu };
}
const RGB = (h) => { const n = parseInt(h.slice(1), 16); return Math.max(n >> 16, (n >> 8) & 255, n & 255); };
const HEX = /^#[0-9a-f]{6}$/i; const YED = ["#c81f34", "#f6edd9", "#ffd21f"];
const renkBul = (api, ad) => { let r = null; try { r = (api.kulupRenk && api.kulupRenk(ad)) || null; if (!r && api.armaKimlik) { const k = api.armaKimlik(ad); r = [k.ana, k.ikinci, k.vurgu]; } } catch (e) {} return YED.map((y, i) => (r && HEX.test(r[i] || "") ? r[i] : i === 2 && r && HEX.test(r[1] || "") ? r[1] : y)); };

export function Dunya(p) {
  const { d, bugun, simdi, od, sekme, altSekme, git: git0, api, modDegis, nav, navGrup, grupBildirim, kalite, eylem, acikKatman, kilit, children } = p; const { H, sz, gun, kutu } = p.dunya; const gruplar = api.gruplar; const kh = api.kh;
  const az = useMemo(() => azMi() || (d.ayarlar && d.ayarlar.hareket === false), [d.ayarlar && d.ayarlar.hareket]); const olc = api.olcek || 0.85; const net = olc * 1.176; const ses = cal; const yer = useYer(net), dar = yer.dar, orta = yer.sik;
  const [kat, setKat] = useState(null); const yuva = useRef(null); const [ev, setEv] = useState(null); const [yok, setYok] = useState(false); const [us, setUs] = useState(null);
  const bu = haftaBasi(bugun); const [bas, setBas] = useState(bu); const [did, setDid] = useState(null); const [cek, setCek] = useState(null); const [ilk, setIlk] = useState(null); const [devam, setDevam] = useState(false); const [fer, setFer] = useState(0); const ferOrta = useRef(null); const [film, setFilm] = useState(null); const [gos, setGos] = useState(null); const [lup, setLup] = useState(false); const [acl, setAcl] = useState(false);
  const [kart, setKart] = useState(null); const [kim, setKim] = useState(null); const [olcum, setOlcum] = useState(null); const [mektup, setMektup] = useState(false); const [blok, setBlok] = useState(null); const [tost, tostEl] = useTost(); const dR = useRef(d); dR.current = d;
  /* aynı tıklamada art arda iki yazım birbirini ezmesin: en güncel kayıt hemen elde tutulur */
  const kaydet = useMemo(() => { const f = (y) => { dR.current = y; p.kaydet(y); }; f.sessiz = (y) => { dR.current = y; (p.kaydet.sessiz || p.kaydet)(y); }; return f; }, [p.kaydet]); const sessiz = kaydet.sessiz;
  const ad = (d.kulup && d.kulup.ad) || "FORMA"; const renk = useMemo(() => renkBul(api, ad), [ad]); const y81 = y81Al(d); const ilkSinav = H.ib.oturum.ilkSinav;
  const evv = useMemo(() => evrenVeri({ H, sz, d, kutu, gun, gruplar, kh, renk, bas }), [H, sz, kutu, gun, renk, bas]); const evvR = useRef(evv); evvR.current = evv; const mac = sz.bu.mac;
  const yeni = ODA_ID.has(sekme) && !kilit; const durak = yeni ? DUR[sekme] : null; const durR = useRef(durak); durR.current = durak; const panelR = useRef(null); const didR = useRef(did); didR.current = did; const evR = useRef(null); evR.current = ev;

  /* ── gezinme ── */
  const git = useCallback((s, a) => { setDevam(false); setUs(null); ses(s === "kulupoda" || !ODA_ID.has(s) ? "cekmece" : s === "simulator" ? "tunel" : s === "manset" ? "kagit" : "gecis"); if (s !== "oyuncular") setDid(null); if (s !== "konuk") setKim(null); setKart(null); if (s === "kayitmasa" && !(a && a.ilk)) setIlk(null); git0(s, ODA_ID.has(s) ? undefined : a); }, [git0]);
  const okundu = (id) => { const y = yAl(dR.current); if (!y.okundu[id]) sessiz(yYaz(dR.current, { okundu: Object.fromEntries([...Object.entries(y.okundu).slice(-160), [id, 1]]) })); };
  const devamAc = useCallback(() => { if (evR.current && evR.current.mesgul) return; ferOrta.current = () => { git0("ana"); setDevam(true); const e = evR.current; if (e) { panelR.current = null; e.git("nate", { panel: { yer: "alt", boy: 200 }, sure: 0 }); } }; if (az) { ferOrta.current(); return; } setFer((k) => k + 1); }, [az, git0]);
  const filmAc = useCallback((b) => { const h = sz.haftalar.find((q) => q.bas === (b || bu)); const m = h && h.mac; if (!m || m.tatil) { tost(m ? "Milli arada maç yok" : "Bu haftanın maçı yok"); return; } if (!evR.current || evR.current.mesgul) { if (!evR.current) tost("Film için üç boyutlu dünya gerekiyor"); return; } setDevam(false); setFilm(m); }, [sz, bu]);
  const is = useCallback((ne, q = {}) => { const cur = dR.current; const pid = q.pid || (q.did ? dersPid(api.gruplar, q.did) : null);
    if (ne.startsWith("ib:")) { setDevam(false); eylem({ ib: ne.slice(3) }); return; } if (ne.startsWith("eski:")) { git(ne.slice(5), q.a); return; }
    if (ne === "elle") { setIlk({ pid, dk: q.dk, tarih: q.tarih, konu: q.konu, k: Date.now() }); git("kayitmasa", { ilk: 1 }); return; } if (ne === "odak") { setDevam(false); api.odakAc(pid ? { pid } : {}); return; } if (ne === "olcum") { setDevam(false); setOlcum({ did: q.did }); return; } if (ne === "mektup") { setDevam(false); setMektup(true); return; }
    if (ne === "kadro") { git("oyuncular"); setDid(q.did || null); return; } if (ne === "sezon") { if (q.h) setBas(q.h); git("sezonyolu"); return; } if (ne === "sim") { git("simulator"); return; } if (ne === "konuk") { git("konuk"); setKim(q.kim || null); return; } if (ne === "kart") { setDevam(false); setKart(q.h || null); return; } if (ne === "kulup") { git("kulupoda"); return; } if (ne === "plan") { setBas(bu); git("plan"); return; } if (ne === "devam") { devamAc(); return; } if (ne === "film") { filmAc(q.h); return; } if (ne === "acilis") { aclAcR.current(); return; } if (ODA_ID.has(ne)) { git(ne); return; }
    if (ne === "blok" && pid) { /* bu haftada bugünden sonraki ilk boş yer */ let b0 = haftaBasi(bugun); const s = new Date().getHours() + new Date().getMinutes() / 60; for (let h = 0; h < 2; h++, b0 = gunEkle(b0, 7)) { const { g } = planAl(cur, b0); for (let i = 0; i < 7; i++) { const t = gunEkle(b0, i); if (t < bugun) continue; for (const b of BLOK) { if (g[i][b.id] || (t === bugun && b.bas < s)) continue; const y = g.map((e) => ({ ...e })); y[i][b.id] = pid; kaydet(planYaz(cur, b0, y)); ses("tik"); tost(`${pidBilgi(cur, api.gruplar, pid).ad}: ${tarihKisa(t)}, ${b.ad.toLocaleLowerCase("tr")} bloğu`, () => kaydet(cur)); return; } } } tost("Bu iki haftada boş blok kalmadı"); } }, [git, eylem, api, bugun, bu, kaydet, devamAc, filmAc]);
  const aclAcR = useRef(() => {}); const isR = useRef(is); isR.current = is; const gitR = useRef(git); gitR.current = git;

  /* ── kumaş dokuları bütün uygulamaya ── */
  const kokE = useRef(null); useLayoutEffect(() => { const k = kokE.current && kokE.current.closest("[data-arena-kok]"); if (!k) return; const v = kumasKur(); for (const n in v) k.style.setProperty(n, v[n]); k.classList.add("e-kum"); }, []);
  useEffect(() => { try { window.localStorage.setItem("forma:perde", JSON.stringify(renk)); } catch (e) {} }, [renk]);
  /* bulut düğmesi dünyada üst köşeye çıkar, sinemada saklanır */
  useEffect(() => { document.documentElement.dataset.dunya = devam || film || gos || acl ? "2" : "1"; return () => { delete document.documentElement.dataset.dunya; }; }, [devam, film, gos, acl]);
  useEffect(() => { ayarla(d.ayarlar.ses !== false, d.ayarlar.sesSeviye, d.ayarlar.ortamSes, d.ayarlar.muzikSes, d.ayarlar.efektSes); }, [d.ayarlar.ses, d.ayarlar.sesSeviye, d.ayarlar.ortamSes, d.ayarlar.muzikSes, d.ayarlar.efektSes]); /* üç gün içinde sınav varsa açılışta gerilim müziği */ const sinavYakin = ((H && H.takvim && H.takvim.acik) || []).some((t) => t.tur === "sinav" && !t.bitti && t.kalan >= 0 && t.kalan <= 3); useEffect(() => { sesHal({ gerilim: sinavYakin ? 1 : 0 }); }, [sinavYakin]); useEffect(() => { const f = () => uyandir(); window.addEventListener("pointerdown", f); window.addEventListener("keydown", f); return () => { window.removeEventListener("pointerdown", f); window.removeEventListener("keydown", f); }; }, []);
  /* ── tur bir kez kurulur, sonra değişmez ── */
  useEffect(() => { if (!y81Al(dR.current).tur) sessiz(y81Yaz(dR.current, { tur: turKur(bugun, ilkSinav) })); }, []);

  /* ── üç boyutlu dünya ── */
  const kal = kalite === "pil" ? 0 : kalite === "yuksek" ? (yer.tel ? 1 : 2) : yer.tel ? 0 : 1;
  useEffect(() => { let bit = false; const y = yuva.current; if (!y) return; evrenAl(y, { kalite: kal, az, v: evvR.current, ses: (a, g) => cal(a, g), ustunde: (id) => setUs(id), sec: (id) => { if (SEK[id]) gitR.current(SEK[id]); }, oran: perdeOran }).then((e) => { if (!e) return; if (bit) return; e.saat(new Date().getHours() + new Date().getMinutes() / 60); const n = durR.current; if (n && n !== "tunel") e.git(n, { panel: panelR.current, sure: 0 }); setEv(e); window.__evren = e; e.sesIc = _ic; e.git0 = (s, a) => gitR.current(s, a); e.is0 = (n, q) => isR.current(n, q); setTimeout(perdeBitir, 60); }).catch((e) => { console.error(e); if (!bit) { setYok(true); perdeBitir(); } }); return () => { bit = true; setEv(null); evrenBirak(); }; }, [kal]);
  useEffect(() => { if (ev) { ev.az = az; ev.m.rig.az = az; ev.m.rig.el = az ? 0 : 1; } }, [ev, az]); useEffect(() => { if (ev) ev.saat(simdi / 60); }, [ev, Math.floor(simdi / 5)]);
  useEffect(() => { if (!ev) return; const f = () => ev.boyut(); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, [ev]);
  /* eski ekran ya da tam örten pencere açıkken dünya durur */
  useEffect(() => { if (ev) ev.durdur(!yeni); }, [ev, yeni]);
  /* kulak kamerayla yürür: tünele yaklaştıkça tribün açılır; Nate'in şişleri elleriyle birlikte tıkırdar */
  useEffect(() => { if (!ev) return; let el = 0; const f = () => { const m = ev.m; if (m.sahne !== ev.o) return; kulak(m.kamera.position, m.rig.b); const N = ev.o.nate; if (N.pozAd === "or" && m.zaman % 27 < 11) { const k = Math.floor((m.zaman * 5.2) / Math.PI); if (k !== el) { el = k; natEl(k & 1 ? 1 : 0.7); } } }; ev.m.dinle.add(f); return () => { ev.m.dinle.delete(f); }; }, [ev]);
  useEffect(() => { if (film) { sahne("mac", null); return; } if (!yeni) { sahne("eski", null); return; } if (durak === "tunel") { sahne("oda", "tunel"); const t = setTimeout(() => sahne("iplik", "tunel"), 1500); return () => clearTimeout(t); } sahne("oda", durak); }, [film, yeni, durak]); useEffect(() => () => sahne("eski", null), []);
  /* pano ölçüsünü bildirir, kamera eşyayı boş kalan yana alır */
  const bildir = useCallback((q) => { const e = evR.current; const D = durR.current; let r = q; if (q && !zoomTam()) { const z = (api.olcek || 0.85) * 1.176; r = q.yer === "alt" ? { ...q, boy: q.boy * z } : { ...q, en: q.en * z }; } const o = panelR.current; const ayni = o && r && o.d === D && o.yer === r.yer && Math.abs((o.en || 0) - (r.en || 0)) < 4 && Math.abs((o.boy || 0) - (r.boy || 0)) < 4 && o.k === didR.current; panelR.current = r ? { ...r, d: D, k: didR.current } : null; if (!e || ayni || e.mesgul) { if (e) e.panel = panelR.current; if (e && D === "tunel") e.ipPanel(panelR.current); return; } if (D === "tunel") { e.durak = "tunel"; e.panel = panelR.current; e.ipPanel(panelR.current); return; } if (D === "kadro" && didR.current) { e.durak = "kadro"; e.panel = panelR.current; e.formaBak(DERS_SIRA.indexOf(didR.current)); return; } e.git(D, { panel: panelR.current }); }, []);
  /* panosu olmayan duraklar */
  useEffect(() => { if (!ev || devam || film || acl) return; if (durak === "ana" || durak === "dunya" || (durak === "kadro" && !did && !dar)) { panelR.current = null; ev.git(durak, { panel: null }); } }, [ev, durak, did, devam, film, acl]);
  /* yeni veri dünyaya geçer; bekleyen bir dikiş varsa önce o gösterilir */
  const dikR = useRef(null); const gosN = useRef(null);
  const goster = async (q) => { const e = evR.current; if (!e || e.mesgul || acikKatman) { if (e) e.statOr(evvR.current.v.ilerleme, 1.6); return; } const m = szR.current.bu.mac; const gol = !m.tatil && m.biz > q.biz ? { k: Math.max(0, DERS_SIRA.indexOf(q.did)) } : null; setGos({ ad: q.ad, renk: q.renk, e: "ilmek", dk: q.dk }); await e.dikis({ renk: q.renk, dk: q.dk, once: q.oran, sonra: evvR.current.v.ilerleme, gol, yazi: (q.did ? FORMA_AD[q.did] : q.ad).toLocaleUpperCase("tr").slice(0, 9), adimda: (a, n) => { if (a === "ilmek") { if (gosN.current) gosN.current.textContent = say(n); } else if (a === "stat") setGos((o) => o && { ...o, e: "stat", oran: Math.round(evvR.current.olcu.oran * 1000) / 10 }); else setGos((o) => o && { ...o, e: "gol", skor: `${m.biz}–${m.onlar}` }); } }); setGos(null); const D = durR.current; if (D && D !== "tunel") e.git(D, { panel: panelR.current }); };
  const szR = useRef(sz); szR.current = sz; const topR = useRef(null);
  useEffect(() => { if (!ev) return; const top = evv.olcu.dk; if (!dikR.current && topR.current != null && top - topR.current >= 1 && top - topR.current <= 600 && yeni && !film) { const l = (d.antrenman || {})[bugun] || []; const s = l[l.length - 1]; if (s && Date.now() - (s.ts || 0) < 12 * 60000 && Date.now() - (s.ts || 0) > -60000) { const b = pidBilgi(d, gruplar, s.pid); dikR.current = { dk: Math.round(top - topR.current), renk: b.did ? b.renk : DIGER_RENK, ad: b.ad, did: b.did, biz: bizR.current, oran: 0 }; } } topR.current = top; const q = dikR.current; ev.yaz(evv, { stat: !q || !!gos }); if (q && !gos) { dikR.current = null; goster(q); } bizR.current = sz.bu.mac.biz; }, [ev, evv]); const bizR = useRef(sz.bu.mac.biz);
  const dik = useCallback((y, q) => { dikR.current = { ...q, biz: szR.current.bu.mac.biz || 0, oran: evvR.current.v.ilerleme }; const once = dR.current; kaydet(y); tost(`${q.ad}: ${say(q.dk)} ilmek${q.tarih !== bugun ? `, ${tarihKisa(q.tarih)}` : ""}`, () => kaydet(once)); }, [kaydet, bugun]);

  /* ── açılış filmi: ilk girişte bir kez ── */
  useEffect(() => { if (ev && yeni && sekme === "ana" && !acikKatman && !y81Al(dR.current).acilis2) setAcl(true); }, [ev]); const aclAc = useCallback(() => { if (!evR.current || evR.current.mesgul) return; git0("ana"); setDevam(false); setAcl(true); }, [git0]); aclAcR.current = aclAc;
  /* ── konuklar ve kartlar ── */
  const knk = useMemo(() => konuklar(H, d), [H, d]); const knkIc = durak === "konuk"; const knkBu = knkIc ? kim || knk[0] || "muhabir" : knk[0] || null; const knkG = acl || film ? null : knkBu; useEffect(() => { if (knkIc && !kim) setKim(knk[0] || "muhabir"); }, [knkIc, kim]);
  const knkI = useRef(true); useEffect(() => { if (!ev) return; if (acl || film) return; const gel = () => { const o = ev.o.konukAd; if (o === knkG) return; ev.konuk(knkG); ses(knkG ? "gelen" : "giden"); }; if (knkIc) { gel(); return; } const t = setTimeout(() => { knkI.current = false; if (ev && !ev.mesgul) gel(); }, knkI.current ? 2600 : 900); return () => clearTimeout(t); }, [ev, knkG, knkIc, acl, film]);
  const knkSonra = (k) => { const y = dR.current; sessiz(y81Yaz(y, { konuk: { ...((y.y81 || {}).konuk || {}), [k]: bugun } })); const l = knk.filter((q) => q !== k); if (l.length) setKim(l[0]); else git("ana"); };
  const kartL = useMemo(() => kartlar(H, d, sz), [H, d.y81 && d.y81.tur, sz]); const kartAc = useCallback((b) => { ses("kagit"); setKart(b); }, []);
  /* ── büyüteç ── */
  useEffect(() => { if (!ev) return; const L = ev.m.lup; if (!lup) { L.r = 0; ev.m.uyan(); return; } L.r = dar ? 90 : 142; L.k = 2.1; const f = (e) => { L.x = e.clientX; L.y = e.clientY; ev.m.uyan(); }; L.x = window.innerWidth / 2; L.y = window.innerHeight / 2; window.addEventListener("pointermove", f, { passive: true }); return () => { window.removeEventListener("pointermove", f); L.r = 0; }; }, [ev, lup]); useEffect(() => { if (!yeni || film || devam) setLup(false); }, [yeni, film, devam]);
  /* ── klavye ── */
  useEffect(() => { const f = (e) => { const t = e.target && e.target.tagName; if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.repeat || /^(INPUT|TEXTAREA|SELECT)$/.test(t || "") || (e.key === " " && /^(BUTTON|A)$/.test(t || "")) || (e.target && e.target.isContentEditable)) return; if (blok || olcum || mektup || kart || acikKatman || film || devam || gos || acl) return; if (!yeni) return; if (e.key === " ") { e.preventDefault(); devamAc(); } else if (/^[1-9]$/.test(e.key)) { e.preventDefault(); git(ODA[Number(e.key) - 1][0]); } else if (e.key === "l" || e.key === "L") { e.preventDefault(); setLup((q) => !q); } else if (e.key === "s" || e.key === "S") { e.preventDefault(); const ac = dR.current.ayarlar.ses === false; sessiz({ ...dR.current, ayarlar: { ...dR.current.ayarlar, ses: ac } }); tost(ac ? "Ses açıldı" : "Ses kapandı"); } else if (e.key === "Escape") { if (lup) setLup(false); else if (did) setDid(null); else if (cek != null) setCek(null); else if (sekme !== "ana") git("ana"); } }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [blok, olcum, mektup, acikKatman, film, devam, gos, acl, yeni, sekme, devamAc, git, lup, did, cek, kart]);

  /* ── içerik ── */
  const kap = useCallback(() => gitR.current("ana"), []); const O = { d, H, sz, evv, ev, kat, kaydet, gruplar, bugun, bas, setBas, az, dar, kapat: kap, bildir, ses, is, git, tost, filmAc, od, kartL, kartAc };
  const hafta = useMemo(() => mezuraHafta(sz, evv.turK), [sz, evv.turK]); const secI = Math.max(0, sz.haftalar.findIndex((h) => h.bas === bas)); const buI = Math.max(0, sz.haftalar.findIndex((h) => h.bas === bu)); const macBak = (sz.haftalar[secI] || sz.bu).mac;
  const mezBilgi = (i) => { const h = sz.haftalar[i]; if (!h) return { ad: "", alt: "" }; const s = haftaSehir(evv.turK, h.bas, ilkSinav); const k = Math.round(gunFarki(h.bas, bu) / 7); return { ad: s ? s.ad : "Hazırlık", alt: `${tarihKisa(h.bas)} haftası, ${k === 0 ? "bu hafta" : k === 1 ? "gelecek hafta" : k === -1 ? "geçen hafta" : k > 0 ? `${k} hafta sonra` : `${-k} hafta önce`}` }; };
  const kr = kutu.filter((k) => !k.okundu); const pk = od ? od.paketler.length + od.bildirim.sandik + od.bildirim.cark : 0; const ana = durak === "ana", kure = durak === "dunya";
  const etk = useMemo(() => { const s = evv.sehir; const l = [{ id: "stat", ad: "Kendi stadın", alt: `%${(evv.olcu.oran * 100).toLocaleString("tr-TR", { maximumFractionDigits: 1 })} örüldü`, dur: ana }, { id: "bavul", ad: s ? s.ad : "Bavul", alt: s ? (s.ev ? "ilk iç saha maçı" : `${s.i + 1}. deplasman`) : "tur pazartesi başlıyor", dur: ana && !yer.mini }, { id: "manset", ad: "Manşet", say: kr.length, alt: kr[0] ? kr[0].konu : "yeni haber yok", dur: ana && !dar }, { id: "kayit", ad: "Dikiş makinesi", alt: "yaptığın çalışmayı işle", dur: ana && !yer.mini }, ...(knkG ? [{ id: "konuk", ad: KONUK[knkG].ad, alt: KONUK[knkG].etiket, dur: ana && !dar }] : []), { id: "nate", ad: "Nate", alt: "sor, birlikte bakalım" }, { id: "tur", ad: "Deplasman turu", alt: `${evv.turK.liste.length} şehir` }, { id: "plan", ad: "Kesim panosu", alt: gun.toplam ? `bugün ${gun.toplam} parça, ${gun.biten} dikildi` : "bugün boş" }, { id: "kadro", ad: "Formalar", alt: "altı ders, altı forma" }, { id: "tunel", ad: "Bin İplik", alt: `Kasım'a ${Math.max(0, H.kalanGun)} gün` }, { id: "atki", ad: "Sezon atkısı", alt: `${say(evv.olcu.dk)} ilmek` }, { id: "vitrin", ad: "Vitrin", say: pk, alt: pk ? "açılmayı bekleyen ödül var" : "kupalar, formalar, flamalar" }, { id: "raf", ad: "İplik rafı", say: kh && kh.vade ? kh.vade.length : 0, alt: "konular ve sökükler" }, { id: "cekmece", ad: "Çekmeceler", alt: "bütün eski odalar" }, { id: "tezgah", ad: "Diploma kilimi", alt: H.toplam ? `${H.toplam} / 45, hedef ${H.hedefToplam}` : "notlar bekleniyor" }]; return l; }, [evv, kr.length, pk, ana, gun, dar, knkG, yer.mini]);
  const sakla = !!gos; const sinema = devam || !!film || !!gos || acl; const mezGor = yeni && !sinema && !dar && ["tur", "bavul", "plan"].includes(durak); const grup = !yeni ? nav.find((g) => g.id === navGrup(sekme, altSekme)) : null; const ipSec = IPTE.some((x) => x[0] === sekme) ? sekme : yeni ? (["manset", "stat", "bavul", "nate", "konuk"].includes(durak) ? "ana" : null) : "kulupoda";
  const notu = siradaYazi({ d, H, gun, kutu, simdi, gruplar }); const no = Math.round(gunFarki(bas, evv.turK.bas) / 7) + 1;
  const hedefYaz = (v) => { const o = d; const ib = ibAl(d); kaydet({ ...d, ib: { ...ib, plan: { ...ib.plan, haftaSaat: v } } }); tost(`Haftalık hedefin ${v} saat oldu`, () => kaydet(o)); };
  /* basık ekranda eski odalar: aşağı kaydırınca tepe ve alt çubuk çekilir, yukarı kaydırınca döner */
  const giz = useGiz(!yeni && yer.kis, sekme);
  const pano = !yeni || devam || film || acl ? null : { kayit: () => <KayitPano {...O} api={api} dik={dik} ilk={ilk} makara={(r) => ev && ev.oda.makaraTak(r)} />, plan: () => <PlanPano {...O} blokAc={setBlok} />, kadro: () => <KadroPano {...O} did={did} setDid={setDid} />, tur: () => <TurPano {...O} />, bavul: () => <SehirPano {...O} />, tunel: () => <IplikPano {...O} renk={renk} hedefYaz={hedefYaz} />, atki: () => <AtkiPano {...O} />, tezgah: () => <TezgahPano {...O} ibAc={() => modDegis("ib", { x: window.innerWidth / 2, y: window.innerHeight / 2 })} />, cekmece: () => <CekmecePano {...O} nav={nav} grupBildirim={grupBildirim} ac={cek} setAc={setCek} />, manset: () => <MansetPano {...O} kutu={kutu} okundu={okundu} kulup={ad} />, stat: () => <StatPano {...O} />, raf: () => <RafPano {...O} kh={kh} api={api} />, vitrin: () => <VitrinPano {...O} />, konuk: () => <KonukPano {...O} kim={knkBu} sira={knk} setKim={setKim} sonra={knkSonra} kulup={ad} key={knkBu} />, nate: () => <NatePano {...O} gun={gun} kh={kh} api={api} /> }[durak];
  return <><style>{CSS}</style><div ref={kokE} className={"e" + (dar ? " dar" : "") + (yer.yan ? " yan" : "") + (yer.kis ? " kis" : "") + (yer.mini ? " mini" : "") + (orta && !dar ? " sik" : "") + (pano ? " acik" : "") + (giz && !yeni ? " giz" : "") + (az ? " e-az" : "")} style={{ display: "contents" }}>
    <div className={"e-dunya" + (yok ? " bos" : "")} ref={yuva} data-eski={yeni ? 0 : 1} />
    {!yeni && <div className="e-esk" data-eski-ekran="1">{children}</div>}
    <div className="e-kat" ref={setKat} id="oda">
      {yeni && !ana && !kure && !film && !gos && !acl && ev && <Etiketler ev={ev} l={etk} us={devam || lup ? null : us} sec={(id) => git(SEK[id])} az={az} key={devam ? "d" : "e"} />}
      <div className="e-ui e-tam" data-sinema={sinema ? 1 : 0} data-sakla={sakla ? 1 : 0}>
        {ana && !sinema && <MasaEkran {...{ d, H, sz, ev, od, ad, renk, kutu, git, is, yer, pk, gun, kh, gruplar, simdi, bugun }} dersRenk={evv.v.dersRenk} m={mac} sehir={evv.sehir} okunmaz={kr.length} filmAc={() => filmAc()} ibAc={(e) => { const r = e.currentTarget.getBoundingClientRect(); const z = zoomTam() ? 1 : net; modDegis("ib", { x: (r.left + r.width / 2) * z, y: (r.top + r.height / 2) * z }); }} paletAc={p.paletAc} zilAc={p.zilAc} geriAl={p.geriAl} geriSayi={p.geriSayi} sesAcik={d.ayarlar.ses !== false} sesDegis={() => { const ac = dR.current.ayarlar.ses === false; sessiz({ ...dR.current, ayarlar: { ...dR.current.ayarlar, ses: ac } }); tost(ac ? "Ses açıldı" : "Ses kapandı"); }} />}
        {kure && !sinema && <AnaEkran {...{ H, sz, ev, od, ad, renk, kutu, git, is, api, az, yer, kat, pk }} m={mac} sehir={evv.sehir} no={no} konular={evv.kure.konular} okunmaz={kr.length} filmAc={() => filmAc()} ibAc={(e) => { const r = e.currentTarget.getBoundingClientRect(); const z = zoomTam() ? 1 : net; modDegis("ib", { x: (r.left + r.width / 2) * z, y: (r.top + r.height / 2) * z }); }} paletAc={p.paletAc} zilAc={p.zilAc} geriAl={p.geriAl} geriSayi={p.geriSayi} sesAcik={d.ayarlar.ses !== false} sesDegis={() => { const ac = dR.current.ayarlar.ses === false; sessiz({ ...dR.current, ayarlar: { ...dR.current.ayarlar, ses: ac } }); tost(ac ? "Ses açıldı" : "Ses kapandı"); }} />}
        {!ana && !kure && <div className="e-tepe">{!yeni && <div className="e-bant" />}{!dar && <IpMenu liste={IPTE.map(([id, a], i) => ({ id, ad: a.toLocaleUpperCase("tr"), kisa: String(i + 1) }))} sec={ipSec} degis={(id) => git(id)} sol={orta ? 279 : 334} sag={orta ? 222 : 310} olcek={net} az={az} />}
          <div className="e-ust"><Kulup Arma={api.Arma} ad={ad} od={od} git={git} dar={dar} />{ana && !dar && <div style={{ paddingTop: 12 }}><MacKarti H={H} m={macBak} renk={renk} bas={bas} sehir={haftaSehir(evv.turK, bas, ilkSinav)} no={no} ac={() => filmAc(bas)} az={az} key={bas} /></div>}</div>
          <Araclar {...{ od, git, dar }} paletAc={p.paletAc} zilAc={p.zilAc} geriAl={() => { ses("makara"); p.geriAl(); }} geriSayi={p.geriSayi} sesAcik={d.ayarlar.ses !== false} sesDegis={() => { const ac = dR.current.ayarlar.ses === false; sessiz({ ...dR.current, ayarlar: { ...dR.current.ayarlar, ses: ac } }); if (ac) setTimeout(() => ses("isik"), 60); tost(ac ? "Ses açıldı" : "Ses kapandı"); }} lup={lup} lupDegis={() => setLup((q) => !q)} ib={(e) => { const r = e.currentTarget.getBoundingClientRect(); const z = zoomTam() ? 1 : net; modDegis("ib", { x: (r.left + r.width / 2) * z, y: (r.top + r.height / 2) * z }); }} /></div>}
        {pano && pano()}
        {false && <div className="e-nt"><p className="p" key={notu} onClick={() => 0}>{notu}</p><button type="button" className="e-d ana dv" onClick={devamAc} title="Boşluk">DEVAM<Ikon ad="ok" boy={26} /></button></div>}
        {false && <div className="e-nt"><p className="p">{notu}</p></div>}
        {gos && <Gosteri g={gos} n={gosN} />}{yok && ana && <p className="e-yok">Bu cihazda üç boyutlu dünya açılamadı. Bütün masalar üstteki ipte duruyor.</p>}
      </div>
      {yeni && !ana && !kure && !dar && <div className={"e-mezk" + (mezGor ? "" : " in")}><Mezura hafta={hafta} bu={buI} sec={secI} degis={(i) => { const h = sz.haftalar[i]; if (h && h.bas !== bas) setBas(h.bas); }} bilgi={mezBilgi} olcek={net} az={az} ses={ses} renk={renk[0]} kutu={ana} sol={ana ? 690 : 0} mer={ana ? 0.5 : orta ? 0.27 : 0.29} key={ana ? "a" : "b"} /></div>}
      {devam && kat && <Serit {...{ d, H, gun, kutu, sz, gruplar, simdi, kaydet, is, git, ev, kat, az, dar, ses }} makara={(r) => ev && ev.oda.makaraTak(r)} kapat={() => { setDevam(false); panelR.current = null; }} />}
      {film && kat && <Film {...{ H, d, evv, kaydet, ev, kat, az, dar, ses, ortam, is }} m={film} kulup={ad} desen={api.formaDesen ? api.formaDesen(ad) : "duz"} hafif={kal < 2} kapat={() => setFilm(null)} />}
      {dar && !sinema && !ana && !kure && <AltCubuk sekme={sekme} git={git} devam={devamAc} l={ODA.slice(1).map(([id, a]) => ({ id, ad: a, say: id === "manset" ? kr.length : id === "vitrinoda" ? pk : 0 }))} />}
      {acl && ev && <DunyaAcilis {...{ ev, az, ses, ad }} bitti={() => { setAcl(false); if (!y81Al(dR.current).acilis2) sessiz(y81Yaz(dR.current, { acilis2: Date.now() })); }} />}
      <Imlec ac={yeni && !az && !dar && !film && !lup && !acl} />
    </div>
    <Fermuar k={fer} az={az} renk={renk[0]} ses={ses} orta={() => ferOrta.current && ferOrta.current()} />
    </div>
    {!yeni && grup && !dar && <AltMenu grup={grup} sekme={sekme} altSekme={altSekme} git={git} />}
    {olcum && <OlcumFormu ib={H.ib} bugun={bugun} did={olcum.did} az={az} kapat={() => setOlcum(null)} kaydet={(o, n) => { const once = dR.current; kaydet(olcumKaydet(once, o)); ses("odul"); tost(`${DERSLER[o.did].kisa}: yaklaşık ${n} olarak işlendi`, () => kaydet(once)); }} />}
    {kart && ev !== undefined && <KartPencere {...{ ev, H, az, dar, ses }} liste={kartL} bas={kart} sec={setKart} kapat={() => setKart(null)} kulup={ad} sehirAc={(b) => { setKart(null); setBas(b); git("bavul"); }} />}
    {mektup && <MektupFormu mektup={yAl(d).mektup} bugun={bugun} acilis={ilkSinav} acilisYazi={new Date(ilkSinav + "T12:00:00").toLocaleDateString("tr-TR", { day: "numeric", month: "long", year: "numeric" })} az={az} kapat={() => setMektup(false)} kaydet={(m) => { kaydet(yYaz(dR.current, { mektup: m })); ses("odul"); tost("Mektup dikildi ve mühürlendi"); }} />}
    {blok && <BlokFormu q={blok} {...{ d, H, gruplar, kaydet, is, az }} kapat={() => setBlok(null)} />}{tostEl}</>;
}
/* eski odaların ikinci sırası: çekmecenin içindekiler */
function AltMenu({ grup, sekme, altSekme, git }) { return <nav className="e e-altk" aria-label={`${grup.ad} odaları`}><button type="button" className="e-d ince koyu" onClick={() => git("kulupoda")}><Ikon ad="geri" boy={17} />Çekmeceler</button>{grup.alt.map((a) => <button key={a.ad} type="button" className="al" aria-current={a.s === sekme && (a.a || null) === (altSekme || null) ? "page" : undefined} onClick={() => git(a.s, a.a)}>{a.ad}</button>)}</nav>; }
export { evreBul, saatYaz, pidDers };
