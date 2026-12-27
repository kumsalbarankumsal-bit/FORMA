/* SES DÜNYASI · üç kat: uygulamanın kendi müziği, gerçek tribün kayıtları, sahnenin olayları.
   Müzik dört katmandır (piyano, yaylı, ritim, koro); nerede olduğuna ve ne olduğuna göre katlar açılır. Dokunuşlar sessizdir: ses yalnız bir şey olunca gelir.
   Her sesli olay aynı anda "forma-ses" olayıyla ekrana da yazılır; ses kapalıyken hiçbir bilgi kaybolmaz.
   Kayıtlar: public/ses/tribun (Gregor Quendel, CC BY 4.0, bkz. public/ses/KAYNAK.txt) · Beste: arac/muzik/besteci.py */
import { SR } from "./ses/uret.js";
const kis = (v, a, b) => Math.max(a, Math.min(b, v)), kar = (a, b, t) => a + (b - a) * t, R = (a, b) => a + Math.random() * (b - a);
let C = null, ana = null, cikis = null, G = null, yankiS = null, yankiT = null, isci = null, acik = true;
const AY = { genel: 0.9, muzik: 0.8, ortam: 0.7, efekt: 1 }; /* kullanıcının ayarı */ const KAZ = { muzik: 2.0, ortam: 1.9, efekt: 1.1 }; /* laptop hoparlöründe ölçülen denge */
const D = {}, B = {}, istek = {}; /* D: dosyalar, B: işçinin ürettiği eşya sesleri */
const K = { sahne: "oda", durak: "ana", yakin: 0, t: 0, muzik: false, odak: false, gece: false, gerilim: 0 };
const simdi = () => C.currentTime; const git = (p, v, sn = 0.6) => { try { p.cancelScheduledValues(simdi()); p.setTargetAtTime(v, simdi(), Math.max(0.01, sn / 3)); } catch (e) {} };
const KOK = (typeof import.meta !== "undefined" && import.meta.env && import.meta.env.BASE_URL) || "/";
const DOSYA = { "tema-piyano": "muzik/", "tema-yayli": "muzik/", "tema-ritim": "muzik/", "tema-koro": "muzik/", gece: "muzik/", gerilim: "muzik/", tribun: "tribun/", cosku: "tribun/", tezahurat1: "tribun/", tezahurat2: "tribun/", gol1: "tribun/", gol2: "tribun/", gol3: "tribun/", vah1: "tribun/", vah2: "tribun/", vah3: "tribun/", hey1: "tribun/", hey2: "tribun/", bitis: "tribun/", ...Object.fromEntries(["gol", "zafer", "yenilgi", "yukselme", "odul", "acilis", "mac", "gunsonu", "dogru", "hata", "uyari", "haber"].map((k) => ["ani-" + k, "muzik/"])) };
const hafif = typeof navigator !== "undefined" && (navigator.deviceMemory || 8) < 4;
function al(ad) { if (D[ad]) return Promise.resolve(D[ad]); if (istek[ad]) return istek[ad]; const hz = /^tema|^gece|^gerilim/.test(ad) ? (hafif ? 22050 : 32000) : hafif ? 24000 : 44100; return (istek[ad] = fetch(`${KOK}ses/${DOSYA[ad]}${ad}.mp3`).then((r) => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then((b) => new Promise((ta, ha) => new OfflineAudioContext(2, 1, hz).decodeAudioData(b, ta, ha))).then((b) => { D[ad] = b; return b; }).catch(() => { delete istek[ad]; return null; })); }

/* ── kuruluş: üç ayrı yol, ortak sınırlayıcı ── */
function kur() {
  if (typeof window === "undefined" || !acik) return null;
  if (!C) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return null; C = new A({ latencyHint: "interactive" }); ana = C.createGain(); ana.gain.value = AY.genel; const alt = C.createBiquadFilter(); alt.type = "highpass"; alt.frequency.value = 36; const lim = C.createDynamicsCompressor(); lim.threshold.value = -6; lim.knee.value = 5; lim.ratio.value = 12; lim.attack.value = 0.003; lim.release.value = 0.18; cikis = C.createGain(); cikis.gain.value = 0.94; ana.connect(alt); alt.connect(lim); lim.connect(cikis); cikis.connect(C.destination);
    G = {}; for (const k of ["muzik", "ortam", "efekt"]) { G[k] = C.createGain(); G[k].gain.value = AY[k] * KAZ[k]; G[k].connect(ana); } G.kis = C.createGain(); G.kis.connect(G.muzik); G.hava = C.createGain(); G.hava.connect(G.ortam); yankiS = C.createGain(); yankiT = C.createGain(); isciKur(); sirala(); }
  if (C.state === "suspended") C.resume().catch(() => {}); return C.state === "closed" ? null : C;
}
function isciKur() { if (isci) return; const al2 = (q) => { if (q.bitti || q.hata || !C) return; try { const b = C.createBuffer(q.k.length, q.k[0].length, SR); q.k.forEach((d, i) => b.copyToChannel(d, i)); if (q.ad.startsWith("yanki-")) { const yr = { "yanki-tunel": yankiT, "yanki-stat": yankiS }[q.ad]; if (!yr) return; const k = C.createConvolver(); k.normalize = false; k.buffer = b; yr.connect(k); k.connect(G.efekt); return; } (B[q.ad] = B[q.ad] || [])[q.i] = b; } catch (e) {} }; try { isci = new Worker(new URL("./ses/isci.js", import.meta.url), { type: "module" }); isci.onmessage = (e) => al2(e.data); isci.onerror = () => { isci = {}; }; isci.postMessage({ hafif }); } catch (e) { isci = {}; } }
/* önce açılışta duyulacaklar, sonra gerisi */
async function sirala() { await Promise.all(["ani-acilis", "tribun", "tema-piyano"].map(al)); sahnele(1.2); await Promise.all(["tema-yayli", "ani-gol", "ani-odul", "gol1", "cosku"].map(al)); sahnele(2); for (const ad of ["tema-ritim", "tema-koro", "ani-mac", "tezahurat1", "hey1", "vah1", "gol2", "ani-gunsonu", "ani-dogru", "ani-hata", "ani-haber", "ani-uyari", "ani-yukselme", "ani-zafer", "ani-yenilgi", "bitis", "hey2", "vah2", "vah3", "gol3", "tezahurat2", "gece", "gerilim"]) { if (hafif && (ad === "tema-koro" || ad === "gol3")) continue; await al(ad); if (/^tema|^gece|^gerilim/.test(ad)) sahnele(2); } }

