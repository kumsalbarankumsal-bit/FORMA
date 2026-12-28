# FORMA · proje notları (Claude için)

Kişisel ders çalışma uygulaması: futbol diplomasisi ve hocalık kariyeri ("FORMA") ve IB Diploma panosu (ikinci mod).
Tek kullanıcı; arayüz ve konuşma dili Türkçe.

## Çalışma şekli
- Kullanıcı ne istediğini yazmadan kodda değişiklik yapma, derleme ya da gönderme. İsteği oku, kapsamın dışına çıkma.
- `main` dalına gönderilen her şey Vercel'de hemen yayına girer ve gerçek kullanıcı verisiyle çalışır: göndermeden önce `npm run build` geçsin, değişikliği tarayıcıda dene.
- Commit'leri depodaki mevcut yazar adıyla at (git config'deki kullanıcı).

## Yapı
- `src/App.jsx`: tek büyük dosya: bütün FORMA ekranları, oyun hesapları (`oyunDurum`, `seansAnaliz`, sandık, paket, görev, sezon, Boğaziçi Yolu), odak seansı (`odakAc`), ayarlar, eski ekranlar. Oyuncu adını ekrana `oyK(p)` / `oyA(p)` ile yaz. Bölümleri `grep` ile bul.
- `src/dunya/` (v82 "Diplomasi"): hocanın dünyası; futbol diplomasisi ve hocalık kariyeri. Oyuncu bir hocadır, çalıştıkça itibarı artar, daha büyük kulüplerden ve millî takımdan teklif gelir.
  - `Dunya.jsx` kabuk ve `is(ne, q)` eylem dağıtıcısı; `evren.js` + `motor.js` + `sahne/` three.js: `masa.js` (ana ekran: gece masa, pencere, tünel, saha), `kure.js` (dünya), `yer.js` (soyunma, zirve, kupa koridoru), `gece.js` (final gecesi), `klip.js` (maç çekimleri). Mekânlar önceden çizilir: Blender betikleri `arac/oda/`, çıktı `public/masa`, `public/yer`, `public/film`, `public/dunya`, `public/afis`.
  - `arayuz/`: `masaEkran.jsx` (masa ve üstündeki eşyalar), `masaKagit.jsx` / `masaCalisma.jsx` / `masaKayit.jsx` / `masaArsiv.jsx` (masada açılan kâğıtlar), `masaDefter.jsx`, `seansEkran.jsx` (odak seansı maçın yanında), `film.jsx` (haftanın maç filmi), `ligMac.jsx` (akşam lig maçı yayını), `kurePano.jsx`, `yerler.jsx` (soyunma, zirve, vitrin), `oylama.jsx`, `muzakere.jsx`, `radyo.jsx`, `ust.jsx` (üst çubuk), `eskiKabuk.js` (eski ekranların mekân giysisi), `acilis.jsx`, `yolGecis.jsx`, `brifing.jsx` (günün brifingi), `rakip.jsx` (rakip bayrakları ve marşları).
  - Hesap: `kariyer.js` + `kariyerVeri.js` (itibar, teklif, sözleşme, tempo, eski kulüpler, basamak), `turnuva.js` (ulusal kupa, kıta kupası, eleme, Dünya Kupası), `ustalik.js` (ders ustalığı 1–99), `insanlar.js` (tanıdık insanlar), `geceler.js` (nadir geceler), `yolculuk.js` (seri, veto, uzatma, ağaç, ödül ışığı, ittifak), `iklim.js` (şehrin havası), `elci.js` (kıta elçileri), `vaka.js` (şehir kararından vaka bankasına), `beyin.js` (hafta maçı, simülatör, plan, gelen kutusu; durum `d.y27`), `evrenVeri.js` (durum `d.y81`). Akşam lig maçında takımın gücü son yedi günün çalışmasından gelir (`App.jsx: ligGuc`); izlenmeyen maç ertesi akşama kadar bekler. Yeni kariyer durumu `d.y82`: `y82Al` ile okunur, `y82Yaz` ile yazılır, bilinmeyen alan silinmez.
  - `icerik/`: 54 şehir, kararlar, 124 bölümlük hikâye, kıtalar. `ses.js` + `ses/`: müzik ve tribün kayıtları `public/ses` (kaynaklar `public/ses/KAYNAK.txt`), eşya sesleri işçide üretilir (ölçmek için `node arac/ses-olc.mjs <klasör>`). `piksel.js`: çözünürlük seçimi, büyütmeye göre yerleşim (`useYer`: dar, yan, kis, mini).
  - Kök `.pes-kok` içinde `zoom` vardır; yeni kaplar `zoom: 1.176` taşır. Yazı boyunda `vw` yerine `var(--vw)` kullan: %300 büyütmede de doğru kalır. 14,5'ten küçük yazı koyma.
  - Temada kumaş/dikiş ve inşaat yok. Resmî logo, marş, kupa kopyası, gerçek oyuncu yüzü yok; kulüp adları yalnız düz yazı.
- `api/nate.js`: yardımcı Ekin Soral'ın sunucu bağlantısı (dosya adı eski) (Vercel ortam değişkeni `ANTHROPIC_API_KEY`; eşitleme hesabı ister, günlük sınırı var).
- `src/ib/`: IB panosu ve v73+ eklentileri. `IBDashboard.jsx` kabuk; `ekran1-3.jsx` ekranlar; `motor.js` hesap (not, diploma koşulları, koç); `veri.js` IB sabitleri (bileşen ağırlıkları; not sınırları yaklaşık, tarihler tahminî); `grafik.jsx` SVG grafikler; `hareket.js` hareket kancaları; `stil*.js` IB CSS; `elle.jsx` zamanlayıcısız çalışma kaydı; `bildirim.jsx` bildirim motoru ve canlı sayaç; `cozunurluk.jsx` cihaz başına büyütme (%50–%300) ve çözünürlük (4K dahil); `koltuk.jsx` zirve koltukları (45 puan = 45 koltuk).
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
