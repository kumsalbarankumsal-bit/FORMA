// FORMA · kendi çentiği. MacBook çentiğinin iki yanına ders ve kalan süre, üstüne gelince düğmeli panel, haber gelince açılan kart. Başka uygulama gerekmez.
// Pencere hep aynı yerde ve saydam durur, fareyi altındakine geçirir; imleç kendi alanına girince uyanır. Çentiğin ortası boş bırakılır: orası Sapphire gibi uygulamalarındır.
const { BrowserWindow, screen } = require("electron"), path = require("path");
const W = 600, B = 340, KANAT = 104;
/* çentikli ekranlar 16:10'dan uzundur; aradaki fark çentiğin boyudur (menü çubuğu gizliyken de doğru) */
function olc(e) { const b = e.bounds, cubuk = e.workArea.y - b.y, fark = Math.round(b.height - b.width / 1.6), var_ = e.internal !== false && b.width / b.height < 1.57 && fark >= 24; return { e, centik: var_, h: var_ ? Math.max(fark, cubuk > 60 ? 0 : cubuk) : 30, ara: var_ ? Math.round(b.width * 0.132) : 0 }; }
function yerSec() { const L = screen.getAllDisplays().map(olc); return L.find((q) => q.centik) || olc(screen.getPrimaryDisplay()); }

module.exports = function centikKur({ is, ayar }) {
  let w = null, g = null, durum = null, haber = null, sira = [], acik = false, sicak = false, boy = null, saat = 0, tz = 0, tk = 0, bitis = 0, gizT = 0;
  const canli = () => w && !w.isDestroyed(), gor = () => { const a = ayar(); return !!(a.centik && durum && (durum.odak || a.bos)); };
  function kur() {
    w = new BrowserWindow({ width: W, height: B, frame: false, transparent: true, hasShadow: false, resizable: false, movable: false, minimizable: false, maximizable: false, fullscreenable: false, skipTaskbar: true, focusable: false, acceptFirstMouse: true, enableLargerThanScreen: true, roundedCorners: false, show: false, ...(process.platform === "darwin" ? { type: "panel" } : {}),
      webPreferences: { preload: path.join(__dirname, "centik-kopru.js"), contextIsolation: true, sandbox: true, backgroundThrottling: false } });
    w.setAlwaysOnTop(true, "screen-saver", 2); try { w.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true, skipTransformProcessType: true }); } catch (e) {} w.setIgnoreMouseEvents(true, { forward: true });
    w.webContents.setWindowOpenHandler(() => ({ action: "deny" })); w.webContents.on("will-navigate", (e) => e.preventDefault()); w.webContents.on("did-finish-load", ciz); w.loadFile(path.join(__dirname, "centik.html"));
  }
  function yerles() { g = yerSec(); const b = g.e.bounds, r = { x: Math.round(b.x + (b.width - W) / 2), y: b.y, width: W, height: B }, o = w.getBounds(); if (o.x !== r.x || o.y !== r.y || o.width !== W || o.height !== B) w.setBounds(r); }
  function ciz() {
    const goster = gor() || !!haber; if (!goster && !canli()) return; if (!canli()) kur(); clearTimeout(gizT);
    if (!goster) { acik = false; if (!w.webContents.isLoading()) w.webContents.send("centik:durum", { kapan: 1 }); gizT = setTimeout(() => { if (canli() && !gor() && !haber) { w.hide(); clearInterval(saat); saat = 0; } }, 600); return; }
    if (w.webContents.isLoading()) return; yerles(); w.webContents.send("centik:durum", { h: g.h, ara: ayar().alt ? 0 : g.ara, ust: ayar().alt ? g.h + 2 : 0, kanat: KANAT, sade: !gor(), acik, haber, d: durum });
    if (!w.isVisible()) { w.showInactive(); yerles(); } if (!saat) saat = setInterval(imlec, 90);
  }
  /* imlecin yerine bakmak, saydam pencerede fare olayı beklemekten güvenilirdir */
  function imlec() {
    if (!canli() || !g) return; const p = screen.getCursorScreenPoint(), b = w.getBounds(), x = p.x - b.x - W / 2, y = p.y - b.y, ust = ayar().alt ? g.h + 2 : 0, ara = ayar().alt ? 0 : g.ara / 2; let ic;
    if ((acik || haber) && boy) ic = Math.abs(x) <= boy.w / 2 + 6 && y >= ust - 2 && y <= ust + boy.h + 8; else ic = gor() && y >= ust - 2 && y <= ust + g.h && Math.abs(x) >= ara && Math.abs(x) <= ara + KANAT;
    if (ic !== sicak) { sicak = ic; w.setIgnoreMouseEvents(!ic, { forward: true }); clearTimeout(tz); if (!haber) tz = setTimeout(() => { if (acik !== sicak) { acik = sicak; ciz(); } }, ic ? 170 : 380); }
    if (haber && !sicak && Date.now() > bitis) kapat(); else if (haber && sicak) bitis = Math.max(bitis, Date.now() + 2500);
  }
  function siradaki() { haber = sira.shift() || null; if (haber) { bitis = Date.now() + (haber.kalici ? 25000 : 9000); acik = false; } }
  function kapat() { haber = null; ciz(); clearTimeout(tk); tk = setTimeout(() => { if (!haber) { siradaki(); ciz(); } }, 700); }
  for (const o of ["display-added", "display-removed", "display-metrics-changed"]) screen.on(o, () => { if (canli() && w.isVisible()) ciz(); });
  return {
    durum(d) { /* ders başladı: çalışmaya çağıran kartların işi bitti */ if (d && d.odak && !(durum && durum.odak)) { const k = (h) => /^forma-(etut|odak|mola|oyun)/.test(h.etiket); sira = sira.filter(k); if (haber && !k(haber)) haber = null; } durum = d; ciz(); }, yenile: ciz,
    haber(q) { if (!ayar().haber) return; const h = { id: String(q.id || ""), baslik: String(q.baslik || "").slice(0, 120), govde: String(q.govde || "").slice(0, 260), kalici: !!q.kalici, etiket: String(q.etiket || ""), ac: q.ac !== false };
      if (haber && haber.etiket && haber.etiket === h.etiket) { haber = h; bitis = Date.now() + (h.kalici ? 25000 : 9000); } else { sira = sira.filter((x) => !x.etiket || x.etiket !== h.etiket).slice(-4); sira.push(h); if (!haber) siradaki(); } ciz(); },
    gelen(ad, v) { if (ad === "boy") { if (v && v.w > 0 && v.h > 0) boy = { w: Math.min(W, v.w), h: Math.min(B, v.h) }; return; } const h = haber; if (ad === "haberAc" || /^haber(Kapat|Ders|Oyun|Uzat)$/.test(ad)) { kapat(); if (h && ad !== "haberKapat") is(ad, h); return; } if (ad === "ac" || ad === "kur" || ad === "oyunKur") { acik = false; ciz(); } is(ad); },
    bak: () => ({ acik, haber, sira: sira.length, gorunur: !!(canli() && w.isVisible()), g: g && { h: g.h, ara: g.ara, centik: g.centik }, boy }),
  };
};
module.exports.olc = olc;
