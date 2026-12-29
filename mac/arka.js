// FORMA · uygulama kapalıyken de haber: Mac'e giriş yapınca ve yarım saatte bir, FORMA çalışmıyorsa onu penceresiz başlatan küçük macOS görevi (LaunchAgent).
// Kullanıcı o gün "Tamamen çık" dediyse ertesi güne kadar dokunmaz. Uygulama diskten silinirse görev boşa döner, hiçbir şey açmaz.
const path = require("path"), fs = require("fs"), { execFile } = require("child_process"); const AD = "com.baranca.forma.arka";
const BETIK = 'app="$1"; sus="$2"; [ -d "$app" ] || exit 0; [ "$(cat "$sus" 2>/dev/null)" = "$(date +%Y-%m-%d)" ] && exit 0; pgrep -x FORMA >/dev/null 2>&1 && exit 0; exec /usr/bin/open -gj "$app" --args --arka';
const kac = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const plist = (uyg, sus) => `<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>${AD}</string>
<key>AssociatedBundleIdentifiers</key><string>com.baranca.forma</string>
<key>ProgramArguments</key><array>${["/bin/sh", "-c", BETIK, "forma", uyg, sus].map((x) => `<string>${kac(x)}</string>`).join("")}</array>
<key>RunAtLoad</key><true/><key>StartInterval</key><integer>1800</integer><key>ProcessType</key><string>Background</string>
</dict></plist>
`;
/* exe: …/FORMA.app/Contents/MacOS/FORMA. DMG'nin içinden ya da macOS'in geçici kopyasından çalışıyorsa kurulmaz: o yol kalıcı değil */
const uygYol = (exe) => { const m = /^(.*\.app)\/Contents\/MacOS\//.exec(exe); return m && !/^\/Volumes\/|\/AppTranslocation\//.test(m[1]) ? m[1] : null; };
const kos = (a) => new Promise((r) => execFile("/bin/launchctl", a, { timeout: 15000 }, (h) => r(!h)));
async function arkaKur(ac, { exe, ev, sus, uid }) {
  const f = path.join(ev, "Library", "LaunchAgents", AD + ".plist"), alan = `gui/${uid}`; let eski = null; try { eski = fs.readFileSync(f, "utf8"); } catch (e) {}
  if (!ac) { if (eski != null) { await kos(["bootout", `${alan}/${AD}`]); try { fs.unlinkSync(f); } catch (e) {} } return true; }
  const u = uygYol(exe); if (!u) return false; const y = plist(u, sus); if (eski === y && await kos(["print", `${alan}/${AD}`])) return true;
  try { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, y); } catch (e) { return false; }
  if (eski != null) await kos(["bootout", `${alan}/${AD}`]); return kos(["bootstrap", alan, f]);
}
module.exports = { arkaKur, plist, uygYol, BETIK };
