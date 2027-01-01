/* ETÜT HATTI · uygulamanın her yerinden etüdü açan kapı ve üst çubuktaki canlı süre. Küçük tutulur: ekranı ve müziği yanında getirmez. */
const HAT = new Set();
/* a: {} aç · { bas, bit, gun } kurulumu o saatlerle aç · { basla: 1, … } sormadan kur ve başlat · { sure: 1, pid } yalnız süre tut */
export const etutAc = (a) => HAT.forEach((f) => { try { f(a || {}); } catch (e) { console.error("etüt", e); } });
export const etutKapisi = (f) => { HAT.add(f); return () => HAT.delete(f); };
/* { dk: bugünün toplamı (süren dahil), on: ders | mola | "" , ad, metin } dakikada bir değişir */
let V = { dk: 0, on: "", ad: "", renk: "#ffb24d" }; const L = new Set();
export const canliAl = () => V; export const canliDinle = (f) => { L.add(f); return () => L.delete(f); };
export const canliYaz = (y) => { if (y.dk === V.dk && y.on === V.on && y.ad === V.ad && y.renk === V.renk) return; V = y; L.forEach((f) => f()); };
/* OYUN POMODOROSU · aynı düzen. {} aç · { dk, ad } kurulumu doldur · { eylem: "bitir" | "ara" | "uzat" | "duraklat" } süren oyuna komut */
const OHAT = new Set();
export const oyunAc = (a) => OHAT.forEach((f) => { try { f(a || {}); } catch (e) { console.error("oyun", e); } });
export const oyunKapisi = (f) => { OHAT.add(f); return () => OHAT.delete(f); };
/* { on: süren evre ya da "", ad, dk: kalan (düdükten sonra geçen) dakika } */
let OV = { on: "", ad: "", dk: 0 }; const OL = new Set();
export const oyunCanliAl = () => OV; export const oyunCanliDinle = (f) => { OL.add(f); return () => OL.delete(f); };
export const oyunCanliYaz = (y) => { if (y.on === OV.on && y.ad === OV.ad && y.dk === OV.dk) return; OV = y; OL.forEach((f) => f()); };
