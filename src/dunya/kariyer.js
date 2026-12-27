/* KARİYER · ders ustalığı ve "bir blok daha" hesabı. Saf işlevler: yalnız kaydedilmiş gerçek çalışma dakikalarını okur, hiçbir şey yazmaz.
   Ustalık 1–99: ilk seviyeler dakikalarla, son seviyeler haftalarla ölçülür. 99 yaklaşık 417 saattir. */
export const EN_UST = 99;
export const esik = (sv) => { const n = Math.max(0, Math.min(EN_UST, sv) - 1); return Math.round(30 * n + 2.3 * n * n); };
export function ustalik(dk) { const t = Math.max(0, Number(dk) || 0); let a = 1, b = EN_UST; while (a < b) { const m = (a + b + 1) >> 1; if (esik(m) <= t) a = m; else b = m - 1; } const bas = esik(a), son = a >= EN_UST ? bas : esik(a + 1); return { sv: a, dk: t, kalan: a >= EN_UST ? 0 : Math.ceil(son - t), oran: a >= EN_UST ? 1 : (t - bas) / Math.max(1, son - bas) }; }
export const ustalikAd = (sv) => (sv >= 90 ? "Efsane" : sv >= 70 ? "Dünya klası" : sv >= 50 ? "Yıldız" : sv >= 30 ? "As oyuncu" : sv >= 15 ? "Kadroda" : sv >= 5 ? "Genç yetenek" : "Aday");
/* en yakın ödül: gol, ders seviyesi ya da günün hedefi; hangisi daha azsa o */
export function birBlokDaha({ dersler = [], mac, sev = (x) => ustalik(x.dkToplam) }) { const l = []; if (mac && mac.siradaki > 0 && mac.durum !== "gecti") l.push({ tur: "gol", dk: Math.ceil(mac.siradaki), ad: `${mac.rakip.ad} maçında gol` }); for (const x of dersler) { const u = sev(x); if (u.kalan > 0) l.push({ tur: "seviye", dk: u.kalan, did: x.id, ad: `${x.ad} ${u.sv + 1}. seviye` }); } return l.sort((a, b) => a.dk - b.dk); }

/* ══ İTİBAR ══ eski çalışman da sayılır: tanınmayan hoca kayıttaki ilk dakikadan beri bu yoldadır. Hiçbir sonuç itibarı düşürmez. */
export const UN = [[0, "Tanınmayan hoca"], [12, "Mahallenin hocası"], [25, "Şehrin konuştuğu isim"], [40, "Ülkenin tanıdığı hoca"], [55, "Kıtanın aradığı hoca"], [70, "Dünya hocası"], [85, "Yaşayan efsane"]];
export function itibar({ toplamDk = 0, galibiyet = 0, kupa = 0, olcum = 0 }) { const saat = Math.max(0, toplamDk) / 60; const p = 62 * (1 - Math.exp(-saat / 420)) + Math.min(16, galibiyet * 0.6) + Math.min(14, kupa * 2.5) + Math.min(8, olcum * 0.35); const puan = Math.min(100, Math.round(p * 10) / 10); let i = 0; while (i < UN.length - 1 && puan >= UN[i + 1][0]) i++; return { puan, ad: UN[i][1], sira: i, sonraki: UN[i + 1] ? { ad: UN[i + 1][1], kalan: Math.round((UN[i + 1][0] - puan) * 10) / 10 } : null, milli: puan >= 40 }; }

/* ══ SÖZLEŞME ══ kulüp gerçek bir hedef ister: son haftalarının ortalamasından biraz fazlası, asla sıçrama değil */
export function sozlesmeOner({ sonHaftalar = [], planSaat = 20, zorluk = 1, zayif = null, hafta = 6 }) { const l = sonHaftalar.filter((n) => n > 0); const ort = l.length ? l.reduce((a, b) => a + b, 0) / l.length / 60 : planSaat * 0.6; /* koşul kişinin kendi ortalamasından kurulur: rahat, dengeli, iddialı */ const kat = [0.8, 0.95, 1.1][Math.max(0, Math.min(2, zorluk))]; const saat = Math.max(3, Math.min(45, Math.round(Math.max(ort, 2.5) * kat * 2) / 2)); return { saat, hafta, gereken: Math.max(1, Math.ceil(hafta * 0.66)), ders: zayif, dersDk: zayif ? Math.max(40, Math.round((saat * 60 * [0.1, 0.12, 0.16][Math.max(0, Math.min(2, zorluk))]) / 10) * 10) : 0, zorluk }; }
/* haftaDk(i) o haftanın dakikası, dersDk(i) zayıf dersin dakikası; hedef haftaların onda yedisi yeter: hasta olunan hafta sözleşme yakmaz */
export function sozlesmeDurum(s, { haftaDk, dersDk = () => 0, gecen = 0 }) { let tut = 0; const h = []; for (let i = 0; i < Math.min(gecen, s.hafta); i++) { const ok = haftaDk(i) >= s.saat * 60 && (!s.ders || dersDk(i) >= s.dersDk); h.push(ok); if (ok) tut++; } const kalan = s.hafta - h.length; return { haftalar: h, tut, gereken: s.gereken, kalan, sonuc: tut >= s.gereken ? "tuttu" : tut + kalan < s.gereken ? "tutmadi" : "suruyor" }; }

