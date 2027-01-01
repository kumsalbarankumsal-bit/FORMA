/* İstemci tarafı eşitleme: kayıt her yazıldığında birkaç saniye sonra buluta gönderilir;
   açılışta buluttaki daha yeniyse önce o yüklenir; açıkken başka cihaz yazarsa uyarı çıkar. */
import { depo } from "./storage.js";
export const KEY = "forma:td:v3";
const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, String(v)); } catch (e) { return null; } };
export const kodAl = () => LS("forma:senkronKod");
export const kodYaz = (k) => LS("forma:senkronKod", k || null);
const cihaz = LS("forma:cihaz") || (LS("forma:cihaz", Math.random().toString(36).slice(2, 10)), LS("forma:cihaz"));
const yerelT = () => Number(LS("forma:senkronT")) || 0;
export const durum = { ad: "kapali", zaman: null, dinle: new Set(), yeniVar: false };
const bildir = (ad, ek = {}) => { Object.assign(durum, { ad, ...ek }); durum.dinle.forEach((f) => f({ ...durum })); };
/* e-posta + şifre → değişmez hesap anahtarı (SHA-256); şifre hiçbir yere gönderilmez */
export async function hesapAnahtari(ep, sf) { const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("forma|" + ep.trim().toLowerCase() + "|" + sf));
  return Array.from(new Uint8Array(b), (x) => x.toString(16).padStart(2, "0")).join("").slice(0, 40); }
