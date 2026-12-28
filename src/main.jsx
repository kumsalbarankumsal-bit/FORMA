import React, { useState } from "react";
import "./dunya/yazi.css";
import { createRoot } from "react-dom/client";
import { depoKur, depo } from "./storage.js";
import App from "./App.jsx";
import SenkronDugme from "./SenkronDugme.jsx";
import { kancaKur, acilis, izle, kodAl, kodYaz, hesapAnahtari, uzakT, cek, gonder } from "./senkron.js";

const KEY = "forma:td:v3";
depoKur();
kancaKur();

/* KAPI · dünyaya girmeden önceki iki ekran (hesap, yedekten taşıma): gece, hocanın masası; önünde tek bir kâğıt. */
const YZ = "'Atkinson Hyperlegible Next Variable', system-ui, sans-serif", BS = "'Besley Variable', Georgia, serif";
const KAPI_CSS = `
.kp { position: relative; min-height: 100vh; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 600px); align-items: safe center; gap: 40px; padding: 30px clamp(18px, 5vw, 90px); box-sizing: border-box; background: #06080b; color: #fff; font: 18px/1.5 ${YZ}; isolation: isolate; } .kp::before { content: ""; position: fixed; inset: 0; z-index: -1; background: linear-gradient(90deg, #04060a4d, #04060a26 45%, #04060acc), url("./afis/masa.jpg") 50% 50% / cover; }
.kp > h2 { align-self: end; margin: 0 0 6vh; font: 830 clamp(64px, 9vw, 150px)/.85 'Anybody Variable', system-ui; font-stretch: 114%; letter-spacing: -.02em; text-shadow: 0 6px 40px #000a; } .kp > h2 small { display: block; font: 600 21px/1.4 ${YZ}; letter-spacing: 0; margin-top: 20px; max-width: 26em; }
.kp section { background: linear-gradient(170deg, #f6eedd, #eadfc8); color: #14171f; padding: 34px 38px 28px; box-shadow: 0 40px 90px -20px #000; display: grid; gap: 14px; } .kp h1 { margin: 0; font: 740 36px/1.08 ${BS}; letter-spacing: -.01em; } .kp p { margin: 0; } .kp .kucuk { color: #3a404c; font-size: 17px; }
.kp .sec { display: grid; grid-template-columns: 1fr 1fr; gap: 0; border: 2px solid #14171f; } .kp .sec button { border: 0; } .kp button, .kp label.dg { font: 700 18px/1.2 ${YZ}; min-height: 54px; padding: 0 20px; border: 2px solid #14171f; background: transparent; color: #14171f; cursor: pointer; display: grid; place-items: center; box-sizing: border-box; } .kp button:hover, .kp label.dg:hover { background: #14171f14; } .kp .ana, .kp .sec [aria-pressed="true"] { background: #14171f !important; color: #fff !important; } .kp button:disabled { opacity: .45; cursor: default; } .kp .bag { border: 0; justify-self: center; text-decoration: underline; text-underline-offset: 5px; min-height: 46px; }
.kp input:not([type=file]), .kp textarea { width: 100%; box-sizing: border-box; min-height: 54px; padding: 12px 16px; border: 2px solid #14171f; border-radius: 0; background: #fffaf0; color: #14171f; font: 19px/1.4 ${YZ}; } .kp textarea { resize: vertical; } .kp ::placeholder { color: #5b6070; } .kp :focus-visible { outline: 3px solid #b86a00; outline-offset: 3px; } .kp input[type=file] { position: absolute; width: 1px; height: 1px; opacity: 0; } .kp label.dg:focus-within { outline: 3px solid #b86a00; outline-offset: 3px; }
.kp .hata { padding: 12px 16px; background: #fff; border-left: 5px solid #a01824; color: #8f1723; font-weight: 650; } .kp .iyi { padding: 16px 18px; background: #fff; border-left: 5px solid #14713a; display: grid; gap: 10px; } .kp form { display: contents; }
@media (max-width: 1000px) { .kp { grid-template-columns: minmax(0, 620px); justify-content: center; gap: 0; } .kp > h2 { margin: 24px 0 26px; align-self: start; } .kp > h2 small { font-size: 18px; margin-top: 12px; } } @media (max-width: 480px) { .kp section { padding: 26px 22px 22px; } }`;
function Kapi({ children }) { return <div className="kp"><style>{KAPI_CSS}</style><h2>FORMA<small>Çalıştığın her saat, sahadaki bir gole dönüşür.</small></h2><section>{children}</section></div>; }

