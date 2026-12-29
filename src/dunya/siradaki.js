/* SIRADAKİ · çalıştıkça gelen en yakın şeyler, hepsi gerçek çalışma dakikasıyla ölçülür. Masa, seans ve bitiş bileti aynı listeyi okur.
   Saf hesap: ekDk şu an süren çalışmanın dakikasıdır. */
import { seviye } from "./ustalik.js";
import { DERSLER } from "../ib/veri.js";
import { y83Al, bugunKatar, VAGON_DK, VAGON_EN, OYKU_DK, yolBak } from "./rota.js";
import { oykuAl, OYKU_SAY } from "./icerik/yolcular.js";
import { kasmaSiradaki } from "./zincir.js";
export const golKalan = (m, dk) => { if (!m || m.tatil || m.durum !== "canli") return 0; for (let k = 1; k <= 4; k++) { const t = (m.hedef * k) / 4 - 0.01; if (t > m.dk + Math.floor(dk)) return Math.max(1, Math.ceil(t - m.dk - dk)); } return 0; };
/* bugün çalışılan gerçek dakika; uyku saatindekiler hariç */
export const bugunDk = (d, gun, uykuda) => ((d.antrenman || {})[gun] || []).reduce((n, s) => n + (s && Number(s.dakika) > 0 && !(uykuda && uykuda(s, gun)) ? Number(s.dakika) : 0), 0);
export function siradaki({ d, H, K, mac, did, ekDk = 0, hat, dk0 = 0, gun, uykuda, izle = [], suruyor = false, kasma = null }) {
  const l = [], koy = (id, dk, ad, not, oran) => { if (dk > 0 && Number.isFinite(dk)) l.push({ id, dk: Math.max(1, Math.ceil(dk - 0.02)), ad, not, oran }); };
  if (hat) { const y = yolBak(hat, dk0 + ekDk); if (y.sonraki) koy("durak", y.sonrakiDk, y.sonraki.varis ? `${y.sonraki.ad}, yolun sonu` : y.sonraki.ad, y.sonraki.varis ? "Haftanın şehrine varış" : "Sonraki durak, yeni damga", 1 - Math.min(1, y.sonrakiDk / 50)); }
  const x = H && did ? H.dersler.find((q) => q.id === did) : null; if (x) { const u = seviye(x, ekDk); if (u.kalan > 0) koy("seviye", u.kalan, `${DERSLER[did].kisa || x.ad} ${u.sv + 1}. seviye`, "Ders ustalığı", u.oran); }
  const g = golKalan(mac, ekDk); if (g) koy("gol", g, `${mac.rakip.ad} maçında gol`, "Haftalık hedefinin çeyreği");
  const b = bugunDk(d, gun, uykuda), y3 = y83Al(d);
  if (bugunKatar(d, gun).length < VAGON_EN) { const k = suruyor ? VAGON_DK - ekDk : VAGON_DK; if (k > 0) koy("vagon", k, "Trene yeni bir vagon", "Kırk dakikalık her çalışma bir vagon", 1 - k / VAGON_DK); }
  if (y3.oyku.n < OYKU_SAY && b + ekDk < OYKU_DK) { const q = oykuAl(y3.oyku.n + 1); koy("oyku", OYKU_DK - b - ekDk, `${q.kim} anlatıyor`, `Yarım Kalan Maç, ${q.dk}. dakika`, (b + ekDk) / OYKU_DK); }
  const s = K && K.sozlesme; if (s && s.buHafta && s.buHafta.dk + ekDk < s.buHafta.gereken) koy("soz", s.buHafta.gereken - s.buHafta.dk - ekDk, "Sözleşmenin bu haftası", "Kulübüne verdiğin söz", (s.buHafta.dk + ekDk) / s.buHafta.gereken);
  if (K && K.bolum && K.bolum.kalan > 0) koy("bolum", K.bolum.kalan - ekDk, `Hikâyenin ${K.bolum.no + 1}. bölümü`, "Her on saatte bir bölüm", 1 - (K.bolum.kalan - ekDk) / 600);
  for (const q of izle) if (q.kalan - ekDk > 0) koy("izle-" + q.id, q.kalan - ekDk, `${q.ad} kararını verecek`, q.not || "Seni izliyorlar", 1 - (q.kalan - ekDk) / Math.max(1, q.gerek));
  if (kasma) try { for (const [id, dk, ad, not, oran] of kasmaSiradaki({ d, gun, ...kasma.o, ekDk, did, canli: kasma.canli || null, now: kasma.now || 0, dersAd: (q) => (DERSLER[q] && DERSLER[q].kisa) || q })) koy(id, dk, ad, not, oran); } catch (e) {}
  return l.sort((a, c) => a.dk - c.dk);
}
