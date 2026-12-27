/* YAN PANO · istasyonun kumaş panosu. Eşya bir yanda kalır, pano öteki yana serilir; telefonda alttan çekilir. */
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Kenar, Kapat } from "./parca.jsx";
export const PANO_CSS = `
.e-selvec { position: absolute; top: 34px; bottom: 34px; width: 13px; display: flex; flex-direction: column; justify-content: center; gap: 8px; align-items: center; z-index: 1; } .e-selvec i { width: 9px; height: 9px; border-radius: 50%; box-shadow: inset 0 0 0 1.5px rgba(0,0,0,.25); }
.e-altta { position: relative; z-index: 2; display: flex; flex-wrap: wrap; gap: 12px; margin: 0 14px 13px; padding: 13px 16px 11px; border-top: 2.5px dashed #c9b88f; } .e.dar .e-altta { margin: 0 10px; padding: 11px 12px calc(88px + env(safe-area-inset-bottom)); } .e.dar .e-altta .e-d { flex: 1 1 auto; justify-content: center; }
.e.dar .e-yan { left: 0 !important; right: 0 !important; top: auto; bottom: 0; width: 100% !important; max-height: var(--bh, 62%); transition: max-height .35s cubic-bezier(.3,.9,.3,1); } .e.dar .e-yan > .e-pano { border-radius: 16px 16px 0 0; max-height: 100%; } .e.dar .e-pano .ust { padding: 26px 22px 10px; } .e.dar .e-yan .kay > .govde { padding: 4px 13px 96px; } .e.dar .e-yan .kay { margin: 0 9px 0; } .e-tutac { display: none; } .e.dar .e-tutac { display: block; position: absolute; top: 0; left: 50%; transform: translateX(-50%); width: 120px; height: 30px; z-index: 6; } .e.dar .e-tutac i { display: block; width: 56px; height: 6px; margin: 9px auto; border-radius: 4px; background: #a98d57; }
`;
export function YanPano({ id, baslik, ust, kapat, children, sol, genis, az, dar, bildir, renk, altta, h1 }) {
  const kok = useRef(null); const [tam, setTam] = useState(false); const kay = useRef(null);
  useLayoutEffect(() => { const e = kok.current; if (!e || !bildir) return; const f = () => { const r = e.getBoundingClientRect(); bildir(dar ? { yer: "alt", boy: r.height } : { yer: sol ? "sol" : "sag", en: r.width }); }; f(); const g = new ResizeObserver(() => f()); g.observe(e); return () => g.disconnect(); }, [sol, dar, genis]);
  useEffect(() => { const e = kok.current && kok.current.querySelector("h2"); if (e) e.focus({ preventScroll: true }); if (kay.current) kay.current.scrollTop = 0; }, [id]);
  return <div className={"e-yan" + (sol ? " sol" : "") + (genis ? " genis" : "")} ref={kok} style={dar ? { "--bh": tam ? "92%" : "62%" } : undefined}><section className={"e-pano" + (az ? "" : " ac")} aria-label={typeof baslik === "string" ? baslik : undefined} key={id}><Kenar az={az} renk={renk} />{dar && <button type="button" className="e-tutac" aria-label={tam ? "Panoyu küçült" : "Panoyu büyüt"} onClick={() => setTam(!tam)}><i /></button>}
    <div className="ust"><div style={{ minWidth: 0, display: "grid", gap: 5 }}><h2 tabIndex={-1} style={{ outline: "none", fontSize: h1 ? 34 : 29 }}>{baslik}</h2>{ust}</div>{kapat && <Kapat kapat={kapat} />}</div><div className="kay" ref={kay}><div className="govde">{children}</div></div>{altta}</section></div>;
}
export const saatYaz = (dk) => { const v = Math.round(dk); return v >= 60 ? `${Math.floor(v / 60)} sa${v % 60 ? ` ${v % 60} dk` : ""}` : `${v} dk`; };
export const say = (v) => Math.round(v).toLocaleString("tr-TR");