/* ── çalma ── */
const sonN = {}; const sec = (l) => { const k = l[0]; let i = Math.floor(Math.random() * l.length); if (l.length > 1 && i === sonN[k]) i = (i + 1) % l.length; sonN[k] = i; return l[i]; };
function cal1(ad, { t = 0, v = 1, hiz = 1, sap = 0.02, pan = 0, no, al: kes, yol = "efekt", stat = 0, tunel = 0, bas = 0 } = {}) {
  if (!C) return null; let b = D[ad]; if (!b && B[ad]) { const d = B[ad].filter(Boolean); if (!d.length) return null; b = d[no == null ? Math.floor(Math.random() * d.length) : no % d.length]; } if (!b) { if (DOSYA[ad]) al(ad); return null; }
  const s = C.createBufferSource(); s.buffer = b; s.playbackRate.value = hiz * (1 + R(-sap, sap)); const g = C.createGain(); g.gain.value = v; let u = s; if (kes) { const f = C.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = kes; f.Q.value = 0.5; u.connect(f); u = f; } u.connect(g); let c = g; if (pan && C.createStereoPanner) { const p = C.createStereoPanner(); p.pan.value = kis(pan, -0.8, 0.8); g.connect(p); c = p; } c.connect(G[yol]); if (stat) { const e = C.createGain(); e.gain.value = stat; c.connect(e); e.connect(yankiS); } if (tunel) { const e = C.createGain(); e.gain.value = tunel; c.connect(e); e.connect(yankiT); } s.start(simdi() + t, bas); return { s, g, sn: b.duration }; }
