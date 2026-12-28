/* v73.1 · Elle çalışma kaydı: zamanlayıcı açmadan, yapılmış çalışmayı yaz.
   Kayıt odak seanslarıyla aynı listeye (d.antrenman[tarih]) gider; ödül, seri ve uyku penceresi kuralları aynen işler. */
import React, { useEffect, useMemo, useState } from "react";

export const ELLE_CSS = `
.el-perde { position: fixed; inset: 0; z-index: 99980; background: linear-gradient(90deg, #05070b80, #05070be0 62%); display: grid; place-items: stretch end; animation: elSol .24s ease-out both; }
@keyframes elSol { from { opacity: 0; } }
.el-kutu { --el-koyu: #14171f; --el-soluk: #454b58; width: min(680px, 100%); box-sizing: border-box; height: 100%; overflow: auto; overscroll-behavior: contain; background: radial-gradient(120% 90% at 30% 0%, #fbf5e8, #efe5d0 62%, #dccfb4); color: #14171f; box-shadow: 0 0 90px #000c; padding: 30px 38px 40px; display: grid; gap: 22px; align-content: start;
  font-family: 'Atkinson Hyperlegible Next Variable','Atkinson Hyperlegible Next',system-ui,sans-serif; font-size: 19px; line-height: 1.45; animation: elGir .4s cubic-bezier(.2,.75,.2,1) both; }
@keyframes elGir { from { opacity: 0; transform: translateX(60px); } }
.el-bas { display: flex; justify-content: space-between; align-items: flex-start; gap: 18px; } .el-bas h2 { margin: 0; font: 740 36px/1.08 'Besley Variable',Georgia,serif; letter-spacing: -.014em; } .el-bas p { margin: 8px 0 0; color: #333945; font-size: 18.5px; max-width: 46ch; }
.el-x { border: 0; background: none; color: #14171f; min-width: 46px; min-height: 46px; padding: 0 12px; cursor: pointer; font: 650 22px/1 'Atkinson Hyperlegible Next Variable','Atkinson Hyperlegible Next',system-ui,sans-serif; box-shadow: inset 0 0 0 2px #14171f; flex: 0 0 auto; } .el-x:hover { background: #14171f; color: #fff; }
.el-etk { font-size: 18px; font-weight: 700; color: #14171f; margin-bottom: 9px; display: block; }
.el-cipler { display: flex; flex-wrap: wrap; gap: 8px; }
.el-cip { border: 0; cursor: pointer; min-height: 44px; padding: 0 15px; background: none; color: #14171f; font: inherit; font-weight: 620; font-size: 18px; box-shadow: inset 0 0 0 1.5px #14171f73; }
.el-cip:hover { background: #14171f14; } .el-cip[aria-pressed="true"] { background: #14171f; color: #fff; box-shadow: none; }
.el-izg { display: grid; gap: 18px; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); }
.el-girdi { width: 100%; box-sizing: border-box; min-height: 48px; padding: 8px 12px; border: 0; border-radius: 0; background: #fffaf0; color: #14171f; font: inherit; font-size: 19px; box-shadow: inset 0 0 0 1.5px #14171f8c; color-scheme: light; } .el-girdi:disabled { opacity: .55; }
.el-girdi:focus, .el-cip:focus-visible, .el-x:focus-visible, .el-kaydet:focus-visible, .el-adim:focus-visible, .el-sil:focus-visible { outline: 3px solid #b3202e; outline-offset: 2px; }
.el-sure { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; } .el-sure b { font: 740 46px/1 'Besley Variable',Georgia,serif; letter-spacing: -.02em; min-width: 190px; text-align: center; font-variant-numeric: tabular-nums; }
.el-adim { border: 0; cursor: pointer; width: 50px; height: 50px; background: none; color: #14171f; font: 700 26px/1 'Atkinson Hyperlegible Next Variable','Atkinson Hyperlegible Next',system-ui,sans-serif; box-shadow: inset 0 0 0 2px #14171f; } .el-adim:hover { background: #14171f; color: #fff; }
.el-not { font-size: 18px; color: #8f1723; font-weight: 600; display: flex; gap: 8px; align-items: flex-start; } .el-not.el-iyi { color: #1c6b39; }
.el-alt { display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; padding-top: 18px; border-top: 2px solid #14171f; }
.el-kaydet { border: 0; cursor: pointer; min-height: 56px; padding: 0 30px; background: #b3202e; color: #fff; font: inherit; font-weight: 720; font-size: 20px; } .el-kaydet:hover { background: #8f1723; } .el-kaydet:disabled { background: #14171f2e; color: #14171f; cursor: default; }
.el-liste { display: grid; } .el-satir { display: flex; align-items: center; gap: 14px; padding: 12px 0; border-bottom: 1px solid #14171f33; background: none; font-size: 18.5px; }
.el-satir span { flex: 1; min-width: 0; } .el-satir small { color: var(--el-soluk); font-size: 17px; } .el-sil { border: 0; background: none; color: #8f1723; cursor: pointer; font: inherit; font-weight: 700; min-height: 44px; padding: 0 8px; text-decoration: underline; text-underline-offset: 4px; }
.el-tost { position: fixed; left: 50%; bottom: 34px; transform: translateX(-50%); z-index: 99985; background: #0a0e15; color: #fff; font-family: 'Atkinson Hyperlegible Next Variable','Atkinson Hyperlegible Next',system-ui,sans-serif; font-size: 19px; font-weight: 650; padding: 15px 22px; box-shadow: inset 0 3px 0 #ffb24d, 0 18px 50px #000b; animation: elSol .25s both; display: flex; gap: 16px; align-items: center; }
.el-tost button { border: 0; background: none; color: #ffcd8a; font: inherit; font-weight: 700; cursor: pointer; text-decoration: underline; text-underline-offset: 4px; }
.el-dugme { display: inline-flex; align-items: center; gap: 8px; border: 0; cursor: pointer; min-height: 44px; padding: 0 16px; font: 680 17px/1.2 'Atkinson Hyperlegible Next Variable','Atkinson Hyperlegible Next',system-ui,sans-serif; background: #ffb24d; color: #14100a; white-space: nowrap; } .el-dugme:hover { background: #ffc677; }
.el-dar .el-kutu, .el-kutu { scrollbar-width: thin; scrollbar-color: #14171f66 transparent; } @media (max-width: 720px) { .el-kutu { padding: 22px 20px 34px; width: 100%; } .el-bas h2 { font-size: 30px; } }
@media (prefers-reduced-motion: reduce) { .el-perde, .el-kutu, .el-tost { animation: none; } }
`;