export async function uzakT() { const { t } = await api(`?k=${encodeURIComponent(kodAl())}&meta=1`); return t || 0; }
async function api(yol, ayar) { const r = await fetch("/api/sync" + yol + (yol ? `&_=${Date.now()}` : ""), { cache: "no-store", ...ayar }); /* eski servis çalışanı aynı adresin ilk cevabını saklıyordu: her soru yeni adresle gider */ const j = await r.json().catch(() => ({})); if (!r.ok) { const e = new Error(j.hata || r.status); e.kod = r.status; e.j = j; throw e; } return j; }
let zaman = null, bekleyen = false;
/* bu cihazın bulutla en son aynı olduğu an: ondan sonra iki taraf da değiştiyse biri öbürünün üstüne yazılmaz, birleştirilir */
const sonT = () => Number(LS("forma:senkronSon")) || 0;
/* iki kayıttan biri olduğu gibi kalır; öbüründen yalnız onda bulunmayan çalışmalar ve ölçümler eklenir. XP, seviye, paket ve maçlar bunlardan hesaplandığı için hiçbir çalışma boşa gitmez */
export function birlestir(ana, ek) {
  const y = JSON.parse(ana), e = JSON.parse(ek); let n = 0; const im = (x) => (x && x.id != null ? "i" + x.id : JSON.stringify(x)); const kat = (a, b) => { const l = Array.isArray(a) ? [...a] : [], g = new Set(l.map(im)); for (const x of Array.isArray(b) ? b : []) if (x && !g.has(im(x))) { l.push(x); n++; } return l; };
  const A = { ...(y.antrenman || {}) }; for (const [t, l] of Object.entries(e.antrenman || {})) if (Array.isArray(l) && l.length) { const o = n, q = kat(A[t], l); if (n > o) A[t] = q; } y.antrenman = A;
  if (e.ib && Array.isArray(e.ib.olcum) && e.ib.olcum.length) { const o = n, q = kat(y.ib && y.ib.olcum, e.ib.olcum); if (n > o) y.ib = { ...(y.ib || {}), olcum: q }; }
  /* oynanan süreler de birleşir; yeşil kartın sandığı kaydıyla birlikte gelir */
  const G = e.y86 && e.y86.gun; if (G && typeof G === "object") { const o = n, B = { ...((y.y86 && y.y86.gun) || {}) }, yeni = new Set(); for (const [t, l] of Object.entries(G)) if (Array.isArray(l) && l.length) { const var_ = new Set((Array.isArray(B[t]) ? B[t] : []).map(im)), q = kat(B[t], l); if (q.length > var_.size) { B[t] = q; for (const k of l) if (k && !var_.has(im(k))) yeni.add("y86:" + k.id); } } n = o;
    if (yeni.size) { y.y86 = { ...(y.y86 || {}), gun: B }; const S = (y.oyun && y.oyun.sandikEk) || [], ek2 = ((e.oyun && e.oyun.sandikEk) || []).filter((q) => q && yeni.has(q.id) && !S.some((x) => x && x.id === q.id)); if (ek2.length) y.oyun = { ...(y.oyun || {}), sandikEk: [...S, ...ek2] }; } }
  return { v: JSON.stringify(y), n };
}
/* kip "bulut": öbür cihazın kaydı temel alınır · "burasi": bu cihazınki. İki durumda da çalışmalar birleşir ve bu cihazdaki eski hâl yedekte durur */
export async function cakismaCoz(kip = "bulut") {
  const k = kodAl(), r = await depo.get(KEY); const j = await api(`?k=${encodeURIComponent(k)}`); if (!j.v) { await gonder(true); return 0; } if (!r) { await cek(); return 0; }
  try { await depo.set("forma:cakisma-yedek", JSON.stringify({ t: Date.now(), v: r.value })); } catch (e) {}
  const b = kip === "burasi" ? birlestir(r.value, j.v) : birlestir(j.v, r.value); depo.__cekiyor = true; try { await depo.set(KEY, b.v); } finally { depo.__cekiyor = false; }
  LS("forma:senkronSon", j.t); LS("forma:senkronT", Math.max(Date.now(), j.t + 1)); await gonder(true); return b.n;
}
export async function gonder(zorla = false) {
  const k = kodAl(); if (!k) return;
  const r = await depo.get(KEY); if (!r) return;
  bildir("gonderiyor");
  try { if (!zorla && sonT()) { const m = await api(`?k=${encodeURIComponent(k)}&meta=1`); if (m.t > sonT()) { bildir("cakisma", { yeniVar: false }); return; } }
    const t = Math.max(yerelT(), Date.now()); await api("", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ k, t, cihaz, v: r.value, zorla }) });
    LS("forma:senkronT", t); LS("forma:senkronSon", t); bekleyen = false; bildir("tamam", { zaman: Date.now(), yeniVar: false });
  } catch (e) { bildir(e.kod === 409 ? "cakisma" : "hata", { hata: e.message }); }
}
/* uygulamanın her kaydı buradan geçer */
export function kancaKur() {
  const set = depo.set;
  depo.set = async (k, v) => { const r = await set(k, v); if (k === KEY && kodAl() && !depo.__cekiyor) { LS("forma:senkronT", Date.now()); bekleyen = true; clearTimeout(zaman); zaman = setTimeout(() => gonder(), 4000); } return r; };
  window.addEventListener("pagehide", () => { if (bekleyen) gonder(); });
}
/* buluttakini indirip yerel kayda yazar (gönderme tetiklenmez) */
export async function cek() {
  const k = kodAl(); if (!k) return false;
  const j = await api(`?k=${encodeURIComponent(k)}`); if (!j.v) return false;
  depo.__cekiyor = true; try { await depo.set(KEY, j.v); } finally { depo.__cekiyor = false; }
  LS("forma:senkronT", j.t); LS("forma:senkronSon", j.t); bildir("tamam", { zaman: Date.now(), yeniVar: false }); return true;
}
/* açılışta: yalnız bulut değiştiyse onu al, yalnız burası değiştiyse gönder; ikisi de değiştiyse birleştir */
export async function acilis() {
  if (!kodAl()) return bildir("kapali");
  try { const { t } = await api(`?k=${encodeURIComponent(kodAl())}&meta=1`);
    const y = yerelT(), son = sonT();
    if (son && t > son && y > son) await cakismaCoz(t >= y ? "bulut" : "burasi"); else if (t > y) { /* eski sürümden ilk geçiş: buluttaki daha yeni; buradaki hâl silinmeden bir kopyası durur */ if (!son && y) { try { const r = await depo.get(KEY); if (r) await depo.set("forma:cakisma-yedek", JSON.stringify({ t: Date.now(), v: r.value })); } catch (e) {} } await cek(); } else if (t < y) await gonder(); else { LS("forma:senkronSon", t); bildir("tamam", { zaman: Date.now() }); }
  } catch (e) { bildir("hata", { hata: e.message }); }
}
/* açıkken: arada bir ve sekmeye dönünce kontrol */
export function izle() {
  const bak = async () => { const M = window.formaMac, arka = !!(M && M.gizli && M.gizli()); if (!kodAl() || (document.hidden && !arka)) return;
    try { const { t } = await api(`?k=${encodeURIComponent(kodAl())}&meta=1`); if (t > Math.max(sonT(), sonT() ? 0 : yerelT()) + 1000) { if (arka && !bekleyen) { window.dispatchEvent(new Event("forma-arka-yenile")); } bildir(durum.ad, { yeniVar: true }); } } catch (e) {} };
  setInterval(bak, 60000); document.addEventListener("visibilitychange", bak);
}
