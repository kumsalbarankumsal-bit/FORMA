// FORMA · Kestirmeler uygulamasına forma:// düğmeleri ekler: dosyalar yazılır, macOS'in "shortcuts sign" aracıyla imzalanır, açılır; her birini kullanıcı onaylar.
// İmza aracı yoksa ya da çalışmazsa 0 döner; sayfa o zaman elle ekleme adımlarını gösterir.
const path = require("path"), fs = require("fs"), { execFile } = require("child_process"), { randomUUID } = require("crypto");
const DUGME = [["FORMA Ders düğmesi", "dugme"], ["FORMA Etüt kur", "etut"], ["FORMA Süre tut", "sure"], ["FORMA Mola ver", "mola"], ["FORMA Derse dön", "don"], ["FORMA Müzik", "muzik"], ["FORMA Oyun süresi", "oyun"]];
const plist = (adres, u = randomUUID().toUpperCase()) => `<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>WFWorkflowActions</key><array>
<dict><key>WFWorkflowActionIdentifier</key><string>is.workflow.actions.url</string><key>WFWorkflowActionParameters</key><dict><key>UUID</key><string>${u}</string><key>WFURLActionURL</key><string>${adres}</string></dict></dict>
<dict><key>WFWorkflowActionIdentifier</key><string>is.workflow.actions.openurl</string><key>WFWorkflowActionParameters</key><dict><key>WFInput</key><dict><key>Value</key><dict><key>OutputName</key><string>URL</string><key>OutputUUID</key><string>${u}</string><key>Type</key><string>ActionOutput</string></dict><key>WFSerializationType</key><string>WFTextTokenAttachment</string></dict></dict></dict>
</array>
<key>WFWorkflowClientVersion</key><string>2302.0.4</string><key>WFWorkflowMinimumClientVersion</key><integer>900</integer><key>WFWorkflowMinimumClientVersionString</key><string>900</string>
<key>WFWorkflowIcon</key><dict><key>WFWorkflowIconGlyphNumber</key><integer>59845</integer><key>WFWorkflowIconStartColor</key><integer>4292093695</integer></dict>
<key>WFWorkflowHasShortcutInputVariables</key><false/><key>WFWorkflowImportQuestions</key><array/><key>WFWorkflowInputContentItemClasses</key><array/><key>WFWorkflowOutputContentItemClasses</key><array/><key>WFWorkflowTypes</key><array/>
</dict></plist>
`;
async function kestirmeEkle(klasor, ac) {
  if (process.platform !== "darwin" || !fs.existsSync("/usr/bin/shortcuts")) return 0; const k = path.join(klasor, "kestirme"); fs.mkdirSync(k, { recursive: true });
  const l = await Promise.all(DUGME.map(([ad, a]) => new Promise((r) => { const g = path.join(k, `.${a}.shortcut`), c = path.join(k, `${ad}.shortcut`); try { fs.writeFileSync(g, plist(`forma://${a}`)); if (fs.existsSync(c)) fs.unlinkSync(c); } catch (e) { return r(null); } execFile("/usr/bin/shortcuts", ["sign", "--mode", "anyone", "--input", g, "--output", c], { timeout: 45000 }, (h) => r(!h && fs.existsSync(c) ? c : null)); })));
  const iyi = l.filter(Boolean); for (const f of iyi) { await ac(f); await new Promise((r) => setTimeout(r, 700)); } return iyi.length;
}
module.exports = { kestirmeEkle, plist, DUGME };
