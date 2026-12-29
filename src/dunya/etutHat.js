/* ETÜT HATTI · uygulamanın her yerinden etüdü açan kapı ve üst çubuktaki canlı süre. Küçük tutulur: ekranı ve müziği yanında getirmez. */
const HAT = new Set();
/* a: {} aç · { bas, bit, gun } kurulumu o saatlerle aç · { basla: 1, … } sormadan kur ve başlat · { sure: 1, pid } yalnız süre tut */
export const etutAc = (a) => HAT.forEach((f) => { try { f(a || {}); } catch (e) { console.error("etüt", e); } });
export const etutKapisi = (f) => { HAT.add(f); return () => HAT.delete(f); };
/* { dk: bugünün toplamı (süren dahil), on: ders | mola | "" , ad, metin } dakikada bir değişir */
let V = { dk: 0, on: "", ad: "", renk: "#ffb24d" }; const L = new Set();
export const canliAl = () => V; export const canliDinle = (f) => { L.add(f); return () => L.delete(f); };
export const canliYaz = (y) => { if (y.dk === V.dk && y.on === V.on && y.ad === V.ad && y.renk === V.renk) return; V = y; L.forEach((f) => f()); };
