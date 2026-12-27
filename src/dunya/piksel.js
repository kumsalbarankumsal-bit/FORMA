import { useEffect, useLayoutEffect, useRef, useState } from "react";
/* PİKSEL · bu cihazın görüntü çözünürlüğü seçimi. 3B dünya, efekt tuvali ve örgü çizimleri aynı kapıdan geçer.
   Kayıt: localStorage "forma:keskinlik". 0 = otomatik; 720…2160 = görüntünün satır sayısı; EKRAN = ekranın kendi pikseli.
   v80'e kadarki oran değerleri (0.75…2) yeni karşılıklarına çevrilir, seçim kaybolmaz. */
const KK = "forma:keskinlik", ESKI = { 2: 9999, 1.5: 1440, 1: 1080, 0.75: 720 };
export const EKRAN = 9999;
export const COZLER = [[0, "Otomatik", "Akıcılığı korur"], [720, "Hafif", "720 satır"], [1080, "Full HD", "1920 × 1080"], [1440, "QHD", "2560 × 1440"], [2160, "4K", "3840 × 2160"], [EKRAN, "Ekranın kendisi", "Her piksel"]];
export function cozAl() { let v = 0; try { v = Number(window.localStorage.getItem(KK)) || 0; } catch (e) {} return ESKI[v] || (v >= 480 ? v : 0); }
export function cozYaz(v) { try { window.localStorage.setItem(KK, String(v)); } catch (e) {} try { window.dispatchEvent(new Event("resize")); } catch (e) {} }
const dpr = () => (typeof window !== "undefined" && window.devicePixelRatio) || 1;
/* pencere pikseli başına çizilecek piksel. oto: otomatikteki tavan; mp: otomatikte en çok kaç milyon piksel */
export function oran(oto = 1.5, { mp = 0, w = window.innerWidth, h = window.innerHeight } = {}) {
  const k = cozAl();
  if (!k) { const r = Math.min(dpr(), oto); return mp ? Math.min(r, Math.max(0.6, Math.sqrt((mp * 1e6) / Math.max(1, w * h)))) : r; }
  if (k === EKRAN) return dpr();
  /* geniş ya da dik pencerede satır sayısı değil, toplam piksel esas: 4K her zaman 8,3 milyon piksel eder */
  return Math.min(4, Math.sqrt((k * k * 16) / 9 / Math.max(1, w * h)));
}
/* bir öğenin ekrandaki gerçek büyütmesi (iç içe zoom'lar dahil) */
export function buyutme(el) { if (!el) return 1; if (typeof el.currentCSSZoom === "number" && el.currentCSSZoom > 0) return el.currentCSSZoom; const w = el.offsetWidth; return w ? el.getBoundingClientRect().width / w : 1; }
/* örgü ve dikiş tuvalleri: %300'de de iplik iplik net kalsın diye büyütme hesaba katılır */
export const cizimOran = (el, tavan = 6) => Math.max(1, Math.min(tavan, dpr() * buyutme(el)));
/* ölçek ya da ekran değişince çizimleri tazeleyen sayaç: tuval yeni büyütmede yeniden örülür */
const dinle = new Set(); let say = 0, imza = "", zam = 0;
if (typeof window !== "undefined") { const f = () => { clearTimeout(zam); zam = setTimeout(() => { let o = ""; try { o = window.localStorage.getItem("forma:olcek") || ""; } catch (e) {} const y = o + "·" + dpr(); if (y === imza) return; imza = y; say++; dinle.forEach((g) => g(say)); }, 260); }; try { imza = (window.localStorage.getItem("forma:olcek") || "") + "·" + dpr(); } catch (e) {} window.addEventListener("forma-olcek", f); window.addEventListener("resize", f); window.addEventListener("storage", f); }
export function useBuyutme() { const [v, setV] = useState(say); useEffect(() => { dinle.add(setV); return () => { dinle.delete(setV); }; }, []); return v; }
/* basık ekranda aşağı kaydırınca çubuklar çekilir, yukarı kaydırınca döner */
export function useGiz(etkin, anahtar) { const [giz, setGiz] = useState(false); useEffect(() => { if (!etkin) { setGiz(false); return; } let o = window.scrollY; const f = () => { const y = window.scrollY; if (y < 60) setGiz(false); else if (y > o + 6) setGiz(true); else if (y < o - 14) setGiz(false); o = y; }; window.addEventListener("scroll", f, { passive: true }); return () => window.removeEventListener("scroll", f); }, [etkin, anahtar]); return giz; }
/* YERLEŞİM · büyütülmüş ekran küçük ekrandır. Ölçüler arayüz birimiyle: %300'de 1470'lik pencere 417 birim eder.
   dar: alt çubuk ve tek sıra tepe; yan: panolar yandan, tam boy açılır; kis: basık ekran, pano bütün ekranı kaplar; mini: en küçük düzen */
const yerHesap = (net) => { const uW = window.innerWidth / net, uH = window.innerHeight / net; const dar = uW < 1198 || uH < 560; const yan = dar && uW >= 760 && uW > uH * 1.15; const kis = dar && uH < 560; return { uW, uH, dar, yan, kis, mini: uW < 520, sik: uW < 1250, tel: Math.min(window.innerWidth, window.innerHeight) < 520 }; };
/* yazı boyları pencereye değil büyütülmüş ekrana göre ayarlanır: CSS'te 1vw yerine var(--vw) */
export function useYer(net) {
  const [v, setV] = useState(() => yerHesap(net)); const n = useRef(net); n.current = net;
  useLayoutEffect(() => { document.documentElement.style.setProperty("--vw", (v.uW / 100).toFixed(3) + "px"); document.documentElement.style.setProperty("--uh", Math.round(v.uH) + "px"); }, [v.uW, v.uH]);
  useEffect(() => { const f = () => setV((o) => { const y = yerHesap(n.current); return Object.keys(y).every((k) => (typeof y[k] === "number" ? Math.abs(y[k] - o[k]) < 2 : y[k] === o[k])) ? o : y; }); f(); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, [net]);
  return v;
}
