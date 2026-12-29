/* MEDYA · dersi işletim sisteminin "şimdi çalıyor" yerine yazar: MacBook çentiği (Sapphire gibi uygulamalar), Denetim Merkezi, klavye ve kulaklık tuşları.
   Tarayıcı bu yeri yalnız beş saniyeden uzun, sesi kapalı olmayan bir ses çalarken verir; o yüzden dersin altında sessiz bir kayıt döner.
   Başlık ve alt satır ders boyunca aynı kalır (çentik her değişimde açılıp kapanmasın), kalan dakika kapak resminde sayar.
   Tuşlar: derste duraklat = mola · molada geri = derse dön · ileri = sıradaki parça. Yalnız istenirse açılır: açıkken medya tuşları başka müziği değil dersi yönetir. Mac uygulamasının kendi çentiği bunu kullanmaz (mac/centik.js) */
const LSK = "forma:medya", N = 512; let ses = null, sonMeta = "", sonYer = "", sonDurum = "", bagli = false, acik = false, T = {}, url = null, istek = 0;
const mac = () => (typeof window !== "undefined" && window.formaMac) || null;
export const medyaVar = () => typeof navigator !== "undefined" && "mediaSession" in navigator && typeof MediaMetadata !== "undefined";
export const medyaAyar = () => { try { const v = window.localStorage.getItem(LSK); return v === "1"; } catch (e) { return false; } };
export const medyaAyarYaz = (v) => { try { window.localStorage.setItem(LSK, v ? "1" : "0"); } catch (e) {} if (!v) medyaBirak(); };
/* on iki saniyelik sessizlik: 8 kHz, tek kanal */
function sessiz() { const n = 8000 * 12, b = new Uint8Array(44 + n), v = new DataView(b.buffer), y = (o, s) => { for (let i = 0; i < s.length; i++) b[o + i] = s.charCodeAt(i); }; y(0, "RIFF"); v.setUint32(4, 36 + n, true); y(8, "WAVEfmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); y(36, "data"); v.setUint32(40, n, true); b.fill(128, 44); return URL.createObjectURL(new Blob([b], { type: "audio/wav" })); }

/* KAPAK · çentikte yirmi piksele iner: tek sayı, kalın halka. Derste koyu zemin, molada açık zemin; ikisi göz ucuyla ayrılır */
export function kapakCiz({ tur, sayi, oran, renk }) {
  const c = document.createElement("canvas"); c.width = c.height = N; const g = c.getContext("2d"), mola = tur === "mola", R = 206, m = N / 2; g.fillStyle = mola ? "#8dffac" : "#0d1320"; g.fillRect(0, 0, N, N); const on = mola ? "#0c2416" : "#fff";
  if (tur === "muzik") { g.fillStyle = "#ffb24d"; [0.42, 0.82, 0.58, 1, 0.5].forEach((h, i) => { const y = h * 270; g.fillRect(m - 158 + i * 68, m - y / 2, 44, y); }); return c; }
  g.lineWidth = 58; g.strokeStyle = mola ? "rgba(12,36,22,.2)" : "rgba(255,255,255,.17)"; g.beginPath(); g.arc(m, m, R, 0, 7); g.stroke(); if (oran > 0) { g.strokeStyle = mola ? "#0c2416" : renk || "#ffb24d"; g.beginPath(); g.arc(m, m, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(1, oran)); g.stroke(); }
  const s = String(sayi); g.fillStyle = on; g.textAlign = "center"; g.textBaseline = "alphabetic"; g.font = `800 ${s.length > 2 ? 168 : 236}px "Anybody", "Atkinson Hyperlegible Next", system-ui, sans-serif`; const q = g.measureText(s); g.fillText(s, m - (q.actualBoundingBoxRight - q.actualBoundingBoxLeft) / 2, m + (q.actualBoundingBoxAscent - q.actualBoundingBoxDescent) / 2); return c;
}
function bagla() { if (bagli) return; bagli = true; const ms = navigator.mediaSession; const k = (ad, f) => { try { ms.setActionHandler(ad, f); } catch (e) {} }; k("play", () => T.oynat && T.oynat()); k("pause", () => T.duraklat && T.duraklat()); k("nexttrack", () => T.ileri && T.ileri()); k("previoustrack", () => T.geri && T.geri()); }
function cal() { if (!ses) { ses = new Audio(); ses.src = sessiz(); ses.loop = true; ses.preload = "auto"; } if (!ses.paused) return; const p = ses.play(); if (p && p.catch) p.catch(() => { /* tarayıcı ilk dokunuşu bekler */ const f = () => { window.removeEventListener("pointerdown", f, true); if (acik) ses.play().catch(() => {}); }; window.addEventListener("pointerdown", f, true); }); }

/* k: { tur: "ders"|"mola"|"muzik", baslik, alt, sayi, oran, renk, sure (sn), yer (sn), dur, no } · t: { oynat, duraklat, ileri, geri } */
export function medyaYaz(k, t) {
  if (!medyaVar() || !medyaAyar()) return; if (!k) { medyaBirak(); return; } T = t || {}; acik = true; bagla(); /* duraklatınca sessiz kayıt da durur: sistem ancak o zaman “duraklatıldı” der */ if (k.dur) { if (ses && !ses.paused) ses.pause(); } else cal(); const ms = navigator.mediaSession;
  const o = k.oran == null ? 0 : Math.round(k.oran * 60) / 60, meta = [k.tur, k.baslik, k.alt, k.sayi, k.renk].join("|"); if (meta !== sonMeta) { sonMeta = meta; const no = ++istek; try { kapakCiz({ ...k, oran: o }).toBlob((b) => { if (!b || no !== istek || !acik) return; const eski = url; url = URL.createObjectURL(b); try { ms.metadata = new MediaMetadata({ title: k.baslik, artist: k.alt, album: "FORMA", artwork: [{ src: url, sizes: `${N}x${N}`, type: "image/png" }] }); } catch (e) {} if (eski) setTimeout(() => URL.revokeObjectURL(eski), 20000); }, "image/png"); } catch (e) {} }
  const dr = k.dur ? "paused" : "playing"; if (dr !== sonDurum) { sonDurum = dr; ms.playbackState = dr; }
  /* konum yalnız blok değişince yazılır; aradaki saniyeleri sistem kendi sayar */ const yer = k.sure ? `${Math.round(k.sure)}|${Math.round(k.no || 0)}|${dr}` : "yok"; if (yer !== sonYer) { sonYer = yer; try { if (k.sure) ms.setPositionState({ duration: k.sure, position: Math.max(0, Math.min(k.sure, k.yer)), playbackRate: 1 }); else ms.setPositionState(); } catch (e) {} }
}
export function medyaBirak() { if (!acik) return; acik = false; istek++; sonMeta = sonYer = sonDurum = ""; T = {}; try { ses && ses.pause(); navigator.mediaSession.metadata = null; navigator.mediaSession.playbackState = "none"; } catch (e) {} }
