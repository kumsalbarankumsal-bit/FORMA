/* v74 · Görüntü ayarları: çözünürlük (arayüz ölçeği), efekt keskinliği, grafik kalitesi.
   Ölçek artık CİHAZ BAŞINA saklanır: Mac'te %200 seçmek tableti etkilemez. Eski ortak değer yalnız ilk açılışta başlangıç olur.
   Oyunlardaki gibi: büyük bir değişiklikten sonra 12 saniye içinde onaylanmazsa eski ayara dönülür. */
import React, { useEffect, useMemo, useRef, useState } from "react";

import { COZLER, EKRAN, cozAl, cozYaz, oran } from "../dunya/piksel.js";
const OK = "forma:olcek", OLAY = "forma-olcek";
const sayi = (v) => (v == null || v === "" || !isFinite(Number(v)) ? null : Number(v));
export const OLCEK_MIN = 0.5, OLCEK_MAX = 3;
const sinirla = (v) => Math.round(Math.min(OLCEK_MAX, Math.max(OLCEK_MIN, v)) * 100) / 100;
export function olcekAl(d) { let v = null; try { v = sayi(window.localStorage.getItem(OK)); } catch (e) {} return v != null ? sinirla(v) : Math.max((d && d.ayarlar && sayi(d.ayarlar.olcek)) || 0.85, buyukEkran()); }
/* 4K gibi çok geniş pencerede hiçbir şey seçilmediyse yazılar kendiliğinden okunur boya gelir */
const buyukEkran = () => { const W = typeof window !== "undefined" ? window.innerWidth : 0; return W >= 2200 ? Math.min(2.5, Math.floor((W / 1700) * 4) / 4) : 0; };
export function olcekYaz(v) { const y = sinirla(v); try { window.localStorage.setItem(OK, String(y)); } catch (e) {} try { window.dispatchEvent(new CustomEvent(OLAY, { detail: y })); } catch (e) {} return y; }
export function useOlcek(d) {
  const [v, setV] = useState(() => olcekAl(d));
  useEffect(() => { const f = () => setV(olcekAl(d)); window.addEventListener(OLAY, f); window.addEventListener("storage", f); return () => { window.removeEventListener(OLAY, f); window.removeEventListener("storage", f); }; }, [d && d.ayarlar && d.ayarlar.olcek]);
  return v;
}
/* büyük değişiklik onay ister: 12 saniyede "Kalsın" denmezse eski görünüme dönülür. Ayar ekranlarının hepsi bu kapıdan geçer. */
export function olcekSec(v, d) { const eski = olcekAl(d), y = olcekYaz(v); if (Math.abs(y - eski) >= 0.24 || y >= 2 || y <= 0.6) { try { window.dispatchEvent(new CustomEvent("forma-olcek-onay", { detail: { eski, yeni: y, id: Date.now() } })); } catch (e) {} } return y; }
/* ayar penceresi ve onay şeridi her büyütmede ekrana sığar: hep geri dönülebilsin */
const sigdir = (olcek, enW, enH) => { const W = window.innerWidth, H = window.innerHeight; return Math.max(0.8, Math.min(olcek, Math.max(1, Math.min(W / enW, H / enH)))) / (olcek || 1); };

const ADIMLAR = [0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 1, 1.1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 2.75, 3];
const GRAFIK = [["ultra", "Ultra"], ["yuksek", "Yüksek"], ["dengeli", "Dengeli"], ["pil", "Pil tasarrufu"]];
const yuzde = (v) => `%${Math.round(v * 100)}`;

