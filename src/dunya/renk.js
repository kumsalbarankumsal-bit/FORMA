export { DR, DERS_KOD } from "./beyin.js";
export const hexKoyu = (h, k) => { const n = parseInt(h.slice(1), 16); return `rgb(${[16, 8, 0].map((s) => Math.round(((n >> s) & 255) * k)).join(",")})`; };
