/* v73.2 · Bildirimler. Uygulama açıkken (Mac'te Dock uygulaması, tablette ana ekran uygulaması, tarayıcı sekmesi)
   dakikada bir bakar ve gerekeni sistem bildirimi olarak gönderir. Uyku penceresinde hiçbir şey göndermez.
   Ayarlar cihaz başına saklanır; her bildirim günde en çok bir kez gider. */
import React, { useEffect, useState } from "react";
import { ibAl, takvimHesap } from "./motor.js";

const ANAHTAR = "forma:bildirim", GIDEN = "forma:bildirim:giden";
const VARS = { acik: false, calisma: true, calismaSaat: "06:00", tarih: true, tarihSaat: "05:00", yatis: true, checkin: true, checkinSaat: "19:00" };
const oku = (k, v) => { try { return JSON.parse(window.localStorage.getItem(k)) || v; } catch (e) { return v; } };
const yaz = (k, v) => { try { window.localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
export const bildirimAyar = () => ({ ...VARS, ...oku(ANAHTAR, {}) });
const destek = () => typeof window !== "undefined" && "Notification" in window;
const dk = (t) => { const [h, m] = String(t || "0:0").split(":").map(Number); return (h || 0) * 60 + (m || 0); };

async function gonder(baslik, govde, etiket) {
  if (!destek() || Notification.permission !== "granted") return false;
  const ops = { body: govde, tag: etiket, icon: "./icons/icon-192.png", badge: "./icons/icon-192.png", lang: "tr" };
  try { const r = navigator.serviceWorker && (await navigator.serviceWorker.getRegistration()); if (r && r.showNotification) { await r.showNotification(baslik, ops); return true; } } catch (e) {}
  try { const n = new Notification(baslik, ops); n.onclick = () => { try { window.focus(); } catch (e) {} n.close(); }; return true; } catch (e) { return false; }
}

/* dakikalık kontrol: App içinden çağrılır */
export function bildirimKontrol(d, bugun, { gecSaatMi, ritimAl }) {
  const A = bildirimAyar(); if (!A.acik || !destek() || Notification.permission !== "granted") return;
  const simdi = new Date(); const s = simdi.getHours() * 60 + simdi.getMinutes();
  let r; try { r = ritimAl(d); } catch (e) { r = {}; }
  try { if (gecSaatMi(simdi.getHours(), r)) return; } catch (e) {}
  const giden = oku(GIDEN, {}); const bir = (k, f) => { if (giden[k] === bugun) return; giden[k] = bugun; yaz(GIDEN, giden); f(); };
  const bugunDk = ((d.antrenman || {})[bugun] || []).reduce((t, x) => t + (Number(x.dakika) || 0), 0);
  if (A.calisma && s >= dk(A.calismaSaat) && bugunDk === 0) bir("calisma", () => gonder("Bugün henüz çalışma yok", "Kısa bir seansla başla ya da yaptığın çalışmayı yaz.", "forma-calisma"));
  if (A.tarih && s >= dk(A.tarihSaat)) bir("tarih", () => {
    let l = []; try { l = takvimHesap(ibAl(d), bugun).acik.filter((x) => x.tur !== "diger" && [0, 1, 3, 7].includes(x.kalan)); } catch (e) {}
    if (!l.length) return;
    const yazi = l.slice(0, 3).map((x) => `${x.ad}: ${x.kalan === 0 ? "bugün" : x.kalan === 1 ? "yarın" : x.kalan + " gün kaldı"}`).join("\n");
    gonder(l.length === 1 ? "Yaklaşan tarih" : `${l.length} yaklaşan tarih`, yazi, "forma-tarih");
  });
  if (A.checkin && s >= dk(A.checkinSaat)) bir("checkin", () => { let ib; try { ib = ibAl(d); } catch (e) { return; } if (ib.zihin.gun[bugun]) return; gonder("Bugün nasıldın?", "IB panosunda tek dokunuşla günün kaydını gir.", "forma-checkin"); });
  if (A.yatis && r.yatis) { const y = dk(r.yatis); if (s >= y - 15 && s < y) bir("yatis", () => gonder("Yatış saatine 15 dakika", "Bugünü kapatma zamanı. Yarın 03:30'da taze başlarsın.".replace("03:30", r.kalkis || "03:30"), "forma-yatis")); }
}

export function BildirimPaneli({ kapat }) {
  const [A, setA] = useState(bildirimAyar); const [izin, setIzin] = useState(destek() ? Notification.permission : "yok");
  const u = (p) => { const y = { ...A, ...p }; setA(y); yaz(ANAHTAR, y); };
  useEffect(() => { const f = (e) => { if (e.key === "Escape") kapat(); }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [kapat]);
  const ac = async () => { if (!destek()) return; let p = Notification.permission; if (p !== "granted") { try { p = await Notification.requestPermission(); } catch (e) {} } setIzin(p); if (p === "granted") { u({ acik: true }); gonder("Bildirimler açık", "FORMA sana buradan haber verecek.", "forma-deneme"); } };
  const Satir = ({ k, ad, alt, saat }) => <div className="el-satir" style={{ alignItems: "center" }}>
    <button type="button" className="el-cip" aria-pressed={!!A[k]} onClick={() => u({ [k]: !A[k] })} style={{ minWidth: 64 }}>{A[k] ? "Açık" : "Kapalı"}</button>
    <span><b style={{ fontWeight: 700 }}>{ad}</b><br /><small>{alt}</small></span>
    {saat && <input type="time" className="el-girdi" style={{ width: 120, minHeight: 38 }} value={A[saat]} aria-label={`${ad} saati`} onChange={(e) => e.target.value && u({ [saat]: e.target.value })} />}</div>;
  return <div className="el-perde" onPointerDown={(e) => { if (e.target === e.currentTarget) kapat(); }}>
    <div className="el-kutu" role="dialog" aria-modal="true" aria-labelledby="bl-b">
      <div className="el-bas"><div><h2 id="bl-b">Bildirimler</h2><p>Uygulama açıkken çalışır. Uyku pencerende hiçbir bildirim gelmez.</p></div><button type="button" className="el-x" onClick={kapat} aria-label="Kapat">×</button></div>
      {izin === "yok" ? <div className="el-not">Bu tarayıcı bildirim desteklemiyor. Mac'te Safari'de Dosya › Dock'a Ekle ile uygulamayı kurup oradan aç.</div>
        : izin === "denied" ? <div className="el-not">Bildirim izni kapalı. Sistem Ayarları › Bildirimler'den FORMA'ya (ya da tarayıcına) izin ver, sonra bu pencereyi yeniden aç.</div>
        : !A.acik || izin !== "granted" ? <button type="button" className="el-kaydet" onClick={ac}>Bildirimleri aç</button>
        : <div className="el-alt" style={{ borderTop: "none", paddingTop: 0 }}><span className="el-not el-iyi">✓ Bildirimler açık</span><span style={{ display: "flex", gap: 8 }}><button type="button" className="el-cip" onClick={() => gonder("Deneme bildirimi", "Bunu görüyorsan her şey çalışıyor.", "forma-deneme")}>Deneme gönder</button><button type="button" className="el-cip" onClick={() => u({ acik: false })}>Kapat</button></span></div>}
      <div className="el-liste" style={{ opacity: A.acik && izin === "granted" ? 1 : 0.5 }}>
        <Satir k="calisma" ad="Çalışma hatırlatıcısı" alt="Bu saate kadar hiç çalışma girilmediyse" saat="calismaSaat" />
        <Satir k="tarih" ad="Yaklaşan tarihler" alt="Sınav ve teslimlerden 7, 3, 1 gün önce ve o gün" saat="tarihSaat" />
        <Satir k="checkin" ad="Günün kaydı" alt="IB Zihin kaydı girilmediyse" saat="checkinSaat" />
        <Satir k="yatis" ad="Yatış saati" alt="Ritim ayarındaki yatış saatinden 15 dakika önce" />
      </div>
    </div></div>;
}