const z2 = (n) => String(n).padStart(2, "0");
const ymd = (d) => `${d.getFullYear()}-${z2(d.getMonth() + 1)}-${z2(d.getDate())}`;
const gunEkle = (t, n) => { const d = new Date(t + "T12:00:00"); d.setDate(d.getDate() + n); return ymd(d); };
const sureYazi = (dk) => (dk >= 60 ? `${Math.floor(dk / 60)} sa${dk % 60 ? ` ${dk % 60} dk` : ""}` : `${dk} dk`);
const TUR_SIRA = ["hucumHareketleri", "bitiricilik", "duranTop", "pasCalismasi", "savunmaSekli", "macProvasi", "kondisyonSeans"];
/* Seans türlerinin futbol adları yerine ne yaptığın: */
const TUR_AD = { hucumHareketleri: "Yeni konu", bitiricilik: "Soru çözümü", duranTop: "Ezber / kart", pasCalismasi: "Özet / anlatarak", savunmaSekli: "Hata analizi", macProvasi: "Süreli deneme", kondisyonSeans: "Uzun okuma" };

export function ElleSeans({ d, bugun, on, kaydet, kapat, yardim }) {
  const { SEANS_TUR, gecSaatMi, ritimAl, konuUygula, ses } = yardim;
  const dersler = (d.oyuncular || []).filter((p) => p && p.id && !p.emekli);
  const [pid, setPid] = useState((on && on.pid) || "");
  const [tarih, setTarih] = useState(bugun);
  const [dk, setDk] = useState(60);
  const simdi = new Date();
  const [bas, setBas] = useState(() => { const t = new Date(Date.now() - 60 * 60000); return `${z2(t.getHours())}:${z2(Math.floor(t.getMinutes() / 5) * 5)}`; });
  const [tur, setTur] = useState("bitiricilik");
  const [soru, setSoru] = useState(""); const [dogru, setDogru] = useState("");
  const [konu, setKonu] = useState("");
  const [tost, setTost] = useState(null);
  useEffect(() => { const f = (e) => { if (e.key === "Escape") kapat(); }; window.addEventListener("keydown", f); return () => window.removeEventListener("keydown", f); }, [kapat]);
  useEffect(() => { if (!tost) return; const t = setTimeout(() => setTost(null), 5000); return () => clearTimeout(t); }, [tost]);
  const saat = Number(bas.split(":")[0]);
  const uyku = (() => { try { return gecSaatMi(saat, ritimAl(d)); } catch (e) { return false; } })();
  const konular = useMemo(() => (d.konular || []).filter((k) => k && k.pid === pid).slice(0, 200), [d.konular, pid]);
  const gelecek = tarih === bugun && (() => { const [h, m] = bas.split(":").map(Number); return h * 60 + m > simdi.getHours() * 60 + simdi.getMinutes(); })();
  const soruN = Number(soru) || 0, dogruN = Math.min(Number(dogru) || 0, soruN);
  const gecerli = pid && dk > 0 && dk <= 600 && tarih && tarih <= bugun && /^\d{1,2}:\d{2}$/.test(bas) && !gelecek;
  const gunun = (d.antrenman || {})[tarih] || [];
  const ad = (id) => (dersler.find((p) => p.id === id) || {}).ad || id;
  const kaydetBas = () => {
    if (!gecerli) return;
    const [h, m] = bas.split(":").map(Number); const basTs = new Date(`${tarih}T${z2(h)}:${z2(m)}:00`).getTime();
    const s = { id: "el" + Date.now().toString(36), pid, dakika: Math.round(dk), soru: soruN, dogruluk: soruN ? Math.round((dogruN / soruN) * 100) : 0, tahmin: null,
      saat: h, zorluk: 2, tur, bas: basTs, ts: basTs + dk * 60000, elle: true, ...(konu ? { konuId: konu } : {}) };
    let y = { ...d, antrenman: { ...(d.antrenman || {}), [tarih]: [...((d.antrenman || {})[tarih] || []), s] } };
    if (konu && konuUygula) { try { y = konuUygula(y, konu, tarih); } catch (e) {} }
    kaydet(y); try { ses("odul"); } catch (e) {} try { navigator.vibrate && navigator.vibrate(15); } catch (e) {}
    setTost({ metin: `${ad(pid)} · ${sureYazi(dk)} kaydedildi`, id: s.id, tarih });
    setSoru(""); setDogru(""); setKonu("");
  };
  const sil = (id) => { kaydet({ ...d, antrenman: { ...d.antrenman, [tarih]: gunun.filter((x) => x.id !== id) } }); };
  const tarihSec = [[bugun, "Bugün"], [gunEkle(bugun, -1), "Dün"], [gunEkle(bugun, -2), "2 gün önce"]];
  return <>
    <div className="el-perde" onPointerDown={(e) => { if (e.target === e.currentTarget) kapat(); }}>
      <div className="el-kutu" role="dialog" aria-modal="true" aria-labelledby="el-baslik">
        <div className="el-bas"><div><h2 id="el-baslik">Çalıştığımı yaz</h2><p>Kitabın başında geçen süreyi gir. Uygulama açıkken çalışmışsın gibi aynı maça, aynı ödüle sayılır.</p></div><button type="button" className="el-x" onClick={kapat} aria-label="Kapat">Kapat</button></div>

        <div><span className="el-etk">Ders</span><div className="el-cipler" role="radiogroup" aria-label="Ders">{dersler.map((p) =>
          <button key={p.id} type="button" className="el-cip" role="radio" aria-pressed={pid === p.id} aria-checked={pid === p.id} onClick={() => { setPid(p.id); setKonu(""); }}>{p.ad}</button>)}</div></div>

        <div><span className="el-etk">Ne kadar çalıştın?</span>
          <div className="el-sure"><button type="button" className="el-adim" aria-label="5 dakika azalt" onClick={() => setDk((v) => Math.max(5, v - 5))}>−</button><b aria-live="polite">{sureYazi(dk)}</b><button type="button" className="el-adim" aria-label="5 dakika artır" onClick={() => setDk((v) => Math.min(600, v + 5))}>+</button></div>
          <div className="el-cipler" style={{ marginTop: 8 }}>{[25, 45, 60, 90, 120, 180].map((v) => <button key={v} type="button" className="el-cip" aria-pressed={dk === v} onClick={() => setDk(v)}>{sureYazi(v)}</button>)}</div></div>

        <div className="el-izg">
          <div><span className="el-etk">Hangi gün?</span><div className="el-cipler">{tarihSec.map(([t, a]) => <button key={t} type="button" className="el-cip" aria-pressed={tarih === t} onClick={() => setTarih(t)}>{a}</button>)}</div>
            <input type="date" className="el-girdi" style={{ marginTop: 6 }} value={tarih} max={bugun} min={gunEkle(bugun, -30)} aria-label="Tarih" onChange={(e) => e.target.value && setTarih(e.target.value)} /></div>
          <label><span className="el-etk">Saat kaçta başladın?</span><input type="time" className="el-girdi" value={bas} step="300" onChange={(e) => e.target.value && setBas(e.target.value)} /></label>
        </div>
        {uyku && <div className="el-not">Bu saat uyku pencerende. Çalışma kaydedilir ve dakikaların sayılır, ama ödül ve bonus vermez.</div>}
        {gelecek && <div className="el-not">Başlangıç saati henüz gelmedi; saati ya da günü düzelt.</div>}

        <div><span className="el-etk">Ne yaptın?</span><div className="el-cipler">{TUR_SIRA.filter((k) => SEANS_TUR[k]).map((k) => <button key={k} type="button" className="el-cip" aria-pressed={tur === k} onClick={() => setTur(k)}>{TUR_AD[k] || SEANS_TUR[k].ad}</button>)}</div></div>

        <div className="el-izg">
          <label><span className="el-etk">Kaç soru? (isteğe bağlı)</span><input type="number" inputMode="numeric" min="0" className="el-girdi" value={soru} onChange={(e) => setSoru(e.target.value)} /></label>
          <label><span className="el-etk">Kaçı doğru?</span><input type="number" inputMode="numeric" min="0" className="el-girdi" value={dogru} disabled={!soruN} onChange={(e) => setDogru(e.target.value)} /></label>
          {konular.length > 0 && <label style={{ gridColumn: "1 / -1" }}><span className="el-etk">Konu (isteğe bağlı)</span><select className="el-girdi" value={konu} onChange={(e) => setKonu(e.target.value)}><option value="">Seçme</option>{konular.map((k) => <option key={k.id} value={k.id}>{k.kod ? `${k.kod} · ` : ""}{k.ad || k.baslik || k.id}</option>)}</select></label>}
        </div>

        {gunun.length > 0 && <div><span className="el-etk">{tarih === bugun ? "Bugün" : tarih} kayıtlı ({sureYazi(gunun.reduce((s, x) => s + (Number(x.dakika) || 0), 0))})</span>
          <div className="el-liste">{gunun.slice().reverse().slice(0, 8).map((x) => <div key={x.id} className="el-satir"><span>{ad(x.pid)} <small>· {sureYazi(Number(x.dakika) || 0)}{x.saat != null ? ` · ${z2(x.saat)}:00` : ""}{x.elle ? " · elle" : ""}</small></span>
            {x.elle && <button type="button" className="el-sil" onClick={() => sil(x.id)}>Sil</button>}</div>)}</div></div>}

        <div className="el-alt"><span style={{ color: "#333945", fontSize: 18 }}>{pid ? `${ad(pid)} · ${sureYazi(dk)} · ${tarih === bugun ? "bugün" : tarih} ${bas}` : "Önce dersi seç"}</span>
          <button type="button" className="el-kaydet" disabled={!gecerli} onClick={kaydetBas}>Kaydet</button></div>
      </div>
    </div>
    {tost && <div className="el-tost" role="status">✓ {tost.metin}</div>}
  </>;
}