/* kısa müzik işareti: ana müzik altında çekilir, bitince geri gelir */
let kisT = 0; function ani(ad, v = 1, { t = 0, der = 0.22 } = {}) { const q = cal1("ani-" + ad, { t, yol: "muzik", v: v * 0.62, sap: 0 }); if (!q) return; git(G.kis.gain, der, 0.25); clearTimeout(kisT); kisT = setTimeout(() => C && git(G.kis.gain, 1, 2.4), (t + q.sn * 0.72) * 1000); return q; }
const tribunSes = (l, o = {}) => cal1(sec(l), { yol: "ortam", ...o, v: (o.v || 1) * 0.72 });
/* sesin ekrandaki karşılığı */
const YAZI = {}; function yaz(ad, metin) { const n = Date.now(); if (n - (YAZI[ad] || 0) < 1500) return; YAZI[ad] = n; try { window.dispatchEvent(new CustomEvent("forma-ses", { detail: { ad, metin } })); } catch (e) {} }

/* ── döngüler ── dosyanın iki ucunda 0,30 sn pay var; ek yeri payın içinde kalır */
const PAY = 0.30, DN = {}; function dongu(ad, yol, bas) { let q = DN[ad]; if (q && q.s) return q; if (!D[ad]) { al(ad); return null; } const s = C.createBufferSource(); s.buffer = D[ad]; s.loop = true; s.loopStart = PAY; s.loopEnd = D[ad].duration - PAY; const f = C.createBiquadFilter(); f.type = "lowpass"; f.frequency.value = 16000; f.Q.value = 0.4; const g = C.createGain(); g.gain.value = 0; const p = C.createStereoPanner ? C.createStereoPanner() : C.createGain(); s.connect(f); f.connect(g); g.connect(p); p.connect(yol); s.start(0, bas == null ? PAY + Math.random() * (s.loopEnd - PAY - 1) : bas); return (DN[ad] = { s, f, g, p, h: 0 }); }
function kat(ad, v, { yol = G.kis, al: kes = 16000, pan = 0, sn = 1.6, bas } = {}) { const q = v > 0.001 || (DN[ad] && DN[ad].s) ? dongu(ad, yol, bas) : null; if (!q) return; if (Math.abs(q.h - v) > 0.001) { q.h = v; git(q.g.gain, v, sn); } git(q.f.frequency, kes, sn); if (q.p.pan) git(q.p.pan, pan, sn); clearTimeout(q.dt); if (v <= 0.001) q.dt = setTimeout(() => { if (q.h <= 0.001 && DN[ad] === q) { try { q.s.stop(); } catch (e) {} delete DN[ad]; } }, (sn + 1.5) * 1000); }
/* tema katları birlikte yürür: hepsi aynı anda başlar, yalnız sesleri değişir */
let temaT0 = 0; const temaBas = () => { const b = D["tema-piyano"]; if (!b) return PAY; const L = b.duration - 2 * PAY; if (!["piyano", "yayli", "ritim", "koro"].some((k) => DN["tema-" + k])) temaT0 = simdi(); return PAY + ((simdi() - temaT0) % L); };
let coskun = 0.2, tezBit = 0, uyku = false, dinlen = false, acildi = 0, gerT = 0;
/* sahnenin kendisi: müzik ve tribün buradan yönetilir */
export function sahnele(sn = 1.8) {
  if (!C || !G) return; const sus = !acik || uyku || document.hidden; const S = K.sahne, y = kis(K.yakin, 0, 1), od = K.odak; const ay = D["ani-acilis"] && Date.now() - acildi < 6800;
  /* müzik */
  const mz = sus || K.muzik || od ? 0 : 1; const ger = mz && K.gerilim > 0 && Date.now() < gerT ? 1 : 0; const gec = mz && !ger && K.gece && S !== "mac" ? 1 : 0; const T = mz && !ger && !gec ? (dinlen && S !== "mac" ? 0 : 1) : 0; const bas = temaBas(); const M = S === "mac" ? [0.35, 0.60, 0.95, 0.70] : S === "eski" ? [0.55, 0.32, 0, 0] : [0.80, kar(0.50, 0.85, y), 0.75 * y * y, 0.70 * y * y]; const kd = (S === "mac" ? 0.48 : S === "oda" ? kar(1, 0.70, y) : 1.25) * (ay ? 0.35 : 1);
  ["piyano", "yayli", "ritim", "koro"].forEach((k, i) => kat("tema-" + k, T * M[i] * kd, { sn: ay ? 3 : sn, bas })); kat("gece", gec * 0.46, { sn: sn + 0.6 }); kat("gerilim", ger * 0.60, { sn });
  /* tribün: içeride duvarın ardından, sahaya yaklaştıkça açık */
  const tr = sus ? 0 : od ? 0.10 : K.muzik ? 0.22 : 1; const hv = { yol: G.hava, sn }; const c = kis(coskun, 0, 1);
  if (S === "mac") { kat("tribun", tr * kar(0.62, 0.34, c), { ...hv, al: 15000 }); kat("cosku", tr * kar(0.10, 0.74, c), { ...hv, al: 15000, sn: 0.8 }); }
  else if (S === "eski") { kat("tribun", tr * 0.17, { ...hv, al: 1500 }); kat("cosku", 0, hv); }
  else { kat("tribun", tr * kar(0.36, 0.62, y) * (K.gece ? 0.6 : 1), { ...hv, al: kar(1900, 12000, y * y), pan: (1 - y) * -0.18 }); kat("cosku", tr * 0.28 * y * y, { ...hv, al: 9000 }); }
}
/* tribün kendi kendine yaşar: arada tezahürat başlar, bir pozisyona ses çıkar. Müzik de iki turdan sonra dinlenir */
let canT = 0, turT = 0; function canli() { clearTimeout(canT); canT = setTimeout(() => { try { if (C && acik && !uyku && !document.hidden && !K.odak && C.state === "running" && K.sahne !== "eski") { const mac = K.sahne === "mac", y = K.yakin, v = mac ? 0.85 : kar(0.26, 0.75, y), kes = mac ? undefined : kar(1700, 9000, y * y); if (Date.now() > tezBit && Math.random() < (mac ? 0.8 : 0.5)) { tezBit = Date.now() + 34000; tribunSes(["tezahurat1", "tezahurat2"], { v, al: kes }); } else tribunSes(["hey1", "hey2"], { v: v * 0.8, al: kes, pan: R(-0.3, 0.3) }); } } catch (e) {} canli(); }, (K.sahne === "mac" ? R(9, 17) : R(24, 48)) * 1000); }
function dinlenKur() { clearTimeout(turT); turT = setTimeout(() => { dinlen = true; sahnele(5); turT = setTimeout(() => { dinlen = false; sahnele(4); dinlenKur(); }, R(55, 85) * 1000); }, 176000); }
let uyT = 0; const kipirti = () => { if (uyku) { uyku = false; sahnele(1.5); } clearTimeout(uyT); uyT = setTimeout(() => { uyku = true; sahnele(4); }, 240000); };
let dinliyor = false, seslendi = 0; function dinle() { if (dinliyor || typeof window === "undefined") return; dinliyor = true; for (const o of ["pointerdown", "pointermove", "keydown", "wheel"]) window.addEventListener(o, () => { const n = Date.now(); if (uyku || n - seslendi > 4000) { seslendi = n; kipirti(); } }, { passive: true }); document.addEventListener("visibilitychange", () => sahnele(document.hidden ? 0.5 : 1.6)); canli(); kipirti(); dinlenKur(); }

