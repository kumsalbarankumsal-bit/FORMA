# FORMA · Mac uygulaması

Electron ile yazılmış kabuk. Derlenmiş site (`dist/`) uygulamanın içinde `site/` klasöründe gelir: internetsiz açılır.
Sayfa yine https://forma-beta-tawny.vercel.app/ adresiyle açılır, dosyaları `main.js` içindeki `protocol.handle` verir. Böylece eski Mac uygulamasının kaydı, hesap ve bulut eşitlemesi sürer; yalnız `/api/` ve başka adresler ağa çıkar.

- `main.js`: dosya sunumu, pencere (kapatınca gizlenir, Cmd+Q ile arkaya geçer; yeri hatırlanır), menü çubuğu simgesi ve canlı sayaç, Dock rozeti ve ilerleme çubuğu, uygulama menüsü (Dünya durakları, Büyütme %85–%300), uykudan uyanınca kontrol; etüt sürerken ekranı açık tutma, hareketsizlik süresi, `forma://` adresleri (`forma://etut/9-17`, `mola`, `don`, `sure/biyoloji`, `muzik/lofi`… listesi `src/dunya/adres.js`).
- `sayac.html`, `sayac-kopru.js`: her pencerenin üstünde duran küçük sayaç (menü çubuğundan açılır; yeri `sayac.json` içinde).
- `kestirme.js`: FORMA düğmelerini Kestirmeler uygulamasına ekler (çentik uygulamaları oradan çalıştırır); `/usr/bin/shortcuts sign` ile imzalar, olmazsa sayfa elle ekleme adımlarını gösterir.
- `centik.js`, `centik.html`, `centik-kopru.js`: FORMA'nın kendi çentiği. Çentikli ekranı 16:10'dan uzun oluşundan tanır; imleç kanatlara gelince panel, haber gelince kart açılır.
- `arka.js`: `~/Library/LaunchAgents/com.baranca.forma.arka.plist`. Girişte ve yarım saatte bir, FORMA çalışmıyorsa `--arka` ile penceresiz başlatır. "Tamamen çık" o günü `sustur` dosyasına yazar.
- `preload.js`: sayfaya `window.formaMac` köprüsünü açar: `durum(p)`, `goster()`, `on(cb)`, `bosta()`, `uyanik(b)`, `ayar(a)`, `kestirme()`, `surum`. Karşılığı `src/ib/bildirim.jsx` ve `src/App.jsx` (`eylemRef`).
- `trayTemplate*.png`: menü çubuğu şablon simgesi.

## Paketlemek (Mac gerekmez)

```bash
mac/paket/yap.sh . <çıktı klasörü>
```
Siteyi derler, Electron kabuğuna koyar, ad-hoc imzalar, DMG'yi yazar ve baştan açıp denetler (`denetim.txt`). Araçlar ilk seferde iner, özetleri `arac.sh` içinde. Sürümü tek yerden değiştirmek için: `python3 mac/paket/surum.py . --yaz <no> "<ad>" <ayGün>`.

## Paketlemek (Mac'te)

```bash
npm run build && rm -rf mac/site && cp -r dist mac/site
cd mac && npx @electron/packager . FORMA --platform=darwin --arch=arm64 --electron-version=45.8.2 --app-bundle-id=com.baranca.forma --app-version=85.0 --icon=forma.icns --overwrite
codesign --force --deep -s - FORMA-darwin-arm64/FORMA.app
hdiutil create -volname FORMA -srcfolder FORMA-darwin-arm64/FORMA.app -ov -format UDZO FORMA.dmg
```
`mac/site`, `FORMA-darwin-arm64` ve `.dmg` depoya eklenmez. İmza ad-hoc olduğu için ilk açılışta Sistem Ayarları › Gizlilik ve Güvenlik'ten "Yine de Aç" gerekir.
