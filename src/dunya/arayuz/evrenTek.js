/* TEK EVREN · üç boyutlu dünya bir kez kurulur. FORMA ile IB arasında gidip gelirken yıkılmaz; tuval yerinden alınır, durur, geri takılır. */
let T = null; let isler = 0;
/* tren yoldayken üç boyutlu dünya durur: ekran kartı tek bir manzara çizer */
let kilit = false; const bekL = []; export function evrenKilit(v) { kilit = !!v; if (T && T.ev) { T.ev.kilit = kilit; T.ev.durdur(false); } if (!kilit) bekL.splice(0).forEach((f) => f()); }
/* CSS zoom altında ölçü: Chrome gerçek pikseli, eski Safari ölçeksiz pikseli verir */
let _z = null; export const zoomTam = () => { if (_z == null) { try { const e = document.createElement("div"); e.style.cssText = "position:absolute;visibility:hidden;left:0;top:0;width:100px;height:1px;zoom:2"; document.body.appendChild(e); _z = e.getBoundingClientRect().width > 150; e.remove(); } catch (e) { _z = true; } } return _z; };
const yaziYukle = async () => { if (!document.fonts || !document.fonts.load) return; const l = ['900 60px "Anybody Variable"', '600 30px "Shantell Sans Variable"', '900 40px "Besley Variable"', '700 20px "Atkinson Hyperlegible Next Variable"']; await Promise.race([Promise.all(l.map((f) => document.fonts.load(f, "FORMA ĞÜŞİÖÇ ğüşıöç 0123").catch(() => 0))), new Promise((r) => setTimeout(r, 7000))]); };
/* secenek: kalite, az, v, tel, ses, ustunde, sec, oran(0..1) */
export async function evrenAl(yuva, o) {
  const no = ++isler; const oran = o.oran || (() => {});
  if (T && T.kalite !== o.kalite) { try { T.ev && T.ev.bitir(); T.tuval.remove(); } catch (e) {} T = null; }
  if (T && T.ev) { const { ev, tuval } = T; if (tuval.parentNode !== yuva) yuva.prepend(tuval); Object.assign(ev, { ustunde: o.ustunde, sec: o.sec, ses: o.ses, az: o.az }); ev.m.rig.az = o.az; ev.m.rig.el = o.az ? 0 : 1; ev.m.boy(); ev.durdur(false); oran(1); return ev; }
  oran(0.12); await yaziYukle(); /* uygulama seans açıkken yenilendiyse önce tren gelir, dünya inişte kurulur */ if (kilit) { await new Promise((r) => bekL.push(r)); if (no !== isler) return null; } oran(0.3); const { Evren } = await import("../evren.js"); oran(0.55); await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0))); if (no !== isler) return null;
  const tuval = document.createElement("canvas"); tuval.className = "uc"; tuval.setAttribute("aria-hidden", "true"); yuva.prepend(tuval); try { const ev = new Evren(tuval, o); T = { ev, tuval, kalite: o.kalite }; ev.kilit = kilit; oran(0.9); ev.basla(); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); oran(1); return ev; } catch (e) { tuval.remove(); throw e; }
}
export function evrenBirak() { isler++; if (!T || !T.ev) return; const { ev, tuval } = T; ev.uzerine && ev.uzerine(null); ev.ustunde = null; ev.sec = null; ev.durdur(true); if (tuval.parentNode) tuval.remove(); }