/* ── olaylar ── */
const cosku = (v, ms, yum = 2.4) => { coskun = Math.max(coskun, v); sahnele(0.4); clearTimeout(cosku.t); cosku.t = setTimeout(() => { coskun = 0.2; sahnele(yum); }, ms); };
const mac = () => K.sahne === "mac";
const SES = {
  /* dünyadaki olaylar */
  gol: () => { yaz("gol", "Tribün gole ayağa kalktı"); cal1("file", { v: 0.5 }); tribunSes(["gol1", "gol2", "gol3"], { t: 0.05, v: 1.25 }); ani("gol", 0.85, { t: 0.35 }); cosku(1, 8000); tezBit = Date.now() + 9000; setTimeout(() => C && acik && tribunSes(["tezahurat1", "tezahurat2"], { v: mac() ? 0.9 : 0.6 }), 8200); },
  golYedik: () => { yaz("gol", "Rakip gol attı, tribün sustu"); cal1("file", { v: 0.4 }); tribunSes(["vah1", "vah2"], { v: 0.8, hiz: 0.86 }); ani("yenilgi", 0.55, { t: 0.5 }); coskun = 0; sahnele(0.6); setTimeout(() => { coskun = 0.2; sahnele(3); }, 3200); },
  duduk: () => { yaz("duduk", "Başlama düdüğü"); cal1("duduk", { no: 0, v: 0.42, stat: 0.5 }); ani("mac", 0.75, { t: 0.15, der: 0.35 }); tribunSes(["hey1", "hey2"], { t: 0.3, v: 1.0 }); cosku(0.7, 4200); },
  duduk3: () => { yaz("duduk", "Son düdük"); for (const [n, t] of [[1, 0], [1, 0.38], [2, 0.80]]) cal1("duduk", { no: n, t, v: 0.42, sap: 0.004, stat: 0.5 }); tribunSes(["bitis"], { t: 1.0, v: 1.0 }); cosku(0.75, 7000); },
  pas: (g = 0.5) => cal1("vurus", { v: 0.34 + (Number(g) || 0) * 0.25, sap: 0.06, stat: 0.2 }), sur: () => cal1("vurus", { v: 0.16, hiz: 1.25, sap: 0.08 }), sut: () => { cal1("sut", { v: 0.85, stat: 0.4 }); cosku(0.8, 1700); }, hava: () => { cal1("vurus", { v: 0.5, hiz: 0.9, stat: 0.25 }); cosku(0.5, 1800); }, kafa: () => cal1("eldiven", { v: 0.42, hiz: 1.18 }), file: () => cal1("file", { v: 0.55, stat: 0.2 }),
  direk: () => { yaz("vah", "Direk! Tribün iç geçirdi"); cal1("direk", { v: 0.55, sap: 0.01, stat: 0.4 }); tribunSes(["vah1", "vah2", "vah3"], { t: 0.12, v: 1.1 }); }, kurtar: () => { yaz("vah", "Kaleci kurtardı"); cal1("eldiven", { v: 0.62 }); tribunSes(["vah1", "vah2", "vah3"], { t: 0.08, v: 0.9 }); }, vah: () => tribunSes(["vah1", "vah2", "vah3"], { v: 0.95 }), alkis: () => tribunSes(["hey1", "hey2"], { v: 0.8 }), sevinc: () => tribunSes(["hey1", "hey2"], { v: 1 }), hey: () => tribunSes(["hey1", "hey2"], { v: 0.8 }),
  tunel: () => { yaz("tunel", "Tünelden tribünün sesine"); for (let i = 0; i < 4; i++) cal1("adimB", { t: i * 0.42, v: 0.32, pan: i & 1 ? 0.14 : -0.14, tunel: 0.7 }); tribunSes(["hey1", "hey2"], { t: 0.6, v: 0.8, al: 5200 }); },
  gelen: () => { for (let i = 0; i < 6; i++) cal1(i < 2 ? "adimB" : "adim", { t: 0.10 + i * 0.44, v: 0.22 + i * 0.015, pan: kar(-0.5, 0.35, i / 5), tunel: i < 2 ? 0.5 : 0.1 }); }, giden: () => { for (let i = 0; i < 6; i++) cal1(i > 3 ? "adimB" : "adim", { t: 0.95 + i * 0.44, v: 0.26 - i * 0.022, pan: kar(0.35, -0.5, i / 5), tunel: i > 3 ? 0.5 : 0.1 }); }, flas: () => cal1("deklansor", { v: 0.42, sap: 0 }),
  /* çalışma kaydı: düdük, takım çıkar */
  makine: (sn = 1.6) => { yaz("kayit", "Antrenman başladı"); cal1("duduk", { no: 1, v: 0.34, stat: 0.3 }); for (let i = 0; i < 5; i++) cal1("vurus", { t: 0.35 + i * (sn / 6), v: 0.22 + i * 0.05, sap: 0.07 }); tribunSes(["hey1", "hey2"], { t: sn * 0.5, v: 0.6 }); }, orgu: () => cosku(0.6, 2600),
  /* ödüller ve eşyalar */
  odul: () => { yaz("odul", "Tamamlandı"); ani("odul", 0.8); }, kagit: () => cal1("kagit", { v: 0.40 }), kart: () => cal1("kart", { v: 0.42 }), muhur: () => cal1("muhur", { v: 0.5 }), cekmece: () => cal1("cekmece", { v: 0.34 }), fermuar: () => cal1("kagit", { v: 0.3 }), fermuarAc: () => { cal1("kart", { v: 0.4 }); ani("odul", 0.6, { t: 0.1 }); }, perde: () => { cosku(0.5, 2600); tribunSes(["hey1", "hey2"], { v: 0.7 }); }, isik: () => { ani("haber", 0.7); },
};
/* eski ekranların adları */
const zaf = () => { yaz("zafer", "Zafer"); ani("zafer", 0.9); tribunSes(["gol1", "gol2", "gol3"], { t: 0.1, v: 0.9 }); };
const ESKI = { odul: SES.odul, yukselme: () => { yaz("yuksel", "Seviye yükseldi"); ani("yukselme", 0.9); tribunSes(["hey1", "hey2"], { t: 0.6, v: 0.6 }); }, seviye: () => ESKI.yukselme(), xp: () => {}, para: () => ani("dogru", 0.45), paketAc: () => { cal1("kagit", { v: 0.5 }); cal1("kagit", { t: 0.28, v: 0.38 }); }, paketSalla: () => cal1("kagit", { v: 0.3, hiz: 1.15 }), kart: SES.kart, kartCevir: () => cal1("kart", { v: 0.40, hiz: 1.08 }), kombo: () => ani("dogru", 0.7), destansi: () => ani("yukselme", 0.75), efsane: zaf, altinDakika: () => { yaz("altin", "Altın dakika"); ani("odul", 0.9); }, kupa: zaf, dus: () => ani("odul", 0.7), nate: () => ani("haber", 0.75), baski: () => { yaz("baski", "Tribün bastırıyor"); tribunSes(["hey1", "hey2"], { v: 0.9 }); },
  sinavDogru: () => ani("dogru", 0.8), sinavYanlis: () => ani("hata", 0.7), hata: () => ani("hata", 0.6), uyari: () => { yaz("uyari", "Uyarı"); ani("uyari", 0.85); }, pomodoro: () => { yaz("mola", "Düdük: mola zamanı"); cal1("duduk", { no: 1, v: 0.40, stat: 0.4 }); ani("odul", 0.8, { t: 0.45 }); }, blokBitti: () => { yaz("mola", "Son düdük: blok bitti"); cal1("duduk", { no: 1, v: 0.40, stat: 0.4 }); cal1("duduk", { no: 2, t: 0.4, v: 0.40, stat: 0.4 }); ani("gunsonu", 0.85, { t: 1.2 }); tribunSes(["hey1", "hey2"], { t: 1.0, v: 0.7 }); }, gunTamam: () => { yaz("gun", "Gün tamam"); ani("gunsonu", 1); tribunSes(["bitis"], { t: 0.4, v: 0.55 }); },
  dudukBas: () => { yaz("duduk", "Başlama düdüğü"); cal1("duduk", { no: 0, v: 0.40, stat: 0.5 }); tribunSes(["hey1", "hey2"], { t: 0.2, v: 0.7 }); }, dudukSon: () => { yaz("duduk", "Son düdük"); for (const [n, t] of [[1, 0], [1, 0.38], [2, 0.80]]) cal1("duduk", { no: n, t, v: 0.40, sap: 0.004, stat: 0.5 }); tribunSes(["bitis"], { t: 1, v: 0.7 }); }, golBiz: SES.gol, golRakip: SES.golYedik, direk: SES.direk, pozisyon: () => tribunSes(["vah1", "vah2", "vah3"], { v: 0.9 }), galibiyet: zaf, maglubiyet: () => ani("yenilgi", 0.8), };
