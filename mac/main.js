// FORMA · Mac uygulaması. Ekranlar, sesler ve yazı tipleri uygulamanın içinde gelir (site/ klasörü): internetsiz açılır, beklemez.
// Sayfa yine sitenin adresiyle açılır; böylece bu Mac'teki eski kayıt, hesap ve bulut eşitlemesi olduğu gibi sürer. Yalnız /api/ ve başka adresler ağa çıkar.
// Pencere kapanınca arka planda çalışır: bildirimler, menü çubuğu sayacı ve Dock göstergeleri sürer. Cmd+Q pencereyi ve Dock simgesini kapatır, haberler sürer (ayar "arka"); tam çıkış menü çubuğunda.
const { app, BrowserWindow, shell, Menu, Tray, nativeImage, nativeTheme, ipcMain, powerMonitor, powerSaveBlocker, session, screen } = require("electron");
const path = require("path"), fs = require("fs"), { execFile } = require("child_process");
const ADRES = "https://forma-beta-tawny.vercel.app/", EV = new URL(ADRES).host, SITE = path.join(__dirname, "site"), BOLUM = "persist:forma", SURUM = require("./package.json").version;
app.setName("FORMA"); nativeTheme.themeSource = "dark"; app.commandLine.appendSwitch("autoplay-policy", "no-user-gesture-required"); app.commandLine.appendSwitch("disable-features", "IntensiveWakeUpThrottling"); /* gizli pencerede saat dakikada bire düşmesin */
const ARKA = process.argv.includes("--arka"), bas0 = Date.now(); if (ARKA && app.dock) app.dock.hide();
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
let pen = null, tepsi = null, cikiyor = false, durum = { odak: null, rozet: "", bilgi: [], mac: null }, sonMenu = "", hazir = false; const sira = [];