export const COZ_CSS = `
.cz-liste { display: grid; grid-template-columns: repeat(auto-fill, minmax(148px, 1fr)); gap: 0; border-top: 2px solid #14171f; border-bottom: 2px solid #14171f; }
.cz-oge { border: 0; cursor: pointer; text-align: left; padding: 12px 14px 13px; background: none; color: #14171f; font: inherit; box-shadow: 0 0 0 .5px #14171f40; }
.cz-oge b { display: block; font-size: 20px; font-variant-numeric: tabular-nums; letter-spacing: -.01em; } .cz-oge small { color: #454b58; font-size: 16.5px; } .cz-not { margin: 12px 0 0; font-size: 18px; line-height: 1.5; color: #333945; } .cz-not b { color: #14171f; }
.cz-oge:hover { background: #14171f12; } .cz-oge:focus-visible { outline: 3px solid #b3202e; outline-offset: -3px; position: relative; z-index: 1; }
.cz-oge[aria-pressed="true"] { background: #14171f; color: #fff; } .cz-oge[aria-pressed="true"] small { color: #ffcd8a; }
.cz-onizleme { position: relative; height: 146px; justify-items: start; padding-left: 22px; background: #0a0e15; color: #fff; overflow: hidden; display: grid; place-items: center; }
.cz-ekran { position: relative; background: linear-gradient(170deg, #1a2433, #0a0e15); box-shadow: 0 0 0 2px #ffb24d; overflow: hidden; transition: width .35s cubic-bezier(.2,.9,.25,1), height .35s cubic-bezier(.2,.9,.25,1); }
.cz-ekran i { position: absolute; left: 8%; right: 8%; height: 6%; background: #ffcd8a80; transition: all .35s cubic-bezier(.2,.9,.25,1); }
.cz-kaydir { display: grid; grid-template-columns: auto 1fr auto; gap: 14px; align-items: center; }
.cz-kaydir input[type=range] { width: 100%; accent-color: #b3202e; height: 34px; }
.cz-onay { position: fixed; left: 50%; top: 18px; transform: translateX(-50%); z-index: 99995; display: flex; gap: 14px; align-items: center; flex-wrap: wrap; justify-content: center; max-width: calc(100% - 24px); box-sizing: border-box;
  background: #0a0e15; color: #fff; padding: 15px 18px 15px 22px; box-shadow: inset 0 3px 0 #ffb24d, 0 18px 50px #000b; font-family: 'Atkinson Hyperlegible Next Variable','Atkinson Hyperlegible Next',system-ui,sans-serif; font-size: 19px; font-weight: 620; animation: elSol .25s both; }
.cz-onay button { border: 0; cursor: pointer; min-height: 46px; padding: 0 18px; font: inherit; font-weight: 700; }
.cz-onay .cz-tut { background: #ffb24d; color: #14100a; } .cz-onay .cz-don { background: none; color: #fff; box-shadow: inset 0 0 0 1.5px #ffffff80; }
.cz-onay-cubuk { flex-basis: 100%; height: 4px; background: #ffffff26; overflow: hidden; } .cz-onay-cubuk i { display: block; height: 100%; background: #ffb24d; transform-origin: 0 50%; animation: czGeri 12s linear forwards; }
@keyframes czGeri { from { transform: scaleX(1); } to { transform: scaleX(0); } }
`;

/* panelin dışında yaşar: panel kapansa bile geri sayım sürer */
export function OlcekOnay({ onay, kapat, olcek = 1 }) {
  const [k, setK] = useState(12);
  useEffect(() => { const t = setInterval(() => setK((x) => x - 1), 1000); return () => clearInterval(t); }, [onay.id]);
  useEffect(() => { if (k <= 0) { olcekYaz(onay.eski); kapat(); } }, [k]);
  useEffect(() => { const f = (e) => { if (e.key === "Enter") { e.preventDefault(); kapat(); } else if (e.key === "Escape") { olcekYaz(onay.eski); kapat(); } }; window.addEventListener("keydown", f, true); return () => window.removeEventListener("keydown", f, true); }, [onay.id]);
  return <div className="cz-onay" role="alertdialog" aria-live="assertive" key={onay.id} style={{ zoom: sigdir(olcek, 620, 300) }}>
    <span>{yuzde(onay.yeni)} görünüm kalsın mı? {k} sn sonra eski görünüme ({yuzde(onay.eski)}) dönülecek.</span>
    <button type="button" className="cz-tut" onClick={kapat} autoFocus>Kalsın</button><button type="button" className="cz-don" onClick={() => { olcekYaz(onay.eski); kapat(); }}>Geri dön</button>
    <span className="cz-onay-cubuk"><i /></span></div>;
}

