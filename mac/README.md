# FORMA · Mac uygulaması

Electron ile yazılmış küçük bir sarmalayıcı. Vercel'deki siteyi (https://forma-beta-tawny.vercel.app/) kendi penceresinde açar.
Uygulamanın kendisi sitededir; buradaki dosyalar yalnız Mac'e özgü işleri yapar.

- `main.js`: pencere (kapatınca gizlenir, Cmd+Q ile çıkar), menü çubuğu simgesi ve canlı sayaç, Dock rozeti ve ilerleme çubuğu, uygulama menüsü, Cmd +/−/0 → sitenin çözünürlük ayarı, uykudan uyanınca kontrol.
- `preload.js`: siteye `window.formaMac` köprüsünü açar: `durum(p)`, `goster()`, `on(cb)`, `surum`. Sitedeki karşılığı `src/ib/bildirim.jsx` (canlı gösterge) ve `src/App.jsx` (`eylemRef`).
- `trayTemplate*.png`: menü çubuğu şablon simgesi.

## DMG yapmak (Mac'te)

```bash
cd mac
npm init -y >/dev/null; npm i -D electron@33.2.1 @electron/packager
npx @electron/packager . FORMA --platform=darwin --arch=arm64 --app-bundle-id=com.baranca.forma --app-version=74.0 --icon=forma.icns --overwrite
codesign --force --deep -s - FORMA-darwin-arm64/FORMA.app
hdiutil create -volname FORMA -srcfolder FORMA-darwin-arm64/FORMA.app -ov -format UDZO FORMA.dmg
```
`forma.icns`, `public/icons/icon-512.png`'den `sips` ve `iconutil` ile üretilir. İmza ad-hoc olduğu için ilk açılışta Gizlilik ve Güvenlik'ten "Yine de Aç" gerekir.