const gonder = (h) => { if (pen && !pen.isDestroyed()) pen.webContents.send("forma:eylem", h); };
const goster = () => { if (!pen || pen.isDestroyed()) return ac(); if (app.dock) app.dock.show(); if (pen.isMinimized()) pen.restore(); pen.show(); pen.webContents.setBackgroundThrottling(false); pen.webContents.send("forma:gizli", false); pen.focus(); app.focus({ steal: true }); };
/* pencere gizlenince çizim durur (pil), saat ve bildirimler sürer */
const gizle = () => { if (!pen || pen.isDestroyed()) return; pen.webContents.setBackgroundThrottling(true); pen.webContents.send("forma:gizli", true); if (pen.isFullScreen()) { pen.once("leave-full-screen", () => pen.hide()); pen.setFullScreen(false); } else pen.hide(); };
const bugun = () => { const x = new Date(); return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`; }, SUS = () => path.join(app.getPath("userData"), "sustur");
const tamCik = () => { try { fs.writeFileSync(SUS(), bugun()); } catch (e) {} cikiyor = true; app.quit(); };
function arkaya() { if (!ayar.arka) { cikiyor = true; app.quit(); return; } gizle(); if (app.dock) app.dock.hide(); if (!ayar.anlatti) { ayar.anlatti = true; ayarKaydet(); centik && centik.haber({ id: "arka", baslik: "FORMA arkada sürüyor", govde: "Haberler gelmeye devam eder. Tamamen çıkmak istersen menü çubuğundaki FORMA simgesinden.", ac: false, kalici: true }); } }
const git = (h) => () => { goster(); gonder(h); }; const sessizce = (h) => () => gonder(h);
/* forma:// adresleri: Kestirmeler, Sapphire'in çentik düğmeleri, Raycast. Uygulama yeni açılıyorsa sayfa hazır olana kadar bekler */
const adres = (u) => { if (!/^forma:/i.test(String(u))) return; const h = { adres: String(u).slice(0, 300) }; if (hazir) gonder(h); else sira.push(h); };
app.on("open-url", (e, u) => { e.preventDefault(); adres(u); });

function ac() {
  const y = yerOku(); pen = new BrowserWindow({ ...y, tam: undefined, minWidth: 420, minHeight: 520, title: "FORMA", backgroundColor: "#0a1220", show: !ARKA && !app.getLoginItemSettings().wasOpenedAsHidden,
    webPreferences: { preload: path.join(__dirname, "preload.js"), partition: BOLUM, contextIsolation: true, sandbox: true, backgroundThrottling: ARKA } });
  if (y.tam && !ARKA) pen.setFullScreen(true); pen.loadURL(ADRES); pen.on("page-title-updated", (e) => e.preventDefault()); for (const o of ["resize", "move", "enter-full-screen", "leave-full-screen"]) pen.on(o, yerYaz);
  const izin = ["notifications", "clipboard-sanitized-write", "fullscreen"];
  pen.webContents.session.setPermissionRequestHandler((_w, p, cb) => cb(izin.includes(p)));
  pen.webContents.session.setPermissionCheckHandler((_w, p) => izin.includes(p));
  pen.webContents.setWindowOpenHandler(({ url }) => { if (!url.startsWith(ADRES)) shell.openExternal(url); return { action: "deny" }; });
  pen.webContents.on("will-navigate", (e, url) => { if (!url.startsWith(ADRES)) { e.preventDefault(); shell.openExternal(url); } });
  pen.webContents.on("did-start-navigation", (_e, _u, yerinde, ana) => { if (ana && !yerinde) hazir = false; });
  pen.webContents.on("did-fail-load", (_e, kod) => { if (kod !== -3) setTimeout(() => pen && !pen.isDestroyed() && pen.loadURL(ADRES), 5000); });
  /* yakınlaştırmayı uygulamanın kendi çözünürlük ayarı yönetir: tarayıcı yakınlaştırması kapalı */
  pen.webContents.on("did-finish-load", () => { pen.webContents.send("forma:gizli", !pen.isVisible()); pen.webContents.setZoomFactor(1); pen.webContents.setVisualZoomLevelLimits(1, 1); });
  pen.on("close", (e) => { if (!cikiyor) { e.preventDefault(); gizle(); } });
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
  if (o && o.etut) {
    const ders = o.faz === "ders"; m.push({ type: "separator" }, { label: ders ? `Ders: ${o.ders}${o.bit ? `, mola ${o.bit}` : ""}` : `${o.ders}${o.bit ? `, bitiş ${o.bit}` : ""}`, enabled: false }); if (o.sonra) m.push({ label: `Sonra: ${o.sonra}`, enabled: false });
    if (o.faz !== "once") m.push({ label: ders ? "Mola ver" : "Derse dön", click: sessizce({ etut: { eylem: "dugme" } }) }, { label: "5 dakika uzat", click: sessizce({ etut: { eylem: "uzat5" } }) }); m.push({ label: "Salonu aç", click: git({ etut: 1 }) });
  } else if (o && o.oyun) {
    m.push({ type: "separator" }, { label: `${o.faz === "ara" ? "" : "Oyun: "}${o.ders}, ${String(o.alt).replace(/^[A-ZÇĞİÖŞÜ]/, (x) => x.toLocaleLowerCase("tr"))}`, enabled: false }); if (o.faz === "oto") m.push({ label: "Süre kur…", click: git({ oyun: { ad: o.ders } }) });
    else { m.push({ label: o.ana, click: sessizce({ oyun: { eylem: "dugme" } }) }); if (o.uz) m.push({ label: "10 dakika uzat", click: sessizce({ oyun: { eylem: "uzat" } }) }); if (o.ana !== "Bıraktım") m.push({ label: "Oyunu bitir", click: sessizce({ oyun: { eylem: "biraktim" } }) }); m.push({ label: "Oyun odasını aç", click: git({ oyun: 1 }) }); }
  } else if (o) {
    m.push({ type: "separator" }, { label: `${o.durakli ? "Duraklatıldı" : "Odakta"} · ${o.ders}`, enabled: false });
    m.push({ label: o.durakli ? "Sürdür" : "Duraklat", click: () => gonder({ duraklat: 1 }) }, { label: "Odak ekranını aç", click: git({ odak: 1 }) });
  } else { m.push({ type: "separator" }); if (durum.oneri) m.push({ label: `Etüt kur: ${durum.oneri.ad}`, click: git({ etut: { bas: durum.oneri.bas, bit: durum.oneri.bit } }) }); m.push({ label: durum.oneri ? "Başka saatler…" : "Etüt kur…", click: git({ etut: 1 }) }, { label: "Süre tut", click: sessizce({ etut: { sure: 1 } }) }, { label: "Oyun süresi…", click: git({ oyun: 1 }) }, { label: "Gece trenine bin…", click: git({ odak: 1 }) }); }
  const mz = durum.muzik; if (mz && durum.ist) m.push({ type: "separator" }, { label: mz.calan ? `Müzik: ${mz.ad}` : "Müzik", submenu: [{ label: mz.calan ? "Durdur" : "Çal", click: sessizce({ muzik: 1 }) }, { label: "Sıradaki parça", enabled: !!mz.calan, click: sessizce({ muzik: 2 }) }, { type: "separator" }, ...durum.ist.map(([id, ad]) => ({ label: ad, type: "radio", checked: mz.id === id, click: sessizce({ muzik: id }) }))] });
  m.push({ label: "Küçük sayaç penceresi", type: "checkbox", checked: ayar.sayac, click: (x) => ayarYaz({ sayac: x.checked }) });
  m.push({ label: "Çalıştığımı yaz…", click: git({ elle: 1 }) }, { type: "separator" },
    { label: "Masana otur", click: git({ s: "ana" }) }, { label: "Zirve salonu", click: git({ s: "dokuma" }) }, { label: "IB panosu", click: git({ ib: "kokpit" }) }, { label: "Sandıklar", click: git({ s: "sandik" }) },
    { type: "separator" }, { label: "Bildirim ayarları…", click: git({ zil: 1 }) }, { label: "Çözünürlük ve görüntü…", click: git({ coz: 1 }) },
    { label: "Çentikte göster", type: "checkbox", checked: ayar.centik, click: (x) => ayarYaz({ centik: x.checked }) }, { label: "Kapalıyken de haber ver", type: "checkbox", checked: ayar.arka, click: (x) => ayarYaz({ arka: x.checked }) },
    { type: "separator" }, ...(ayar.arka ? [{ label: "Pencereyi kapat, haberler sürsün", click: arkaya }, { label: "Tamamen çık (yarına kadar susar)", click: tamCik }] : [{ label: "FORMA'dan çık", click: tamCik }]));
  return m;
}
function tepsiGuncelle(zorla) {
  if (!tepsi) return; const o = durum.odak;
  tepsi.setTitle(o && o.metin ? ` ${o.metin}` : durum.mac && durum.mac.metin ? ` ${durum.mac.metin}` : "", { fontType: "monospacedDigit" });
  const imza = JSON.stringify([durum.bilgi, durum.mac && durum.mac.satir, o ? [o.durakli, o.ders, o.faz, o.bit, o.sonra, o.alt, o.uz] : null, durum.muzik && [durum.muzik.calan, durum.muzik.id], durum.oneri && durum.oneri.ad, ayar.sayac, ayar.centik, ayar.arka]);
  if (zorla || imza !== sonMenu) { sonMenu = imza; const menu = Menu.buildFromTemplate(menuSablon()); tepsi.setContextMenu(menu); if (app.dock) app.dock.setMenu(Menu.buildFromTemplate(menuSablon().filter((x) => !/çık/.test(x.label || "")))); }
}
ipcMain.on("forma:durum", (_e, p) => {
  durum = p && typeof p === "object" ? p : durum; if (!hazir) { hazir = true; for (const h of sira.splice(0)) setTimeout(() => gonder(h), 600); } skorYaz(durum.mac); tepsiGuncelle(false); sayacIsle(); centik && centik.durum(durum);
  try { if (app.dock) app.dock.setBadge(durum.rozet ? String(durum.rozet).slice(0, 3) : ""); } catch (e) {}
  try { if (pen && !pen.isDestroyed()) pen.setProgressBar(durum.odak && durum.odak.oran >= 0 ? Math.max(0.01, durum.odak.oran) : -1); } catch (e) {}
});
ipcMain.on("forma:goster", goster);
/* önde bir oyun açıksa adı sayfaya gider, süreyi sayfa tutar; kilitliyken ve uykudayken susar */
const oyunIz = process.platform === "darwin" ? require("./oyun.js").izle({ gonder: (o) => { if (pen && !pen.isDestroyed()) pen.webContents.send("forma:oyun", o); } }) : null; ipcMain.on("forma:oyunIzle", (_e, v) => oyunIz && oyunIz.ac(!!v));
ipcMain.handle("forma:bosta", () => powerMonitor.getSystemIdleTime());
/* ders sürerken ekran kararmasın; ders ya da pencere kapanınca bırakılır */
let uyanik = null; ipcMain.on("forma:uyanik", (_e, v) => { if (v && uyanik == null) uyanik = powerSaveBlocker.start("prevent-display-sleep"); else if (!v && uyanik != null) { powerSaveBlocker.stop(uyanik); uyanik = null; } });
ipcMain.handle("forma:kestirme", async () => ({ n: await require("./kestirme.js").kestirmeEkle(app.getPath("userData"), (f) => shell.openPath(f)) }));

/* küçük sayaç: ders sürerken her pencerenin ve tam ekran uygulamaların üstünde durur, odağı çalmaz, yeri hatırlanır */
const AYAR = () => path.join(app.getPath("userData"), "sayac.json"); const ACMA = { sayac: false, centik: true, haber: true, arka: true, bos: false, alt: false, anlatti: false }; let centik = null, ayar = { ...ACMA, yer: null }, kucuk = null; const ayarKaydet = () => { try { fs.writeFileSync(AYAR(), JSON.stringify(ayar)); } catch (e) {} };
const ayarOku = () => { try { const q = JSON.parse(fs.readFileSync(AYAR(), "utf8")); ayar = { ...Object.fromEntries(Object.entries(ACMA).map(([k, v]) => [k, typeof q[k] === "boolean" ? q[k] : v])), yer: q.yer && Number.isFinite(q.yer.x) && Number.isFinite(q.yer.y) ? q.yer : null }; } catch (e) {} };
const ayarVer = () => { const { yer, anlatti, ...a } = ayar; return a; };
const arkaIsle = () => { if (process.platform === "darwin" && app.isPackaged) { if (ayar.arka) try { app.setLoginItemSettings({ openAtLogin: false }); } catch (e) {} return require("./arka.js").arkaKur(ayar.arka, { exe: process.execPath, ev: app.getPath("home"), sus: SUS(), uid: process.getuid() }).catch(() => false); } };
function ayarYaz(q) { const o = ayar.arka; for (const k of Object.keys(ACMA)) if (typeof q[k] === "boolean") ayar[k] = q[k]; ayarKaydet(); sayacIsle(); centik && centik.yenile(); if (o !== ayar.arka) arkaIsle(); tepsiGuncelle(true); return ayarVer(); }
ipcMain.handle("forma:ayar", (_e, q) => (q && typeof q === "object" ? ayarYaz(q) : ayarVer()));
ipcMain.on("forma:haber", (_e, h) => { if (h && typeof h === "object" && centik) centik.haber(h); });
ipcMain.on("centik:is", (_e, ad, v) => centik && centik.gelen(ad, v));
function centikIs(ad, h) {
  const o = durum.odak; if (ad === "haberAc") { goster(); gonder({ haber: h.id }); } else if (ad === "haberDers") gonder({ etut: { eylem: "don" } }); else if (ad === "haberOyun") gonder({ oyun: { eylem: "biraktim" } }); else if (ad === "haberUzat") gonder({ oyun: { eylem: "uzat" } }); else if (ad === "ac") { goster(); gonder(o && o.oyun ? { oyun: 1 } : o && o.etut ? { etut: 1 } : o ? { odak: 1 } : { s: "ana" }); }
  else if (ad === "dugme" && o) gonder(o.oyun ? { oyun: { eylem: "dugme" } } : o.etut ? { etut: { eylem: "dugme" } } : o.durakli ? { surdur: 1 } : { duraklat: 1 }); else if (ad === "uzat") gonder(o && o.oyun ? { oyun: { eylem: "uzat" } } : { etut: { eylem: "uzat5" } }); else if (ad === "oyunKur") { goster(); gonder({ oyun: 1 }); } else if (ad === "muzik") gonder({ muzik: 1 }); else if (ad === "sure") gonder({ etut: { sure: 1 } });
  else if (ad === "kur") { goster(); gonder({ etut: durum.oneri ? { bas: durum.oneri.bas, bit: durum.oneri.bit } : 1 }); }
}
function sayacIsle() {
  const o = durum.odak; if (!ayar.sayac || !o) { if (kucuk && !kucuk.isDestroyed()) kucuk.hide(); return; }
  if (!kucuk || kucuk.isDestroyed()) {
    const W = 316, B = 76, a = screen.getPrimaryDisplay().workArea; let y = ayar.yer; if (y && !screen.getAllDisplays().some((e) => y.x + W / 2 > e.workArea.x && y.x + W / 2 < e.workArea.x + e.workArea.width && y.y >= e.workArea.y - 8 && y.y + B / 2 < e.workArea.y + e.workArea.height)) y = null;
    kucuk = new BrowserWindow({ width: W, height: B, x: y ? y.x : Math.round(a.x + (a.width - W) / 2), y: y ? y.y : a.y + 4, frame: false, transparent: true, hasShadow: false, resizable: false, minimizable: false, maximizable: false, fullscreenable: false, skipTaskbar: true, focusable: false, acceptFirstMouse: true, show: false, ...(process.platform === "darwin" ? { type: "panel" } : {}), webPreferences: { preload: path.join(__dirname, "sayac-kopru.js"), contextIsolation: true, sandbox: true, backgroundThrottling: false } });
    kucuk.setAlwaysOnTop(true, "floating"); try { kucuk.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true, skipTransformProcessType: true }); } catch (e) {} kucuk.loadFile(path.join(__dirname, "sayac.html")); kucuk.webContents.setWindowOpenHandler(() => ({ action: "deny" })); kucuk.webContents.on("will-navigate", (e) => e.preventDefault());
    kucuk.webContents.on("did-finish-load", () => sayacIsle()); let t = 0; kucuk.on("move", () => { clearTimeout(t); t = setTimeout(() => { if (!kucuk || kucuk.isDestroyed()) return; const [x, y1] = kucuk.getPosition(); ayar.yer = { x, y: y1 }; ayarKaydet(); }, 500); });
  }
  if (kucuk.webContents.isLoading()) return; kucuk.webContents.send("sayac:durum", o); if (!kucuk.isVisible()) kucuk.showInactive();
}
ipcMain.on("sayac:is", (_e, ad) => { if (ad === "ac") { goster(); gonder(durum.odak && durum.odak.oyun ? { oyun: 1 } : durum.odak && durum.odak.etut ? { etut: 1 } : { odak: 1 }); } else if (ad === "kapat") ayarYaz({ sayac: false }); else if (ad === "dugme" && durum.odak) gonder(durum.odak.oyun ? { oyun: { eylem: "dugme" } } : durum.odak.etut ? { etut: { eylem: "dugme" } } : durum.odak.durakli ? { surdur: 1 } : { duraklat: 1 }); });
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
      { label: "Bildirim ayarları…", accelerator: "CmdOrCtrl+,", click: git({ zil: 1 }) }, { label: "Çalıştığımı yaz…", accelerator: "CmdOrCtrl+N", click: git({ elle: 1 }) }, { label: "Etüt kur…", accelerator: "CmdOrCtrl+E", click: git({ etut: 1 }) },
      { type: "separator" }, { role: "hide", label: "FORMA'yı Gizle" }, { role: "hideOthers", label: "Diğerlerini Gizle" }, { type: "separator" }, { label: "FORMA'dan Çık", accelerator: "CmdOrCtrl+Q", click: arkaya }] },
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
  app.on("second-instance", (_e, l) => { const u = (l || []).find((q) => /^forma:/i.test(q)); if (u) adres(u); else if (!(l || []).includes("--arka")) goster(); });
  app.whenReady().then(async () => {
    await siteKur();
    app.setAboutPanelOptions({ applicationName: "FORMA", applicationVersion: SURUM, version: "Etüt", copyright: "Baranca" });
    ayarOku(); if (app.isPackaged) app.setAsDefaultProtocolClient("forma"); centik = require("./centik.js")({ is: centikIs, ayar: () => ayar }); uygulamaMenusu(); ac(); tepsiKur(); if (!ARKA) try { fs.unlinkSync(SUS()); } catch (e) {} arkaIsle();
    for (const q of ["suspend", "lock-screen"]) powerMonitor.on(q, () => oyunIz && oyunIz.sus()); powerMonitor.on("resume", () => gonder({ tip: "uyandi" })); powerMonitor.on("unlock-screen", () => gonder({ tip: "uyandi" }));
  });
  app.on("activate", () => { if (!ARKA || Date.now() - bas0 > 5000) goster(); });
  app.on("before-quit", () => { cikiyor = true; });
}
