/* IB kokpitinin sahnesi: diploma bir şantiye. Kanat = ders, kat = not. Örülü kat bugünkü notun, iskele hedefe kalan. */
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { binaKur } from "./bina.js";
import { enDegerli, varsSaat } from "./beyin.js";
const RENK = { tr: "#D95926", bio: "#199E70", mat: "#C98500", en: "#D55181", fr: "#3F9B2F", gp: "#9085E9" };
export function Bina({ H, tema, kalite = "yuksek", az, git, uz, setUz }) {
  const kap = useRef(null), tv = useRef(null), m = useRef(null), et = useRef({}); const [yok, setYok] = useState(false); const [en, setEn] = useState(null);
  const veri = useMemo(() => H.dersler.map((x) => ({ id: x.id, not: x.not == null ? null : Math.max(x.notTam || 0, Math.min(7, x.not)), hedef: x.hedef, duzey: x.duzey, renk: RENK[x.id] })), [H]);
  useLayoutEffect(() => { const el = kap.current, c = document.createElement("canvas"); el.prepend(c); tv.current = c; let mo = null; try { mo = binaKur(c, { kalite, az, tema }); } catch (e) { mo = null; } if (!mo) { setYok(true); c.remove(); return; } m.current = mo;
    mo.veri(veri, { puan: H.cek.puan }); mo.etiket((P, kanat) => { const w = el.clientWidth, h = el.clientHeight; for (const k of kanat) { const n = et.current[k.id]; if (!n) continue; const q = P(k.ust); const x = Math.max(6, Math.min(w - n.offsetWidth - 6, q.x - n.offsetWidth / 2)), y = Math.max(6, Math.min(h - 70, q.y - n.offsetHeight)); n.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; n.style.zIndex = String(Math.max(1, Math.round(1000 - q.z * 8))); } });
    let b = null; const pd = (e) => { if (e.button) return; b = [e.clientX, e.clientY]; mo.surukle.bas(); try { c.setPointerCapture(e.pointerId); } catch (q) {} }, pm = (e) => { if (!b) return; mo.surukle.oynat(e.clientX - b[0], e.pointerType === "touch" ? 0 : e.clientY - b[1]); b = [e.clientX, e.clientY]; }, pu = () => { if (b) { b = null; mo.surukle.birak(); } }; c.onpointerdown = pd; c.onpointermove = pm; c.onpointerup = pu; c.onpointercancel = pu;
    return () => { m.current = null; mo.yok(); c.remove(); }; }, [kalite, az]);
  useEffect(() => { m.current && m.current.veri(veri, { puan: H.cek.puan }); }, [veri]); useEffect(() => { m.current && m.current.tema(tema); }, [tema]);
  useEffect(() => { m.current && m.current.sec(uz ? H.dersler.findIndex((x) => x.id === uz) : -1); }, [uz]);
  useEffect(() => { const t = setTimeout(() => { const l = enDegerli(H, varsSaat(H)); setEn(l[0]); m.current && m.current.vinc(H.dersler.findIndex((x) => x.id === l[0].id)); }, 500); return () => clearTimeout(t); }, [H]);
  const eksik = H.dersler.reduce((s, x) => s + Math.max(0, x.hedef - (x.notTam || 0)), 0); const veriYok = H.dersler.filter((x) => x.not == null);
  return <section className="bn" ref={kap} aria-label="Diploma binası">
    <div className="bn-ust"><div className="bn-top">{H.toplam}<small>/ {H.hedefToplam}</small></div><p style={{ margin: "12px 0 0", fontSize: 17, maxWidth: "26ch" }}>{eksik ? `Hedefe ${eksik} kat var.` : "Bütün kanatlar hedef katında."}{veriYok.length ? ` ${veriYok.map((x) => x.kisa).join(", ")} kanadının ölçümü yok.` : ""}</p></div>
    {!yok && H.dersler.map((x) => <button key={x.id} type="button" className="bn-et" ref={(n) => { et.current[x.id] = n; }} style={{ "--r": RENK[x.id] }} onPointerEnter={() => setUz(x.id)} onPointerLeave={() => setUz(null)} onClick={() => git("dersler", { did: x.id })} aria-label={`${x.ad}: not ${x.notTam || "yok"}, hedef ${x.hedef}`}>{x.kisa}<b>{x.notTam || "–"}</b><span>/ {x.hedef}</span></button>)}
    <div className="bn-alt"><p style={{ margin: 0, fontSize: 16, maxWidth: "46ch" }}>{en ? <>Vinç <b>{en.ad}</b> kanadında: haftana ekleyeceğin bir saat en çok orada kazandırır.</> : "Vinç en değerli saati arıyor."}</p><span className="ib-sira" style={{ gap: 10 }}>{!az && !yok && <button type="button" className="ib-dugme ib-dugme-ikincil" onClick={() => m.current && m.current.bastan()}>Baştan ör</button>}<button type="button" className="ib-dugme" onClick={() => git("sim")}>Kasım'ı simüle et</button></span></div>
  </section>;
}
