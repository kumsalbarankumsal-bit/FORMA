// FORMA · Mac uygulaması (v74). Vercel'deki uygulamayı kendi penceresinde açar.
// Pencere kapanınca arka planda çalışır: bildirimler, menü çubuğu sayacı ve Dock göstergeleri sürer. Cmd+Q tamamen kapatır.
const { app, BrowserWindow, shell, Menu, Tray, nativeImage, ipcMain, powerMonitor } = require("electron");
const path = require("path");
const ADRES = "https://forma-beta-tawny.vercel.app/";
app.setName("FORMA");
let pen = null, tepsi = null, cikiyor = false, durum = { odak: null, rozet: "", bilgi: [] }, sonMenu = "";

const gonder = (h) => { if (pen && !pen.isDestroyed()) pen.webContents.send("forma:eylem", h); };
const goster = () => { if (!pen || pen.isDestroyed()) return ac(); if (pen.isMinimized()) pen.restore(); pen.show(); pen.focus(); app.focus({ steal: true }); };
const git = (h) => () => { goster(); gonder(h); };

function ac() {
  pen = new BrowserWindow({ width: 1360, height: 860, minWidth: 420, minHeight: 560, title: "FORMA", backgroundColor: "#06142E", titleBarStyle: "hiddenInset", show: !app.getLoginItemSettings().wasOpenedAsHidden,
    webPreferences: { preload: path.join(__dirname, "preload.js"), partition: "persist:forma", contextIsolation: true, sandbox: true, backgroundThrottling: false } });
  pen.loadURL(ADRES);
  const izin = ["notifications", "clipboard-sanitized-write", "fullscreen"];
  pen.webContents.session.setPermissionRequestHandler((_w, p, cb) => cb(izin.includes(p)));
  pen.webContents.session.setPermissionCheckHandler((_w, p) => izin.includes(p));
  pen.webContents.setWindowOpenHandler(({ url }) => { if (!url.startsWith(ADRES)) shell.openExternal(url); return { action: "deny" }; });
  pen.webContents.on("will-navigate", (e, url) => { if (!url.startsWith(ADRES)) { e.preventDefault(); shell.openExternal(url); } });
  pen.webContents.on("did-fail-load", (_e, kod) => { if (kod !== -3) setTimeout(() => pen && !pen.isDestroyed() && pen.loadURL(ADRES), 5000); });
  /* yakınlaştırmayı uygulamanın kendi çözünürlük ayarı yönetir: tarayıcı yakınlaştırması kapalı */
  pen.webContents.on("did-finish-load", () => { pen.webContents.setZoomFactor(1); pen.webContents.setVisualZoomLevelLimits(1, 1); });
  pen.on("close", (e) => { if (!cikiyor) { e.preventDefault(); pen.hide(); } });
}

/* menü çubuğu simgesi: şablon görüntü, açık ve koyu menü çubuğuna kendiliğinden uyar */
function tepsiKur() {
  const img = nativeImage.createFromPath(path.join(__dirname, "trayTemplate.png")); img.setTemplateImage(true);
  tepsi = new Tray(img); tepsi.setToolTip("FORMA"); tepsiGuncelle(true);
}
function menuSablon() {
  const o = durum.odak; const m = [];
  for (const b of durum.bilgi || []) m.push({ label: b, enabled: false });
  if (o) {
    m.push({ type: "separator" }, { label: `${o.durakli ? "Duraklatıldı" : "Odakta"} · ${o.ders}`, enabled: false });
    m.push({ label: o.durakli ? "Sürdür" : "Duraklat", click: () => gonder({ duraklat: 1 }) }, { label: "Odak ekranını aç", click: git({ odak: 1 }) });
  } else m.push({ type: "separator" }, { label: "Odak başlat…", click: git({ odak: 1 }) });
  m.push({ label: "Çalıştığımı yaz…", click: git({ elle: 1 }) }, { type: "separator" },
    { label: "FORMA'yı aç", click: goster }, { label: "IB panosu", click: git({ ib: "kokpit" }) }, { label: "Sandıklar", click: git({ s: "sandik" }) },
    { type: "separator" }, { label: "Bildirim ayarları…", click: git({ zil: 1 }) }, { label: "Çözünürlük ve görüntü…", click: git({ coz: 1 }) },
    { label: "Girişte aç", type: "checkbox", checked: app.getLoginItemSettings().openAtLogin, click: (x) => app.setLoginItemSettings({ openAtLogin: x.checked, openAsHidden: true }) },
    { type: "separator" }, { label: "FORMA'dan çık", click: () => { cikiyor = true; app.quit(); } });
  return m;
}
function tepsiGuncelle(zorla) {
  if (!tepsi) return; const o = durum.odak;
  tepsi.setTitle(o && o.metin ? ` ${o.metin}` : "", { fontType: "monospacedDigit" });
  const imza = JSON.stringify([durum.bilgi, o ? [o.durakli, o.ders] : null, app.getLoginItemSettings().openAtLogin]);
  if (zorla || imza !== sonMenu) { sonMenu = imza; const menu = Menu.buildFromTemplate(menuSablon()); tepsi.setContextMenu(menu); if (app.dock) app.dock.setMenu(Menu.buildFromTemplate(menuSablon().filter((x) => x.label !== "FORMA'dan çık"))); }
}
ipcMain.on("forma:durum", (_e, p) => {
  durum = p && typeof p === "object" ? p : durum; tepsiGuncelle(false);
  try { if (app.dock) app.dock.setBadge(durum.rozet ? String(durum.rozet).slice(0, 3) : ""); } catch (e) {}
  try { if (pen && !pen.isDestroyed()) pen.setProgressBar(durum.odak && durum.odak.oran >= 0 ? Math.max(0.01, durum.odak.oran) : -1); } catch (e) {}
});
ipcMain.on("forma:goster", goster);

