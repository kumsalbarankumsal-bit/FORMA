import React, { useEffect, useState } from "react";
import { durum, kodAl, kodYaz, gonder, cek, cakismaCoz, hesapAnahtari, uzakT } from "./senkron.js";

/* sağ altta küçük bulut düğmesi: eşitleme durumu, kod oluşturma/girme, e-postayla kod gönderme */
export default function SenkronDugme() {
  const [d, setD] = useState({ ...durum }); const [acik, setAcik] = useState(false); const [ep, setEp] = useState(""); const [sf, setSf] = useState(""); const [bekle, setBekle] = useState(false); const [hata, setHata] = useState(""); const [kod, setKod] = useState(kodAl());
  useEffect(() => { const f = (x) => setD(x); durum.dinle.add(f); return () => durum.dinle.delete(f); }, []);
  const renk = { tamam: "#39E58C", gonderiyor: "#FFCB52", hata: "#FF5D6C", cakisma: "#FF9A3C", kapali: "#6E7591" }[d.ad] || "#6E7591";
  const renkK = { tamam: "#14713a", gonderiyor: "#8a5a00", hata: "#8f1723", cakisma: "#a04a10", kapali: "#5b6070" }[d.ad] || "#5b6070";
  const yaz = { tamam: d.zaman ? `Eşitlendi · ${new Date(d.zaman).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" })}` : "Eşitlendi", gonderiyor: "Gönderiliyor…", hata: "Bağlantı yok, sonra denenecek", cakisma: "İki cihazda da çalışmışsın, birleştirilmeyi bekliyor", kapali: "Eşitleme kapalı" }[d.ad];
  useEffect(() => { const f = () => setAcik((v) => !v); window.addEventListener("forma:esitle", f); return () => window.removeEventListener("forma:esitle", f); }, []);
  const kapat = () => { localStorage.setItem("forma:girisSoruldu", "1"); setAcik(false); };
  /* giriş: e-posta + şifreden hesap anahtarı türetilir; bulutta kayıt varsa bu cihaza gelir, yoksa bu cihazdaki kayıt hesaba yüklenir */
  const giris = async () => { setBekle(true); setHata("");
    try { const k = await hesapAnahtari(ep, sf); kodYaz(k); localStorage.setItem("forma:hesap", ep.trim().toLowerCase()); localStorage.removeItem("forma:senkronT");
      if ((await uzakT()) > 0) { await cek(); location.reload(); } else { await gonder(true); setKod(k); kapat(); }
    } catch (e) { kodYaz(null); setHata("Bağlanılamadı. İnternetini kontrol edip yeniden dene."); } setBekle(false); };
  const cikis = () => { kodYaz(null); localStorage.removeItem("forma:hesap"); setKod(null); };
  const B = { border: "none", borderRadius: 2, minHeight: 46, padding: "0 18px", font: "700 17px 'Atkinson Hyperlegible Next Variable', system-ui", cursor: "pointer" };
  return <>
    {(d.yeniVar || d.ad === "cakisma") && <div role="status" style={{ position: "fixed", left: "50%", top: 12, transform: "translateX(-50%)", zIndex: 99999, display: "flex", gap: 14, alignItems: "center", flexWrap: "wrap", justifyContent: "center", maxWidth: "calc(100vw - 24px)", boxSizing: "border-box", padding: "13px 16px 13px 20px", background: "#0a0e15", color: "#fff", boxShadow: "0 16px 50px rgba(0,0,0,.7), inset 0 3px 0 #ffb24d", font: "600 18px 'Atkinson Hyperlegible Next Variable', system-ui" }}>
      {d.ad === "cakisma" ? "Öbür cihazında da çalışmışsın." : "Öbür cihazında yeni kayıt var."}<button style={{ ...B, background: "#ffb24d", color: "#14100a" }} onClick={async () => { try { await cakismaCoz("bulut"); location.reload(); } catch (e) { gonder(); } }}>{d.ad === "cakisma" ? "İkisini birleştir" : "Buraya getir"}</button></div>}
    <style>{".senkron-d { bottom: 12px; } html[data-dunya] .senkron-d { display: none !important; } html[data-dunya] .senkron-p { bottom: auto !important; top: 84px; right: 26px !important; } @media (max-width: 760px) { .senkron-d { bottom: 104px; } html[data-dunya] .senkron-p { top: 72px; right: 12px !important; } }"}</style>
    <button aria-label={"Eşitleme: " + yaz} title={yaz} onClick={() => setAcik(!acik)} className="senkron-d" style={{ position: "fixed", right: 12, zIndex: 99998, width: 40, height: 40, borderRadius: 999, border: "none", cursor: "pointer", background: "rgba(9,18,16,.9)", boxShadow: `inset 0 0 0 1.5px ${renk}`, color: renk, display: "grid", placeItems: "center" }}>
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="M7 18h10a4 4 0 0 0 .5-7.97A6 6 0 0 0 6 9.5 4.25 4.25 0 0 0 7 18z" />{d.ad === "tamam" && <path d="m9.5 13.5 2 2 3.5-4" />}</svg></button>
    {acik && <div className="senkron-p" style={{ position: "fixed", right: 12, bottom: 60, zIndex: 99998, width: "min(400px, calc(100vw - 24px))", boxSizing: "border-box", padding: 24, borderRadius: 2, background: "#f0e6d0", color: "#14171f", boxShadow: "0 24px 70px rgba(0,0,0,.7)", font: "17px/1.5 'Atkinson Hyperlegible Next Variable', system-ui" }}>
      <div style={{ font: "740 27px 'Besley Variable', Georgia, serif" }}>Hesap ve eşitleme</div>
      <div style={{ color: renkK, fontSize: 16, fontWeight: 650, margin: "2px 0 10px" }}>{yaz}</div>
      {kod ? <>
        <div style={{ color: "#3a404c", fontSize: 16.5 }}>{localStorage.getItem("forma:hesap") || "Hesap"} ile giriş yapıldı. Çalışmaların, ödüllerin ve kayıtların her cihazda kendiliğinden güncel kalır.</div>
        <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginTop: 10 }}>
          <button style={{ ...B, background: "#14171f", color: "#fff" }} onClick={() => gonder()}>Şimdi eşitle</button>
          <button style={{ ...B, background: "transparent", color: "#3a404c" }} onClick={cikis}>Çıkış yap</button></div>
      </> : <>
        <div style={{ color: "#3a404c", fontSize: 16.5 }}>Her cihazda aynı e-posta ve şifreyle giriş yap; gerisi otomatik. İlk girişte hesap kendiliğinden açılır.</div>
        <input type="email" value={ep} onChange={(e) => setEp(e.target.value)} placeholder="E-posta" autoComplete="email" style={{ display: "block", width: "100%", boxSizing: "border-box", marginTop: 10, borderRadius: 2, border: "2px solid #14171f", padding: "0 14px", minHeight: 50, background: "#fffaf0", color: "#14171f", font: "18px 'Atkinson Hyperlegible Next Variable', system-ui" }} />
        <input type="password" value={sf} onChange={(e) => setSf(e.target.value)} placeholder="Şifre (en az 6 karakter)" autoComplete="current-password" onKeyDown={(e) => e.key === "Enter" && ep.includes("@") && sf.length >= 6 && giris()} style={{ display: "block", width: "100%", boxSizing: "border-box", marginTop: 8, borderRadius: 2, border: "2px solid #14171f", padding: "0 14px", minHeight: 50, background: "#fffaf0", color: "#14171f", font: "18px 'Atkinson Hyperlegible Next Variable', system-ui" }} />
        {hata && <div style={{ color: "#8f1723", fontWeight: 650, fontSize: 16, marginTop: 8 }}>{hata}</div>}
        <button style={{ ...B, marginTop: 10, width: "100%", minHeight: 46, background: "#14171f", color: "#fff", opacity: bekle ? 0.6 : 1 }} disabled={bekle || !ep.includes("@") || sf.length < 6} onClick={giris}>{bekle ? "Bağlanıyor…" : "Giriş yap"}</button>
        <button style={{ ...B, marginTop: 4, width: "100%", background: "transparent", color: "#3a404c", fontWeight: 600 }} onClick={kapat}>Şimdilik bu cihazda kalsın</button>
        <div style={{ color: "#3a404c", fontSize: 15, marginTop: 6 }}>Şifreyi unutursan kayda ulaşılamaz; onu bir yere not et.</div>
      </>}
    </div>}
  </>;
}
