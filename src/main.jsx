import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import { depoKur, depo } from "./storage.js";
import App from "./App.jsx";
import SenkronDugme from "./SenkronDugme.jsx";
import { E_CSS } from "./dunya/arayuz/stil.js";
import { kumasKur } from "./dunya/arayuz/kumas.js";
import { Kenar } from "./dunya/arayuz/parca.jsx";
import { Orgu, yaziBas } from "./dunya/arayuz/orgu.jsx";
import { azMi } from "./ib/hareket.js";
import { kancaKur, acilis, izle, kodAl, kodYaz, hesapAnahtari, uzakT, cek, gonder } from "./senkron.js";

const KEY = "forma:td:v3";
depoKur();
kancaKur();

/* KAPI · dünyaya girmeden önceki iki ekran (hesap, yedekten taşıma). Aynı yün, aynı keten: ilk bakışta terzihane. */
const KAPI_CSS = `
.kp { position: relative; min-height: 100vh; display: grid; place-items: safe center; gap: 0; padding: 26px 16px; background-color: #17233d; background-image: radial-gradient(80% 70% at 50% 34%, rgba(255,236,200,.10), transparent 60%), radial-gradient(120% 100% at 50% 40%, transparent 40%, rgba(3,6,16,.72)), var(--k-orgu); background-size: auto, auto, 44px 38px; overflow: hidden; }
.kp > .ic { display: grid; justify-items: center; gap: 24px; width: 100%; } .kp .lv { filter: drop-shadow(0 16px 22px rgba(0,0,0,.6)); max-width: 100%; } .kp .e-pano { width: min(500px, 100%); padding: 32px 34px 28px; display: grid; gap: 14px; } .kp .e-pano.gen { width: min(620px, 100%); }
.kp h1 { font-size: 31px !important; } .kp p { font-size: 17.5px; line-height: 1.5; } .kp .sec { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; } .kp .hata { padding: 10px 14px; background: #fff3ef; border-left: 5px solid #c81f34; color: #8a1023; font-weight: 650; } .kp .iyi { padding: 14px 16px; background: #eef7e8; border-left: 5px solid #1c7a45; display: grid; gap: 8px; } .kp form { display: contents; } .kp .e-d.ana { width: 100%; } .kp .alt { justify-self: center; }
.kp input[type=file] { position: absolute; width: 1px; height: 1px; opacity: 0; } .kp label.e-d:focus-within { outline: 3px solid #d7263d; outline-offset: 3px; }
@media (max-width: 480px) { .kp .e-pano { padding: 28px 24px 24px; } }`;
function Kapi({ children, gen }) {
  const az = azMi(); React.useMemo(() => { const k = kumasKur(); for (const a in k) document.documentElement.style.setProperty(a, k[a]); }, []);
  return <div className={"e kp" + (az ? " e-az" : "")}><style>{E_CSS + KAPI_CSS}</style><div className="ic">
    <div className="lv"><Orgu w={86} h={27} s={4.6} az={az} sure={1500} ad="FORMA" imza="kapi" ciz={(x, w, h) => { x.fillStyle = "#d5203a"; x.fillRect(0, 0, w, h); x.fillStyle = "#fff3d8"; for (let i = 0; i < w; i += 2) { x.fillRect(i, 1, 1, 1); x.fillRect(i, h - 2, 1, 1); } yaziBas(x, "FORMA", 21, w / 2, h / 2, "#fff3d8", { gen: 120, en: w - 10 }); }} /></div>
    <section className={"e-pano" + (gen ? " gen" : "")}><Kenar az={az} />{children}</section></div></div>;
}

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
  return <Kapi gen>
    <h1>Kaydını buraya taşı</h1>
    <p>Bu cihazda henüz kayıt yok. Başka bir yerde kullandıysan orada <b>Çekmece → Kulüp → Veri → Yedeği indir</b> ile aldığın dosyayı seç ya da metnini yapıştır: her şey kaldığı yerden devam eder.</p>
    <label className="e-d ana">Yedek dosyasını seç<input type="file" accept=".json,application/json,text/plain" onChange={dosya} /></label>
    <textarea className="e-alan" value={metin} onChange={(e) => setMetin(e.target.value)} rows={3} placeholder="Ya da yedek metnini buraya yapıştır" aria-label="Yedek metni" />
    {metin.trim() && !ozet && <button type="button" className="e-d" onClick={() => coz(metin)}>Metni çözümle</button>}
    {hata && <div className="hata" role="alert">{hata}</div>}
    {ozet && <div className="iyi"><b>Yedek bulundu{ozet.tarih ? `, ${ozet.tarih}` : ""}</b><span>{ozet.gun} günlük antrenman, {ozet.konu} konu</span><button type="button" className="e-d ana" onClick={yukle}>Kaydı yükle ve aç</button></div>}
    <button type="button" className="e-bag alt" onClick={bitti}>Yedeğim yok, sıfırdan başla</button>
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
  const sekme = (id, ad) => <button type="button" className={"e-d" + (kip === id ? " koyu" : "")} aria-pressed={kip === id} onClick={() => { setKip(id); setHata(""); }}>{ad}</button>;
  return <Kapi><form onSubmit={(e) => { e.preventDefault(); gonderForm(); }}>
    <h1>{kip === "kayit" ? "Hesap oluştur" : "Tekrar hoş geldin"}</h1>
    <p>Tablet, Mac, telefon: her cihazda aynı hesapla gir, çalışmaların ve ödüllerin kendiliğinden taşınsın.</p>
    <div className="sec">{sekme("giris", "Giriş yap")}{sekme("kayit", "Kayıt ol")}</div>
    <input className="e-alan" type="email" value={ep} onChange={(e) => setEp(e.target.value)} placeholder="E-posta" aria-label="E-posta" autoComplete="email" />
    <input className="e-alan" type="password" value={sf} onChange={(e) => setSf(e.target.value)} placeholder="Şifre (en az 6 karakter)" aria-label="Şifre" autoComplete={kip === "kayit" ? "new-password" : "current-password"} />
    {kip === "kayit" && <input className="e-alan" type="password" value={sf2} onChange={(e) => setSf2(e.target.value)} placeholder="Şifre tekrar" aria-label="Şifre tekrar" autoComplete="new-password" />}
    {kip === "kayit" && sf2 && sf !== sf2 && <div className="hata" role="alert">Şifreler aynı değil.</div>}
    {hata && <div className="hata" role="alert">{hata}</div>}
    <button type="submit" className="e-d ana" disabled={!gecerli || bekle}>{bekle ? "Bağlanıyor…" : kip === "kayit" ? "Kayıt ol" : "Giriş yap"}</button>
    {kip === "kayit" && <p className="iki kucuk">Şifre sıfırlama yok: şifreni bir yere not et.</p>}
    <button type="button" className="e-bag alt" onClick={() => { localStorage.setItem("forma:hesapAtla", "1"); bitti("devam"); }}>Hesapsız devam et</button>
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