function uygulamaMenusu() {
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: "FORMA", submenu: [{ role: "about", label: "FORMA Hakkında" }, { type: "separator" },
      { label: "Bildirim ayarları…", accelerator: "CmdOrCtrl+,", click: git({ zil: 1 }) }, { label: "Çalıştığımı yaz…", accelerator: "CmdOrCtrl+N", click: git({ elle: 1 }) },
      { type: "separator" }, { role: "hide", label: "FORMA'yı Gizle" }, { role: "hideOthers", label: "Diğerlerini Gizle" }, { type: "separator" }, { label: "FORMA'dan Çık", accelerator: "CmdOrCtrl+Q", click: () => { cikiyor = true; app.quit(); } }] },
    { label: "Düzen", submenu: [{ role: "undo", label: "Geri Al" }, { role: "redo", label: "Yinele" }, { type: "separator" }, { role: "cut", label: "Kes" }, { role: "copy", label: "Kopyala" }, { role: "paste", label: "Yapıştır" }, { role: "selectAll", label: "Tümünü Seç" }] },
    { label: "Görünüm", submenu: [
      { label: "Büyüt", accelerator: "CmdOrCtrl+=", click: () => gonder({ olcek: "+" }) }, { label: "Büyüt", accelerator: "CmdOrCtrl+Plus", visible: false, acceleratorWorksWhenHidden: true, click: () => gonder({ olcek: "+" }) },
      { label: "Küçült", accelerator: "CmdOrCtrl+-", click: () => gonder({ olcek: "-" }) }, { label: "Gerçek boyut (%100)", accelerator: "CmdOrCtrl+0", click: () => gonder({ olcek: "0" }) },
      { label: "Çözünürlük ve görüntü…", click: git({ coz: 1 }) }, { type: "separator" },
      { label: "Mod değiştir (FORMA / IB)", accelerator: "CmdOrCtrl+Shift+M", click: git({ mod: 1 }) }, { type: "separator" },
      { role: "reload", label: "Yenile" }, { role: "forceReload", label: "Zorla Yenile" }, { type: "separator" }, { role: "togglefullscreen", label: "Tam Ekran" }] },
    { label: "Pencere", submenu: [{ role: "minimize", label: "Simge Durumuna Küçült" }, { label: "FORMA'yı Göster", accelerator: "CmdOrCtrl+1", click: goster }, { role: "close", label: "Pencereyi Kapat" }] },
  ]));
}

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on("second-instance", goster);
  app.whenReady().then(() => {
    app.setAboutPanelOptions({ applicationName: "FORMA", applicationVersion: "74", copyright: "Baran Şimşek" });
    uygulamaMenusu(); ac(); tepsiKur();
    powerMonitor.on("resume", () => gonder({ tip: "uyandi" })); powerMonitor.on("unlock-screen", () => gonder({ tip: "uyandi" }));
  });
  app.on("activate", goster);
  app.on("before-quit", () => { cikiyor = true; });
}