export function Cozunurluk({ d, kaydet, kapat, mac }) {
  const simdi = useOlcek(d); const [taslak, setTaslak] = useState(simdi); const [coz3, setCoz3] = useState(cozAl); const [, tazele] = useState(0);
  const ilk = useRef(simdi);
  useEffect(() => { setTaslak(simdi); }, [simdi]);
  useEffect(() => { const f = (e) => { if (e.key === "Escape") kapat(); }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [kapat]);
  /* pencerenin ölçeksiz CSS genişliği: zoom'dan bağımsız */
  const [W, H] = [typeof window !== "undefined" ? window.innerWidth : 1440, typeof window !== "undefined" ? window.innerHeight : 900];
  const dpr = typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1;
  const ekranW = typeof screen !== "undefined" ? screen.width : W, ekranH = typeof screen !== "undefined" ? screen.height : H;
  const coz = (v) => `${Math.round(W / v)} × ${Math.round(H / v)}`;
  const uygula = (v) => olcekSec(v, d);
  useEffect(() => { const f = () => tazele((x) => x + 1); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, []);
  const oneri = useMemo(() => { const w = W; return w >= 2200 ? buyukEkran() : w >= 1700 ? 1 : w >= 1300 ? 0.9 : w >= 900 ? 0.85 : 0.8; }, [W]);
  const grafik = (d && d.ayarlar && d.ayarlar.grafik) || "yuksek";
  const cozSec = (v) => { setCoz3(v); cozYaz(v); };
  const kl = grafik === "pil" ? [1.1, 2.2] : grafik === "yuksek" || grafik === "ultra" ? [2, 6.2] : [1.5, 4];
  const o3 = oran(kl[0], { mp: kl[1], w: W, h: H }), p3 = [Math.round(W * o3), Math.round(H * o3)], agir = p3[0] * p3[1] > 7e6;
  /* önizleme: ekran kutusu sabit; içindeki çubuklar ölçekle büyür */
  const pv = Math.min(1, 1 / taslak);
  return <div className="el-perde" onPointerDown={(e) => { if (e.target === e.currentTarget) kapat(); }}>
    <div className="el-kutu" role="dialog" aria-modal="true" aria-labelledby="cz-b" style={{ width: "min(760px, 100%)", zoom: sigdir(simdi, 560, 470) }}>
      <div className="el-bas"><div><h2 id="cz-b">Görüntü</h2><p>Bu cihaz için. Öbür cihazların kendi ayarı kalır.{mac ? " Kısayol: Cmd + / Cmd − / Cmd 0" : ""}</p></div><button type="button" className="el-x" onClick={kapat} aria-label="Kapat">Kapat</button></div>

      <div className="cz-onizleme" aria-hidden="true">
        <div className="cz-ekran" style={{ width: 210, height: 210 * (H / W) }}>
          {[0, 1, 2, 3, 4].map((i) => <i key={i} style={{ top: `${10 + i * 18 * Math.max(0.55, Math.min(2.2, taslak))}%`, height: `${6 * Math.max(0.6, Math.min(2.4, taslak))}%`, width: i === 0 ? `${40 * Math.min(1.8, taslak)}%` : undefined, right: i === 0 ? "auto" : undefined, opacity: 10 + i * 18 * taslak > 92 ? 0 : 1 }} />)}
        </div>
        <span style={{ position: "absolute", right: 14, top: "50%", transform: "translateY(-50%)", maxWidth: "calc(100% - 270px)", textAlign: "right", fontSize: 17, lineHeight: 1.5, color: "#dbe0e8" }}>Pencere {W} × {H}<br />Ekran {ekranW} × {ekranH}{dpr > 1 ? <><br />{dpr}x Retina</> : null}</span>
      </div>

      <div><span className="el-etk">Büyütme: yazılar, düğmeler, bütün ekranlar</span>
        <div className="cz-liste" role="radiogroup" aria-label="Büyütme">{ADIMLAR.map((v) => <button key={v} type="button" role="radio" className="cz-oge" aria-checked={Math.abs(simdi - v) < 0.005} aria-pressed={Math.abs(simdi - v) < 0.005} onClick={() => uygula(v)}>
          <b>{yuzde(v)}</b><small>{coz(v)}{v === 1 ? " · doğal" : ""}{Math.abs(v - oneri) < 0.001 ? " · önerilen" : ""}</small></button>)}</div>
        <p className="cz-not">Büyük değişiklikten sonra 12 saniye içinde Kalsın demezsen eski görünüme döner. Bu pencere her büyütmede ekrana sığar.</p></div>

      <div><span className="el-etk">İnce ayar</span>
        <div className="cz-kaydir"><button type="button" className="el-adim" aria-label="Küçült" onClick={() => uygula(taslak - 0.05)}>−</button>
          <input type="range" min={OLCEK_MIN * 100} max={OLCEK_MAX * 100} step="5" value={Math.round(taslak * 100)} aria-label="Ölçek yüzdesi" onChange={(e) => setTaslak(Number(e.target.value) / 100)} onPointerUp={() => uygula(taslak)} onKeyUp={(e) => { if (/Arrow|Page|Home|End/.test(e.key)) uygula(taslak); }} />
          <button type="button" className="el-adim" aria-label="Büyüt" onClick={() => uygula(taslak + 0.05)}>+</button></div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginTop: 6, gap: 10, flexWrap: "wrap" }}>
          <b style={{ fontSize: 30, fontVariantNumeric: "tabular-nums" }}>{yuzde(taslak)} <span style={{ fontSize: 18, color: "#454b58", fontWeight: 600 }}>{coz(taslak)}</span></b>
          <span style={{ display: "flex", gap: 6 }}>{Math.abs(ilk.current - simdi) > 0.001 && <button type="button" className="el-cip" onClick={() => uygula(ilk.current)}>Açılıştaki ayar ({yuzde(ilk.current)})</button>}<button type="button" className="el-cip" onClick={() => uygula(oneri)}>Önerilen ({yuzde(oneri)})</button></span></div></div>

      <div><span className="el-etk">Çözünürlük: masa, stat ve maç filmi</span>
        <div className="cz-liste" role="radiogroup" aria-label="Çözünürlük">{COZLER.map(([v, ad, alt]) => <button key={v} type="button" role="radio" className="cz-oge" aria-checked={coz3 === v} aria-pressed={coz3 === v} onClick={() => cozSec(v)}><b>{ad}</b><small>{v === EKRAN ? `${Math.round(W * dpr)} × ${Math.round(H * dpr)}` : alt}{v === 0 ? " · önerilen" : ""}</small></button>)}</div>
        <p className="cz-not"><b>Şu an {p3[0]} × {p3[1]} piksel çiziliyor.</b> {coz3 === 0 ? "Otomatik, takılma olursa çözünürlüğü kendiliğinden indirir." : agir ? "Bu, en keskin ve en ağır ayar: MacBook Air ısınıp yavaşlayabilir. Takılırsa Otomatik'e dön." : "Seçtiğin çözünürlük sabit kalır."} Yazılar her ayarda ekranın kendi keskinliğindedir.</p></div>

      {kaydet && <div><span className="el-etk">Grafik kalitesi (bütün cihazlarda ortak)</span>
        <div className="el-cipler">{GRAFIK.map(([v, ad]) => <button key={v} type="button" className="el-cip" aria-pressed={grafik === v} onClick={() => kaydet({ ...d, ayarlar: { ...d.ayarlar, grafik: v } })}>{ad}</button>)}</div></div>}
    </div></div>;
}