/* küçük dokunuşlar bilerek sessiz */
const SESSIZ = new Set(["tik", "dokun", "santim", "teyel", "kalem", "ilmek", "iplik", "makara", "makas", "gecis", "kapa", "ac", "carkTik", "xp", "sis"]);

const sonT = {}; const ARA = { sur: 160, kart: 60 };
const olur = (ad, on) => { const n = Date.now(); if (n - (sonT[on + ad] || 0) < (ARA[ad] || 110)) return false; sonT[on + ad] = n; return true; };
export function cal(ad, g) { if (SESSIZ.has(ad)) { if (acik) kur(); return; } const f = SES[ad] || ESKI[ad]; if (!f) return; if (!acik || !olur(ad, "")) return; try { if (kur()) f(g); } catch (e) {} }
/* eski ekranlar: buradaki karşılığı yoksa da eski tıkırtılar geri gelmez */
export function calEski(ad) { if (SESSIZ.has(ad)) { if (acik) kur(); return true; } const f = ESKI[ad] || SES[ad]; if (f && acik && olur(ad, "e")) try { if (kur()) f(); } catch (e) {} return true; }
export const hazir = () => !!D.tribun;
/* sahne: oda, mac, iplik (gece göğü), eski */
export function sahne(ad, durak) { const y = ad !== K.sahne; K.sahne = ad; if (durak !== undefined) { K.durak = durak; if (durak !== "tunel" && durak !== "stat" && durak !== "atki") K.yakin = Math.min(K.yakin, 0.35); K.yakin = ad === "oda" ? (durak === "tunel" ? 1 : durak === "stat" || durak === "atki" ? 0.72 : durak === "kayit" ? 0.5 : 0.12) : K.yakin; } if (y && ad === "mac") { coskun = 0.45; tezBit = Date.now() + 14000; } if (C) sahnele(y ? 1.4 : 2.2); }
export function kulak() {}
export function ortam(v) { if (!C || v == null) return; coskun = kis(Number(v) || 0, 0, 1) * 0.45; sahnele(1.2); }
export function natEl() {}
export function muzikVar(v) { if (K.muzik === !!v) return; K.muzik = !!v; sahnele(1.2); }
/* günün hâli: geç saatte tek piyano, sınava az kala gerilim, odak seansında sessizlik */
export function hal({ gece, gerilim, odak } = {}) { const e = JSON.stringify([K.gece, K.gerilim, K.odak]); if (gece !== undefined) K.gece = !!gece; if (gerilim !== undefined) { K.gerilim = Number(gerilim) || 0; } if (odak !== undefined) K.odak = !!odak; if (JSON.stringify([K.gece, K.gerilim, K.odak]) !== e && C) sahnele(2.6); }
export function ayarla(a, genel, or, mz, ef) { const once = acik; acik = a !== false; const s = (v, d, u) => (v == null || !Number.isFinite(Number(v)) ? d : kis(Number(v), 0, u)); AY.genel = s(genel, 0.9, 2.2); if (or !== undefined) AY.ortam = s(or, 0.7, 1.4); if (mz !== undefined) AY.muzik = s(mz, 0.8, 1.4); if (ef !== undefined) AY.efekt = s(ef, 1, 1.4); if (C && G) { git(ana.gain, acik ? AY.genel : 0, 0.15); for (const k of ["muzik", "ortam", "efekt"]) git(G[k].gain, AY[k] * KAZ[k], 0.15); if (once !== acik) sahnele(0.8); } }
export function ortamAyar(v) { AY.ortam = v == null ? 0.7 : kis(Number(v) || 0, 0, 1.4); if (C) git(G.ortam.gain, AY.ortam * KAZ.ortam, 0.15); }
export function uyandir() { if (!acik) return; dinle(); if (!C && !kur()) return; const ac = () => { if (!acildi && C.state === "running") { acildi = Date.now(); al("ani-acilis").then(() => { if (!K.muzik && !K.odak && !K.gece) ani("acilis", 0.9, { der: 0.35 }); if (K.gerilim > 0) { gerT = Date.now() + 75000; setTimeout(() => sahnele(3), 75500); } sahnele(3); setTimeout(() => sahnele(2), 7000); }); } else sahnele(2); }; if (C.state === "suspended") C.resume().then(ac).catch(() => {}); else ac(); }
export const _ic = { K, B, D, AY, cal, calEski, sahne, ortam, hal, sahnele, cikisAl: () => cikis, baglam: () => C, kat: DN, tez: () => tribunSes(["tezahurat1"], { v: 0.8 }), uyu: (v) => { uyku = v; sahnele(0.5); } };
