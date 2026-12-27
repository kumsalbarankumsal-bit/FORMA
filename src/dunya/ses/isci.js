/* ses işçisi: tezgâh arka planda çalışır, hazır olan parça hemen gönderilir */
import { LISTE } from "./uret.js";
self.onmessage = (e) => { const hafif = e.data && e.data.hafif; const l = LISTE.flatMap(([ad, k]) => (hafif && k.length > 4 ? k.slice(0, 4) : k).map((f, i) => [ad, i, f])); let j = 0; const is = () => { if (j >= l.length) { self.postMessage({ bitti: 1 }); self.close(); return; } const [ad, i, f] = l[j++]; try { const k = f(); self.postMessage({ ad, i, k }, k.map((x) => x.buffer)); } catch (h) { self.postMessage({ ad, i, hata: String(h) }); } setTimeout(is, 0); }; is(); };
