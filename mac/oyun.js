/* FORMA · önde bir oyun var mı? macOS'un kendi araçları söyler: lsappinfo, o susarsa NSWorkspace. İzin istemez, ekranı okumaz, tuş dinlemez.
   Yalnız öndeki uygulamanın adına ve klasörüne bakılır; oyun değilse hiçbir şey yazılmaz. Sayfa kapatınca izleme de durur. */
const { execFile } = require("child_process"), path = require("path"), fs = require("fs");
const kos = (k, a) => new Promise((r) => { try { execFile(k, a, { timeout: 5000, maxBuffer: 1 << 21 }, (_h, s) => r(String(s || ""))); } catch (e) { r(""); } });
const al = (t, ad) => { const m = new RegExp(`"?(?:${ad})"?\\s*[=:]\\s*"((?:[^"\\\\]|\\\\.)*)"`, "i").exec(t); return m ? m[1].replace(/\\(.)/g, "$1") : ""; };

/* yeni sürümlerde "front" ikinci yarıyı 0x'siz yazar, "info" ise 0x ister */
const asnCoz = (t) => { const m = /ASN:0x([0-9a-f]+)-(?:0x)?([0-9a-f]+)/i.exec(String(t)); return m ? `ASN:0x${m[1]}-0x${m[2]}:` : ""; };
/* uzun biçim, yalnız alan biçimi ve JSON biçimi aynı kalıpla okunur */
function coz(t) {
  t = String(t || ""); const ad = (/^\s*"([^"]+)"\s+ASN:/m.exec(t) || [])[1] || al(t, "LSDisplayName|CFBundleName") || (/"name"\s*[=:]\s*"([^"]*)"/i.exec(t) || [])[1] || "", id = al(t, "CFBundleIdentifier|bundle ?id(?:entifier)?"), exe = al(t, "CFBundleExecutablePath|executable ?path"); let yol = al(t, "LSBundlePath|bundle ?path");
  if (!yol && /\.app\//.test(exe)) yol = exe.slice(0, exe.indexOf(".app/") + 4); return ad || id || yol || exe ? { ad, id, yol: yol.replace(/\/$/, ""), exe } : null;
}
const JXA = 'ObjC.import("AppKit");const a=$.NSWorkspace.sharedWorkspace.frontmostApplication,f=(g)=>{try{const v=g();return v&&v.js?String(v.js):""}catch(e){return ""}};JSON.stringify({name:f(()=>a.localizedName),bundleid:f(()=>a.bundleIdentifier),bundlepath:f(()=>a.bundleURL.path),executablepath:f(()=>a.executableURL.path)})';
let bosLs = 0;
async function ondeki(k = kos) {
  if (bosLs < 3) { const t = await k("/usr/bin/lsappinfo", ["front"]), asn = asnCoz(t); let u = asn ? coz(await k("/usr/bin/lsappinfo", ["info", asn])) : null; if (!u && asn) u = coz(await k("/usr/bin/lsappinfo", ["info", "-only", "name,bundleid,bundlepath,executablepath", asn])); if (u && (u.yol || u.id)) { bosLs = 0; return u; } bosLs++; }
  return coz(await k("/usr/bin/osascript", ["-l", "JavaScript", "-e", JXA]));
}

/* oyun sayılanlar: App Store'da oyun kategorisi, macOS oyun modu, Steam ve benzeri klasörler, konsoldan ya da buluttan yayın, öykünücüler. Mağaza pencereleri sayılmaz */
const AKIS = /remote ?play|gfnpc|geforce ?now|moonlight|steam ?link|chiaki|greenlight/i, TAKLIT = /openemu|dolphin-?emu|ppsspp|pcsx2|rpcs3|ryujinx|retroarch|duckstation/i, DEGIL = /launcher$|^com\.valvesoftware\.steam(\.helper.*)?$|^net\.battle|battle\.net|^com\.gog\.galaxy|heroic|^com\.isaacmarovitz\.whisky$|^com\.codeweavers|gamecenter|^com\.apple\.games|robloxstudio|riotclient|^com\.baranca\./i, KLASOR = /\/steamapps\/common\/|\/Epic Games\/|\/GOG Games\//i;
function oyunMu(u, xml = "") {
  if (!u) return null; const yer = `${u.yol} ${u.exe}`, ad = String(u.ad || path.basename(u.yol || u.exe || "").replace(/\.app$/, "")).trim().slice(0, 40), kim = String(u.id || u.yol || u.exe || ad).slice(0, 120), v = (kesin) => ({ ad, kim, kesin });
  if (/\/minecraft\/runtime\//i.test(yer)) return { ad: "Minecraft", kim: "minecraft", kesin: 1 }; if (!ad) return null; if (AKIS.test(`${u.id} ${u.ad}`) || TAKLIT.test(`${u.id} ${u.ad}`)) return v(1); if (DEGIL.test(u.id)) return null; if (KLASOR.test(yer)) return v(1);
  const kat = (/<key>LSApplicationCategoryType<\/key>\s*<string>([^<]*)/.exec(xml) || [])[1] || ""; if (/games$/i.test(kat.trim()) || /<key>(?:LS|GC)SupportsGameMode<\/key>\s*<true\/>/.test(xml) || /<key>genreId<\/key>\s*<integer>6014</.test(xml)) return v(1);
  return /\bwine|\.exe\b|CrossOver|Whisky/i.test(u.exe) ? v(0) : null;
}
/* iPad uygulaması olarak inen oyunların bilgisi sarmalayıcının içindedir */
async function plistOku(yol, k = kos) { const i = yol.indexOf("/Wrapper"), kok = i > 0 ? yol.slice(0, i) : yol; for (const f of [path.join(yol, "Contents/Info.plist"), path.join(kok, "Wrapper/iTunesMetadata.plist"), path.join(yol, "Info.plist")]) { let v = false; try { v = fs.existsSync(f); } catch (e) {} if (v) return k("/usr/bin/plutil", ["-convert", "xml1", "-o", "-", f]); } return ""; }

/* sekiz saniyede bir bakar; değişince hemen, oyun sürerken kırk beş saniyede bir haber verir */
function izle({ gonder, onde = ondeki, plist = plistOku, ara = 8000, simdi = Date.now }) {
  let t = null, mesgul = false, son = "", sonT = 0, vardi = -1e12; const bellek = new Map(); const ver = (o, n) => { son = o ? o.kim : ""; sonT = n; gonder(o); };
  const bak = async () => { if (!t || mesgul) return; mesgul = true; try { const u = await onde(); let o = null; if (u) { const an = [u.id, u.yol || u.exe].join(" "); if (!bellek.has(an)) { if (bellek.size > 200) bellek.clear(); bellek.set(an, oyunMu(u, u.yol ? await plist(u.yol) : "")); } o = bellek.get(an); } const n = simdi(); if (o) vardi = n; if ((o ? o.kim : "") !== son || ((o || n - vardi < 360000) && n - sonT >= 45000)) ver(o, n); } catch (e) {} mesgul = false; };
  return { bak, ac(v) { if (v && !t) { t = setInterval(bak, ara); if (t.unref) t.unref(); bak(); } else if (!v && t) { clearInterval(t); t = null; son = ""; } }, sus() { if (t && son) ver(null, simdi()); }, get acik() { return !!t; } };
}
module.exports = { izle, coz, asnCoz, oyunMu, ondeki, plistOku };
