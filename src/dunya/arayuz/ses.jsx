/* SES YAZISI ve SES AYARI · her sesli olayın ekranda bir satırı vardır; duyulmasa da okunur */
import React, { useEffect, useRef, useState } from "react";
import { cal } from "../ses.js";

export function SesYazi({ acik = true }) {
  const [q, setQ] = useState(null); const z = useRef(0);
  useEffect(() => { if (!acik) { setQ(null); return; } const f = (e) => { setQ({ ...e.detail, n: Date.now() }); clearTimeout(z.current); z.current = setTimeout(() => setQ(null), 2600); }; window.addEventListener("forma-ses", f); return () => { window.removeEventListener("forma-ses", f); clearTimeout(z.current); }; }, [acik]);
  return <div aria-live="polite" className="ses-k" style={{ position: "fixed", left: 0, right: 0, bottom: "max(104px, calc(env(safe-area-inset-bottom) + 92px))", display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 2147483000 }}>
    {q && <div key={q.n} className="sesyazi"><i /><i /><i /><span>{q.metin}</span></div>}
    <style>{`html:has(.mf) .ses-k,html:has(.sh) .ses-k{bottom:auto !important;top:96px;justify-content:flex-end !important;padding-right:34px}html:has(.mf) .ses-k{top:30px}@media (max-width:760px){.ses-k{bottom:auto !important;top:68px}html:has(.mf) .ses-k,html:has(.sh) .ses-k{top:74px;padding-right:14px}}.sesyazi{display:flex;align-items:center;gap:4px;padding:10px 18px 10px 15px;border-radius:0;background:rgba(10,14,21,.94);color:#fff;font:680 19px/1.25 "Atkinson Hyperlegible Next Variable",system-ui,sans-serif;box-shadow:0 8px 28px rgba(0,0,0,.35);animation:sesgel 2.6s ease both;max-width:88vw}.sesyazi span{margin-left:8px}.sesyazi i{width:4px;height:16px;border-radius:3px;background:#ffd23f;transform-origin:50% 100%;animation:sescubuk .5s ease-in-out infinite alternate}.sesyazi i:nth-child(2){animation-delay:.16s}.sesyazi i:nth-child(3){animation-delay:.3s}@keyframes sescubuk{from{transform:scaleY(.3)}to{transform:scaleY(1)}}@keyframes sesgel{0%{opacity:0;transform:translateY(10px)}10%,84%{opacity:1;transform:none}100%{opacity:0;transform:translateY(4px)}}@media (prefers-reduced-motion:reduce){.sesyazi,.sesyazi i{animation:none}}`}</style></div>;
}

const YOL = [["sesSeviye", "Genel ses", 0.9, 2, "odul"], ["muzikSes", "Müzik", 0.8, 1.4, null], ["ortamSes", "Tribün ve ortam", 0.7, 1.4, "alkis"], ["efektSes", "Olay sesleri", 1, 1.4, "odul"]];
export function SesAyari({ d, kaydet, yazi = "#fff", soluk = "rgba(255,255,255,.72)", vurgu = "#ffd23f" }) {
  const a = d.ayarlar || {}; const z = useRef(0); const acik = a.ses !== false; const yaz = (k, v) => kaydet({ ...d, ayarlar: { ...a, [k]: v } });
  return <div style={{ display: "grid", gap: 12 }}>
    {YOL.map(([k, ad, on, ust, dene]) => { const v = a[k] == null ? on : Number(a[k]); const y = Math.round((v / ust) * 100); return <label key={k} style={{ display: "grid", gap: 5, opacity: acik ? 1 : 0.5 }}>
      <span style={{ display: "flex", justifyContent: "space-between", color: yazi, fontSize: 15.5, fontWeight: 650 }}><span>{ad}</span><span style={{ color: soluk }}>{y === 0 ? "kapalı" : `%${y}`}</span></span>
      <input type="range" min="0" max="100" step="2" value={y} disabled={!acik} aria-label={ad} aria-valuetext={y === 0 ? "kapalı" : `yüzde ${y}`} onChange={(e) => { yaz(k, Math.round((Number(e.target.value) / 100) * ust * 100) / 100); if (dene) { clearTimeout(z.current); z.current = setTimeout(() => cal(dene), 220); } }} style={{ width: "100%", height: 30, accentColor: vurgu }} /></label>; })}
    <label style={{ display: "flex", gap: 10, alignItems: "center", color: yazi, fontSize: 15.5, fontWeight: 600 }}><input type="checkbox" checked={a.sesYazi !== false} onChange={(e) => yaz("sesYazi", e.target.checked)} style={{ width: 22, height: 22, accentColor: vurgu }} />Sesli olayları ekranda da yaz</label>
    <div style={{ color: soluk, fontSize: 13.5, lineHeight: 1.6 }}>Kendi müziğin çalarken uygulamanın müziği susar. Odak seansında yalnız çok hafif bir ortam sesi kalır, dört dakika dokunmazsan her şey durur.<br />Tribün kayıtları: “Free Crowd Cheering Sounds”, Gregor Quendel, CC BY 4.0, düzenlenerek kullanıldı. Müzik FORMA için bestelendi.</div>
  </div>;
}
