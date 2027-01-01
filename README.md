# FORMA (v86)

Futbol diplomasisi ve hocalık kariyeri kılığında kişisel bir ders çalışma uygulaması. Çalıştıkça itibarın artar; hafta maçları, kupalar, teklifler ve 54 şehirlik dünya gerçek çalışmadan beslenir. İkinci yarısı bir IB Diploma panosudur.

- `src/App.jsx`: oyun hesapları, eski ekranlar, ayarlar. `src/dunya/`: hocanın dünyası. `src/ib/`: IB panosu. Ayrıntı: `CLAUDE.md`.
- `src/storage.js`: kayıt tarayıcıda, IndexedDB içinde durur.
- `mac/`: Mac uygulaması (Electron). Paketleme adımları `mac/README.md` içinde.
- `arac/oda/`: mekânları ve maç çekimlerini üreten Blender betikleri. `arac/muzik/`: müziğin bestesi. Ses kaynakları: `public/ses/KAYNAK.txt`.
- Vercel: çerçeve Vite, derleme `npm run build`, çıktı `dist` (vercel.json'da hazır).

Yerelde: `npm install && npm run dev`.

## Cihazlar arası eşitleme
Vercel → proje → Storage → **Upstash Redis** (ücretsiz) oluşturup projeye bağla; `KV_REST_API_URL` ve `KV_REST_API_TOKEN` kendiliğinden eklenir, sonra yeniden yayınla. Uygulamada her cihazda aynı e-posta ve şifreyle giriş yapılır; gerisi otomatik.