/* Bu sitede hiç kayıt yoksa: claude.ai sürümünden alınan yedeği taşımayı öner.
   Yedek dosyası "Kulüp → Veri → Yedeği indir" ile alınır (baran-calisma-yedek-*.json). */
function Tasima({ bitti }) {
  const [metin, setMetin] = useState(""); const [hata, setHata] = useState(""); const [ozet, setOzet] = useState(null);
  const coz = (txt) => {
    try { const o = JSON.parse(String(txt || "").trim()); const v = o && o.veri ? o.veri : o;
      if (!v || !Array.isArray(v.oyuncular) || !v.ayarlar) throw new Error();
      setHata(""); setOzet({ v, gun: Object.keys(v.antrenman || {}).length, konu: (v.konular || []).length, tarih: o.tarih ? new Date(o.tarih).toLocaleString("tr-TR") : null });
    } catch (e) { setOzet(null); setHata("Bu bir FORMA yedeği değil ya da eksik kopyalanmış. Dosyayı ya da metnin tamamını yeniden dene."); }
  };
  const dosya = (e) => { const f = e.target.files && e.target.files[0]; if (!f) return; const r = new FileReader(); r.onload = () => coz(r.result); r.readAsText(f); };
  const yukle = async () => { await depo.set(KEY, JSON.stringify(ozet.v)); bitti(); };
  return <Kapi>
    <h1>Kaydını buraya taşı</h1>
    <p>Bu cihazda henüz kayıt yok. Başka bir yerde kullandıysan orada <b>Kulüp → Veri ve ayarlar → Dışa aktar</b> ile aldığın dosyayı seç ya da metnini yapıştır: her şey kaldığı yerden devam eder.</p>
    <label className="dg ana">Yedek dosyasını seç<input type="file" accept=".json,application/json,text/plain" onChange={dosya} /></label>
    <textarea value={metin} onChange={(e) => setMetin(e.target.value)} rows={3} placeholder="Ya da yedek metnini buraya yapıştır" aria-label="Yedek metni" />
    {metin.trim() && !ozet && <button type="button" className="dg" onClick={() => coz(metin)}>Metni çözümle</button>}
    {hata && <div className="hata" role="alert">{hata}</div>}
    {ozet && <div className="iyi"><b>Yedek bulundu{ozet.tarih ? `, ${ozet.tarih}` : ""}</b><span>{ozet.gun} günlük antrenman, {ozet.konu} konu</span><button type="button" className="dg ana" onClick={yukle}>Kaydı yükle ve aç</button></div>}
    <button type="button" className="bag" onClick={bitti}>Yedeğim yok, sıfırdan başla</button>
  </Kapi>;
}
/* Hesap: kayıt ol ya da giriş yap. Aynı e-posta + şifre her cihazda aynı kaydı açar. */
function Hesap({ bitti }) {
  const [kip, setKip] = useState(window.formaMac ? "giris" : "kayit"); /* Mac'e gelenin çoğunlukla hesabı vardır */ const [ep, setEp] = useState(""); const [sf, setSf] = useState(""); const [sf2, setSf2] = useState(""); const [hata, setHata] = useState(""); const [bekle, setBekle] = useState(false);
  const gecerli = ep.includes("@") && sf.length >= 6 && (kip === "giris" || sf === sf2);
  const gonderForm = async () => { if (!gecerli || bekle) return; setBekle(true); setHata("");
    try { const k = await hesapAnahtari(ep, sf); kodYaz(k); const t = await uzakT();
      if (kip === "kayit" && t > 0) { kodYaz(null); setHata("Bu e-postayla zaten bir hesap var. Giriş yap'ı seç."); setKip("giris"); }
      else if (kip === "giris" && !t) { kodYaz(null); setHata("Bu e-posta ve şifreyle hesap bulunamadı. Şifreni kontrol et ya da Kayıt ol'u seç."); }
      else { localStorage.setItem("forma:hesap", ep.trim().toLowerCase()); localStorage.removeItem("forma:senkronT");
        if (t > 0) { await cek(); bitti("uygulama"); } else { await gonder(true); bitti("devam"); } }
    } catch (e) { kodYaz(null); setHata(e.kod === 503 ? "Bulut deposu henüz bağlı değil (Vercel → Storage → Upstash Redis)." : "Bağlanılamadı. İnternetini kontrol edip yeniden dene."); }
    setBekle(false); };
  const sekme = (id, ad) => <button type="button" aria-pressed={kip === id} onClick={() => { setKip(id); setHata(""); }}>{ad}</button>;
  return <Kapi><form onSubmit={(e) => { e.preventDefault(); gonderForm(); }}>
    <h1>{kip === "kayit" ? "Hesap oluştur" : "Tekrar hoş geldin"}</h1>
    <p>Tablet, Mac, telefon: her cihazda aynı hesapla gir, çalışmaların ve ödüllerin kendiliğinden taşınsın.</p>
    <div className="sec">{sekme("giris", "Giriş yap")}{sekme("kayit", "Kayıt ol")}</div>
    <input type="email" value={ep} onChange={(e) => setEp(e.target.value)} placeholder="E-posta" aria-label="E-posta" autoComplete="email" />
    <input type="password" value={sf} onChange={(e) => setSf(e.target.value)} placeholder="Şifre (en az 6 karakter)" aria-label="Şifre" autoComplete={kip === "kayit" ? "new-password" : "current-password"} />
    {kip === "kayit" && <input type="password" value={sf2} onChange={(e) => setSf2(e.target.value)} placeholder="Şifre tekrar" aria-label="Şifre tekrar" autoComplete="new-password" />}
    {kip === "kayit" && sf2 && sf !== sf2 && <div className="hata" role="alert">Şifreler aynı değil.</div>}
    {hata && <div className="hata" role="alert">{hata}</div>}
    <button type="submit" className="dg ana" disabled={!gecerli || bekle}>{bekle ? "Bağlanıyor…" : kip === "kayit" ? "Kayıt ol" : "Giriş yap"}</button>
    {kip === "kayit" && <p className="kucuk">Şifre sıfırlama yok: şifreni bir yere not et.</p>}
    <button type="button" className="bag" onClick={() => { localStorage.setItem("forma:hesapAtla", "1"); bitti("devam"); }}>Hesapsız devam et</button>
  </form></Kapi>;
}
function Kok() {
  const [durum, setDurum] = useState("bak");
  const yukle = () => acilis().catch(() => {}).then(() => depo.get(KEY)).then((r) => { izle();
    /* kayıt yoksa ya da henüz hiç antrenman girilmemiş boş bir kayıtsa taşıma ekranı; ?tasi ile her zaman açılır */
    let dolu = false; try { const v = r && JSON.parse(r.value); dolu = !!(v && Object.keys(v.antrenman || {}).length); } catch (e) {}
    setDurum(dolu && !/[?&]tasi\b/.test(location.search) ? "uygulama" : "tasima"); });
  React.useEffect(() => { if (!kodAl() && !localStorage.getItem("forma:hesapAtla")) setDurum("hesap"); else yukle().catch(() => setDurum("uygulama")); }, []);
  if (durum === "bak") return null;
  if (durum === "hesap") return <Hesap bitti={(x) => (x === "uygulama" ? setDurum("uygulama") : yukle())} />;
  return <>{durum === "tasima" ? <Tasima bitti={() => setDurum("uygulama")} /> : <App />}<SenkronDugme /></>;
}
createRoot(document.getElementById("root")).render(<Kok />);
/* Mac uygulamasında dosyalar uygulamanın içinde gelir: servis çalışanı gerekmez */
if ("serviceWorker" in navigator && !window.formaMac && location.protocol === "https:") window.addEventListener("load", () => navigator.serviceWorker.register("./sw.js").catch(() => {}));
