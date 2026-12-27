# FORMA · proje notları (Claude için)

Kişisel ders çalışma uygulaması: Football Manager temalı oyun katmanı ("FORMA / Arena") ve IB Diploma panosu (ikinci mod).
Tek kullanıcı; arayüz ve konuşma dili Türkçe.

## Çalışma şekli
- Kullanıcı ne istediğini yazmadan kodda değişiklik yapma, derleme ya da gönderme. İsteği oku, kapsamın dışına çıkma.
- `main` dalına gönderilen her şey Vercel'de hemen yayına girer ve gerçek kullanıcı verisiyle çalışır: göndermeden önce `npm run build` geçsin, değişikliği tarayıcıda dene.
- Commit'leri depodaki mevcut yazar adıyla at (git config'deki kullanıcı).

## Yapı
- `src/App.jsx`: tek büyük dosya: bütün FORMA ekranları, oyun hesapları (`oyunDurum`, `seansAnaliz`, sandık, paket, görev, sezon, Boğaziçi Yolu), odak seansı (`odakAc`, `OdakKatmani`), ayarlar. Bölümleri `grep` ile bul.
- `src/dunya/` (v81 "İlmek"): Nate'in terzihanesi. `Dunya.jsx` kabuk ve `is(ne, q)` eylem dağıtıcısı, `ODA` durak listesi; `evren.js` + `motor.js` + `sahne/` three.js odası (gl kalitesi, kamera, perde), `film/` maç filmi; `arayuz/` kumaş panolar, ip menü, mezura, örgü sayılar (`orgu.jsx`), açılış filmi, kartpostallar (`kart.jsx`), konuklar (`konuk.jsx`); `ses.js` + `ses/` sesler (dosya yok, hepsi işçide üretilir; ölçmek için `node arac/ses-olc.mjs <klasör>`); `piksel.js` çözünürlük seçimi, büyütmeye göre yerleşim (`useYer`: dar, yan, kis, mini) ve tuval keskinliği; `soz.js` haftanın sözü ve kartpostal yazıları; `icerik/` şehirler ve metinler; `beyin.js` saf hesap (hafta maçı, simülatör, plan, gelen kutusu; durum `d.y27`), `evrenVeri.js` dünyanın verisi (durum `d.y81`). Yazı boyunda `vw` yerine `var(--vw)` kullan: %300 büyütmede de doğru kalır. Eski ekranlar aynı kabuğun içinde, Çekmece'den açılır.
- `api/nate.js`: Nate'in sunucu bağlantısı (Vercel ortam değişkeni `ANTHROPIC_API_KEY`; eşitleme hesabı ister, günlük sınırı var).
- `src/ib/`: IB panosu ve v73+ eklentileri. `IBDashboard.jsx` kabuk; `ekran1-3.jsx` ekranlar; `motor.js` hesap (not, diploma koşulları, koç); `veri.js` IB sabitleri (bileşen ağırlıkları; not sınırları yaklaşık, tarihler tahminî); `grafik.jsx` SVG grafikler; `hareket.js` hareket kancaları; `stil*.js` IB CSS; `gecis.jsx` FORMA↔IB geçişi; `elle.jsx` zamanlayıcısız çalışma kaydı; `bildirim.jsx` bildirim motoru ve canlı sayaç; `cozunurluk.jsx` cihaz başına büyütme (%50–%300) ve çözünürlük (4K dahil); `kilim.jsx` diploma kilimi.
- `src/main.jsx`: hesap ekranı → yedekten taşıma → App. `src/storage.js`: IndexedDB (`window.storage`). `src/senkron.js` ve `api/sync.js`: bulut senkronu (Vercel fonksiyonu → Upstash Redis).
- `public/sw.js`: servis çalışanı; sürüm değişince `KAP` adını değiştir (`forma-kart-1` kartpostal deposu kalır). `mac/`: Mac uygulaması, derlenmiş siteyi içinde taşır (bkz. `mac/README.md`).
- Sürüm: `App.jsx` başında `SURUM`, `YAPIM_ID`, `YAPIM_NO`; ayrıca `package.json` ve `mac/package.json` version.

## Kesin kurallar
- Bütün durum tek kayıtta: anahtar `"forma:td:v3"`, nesne `d`. Anahtarı değiştirme. Göçler geriye uyumlu olmalı; kullanıcının sahip olduğu hiçbir şey kaybolmamalı (seans, kadro, kart, ödül, IB verisi `d.ib`).
- Her ödül gerçek çalışmadan gelir; uygulamada geçirilen süre ödül vermez. Satın alma yok, olasılıklar açık, paketler tohumlu (deterministik).
- Uyku penceresi (ritim ayarındaki yatış+30 dk → kalkış−30 dk): o dakikalar bonus, paket, sandık, görev ilerlemesi vermez; bildirim gelmez (açık odak seansıyla ilgili olanlar hariç).
- Cihaza özel ayarlar localStorage'da: `forma:mod`, `forma:olcek`, `forma:bildirim*`, `forma:keskinlik`. Ortak ayarlar `d.ayarlar` içinde senkronlanır.
- Okuma rahatlığı öncelik (büyük, net yazı; düşük kontrast yok). Ses hiçbir zaman tek uyarı olmasın: her sesli işaretin görsel karşılığı olsun.
- Depo HERKESE AÇIK: kişisel bilgi (şifre, e-posta, sağlık, notlar, yedek dosyaları) koda, commit mesajına ya da dosyaya yazılmaz. Yedek JSON'ları depoya eklenmez.
