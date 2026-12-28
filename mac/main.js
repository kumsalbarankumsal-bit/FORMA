// FORMA · Mac uygulaması. Ekranlar, sesler ve yazı tipleri uygulamanın içinde gelir (site/ klasörü): internetsiz açılır, beklemez.
// Sayfa yine sitenin adresiyle açılır; böylece bu Mac'teki eski kayıt, hesap ve bulut eşitlemesi olduğu gibi sürer. Yalnız /api/ ve başka adresler ağa çıkar.
// Pencere kapanınca arka planda çalışır: bildirimler, menü çubuğu sayacı ve Dock göstergeleri sürer. Cmd+Q tamamen kapatır.
const { app, BrowserWindow, shell, Menu, Tray, nativeImage, nativeTheme, ipcMain, powerMonitor, session, screen } = require("electron");
const path = require("path"), fs = require("fs"), { execFile } = require("child_process");
const ADRES = "https://forma-beta-tawny.vercel.app/", EV = new URL(ADRES).host, SITE = path.join(__dirname, "site"), BOLUM = "persist:forma", SURUM = require("./package.json").version;
app.setName("FORMA"); nativeTheme.themeSource = "dark"; app.commandLine.appendSwitch("autoplay-policy", "no-user-gesture-required");
const TUR = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json", ".webmanifest": "application/manifest+json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".woff2": "font/woff2", ".ico": "image/x-icon", ".wasm": "application/wasm", ".mp4": "video/mp4", ".mp3": "audio/mpeg", ".m4a": "audio/mp4" };

/* site/ içindeki dosyayı verir; bulunmayan sayfa adresi index.html'e düşer, eksik dosya 404 olur. Görüntü ve ses için parça isteği (Range) karşılanır: sarma ve döngü onsuz çalışmaz */
function dosyaVer(url, istek) {
  let y = decodeURIComponent(url.pathname); if (y.endsWith("/")) y += "index.html"; let f = path.normalize(path.join(SITE, y)); if (f !== SITE && !f.startsWith(SITE + path.sep)) return new Response("", { status: 403 });
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { if (path.extname(f)) return new Response("", { status: 404 }); f = path.join(SITE, "index.html"); }
  const bas = { "content-type": TUR[path.extname(f).toLowerCase()] || "application/octet-stream", "cache-control": "no-store", "accept-ranges": "bytes" }, boy = fs.statSync(f).size;
  const r = /^bytes=(\d*)-(\d*)$/.exec((istek && istek.headers.get("range")) || ""); if (r && (r[1] || r[2])) {
    const a = r[1] ? Number(r[1]) : Math.max(0, boy - Number(r[2])), b = r[1] && r[2] ? Math.min(boy - 1, Number(r[2])) : boy - 1; if (a >= boy || a > b) return new Response("", { status: 416, headers: { "content-range": `bytes */${boy}` } });
    const fd = fs.openSync(f, "r"), t = Buffer.alloc(b - a + 1); try { fs.readSync(fd, t, 0, t.length, a); } finally { fs.closeSync(fd); } return new Response(t, { status: 206, headers: { ...bas, "content-range": `bytes ${a}-${b}/${boy}`, "content-length": String(t.length) } });
  }
  return new Response(fs.readFileSync(f), { headers: { ...bas, "content-length": String(boy) } });
}
async function siteKur() {
  const s = session.fromPartition(BOLUM);
  s.protocol.handle("https", async (istek) => {
    const u = new URL(istek.url); if (u.host === EV && !u.pathname.startsWith("/api/")) return dosyaVer(u, istek);
    try { return await s.fetch(istek, { bypassCustomProtocolHandlers: true }); } catch (e) { return new Response(JSON.stringify({ hata: "ag" }), { status: 503, headers: { "content-type": "application/json" } }); }
  });
  /* eski sarmalayıcının servis çalışanı eski sürümü önbellekten vermesin; kayıtlar (IndexedDB) yerinde kalır */
  try { await s.clearStorageData({ origin: ADRES.slice(0, -1), storages: ["serviceworkers"] }); } catch (e) {}
}
/* pencere yeri ve boyu hatırlanır */
const YER = () => path.join(app.getPath("userData"), "pencere.json");
function yerOku() { const a = screen.getPrimaryDisplay().workArea; const o = { width: Math.min(1560, Math.round(a.width * 0.94)), height: Math.min(1040, Math.round(a.height * 0.95)) }; try { const q = JSON.parse(fs.readFileSync(YER(), "utf8")); const b = screen.getDisplayMatching(q.b).workArea; if (q.b.x < b.x + b.width - 80 && q.b.x + q.b.width > b.x + 80 && q.b.y >= b.y - 10 && q.b.y < b.y + b.height - 80) return { ...q.b, tam: q.tam }; } catch (e) {} return o; }
let yaz = 0; const yerYaz = () => { clearTimeout(yaz); yaz = setTimeout(() => { if (!pen || pen.isDestroyed() || pen.isMinimized()) return; try { fs.writeFileSync(YER(), JSON.stringify({ b: pen.getNormalBounds(), tam: pen.isFullScreen() })); } catch (e) {} }, 500); };
let pen = null, tepsi = null, cikiyor = false, durum = { odak: null, rozet: "", bilgi: [], mac: null }, sonMenu = "";

