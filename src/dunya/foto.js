/* PENCEREDEN FOTOĞRAF · nadir bir manzara geçerken camdan alınan kare. Yalnız bu cihazda durur: kayıt (d.y83.gor) senkronlanır, fotoğraf ise süsüdür.
   Kayıp olursa hiçbir şey eksilmez. Her manzaranın son fotoğrafı tutulur. */
const K = "foto:"; const B = {}; const depo = () => (typeof window !== "undefined" && window.storage) || null;
export async function fotoYaz(id, url) { if (!url) return; B[id] = url; try { await depo().set(K + id, url); } catch (e) {} }
export async function fotoAl(id) { if (B[id]) return B[id]; try { const v = await depo().get(K + id); if (v && v.value) { B[id] = v.value; return v.value; } } catch (e) {} return null; }
export const fotoHemen = (id) => B[id] || null;
