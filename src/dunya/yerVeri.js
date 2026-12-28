/* MEKÂNLARIN YAZI YÜZEYLERİ · hangi gerçek yüzeye ne yazılacağı. Dörtgenler arac/oda/mekan.py'nin ölçtüğü köşelerdir. */
import SOYUNMA from "./veri/soyunma.json";
import ZIRVE from "./veri/zirve.json";
import KORIDOR from "./veri/koridor.json";
/* plaka yazısı uzaktan da okunsun: dörtgeni kendi ortasından büyüt */
const buyut = (q, a, b, d = 0) => { const X = (q[0] + q[2] + q[4] + q[6]) / 4, Y = (q[1] + q[3] + q[5] + q[7]) / 4, h = (q[1] + q[3] - q[5] - q[7]) / 2; return q.map((v, i) => (i % 2 ? Y + (v - Y) * b + h * d : X + (v - X) * a)); };
const dar = (a, x, k) => (a < 0.8 ? { mx: k, my: x.dy || 0.5, b: x.db || 0.8 } : a < 1.25 ? { ...x, mx: 0.5 } : x);
export const YER = {
  /* 0-5 forma sırtı, 6-11 dolap plakası */
  soyunma: { veri: SOYUNMA, dosya: "soyunma", golge: 0.6, boya: true, sicak: 1.25, kA: 1.0, kB: 1.05, yay: 1, sert: 3, dikey: 0.12, salin: 0.012, dinlen: (a) => dar(a, { mx: 0.5, my: 0.5, b: 0.985, db: 0.96 }, 0.5), yazilar: [...SOYUNMA.yazi.map((q) => ({ q, w: 560, h: 880, tur: "boya" })), ...SOYUNMA.plaka.map((q) => ({ q: buyut(q, 1.55, 1.62), w: 780, h: 136, tur: "levha", guc: 1.9 }))] },
  /* 0-5 ders sıralarının önü, 6 çekirdek, 7 büyük ekran */
  zirve: { veri: ZIRVE, dosya: "zirve", golge: 0.18, sicak: 1.2, kA: 0.95, kB: 1.3, yay: 0.5, sert: 2, dikey: 1, salin: 0.012, dinlen: (a) => dar(a, { mx: 0.5, my: 0.5, b: 0.985 }, 0.5), yazilar: [...ZIRVE.yazi.map((q) => ({ q, w: 900, h: 200, tur: "levha", guc: 1.6 })), { q: ZIRVE.ekran[0], w: 1900, h: 980, tur: "isik", guc: 0.85 }] },
  /* 0-9 nişlerin altındaki plakalar */
  koridor: { veri: KORIDOR, dosya: "koridor", sicak: 1.2, kA: 0.9, kB: 1.1, yay: 0.55, sert: 3, dikey: 1, salin: 0.013, dinlen: (a) => dar(a, a > 1.25 ? { mx: 0.43, my: 0.58, b: 0.86 } : { mx: 0.42, my: 0.56, b: 0.94, db: 0.72, dy: 0.55 }, 0.4), yazilar: KORIDOR.plaka.map((q) => ({ q: buyut(q, 1.42, 2.75, 0.55), w: 900, h: 156, tur: "levha", guc: 1.5 })) },
};