const gonder = (h) => { if (pen && !pen.isDestroyed()) pen.webContents.send("forma:eylem", h); };
const goster = () => { if (!pen || pen.isDestroyed()) return ac(); if (pen.isMinimized()) pen.restore(); pen.show(); pen.focus(); app.focus({ steal: true }); };
const git = (h) => () => { goster(); gonder(h); };

function ac() {
  const y = yerOku(); pen = new BrowserWindow({ ...y, tam: undefined, minWidth: 420, minHeight: 520, title: "FORMA", backgroundColor: "#0a1220", show: !app.getLoginItemSettings().wasOpenedAsHidden,
    webPreferences: { preload: path.join(__dirname, "preload.js"), partition: BOLUM, contextIsolation: true, sandbox: true, backgroundThrottling: false } });
  if (y.tam) pen.setFullScreen(true); pen.loadURL(ADRES); pen.on("page-title-updated", (e) => e.preventDefault()); for (const o of ["resize", "move", "enter-full-screen", "leave-full-screen"]) pen.on(o, yerYaz);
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

/* haftanın skoru: pencere kapalıyken de menü çubuğunda durur. Son hâli saklanır, Mac açılır açılmaz görünsün diye */
const SKOR = () => path.join(app.getPath("userData"), "skor.json"); let sonSkor = "";
const skorOku = () => { try { const m = JSON.parse(fs.readFileSync(SKOR(), "utf8")); return m && typeof m.metin === "string" ? m : null; } catch (e) { return null; } };
const skorYaz = (m) => { const j = JSON.stringify(m || null); if (j === sonSkor) return; sonSkor = j; try { fs.writeFileSync(SKOR(), j); } catch (e) {} };

/* menü çubuğu simgesi: şablon görüntü, açık ve koyu menü çubuğuna kendiliğinden uyar */
function tepsiKur() {
  const img = nativeImage.createFromPath(path.join(__dirname, "trayTemplate.png")); img.setTemplateImage(true); if (!durum.mac) durum.mac = skorOku();
  tepsi = new Tray(img); tepsi.setToolTip("FORMA"); tepsiGuncelle(true);
}
function menuSablon() {
  const o = durum.odak; const m = []; if (durum.mac && durum.mac.satir) m.push({ label: durum.mac.satir, click: git({ mac: 1 }) });
  for (const b of durum.bilgi || []) m.push({ label: b, enabled: false });
  if (o) {
    m.push({ type: "separator" }, { label: `${o.durakli ? "Duraklatıldı" : "Odakta"} · ${o.ders}`, enabled: false });
    m.push({ label: o.durakli ? "Sürdür" : "Duraklat", click: () => gonder({ duraklat: 1 }) }, { label: "Odak ekranını aç", click: git({ odak: 1 }) });
  } else m.push({ type: "separator" }, { label: "Odak başlat…", click: git({ odak: 1 }) });
  m.push({ label: "Çalıştığımı yaz…", click: git({ elle: 1 }) }, { type: "separator" },
    { label: "Masana otur", click: git({ s: "ana" }) }, { label: "Zirve salonu", click: git({ s: "dokuma" }) }, { label: "IB panosu", click: git({ ib: "kokpit" }) }, { label: "Sandıklar", click: git({ s: "sandik" }) },
    { type: "separator" }, { label: "Bildirim ayarları…", click: git({ zil: 1 }) }, { label: "Çözünürlük ve görüntü…", click: git({ coz: 1 }) },
    { label: "Girişte aç", type: "checkbox", checked: app.getLoginItemSettings().openAtLogin, click: (x) => app.setLoginItemSettings({ openAtLogin: x.checked, openAsHidden: true }) },
    { type: "separator" }, { label: "FORMA'dan çık", click: () => { cikiyor = true; app.quit(); } });
  return m;
}
function tepsiGuncelle(zorla) {
  if (!tepsi) return; const o = durum.odak;
  tepsi.setTitle(o && o.metin ? ` ${o.metin}` : durum.mac && durum.mac.metin ? ` ${durum.mac.metin}` : "", { fontType: "monospacedDigit" });
  const imza = JSON.stringify([durum.bilgi, durum.mac && durum.mac.satir, o ? [o.durakli, o.ders] : null, app.getLoginItemSettings().openAtLogin]);
  if (zorla || imza !== sonMenu) { sonMenu = imza; const menu = Menu.buildFromTemplate(menuSablon()); tepsi.setContextMenu(menu); if (app.dock) app.dock.setMenu(Menu.buildFromTemplate(menuSablon().filter((x) => x.label !== "FORMA'dan çık"))); }
}
ipcMain.on("forma:durum", (_e, p) => {
  durum = p && typeof p === "object" ? p : durum; skorYaz(durum.mac); tepsiGuncelle(false);
  try { if (app.dock) app.dock.setBadge(durum.rozet ? String(durum.rozet).slice(0, 3) : ""); } catch (e) {}
  try { if (pen && !pen.isDestroyed()) pen.setProgressBar(durum.odak && durum.odak.oran >= 0 ? Math.max(0.01, durum.odak.oran) : -1); } catch (e) {}
});
ipcMain.on("forma:goster", goster);
/* haftanın afişi: Resimler/FORMA klasörüne yazılır, istenirse masaüstü resmi olur. macOS ilk seferinde izin sorar; izin yoksa dosya Finder'da gösterilir */
ipcMain.handle("forma:duvar", async (_e, veri, ad) => {
  const b = Buffer.from(veri || []); if (b.length < 100 || b.length > 6e7 || b.readUInt32BE(0) !== 0x89504e47) return { tamam: false };
  const k = path.join(app.getPath("pictures"), "FORMA"), f = path.join(k, String(ad || "afis").toLowerCase().replace(/[^a-z0-9-]+/g, "-").slice(0, 60) + ".png"); fs.mkdirSync(k, { recursive: true }); fs.writeFileSync(f, b);
  const oldu = process.platform === "darwin" && await new Promise((r) => execFile("/usr/bin/osascript", ["-e", `tell application "System Events" to tell every desktop to set picture to (POSIX file "${f}")`], { timeout: 60000 }, (h) => r(!h)));
  if (!oldu) shell.showItemInFolder(f); return { tamam: oldu, dosya: true };
});

function uygulamaMenusu() {
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: "FORMA", submenu: [{ role: "about", label: "FORMA Hakkında" }, { type: "separator" },
      { label: "Bildirim ayarları…", accelerator: "CmdOrCtrl+,", click: git({ zil: 1 }) }, { label: "Çalıştığımı yaz…", accelerator: "CmdOrCtrl+N", click: git({ elle: 1 }) },
      { type: "separator" }, { role: "hide", label: "FORMA'yı Gizle" }, { role: "hideOthers", label: "Diğerlerini Gizle" }, { type: "separator" }, { label: "FORMA'dan Çık", accelerator: "CmdOrCtrl+Q", click: () => { cikiyor = true; app.quit(); } }] },
    { label: "Düzen", submenu: [{ role: "undo", label: "Geri Al" }, { role: "redo", label: "Yinele" }, { type: "separator" }, { role: "cut", label: "Kes" }, { role: "copy", label: "Kopyala" }, { role: "paste", label: "Yapıştır" }, { role: "selectAll", label: "Tümünü Seç" }] },
    { label: "Görünüm", submenu: [
      { label: "Büyüt", accelerator: "CmdOrCtrl+=", click: () => gonder({ olcek: "+" }) }, { label: "Büyüt", accelerator: "CmdOrCtrl+Plus", visible: false, acceleratorWorksWhenHidden: true, click: () => gonder({ olcek: "+" }) },
      { label: "Küçült", accelerator: "CmdOrCtrl+-", click: () => gonder({ olcek: "-" }) }, { label: "Gerçek boyut (%100)", accelerator: "CmdOrCtrl+0", click: () => gonder({ olcek: "0" }) },
      { label: "Büyütme", submenu: [0.85, 1, 1.25, 1.5, 2, 2.5, 3].map((v) => ({ label: `%${Math.round(v * 100)}`, click: () => gonder({ olcek: String(v) }) })) },
      { label: "Çözünürlük ve görüntü…", click: git({ coz: 1 }) }, { type: "separator" },
      { label: "Mod değiştir (FORMA / IB)", accelerator: "CmdOrCtrl+Shift+M", click: git({ mod: 1 }) }, { type: "separator" },
      { role: "reload", label: "Yenile" }, { role: "forceReload", label: "Zorla Yenile" }, { type: "separator" }, { role: "togglefullscreen", label: "Tam Ekran" }] },
    { label: "Git", submenu: [["Masa", "ana", "CmdOrCtrl+Shift+A"], ["Çalışma kaydı", "kayitmasa"], ["Hafta planı", "plan", "CmdOrCtrl+Shift+P"], ["Dünya", "kure"], ["Soyunma odası", "oyuncular"], ["Kupa", "kupa"], ["Zirve salonu", "dokuma"], ["Final gecesi", "simulator"], ["Haftanın şehri", "bavul"], ["Haberler", "manset"], ["Konular", "yunraf"], ["Kupa koridoru", "vitrinoda"], ["Ekin", "natemasa"], ["Kulüp dolabı", "kulupoda"]].map(([label, s, accelerator]) => ({ label, accelerator, click: git({ s }) })) },
    { label: "Pencere", submenu: [{ role: "minimize", label: "Simge Durumuna Küçült" }, { label: "FORMA'yı Göster", accelerator: "CmdOrCtrl+1", click: goster }, { role: "close", label: "Pencereyi Kapat" }] },
  ]));
}

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on("second-instance", goster);
  app.whenReady().then(async () => {
    await siteKur();
    app.setAboutPanelOptions({ applicationName: "FORMA", applicationVersion: SURUM, version: "Deplasman", copyright: "Baranca" });
    uygulamaMenusu(); ac(); tepsiKur();
    powerMonitor.on("resume", () => gonder({ tip: "uyandi" })); powerMonitor.on("unlock-screen", () => gonder({ tip: "uyandi" }));
  });
  app.on("activate", goster);
  app.on("before-quit", () => { cikiyor = true; });
}