/* ══ BÖLÜMLER ══ her on gerçek saat hikâyenin bir bölümünü açar */
export const BOLUM = [
  ["Boş tribün", "İlk antrenmana üç kişi geldi, biri de yanlış sahaya. Sen yine de tahtayı kurdun."],
  ["Malzemeci", "Kulübün eski malzemecisi her sabah ışığı senden önce yakıyor. Bugün ilk kez sana çay bıraktı."],
  ["Tek satırlık haber", "Yerel gazete adını yanlış yazdı. Kesip dolabına yapıştırdın."],
  ["Yağmurlu salı", "Kimse çalışmak istemedi. Sen başladın, on dakika sonra saha doldu."],
  ["İlk telefon", "Tanımadığın bir numara. Karşıdaki yalnız bir şey sordu: her gün mü böyle çalışıyorsunuz?"],
  ["Eski yardımcı", "Yıllar önce bırakan yardımcı antrenör tribüne oturdu. Çıkışta defterini istedi."],
  ["Komşu masa", "Bir federasyon toplantısında yanına, en sert rakibin oturdu. İkiniz de not aldınız."],
  ["Işıklar", "Konuların yandıkça haritada yolunu görmeye başladın. Karanlık yerler artık korkutmuyor."],
  ["Kötü sonuç", "Bir sınav beklediğin gibi gitmedi. Soyunma odasında kimse konuşmadı; sen hatayı tahtaya yazdın."],
  ["Geri dönüş", "Aynı soru yeniden geldi. Bu kez herkes sana baktı ve sen gülümsedin."],
  ["Havaalanı", "Kalem, defter, bir çanta kitap. Uçakta herkes uyurken bir konu daha bitti."],
  ["Yabancı dil", "Basın toplantısında çevirmeni beklemedin. Cümlen kısaydı ama senindi."],
  ["Arabulucu", "İki oyuncun aynı mevki için kavga etti. Masaya oturttun, ikisine de birer görev verdin."],
  ["Gece uçuşu", "Aşağıda şehirlerin ışıkları. Hangisini senin yaktığını biliyorsun."],
  ["Büyük kapı", "Çocukken duvarından atladığın stadın ana kapısından girdin. Bekçi adını biliyordu."],
  ["Ret", "Büyük bir teklifi geri çevirdin. Sebebini yalnız sen biliyorsun: burada işin bitmedi."],
  ["Koro", "Tribün ilk kez senin adını söyledi. Sen saatine baktın, antrenmana yirmi dakika vardı."],
  ["Millî forma", "Zarfın içinde bir bayrak rengi, bir de tarih. Ülken seni bekliyor."],
  ["Kura gecesi", "Toplar döndü. En zor grup size düştü. Yardımcın güldü: başka türlüsü sana yakışmazdı."],
  ["Uzatma", "Doksan dakika yetmedi. Yılın bütün sabahları o on beş dakikaya sığdı."],
  ["Masanın başı", "Bir zamanlar kapısında beklediğin salonda söz sırası sende. Mikrofonun ışığı yandı."],
  ["Son düdük", "Sahanın ortasında durdun. Boş tribünü, üç kişilik ilk antrenmanı düşündün."],
];
export function bolumler(toplamDk) { const n = Math.floor(Math.max(0, toplamDk) / 600); const acik = Math.min(BOLUM.length, n + 1); return { acik, no: acik, ad: BOLUM[acik - 1][0], yazi: BOLUM[acik - 1][1], kalan: acik >= BOLUM.length ? 0 : 600 - (Math.max(0, toplamDk) % 600), toplam: BOLUM.length }; }
