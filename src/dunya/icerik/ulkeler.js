/* MİLLÎ TAKIMLAR · hocaya görev verebilecek ülkeler. Her satır: ad | kıta | başkent | boylam, enlem | futbol gücü (40–94) | üç renk | dosya notları.
   Dosya notları ülkenin diplomasi tarihinden kısa, doğrulanabilir bilgilerdir; güncel siyaset yorumu, tartışmalı sınır ya da sayı konmaz.
   Güç yalnız oyundaki sıradır: küçük ülkeler ilk arayanlardır, büyükler hocanın itibarını bekler. */
const S = `
San Marino|avrupa|San Marino|12.45,43.94|40|#5eb6e4,#ffffff,#d9b24a|Dünyanın en eski cumhuriyetlerinden biri; gelenek kuruluşunu 301 yılına koyar.|Devletin başında altı ayda bir seçilen iki kişi vardır: Kaptan Naipler.
Andorra|avrupa|Andorra la Vella|1.52,42.51|42|#10069f,#fedd00,#d50032|Devlet başkanlığını iki eş prens paylaşır: Fransa cumhurbaşkanı ve Urgell piskoposu.|1993'te hem ilk anayasasını kabul etti hem Birleşmiş Milletler'e katıldı.
Lihtenştayn|avrupa|Vaduz|9.52,47.14|41|#002b7f,#ce1126,#ffd83d|Denize kıyısı yok, komşularının da yok. Dünyada böyle iki ülke var, öbürü Özbekistan.|Ordusunu 1868'de kaldırdı.
Malta|avrupa|Valletta|14.51,35.90|47|#ffffff,#cf142b,#9aa1ab|Aralık 1989'daki Malta zirvesinde Bush ve Gorbaçov Soğuk Savaş'ın bittiğini konuştu.|2004'te Avrupa Birliği'ne katıldı.
Faroe Adaları|avrupa|Tórshavn|-6.77,62.01|50|#ffffff,#0065bd,#ed2939|Danimarka Krallığı'nın özerk parçasıdır, Avrupa Birliği'ne üye değildir.|1990'daki ilk resmî maçında Avusturya'yı 1–0 yendi.
Lüksemburg|avrupa|Lüksemburg|6.13,49.61|57|#ed2939,#ffffff,#00a1de|Schengen Anlaşması 1985'te bu ülkenin Schengen köyünün açığında, bir gemide imzalandı.|Avrupa Birliği Adalet Divanı burada.
Estonya|avrupa|Tallinn|24.75,59.44|56|#0072ce,#000000,#ffffff|2007'de ülke çapındaki parlamento seçiminde internetten oy kullandıran ilk ülke oldu.|NATO'nun siber savunma merkezi Tallinn'de.
Letonya|avrupa|Riga|24.11,56.95|55|#9e3039,#ffffff,#5e1a20|23 Ağustos 1989'da Baltık Yolu buradan geçti: üç ülke el ele bir insan zinciri kurdu.|2004'te hem NATO'ya hem Avrupa Birliği'ne katıldı.
Litvanya|avrupa|Vilnius|25.28,54.69|56|#fdb913,#006a44,#c1272d|11 Mart 1990'da bağımsızlığını ilan eden ilk Sovyet cumhuriyeti oldu.|Baltık Yolu'nun güney ucu Vilnius'tu.
Moldova|avrupa|Kişinev|28.86,47.01|54|#0046ae,#ffd200,#cc092f|1992'de Birleşmiş Milletler'e katıldı.|2022'de Avrupa Birliği'ne aday ülke oldu.
Kuzey Makedonya|avrupa|Üsküp|21.43,42.00|66|#d20000,#ffe600,#ffffff|2018'deki Prespa Anlaşması'yla adını değiştirdi ve Yunanistan'la yıllar süren isim anlaşmazlığını bitirdi.|2020'de NATO'nun otuzuncu üyesi oldu.
Kosova|avrupa|Priştine|21.17,42.67|62|#244aa5,#d0a650,#ffffff|2008'de bağımsızlığını ilan etti; tanıyan ülkeler de var, tanımayanlar da.|Uluslararası Adalet Divanı 2010'da ilanın uluslararası hukuku ihlal etmediği görüşünü verdi.
Azerbaycan|avrupa|Bakü|49.87,40.41|58|#0092bc,#e4002b,#00af66|2024'te iklim zirvesi COP29'a Bakü ev sahipliği yaptı.|1992'de Birleşmiş Milletler'e katıldı.
Kazakistan|avrupa|Astana|71.43,51.13|59|#00afca,#fec50c,#ffffff|Sovyetler Birliği'nden kalan nükleer silahları 1995'e kadar topraklarından çıkardı.|Semipalatinsk'teki deneme alanını 1991'de kapattı.
İzlanda|avrupa|Reykjavik|-21.90,64.15|66|#02529c,#dc1e35,#ffffff|1986'da Reagan ve Gorbaçov Reykjavik'te nükleer silahları konuştu; anlaşma çıkmadı ama yol açıldı.|NATO'nun kurucularından, kendi ordusu yok.
İrlanda|avrupa|Dublin|-6.26,53.35|71|#169b62,#ff883e,#ffffff|1958'den beri Birleşmiş Milletler barış gücünde aralıksız askeri var.|Askerî ittifaklara katılmayan bir ülke.
Kuzey İrlanda|avrupa|Belfast|-5.93,54.60|66|#00843d,#ffffff,#c8102e|1998 Hayırlı Cuma Anlaşması otuz yıllık çatışmayı bitirdi, sonra iki tarafta birden oylandı.|Nobel Barış Ödülü 1998'de bu anlaşmanın iki mimarına verildi.
Galler|avrupa|Cardiff|-3.18,51.48|73|#c8102e,#00ab39,#ffffff|1997'de yüzde birden az farkla kendi meclisini kurmaya karar verdi.|Millî takımı 2022'de altmış dört yıl sonra Dünya Kupası'na döndü.
İskoçya|avrupa|Edinburgh|-3.19,55.95|75|#0b2d6b,#ffffff,#f2c230|2014'teki bağımsızlık oylamasında yüzde 55 hayır çıktı, katılım yüzde 85'e yaklaştı.|1872'deki ilk resmî millî maç İskoçya ile İngiltere arasında oynandı, 0–0 bitti.
Arnavutluk|avrupa|Tiran|19.82,41.33|70|#e41e20,#000000,#ffffff|2009'da NATO'ya katıldı.|Soğuk Savaş'ta ülkeye yayılan küçük beton sığınakların binlercesi hâlâ duruyor.
Gürcistan|avrupa|Tiflis|44.79,41.72|71|#ffffff,#ff0000,#b9bfc9|2003'teki Gül Devrimi'nde göstericiler parlamentoya ellerinde güllerle girdi.|2023'te Avrupa Birliği'ne aday ülke oldu.
Slovenya|avrupa|Ljubljana|14.51,46.05|71|#ffffff,#0f8b4c,#005da4|1991'de bağımsızlığını ilan etti, savaş on gün sürdü.|2004'te hem NATO'ya hem Avrupa Birliği'ne katıldı.
Slovakya|avrupa|Bratislava|17.11,48.15|71|#0b4ea2,#ee1c25,#ffffff|1993'te Çekoslovakya savaşsız ikiye ayrıldı. Buna Kadife Ayrılık denir.|Başkenti Bratislava hem Avusturya'ya hem Macaristan'a sınırdır.
Bosna Hersek|avrupa|Saraybosna|18.41,43.86|67|#002395,#fecb00,#ffffff|1995 Dayton Anlaşması savaşı bitirdi ve ülkenin anayasasını da içine aldı.|Devlet başkanlığını üç kişi dönüşümlü yürütür.
Karadağ|avrupa|Podgorica|19.26,42.44|64|#c40308,#d3ae3b,#1d5e91|2006'da bağımsızlık oylaması yüzde 55 sınırını kıl payı geçti.|2017'de NATO'ya katıldı.
Bulgaristan|avrupa|Sofya|23.32,42.70|63|#ffffff,#00966e,#d62612|1908'de tam bağımsızlığını ilan etti.|2007'de Avrupa Birliği'ne katıldı.
Romanya|avrupa|Bükreş|26.10,44.43|73|#fcd116,#002b7f,#ce1126|2007'de Avrupa Birliği'ne katıldı.|1930'daki ilk Dünya Kupası'na gemiyle giden dört Avrupa takımından biriydi.
Macaristan|avrupa|Budapeşte|19.04,47.50|74|#cd2a3e,#436f4d,#ffffff|1989'da Avusturya sınırındaki telleri sökmeye başladı; Demir Perde'deki ilk gedik buydu.|1953'te İngiltere'yi Wembley'de 6–3 yendi.
Çekya|avrupa|Prag|14.42,50.09|75|#d7141a,#11457e,#ffffff|1989 Kadife Devrimi'nde meydanlar anahtar şıngırdatarak yönetimin gitmesini istedi.|1968'deki Prag Baharı tankla bastırılmıştı.
Yunanistan|avrupa|Atina|23.73,37.98|75|#0d5eaf,#ffffff,#7fb2e5|1896'daki ilk modern olimpiyat Atina'daydı.|1999'daki depremlerde Türkiye ile karşılıklı yardım iki ülke arasında deprem diplomasisi diye anıldı.
Sırbistan|avrupa|Belgrad|20.46,44.79|77|#c6363c,#0c4076,#ffffff|1961'de Bağlantısızlar Hareketi'nin ilk zirvesi Belgrad'da toplandı.|Tuna ile Sava başkentte buluşur.
Finlandiya|avrupa|Helsinki|24.94,60.17|67|#003580,#ffffff,#8fb6e8|1975'te otuz beş ülke Helsinki Nihai Senedi'ni burada imzaladı.|2023'te NATO'ya katıldı.
İsveç|avrupa|Stockholm|18.07,59.33|77|#fecc02,#006aa7,#ffffff|1972'de çevre üzerine ilk büyük Birleşmiş Milletler konferansı Stockholm'deydi.|2024'te NATO'ya katıldı ve iki yüzyıllık askerî tarafsızlığı bitti.
Norveç|avrupa|Oslo|10.75,59.91|79|#ba0c2f,#00205b,#ffffff|Nobel Barış Ödülü Oslo'da verilir.|1993 Oslo Anlaşmaları'na giden gizli görüşmelere ev sahipliği yaptı.
Danimarka|avrupa|Kopenhag|12.57,55.68|81|#c8102e,#ffffff,#8e0b20|1993'te belirlenen Kopenhag ölçütleri, Avrupa Birliği'ne aday ülkelerin uyması gereken koşullardır.|NATO'nun kurucularından.
Avusturya|avrupa|Viyana|16.37,48.21|78|#ed2939,#ffffff,#a81220|1961'de imzalanan Viyana Sözleşmesi, elçiliklerin dokunulmazlığını bugün de düzenler.|1955'te sürekli tarafsızlığını ilan etti.
İsviçre|avrupa|Bern|7.45,46.95|79|#da291c,#ffffff,#8f170f|Tarafsızlığı 1815'te Viyana Kongresi'nde tanındı.|Birleşmiş Milletler'e ancak 2002'de, halk oylamasıyla katıldı.
Polonya|avrupa|Varşova|21.01,52.23|76|#ffffff,#dc143c,#c9ced8|1989'daki Yuvarlak Masa görüşmeleri yönetimi seçime götürdü. O masa hâlâ sergileniyor.|1970'te Willy Brandt Varşova'da diz çöktü.
Ukrayna|avrupa|Kiev|30.52,50.45|78|#ffd700,#0057b7,#ffffff|1994 Budapeşte Memorandumu ile topraklarındaki nükleer silahlardan vazgeçti.|1945'te Birleşmiş Milletler'in kurucu üyeleri arasındaydı.
Türkiye|avrupa|Ankara|32.85,39.93|79|#e30a17,#ffffff,#a40610|1936 Montrö Sözleşmesi Boğazlardan geçişi bugün de düzenler.|1952'de NATO'ya katıldı.
Hırvatistan|avrupa|Zagreb|15.98,45.81|84|#ff0000,#ffffff,#171796|2013'te Avrupa Birliği'ne katıldı.|2018'de Dünya Kupası finali oynadığında bağımsızlığının yirmi yedinci yılıydı.
Belçika|avrupa|Brüksel|4.35,50.85|85|#ed2939,#fae042,#000000|NATO'nun ve Avrupa Komisyonu'nun merkezi Brüksel'de.|1914'te tarafsızlığının çiğnenmesi İngiltere'yi savaşa soktu.
Hollanda|avrupa|Amsterdam|4.90,52.37|88|#f36c21,#ffffff,#21468b|Uluslararası Adalet Divanı ve Uluslararası Ceza Mahkemesi Lahey'de.|1992 Maastricht Antlaşması Avrupa Birliği'ni kurdu.
Portekiz|avrupa|Lizbon|-9.14,38.72|89|#c8102e,#046a38,#ffe900|2007'de imzalanan Lizbon Antlaşması Avrupa Birliği'nin bugünkü işleyişini kurdu.|1974 Karanfil Devrimi'nde askerlerin tüfeklerine karanfil takıldı.
İtalya|avrupa|Roma|12.50,41.90|87|#0064aa,#ffffff,#008c45|1957 Roma Antlaşmaları Avrupa Ekonomik Topluluğu'nu kurdu.|Uluslararası Ceza Mahkemesi'nin tüzüğü 1998'de Roma'da kabul edildi.
Almanya|avrupa|Berlin|13.40,52.52|89|#ffffff,#000000,#dd0000|9 Kasım 1989 gecesi Berlin Duvarı açıldı.|1990'da birleşme, iki Almanya ve dört devletin İki Artı Dört Antlaşması'yla mümkün oldu.
İngiltere|avrupa|Londra|-0.13,51.51|91|#ffffff,#cf081f,#1d2f6f|Birleşmiş Milletler Genel Kurulu ilk kez Ocak 1946'da Londra'da toplandı.|Futbolun ilk ortak kuralları 1863'te burada yazıldı.
İspanya|avrupa|Madrid|-3.70,40.42|93|#c60b1e,#ffc400,#1b2a5e|1991 Madrid Konferansı İsrail ile Arap komşularını yüz yüze görüşmeye oturttu.|1978 Anayasası diktatörlükten demokrasiye geçişi tamamladı.
Fransa|avrupa|Paris|2.35,48.86|93|#0b2a6f,#ffffff,#ed2939|1963 Élysée Antlaşması, üç savaş görmüş Fransa ile Almanya'yı düzenli görüşmeye bağladı.|2015 Paris Anlaşması iklim için ortak bir hedef koydu.
Bhutan|asya|Timbu|89.64,27.47|40|#ff4e12,#ffd520,#ffffff|Kalkınmayı gayrisafi millî mutlulukla da ölçer.|2002'de Dünya Kupası finaliyle aynı gün, dünya sıralamasının son iki takımı Timbu'da oynadı: Bhutan Montserrat'ı 4–0 yendi.
Moğolistan|asya|Ulanbatur|106.91,47.92|43|#c4272f,#015197,#f9cf02|1992'de topraklarını nükleer silahtan arınmış bölge ilan etti.|İki büyük komşusunun yanına uzak dostlar ekleyen siyasetine üçüncü komşu der.
Singapur|asya|Singapur|103.82,1.35|53|#ef3340,#ffffff,#b0121e|2018'de Amerika ve Kuzey Kore liderleri ilk kez burada görüştü.|1965'te Malezya'dan ayrılarak bağımsız oldu.
Tayland|asya|Bangkok|100.50,13.76|60|#2d2a4a,#a51931,#ffffff|ASEAN 1967'de Bangkok Bildirisi'yle kuruldu.|Güneydoğu Asya'da sömürgeleştirilmemiş tek ülkedir.
Vietnam|asya|Hanoi|105.85,21.03|59|#da251d,#ffff00,#a5150f|1973 Paris Barış Anlaşması Amerika'nın savaştan çekilmesini düzenledi.|1995'te ASEAN'a katıldı.
Endonezya|asya|Cakarta|106.83,-6.21|61|#ff0000,#ffffff,#a50000|1955 Bandung Konferansı'nda Asya ve Afrika'dan yirmi dokuz ülke buluştu.|ASEAN'ın merkezi Cakarta'da.
Hindistan|asya|Yeni Delhi|77.21,28.61|54|#0a4da2,#ff9933,#138808|Bağlantısızlar Hareketi'nin kurucularından.|1954'te Çin'le imzaladığı metin, barış içinde bir arada yaşamanın beş ilkesini koydu.
Kırgızistan|asya|Bişkek|74.59,42.87|56|#e8112d,#ffef00,#a80b1f|1992'de Birleşmiş Milletler'e katıldı.|Dünya Göçebe Oyunları ilk kez 2014'te burada yapıldı.
Özbekistan|asya|Taşkent|69.24,41.30|70|#0099b5,#ffffff,#1eb53a|1966 Taşkent Bildirisi Hindistan ile Pakistan arasındaki savaşı bitirdi.|Denize ulaşmak için en az iki sınır geçmek gerekir.
Ürdün|asya|Amman|35.93,31.95|68|#ce1126,#ffffff,#007a3d|1994'te İsrail'le barış antlaşması imzaladı.|2004 Amman Mesajı İslam dünyasında hoşgörü çağrısı olarak yayımlandı.
Umman|asya|Maskat|58.41,23.59|60|#db161b,#ffffff,#008000|Sessiz arabulucu diye bilinir: Amerika ile İran'ın 2013'teki gizli görüşmeleri burada yapıldı.|1971'de Birleşmiş Milletler'e katıldı.
BAE|asya|Abu Dabi|54.37,24.45|64|#ffffff,#ef3340,#009639|2023'te iklim zirvesi COP28 Dubai'deydi.|Uluslararası Yenilenebilir Enerji Ajansı'nın merkezi Abu Dabi'de.
Irak|asya|Bağdat|44.37,33.31|67|#007a3d,#ffffff,#ce1126|OPEC 1960'ta Bağdat'ta kuruldu.|2007'de savaşın ortasında Asya Kupası'nı kazandı, bütün ülke birlikte kutladı.
Katar|asya|Doha|51.53,25.29|68|#8a1538,#ffffff,#5b0c25|2022 Dünya Kupası'na ev sahipliği yaptı.|Dünya Ticaret Örgütü'nün Doha Turu 2001'de burada başladı.
Suudi Arabistan|asya|Riyad|46.72,24.69|70|#006c35,#ffffff,#0a4a29|İslam İşbirliği Teşkilatı'nın merkezi Cidde'de.|2022'de Dünya Kupası'nı kazanacak Arjantin'i ilk maçta 2–1 yendi.
Avustralya|asya|Canberra|149.13,-35.28|76|#ffcd00,#00843d,#ffffff|1959 Antarktika Antlaşması'nı ilk imzalayan on iki ülkeden biri.|1951'den beri Yeni Zelanda ve Amerika'yla ANZUS ittifakında.
Güney Kore|asya|Seul|126.98,37.57|79|#e4002b,#ffffff,#0f4c8a|1953'te ateşkes imzalandı, barış antlaşması hiç imzalanmadı.|1991'de Kuzey Kore'yle aynı gün Birleşmiş Milletler'e katıldı.
Japonya|asya|Tokyo|139.69,35.69|82|#0b1f6b,#ffffff,#bc002d|1997 Kyoto Protokolü sera gazlarına ilk bağlayıcı sınırları koydu.|1951 San Francisco Antlaşması'yla savaş hâli resmen bitti.
Cibuti|afrika|Cibuti|43.15,11.59|42|#6ab2e7,#12ad2b,#ffffff|Amerika, Fransa, Çin, Japonya ve İtalya'nın üsleri aynı küçük ülkede yan yana durur.|1977'de bağımsız oldu.
Botsvana|afrika|Gaborone|25.92,-24.65|52|#75aadb,#000000,#ffffff|1966'da bağımsız olduğundan beri seçimleri aralıksız yapıldı.|Güney Afrika Kalkınma Topluluğu'nun merkezi Gaborone'de.
Namibya|afrika|Windhoek|17.08,-22.56|56|#003580,#d21034,#009543|1990'da, Birleşmiş Milletler'in gözetlediği seçimin ardından bağımsız oldu.|Anayasası çevrenin korunmasını devletin görevi sayan ilklerden.
Etiyopya|afrika|Addis Ababa|38.75,9.03|53|#078930,#fcdd09,#da121a|Afrika Birliği'nin merkezi Addis Ababa'da.|Milletler Cemiyeti'nin ve Birleşmiş Milletler'in ilk Afrikalı üyelerinden.
Ruanda|afrika|Kigali|30.06,-1.95|54|#00a1de,#fad201,#20603d|2016 Kigali Değişikliği iklimi ısıtan soğutucu gazların azaltılmasını kurala bağladı.|Parlamentosunda kadınların oranı dünyadaki en yükseklerden.
Kenya|afrika|Nairobi|36.82,-1.29|57|#bb0000,#006600,#ffffff|Birleşmiş Milletler Çevre Programı'nın merkezi Nairobi'de.|1963'te bağımsız oldu.
Madagaskar|afrika|Antananarivo|47.51,-18.88|59|#fc3d32,#007e3a,#ffffff|1960'ta bağımsız oldu.|Yabani canlılarının büyük bölümü dünyanın başka hiçbir yerinde yaşamaz.
Yeşil Burun|afrika|Praia|-23.51,14.93|67|#003893,#ffffff,#cf2027|1975'te bağımsız oldu.|Yarım milyonluk ada ülkesi 2026 Dünya Kupası'na katılma hakkı kazandı.
Gana|afrika|Akra|-0.19,5.60|72|#ffffff,#fcd116,#006b3f|1957'de bağımsız oldu, Afrika birliği düşüncesinin öncülerinden.|Birleşmiş Milletler'in yedinci genel sekreteri Kofi Annan Ganalıydı.
Kamerun|afrika|Yaoundé|11.52,3.87|73|#007a5e,#ce1126,#fcd116|Uluslararası Adalet Divanı 2002'de Bakassi'yi Kamerun'a verdi; Nijerya kararı uyguladı ve çekildi.|1990'da çeyrek finale çıkan ilk Afrika takımı oldu.
Fildişi Sahili|afrika|Yamoussoukro|-5.28,6.83|77|#ff8200,#ffffff,#009a44|2005'te Dünya Kupası'na giden millî takım, soyunma odasından canlı yayında diz çöküp iç savaşın bitmesini istedi.|Başkenti Yamoussoukro, en büyük şehri Abidjan'dır.
Tunus|afrika|Tunus|10.18,36.81|72|#e70013,#ffffff,#8e000c|2015 Nobel Barış Ödülü, krizde tarafları konuşturan dört sivil kuruluşa verildi.|Arap Birliği'nin merkezi 1979'dan 1990'a kadar Tunus'taydı.
Cezayir|afrika|Cezayir|3.06,36.75|77|#ffffff,#006233,#d21034|1981'de Amerika ile İran arasındaki rehine krizi Cezayir Bildirisi'yle çözüldü.|1962'de Evian Anlaşmaları'ndan sonra bağımsız oldu.
Mısır|afrika|Kahire|31.24,30.04|76|#ce1126,#ffffff,#000000|Arap Birliği'nin merkezi Kahire'de.|1978 Camp David görüşmeleri İsrail'le barış antlaşmasına götürdü.
Nijerya|afrika|Abuja|7.49,9.06|77|#008751,#ffffff,#00512f|Batı Afrika Devletleri Ekonomik Topluluğu ECOWAS'ın merkezi Abuja'da.|1960'ta bağımsız oldu ve aynı yıl Birleşmiş Milletler'e katıldı.
Senegal|afrika|Dakar|-17.44,14.69|80|#ffffff,#00853f,#fdef42|2002 Dünya Kupası'nın açılış maçında son şampiyon Fransa'yı yendi.|1960'ta bağımsız oldu, bugüne kadar hiç askerî darbe görmedi.
Güney Afrika|afrika|Pretoria|28.19,-25.75|72|#ffb81c,#007749,#000000|Kendi yaptığı nükleer silahları kendi isteğiyle söken ilk ülke.|1994'te ilk kez herkes oy kullandı; kuyruklar kilometrelerceydi.
Fas|afrika|Rabat|-6.84,34.02|85|#c1272d,#006233,#ffffff|Afrika Birliği'ne otuz üç yıl aradan sonra 2017'de döndü.|2022'de Dünya Kupası'nda yarı finale çıkan ilk Afrika takımı oldu.
Haiti|kuzeyAmerika|Port-au-Prince|-72.34,18.54|61|#00209f,#d21034,#ffffff|1804'te, kölelerin ayaklanmasıyla kurulan ilk bağımsız devlet oldu.|1945'te Birleşmiş Milletler'in kurucu üyeleri arasındaydı.
Curaçao|kuzeyAmerika|Willemstad|-68.93,12.11|62|#002b7f,#f9e814,#ffffff|Hollanda Krallığı'nın özerk ülkelerinden.|2026 Dünya Kupası'na katılma hakkı kazanan en az nüfuslu ülke oldu.
Jamaika|kuzeyAmerika|Kingston|-76.79,18.00|67|#ffb915,#009b3a,#000000|Okyanus tabanını düzenleyen Uluslararası Deniz Yatağı Otoritesi Kingston'da.|1962'de bağımsız oldu.
Panama|kuzeyAmerika|Panama|-79.52,8.98|70|#da121a,#072357,#ffffff|1977 antlaşmalarıyla kanal 1999'un son günü Panama'ya geçti.|1826'da Simón Bolívar yeni cumhuriyetleri burada bir kongrede topladı.
Kosta Rika|kuzeyAmerika|San José|-84.08,9.93|70|#ce1126,#002b7f,#ffffff|1948'de ordusunu kaldırdı, 1949 Anayasası bunu kalıcı yaptı.|Barış Üniversitesi, Birleşmiş Milletler kararıyla 1980'de burada kuruldu.
Kanada|kuzeyAmerika|Ottawa|-75.70,45.42|77|#d80621,#ffffff,#8c0415|1997 Ottawa Sözleşmesi kara mayınlarını yasakladı.|Lester Pearson, Süveyş krizinde barış gücü fikriyle 1957'de Nobel Barış Ödülü aldı.
Meksika|kuzeyAmerika|Meksiko|-99.13,19.43|80|#006341,#ffffff,#c8102e|1967 Tlatelolco Antlaşması Latin Amerika'yı nükleer silahsız bölge yaptı.|Üç Dünya Kupası'na ev sahipliği yapan ilk ülke oldu.
ABD|kuzeyAmerika|Washington|-77.04,38.91|80|#ffffff,#0a3161,#b31942|Birleşmiş Milletler Antlaşması 1945'te San Francisco'da imzalandı.|1978'de Mısır ve İsrail liderleri Camp David'de on üç gün pazarlık etti.
Bolivya|guneyAmerika|Sucre|-65.26,-19.05|65|#007934,#ffe000,#d52b1e|1879'da başlayan savaşta deniz kıyısını yitirdi; bir donanması hâlâ var, gölde.|Uluslararası Adalet Divanı 2018'de Şili'yi kıyı için pazarlığa zorlayamayacağına karar verdi.
Venezuela|guneyAmerika|Karakas|-66.90,10.48|69|#7b1e3b,#ffcc00,#00247d|OPEC'in beş kurucusundan biri.|1811'de bağımsızlığını ilan etti.
Peru|guneyAmerika|Lima|-77.04,-12.05|70|#ffffff,#d91023,#9b0b19|1998'de Ekvador'la yüz yılı aşan sınır anlaşmazlığını antlaşmayla bitirdi.|Bu barışın bir parçası, sınırda iki ülkenin ortak doğa parkı oldu.
Şili|guneyAmerika|Santiago|-70.67,-33.45|71|#d52b1e,#0039a6,#ffffff|1984'te Arjantin'le Beagle Kanalı anlaşmazlığını Papa'nın arabuluculuğuyla çözdü.|Birleşmiş Milletler'in Latin Amerika ekonomi komisyonu Santiago'da.
Paraguay|guneyAmerika|Asunción|-57.58,-25.26|74|#d52b1e,#ffffff,#0038a8|MERCOSUR 1991'de Asunción Antlaşması'yla kuruldu.|İki resmî dili var: İspanyolca ve Guarani.
Ekvador|guneyAmerika|Kito|-78.47,-0.18|80|#ffdd00,#034ea2,#ed1c24|2008 Anayasası doğaya hak tanıyan ilk anayasa oldu.|Güney Amerika Uluslar Birliği'nin merkezi Kito'nun kuzeyindeydi.
Kolombiya|guneyAmerika|Bogotá|-74.07,4.71|84|#fcd116,#003893,#ce1126|2016'daki barış anlaşması halk oylamasında kıl payı reddedildi, taraflar masaya dönüp yeniden yazdı.|O yılın Nobel Barış Ödülü bu çaba için verildi.
Uruguay|guneyAmerika|Montevideo|-56.16,-34.90|84|#7bafd4,#ffffff,#000000|1930'daki ilk Dünya Kupası'na ev sahipliği yaptı ve kazandı.|MERCOSUR'un merkezi Montevideo'da.
Brezilya|guneyAmerika|Brasília|-47.88,-15.79|91|#ffdf00,#009739,#012169|1992 Rio Zirvesi'nde iklim ve biyolojik çeşitlilik sözleşmeleri imzaya açıldı.|Başkenti Brasília, boş bir yaylada dört yıldan kısa sürede kuruldu.
Arjantin|guneyAmerika|Buenos Aires|-58.38,-34.60|94|#75aadb,#ffffff,#fcbf49|1991'de Brezilya'yla ortak nükleer denetim kurumu ABACC'ı kurdu; iki rakip birbirinin tesislerini denetler.|1984'te Şili'yle dostluk antlaşması imzaladı.
Vanuatu|okyanusya|Port Vila|168.32,-17.73|42|#009543,#fdce12,#d21034|İklim değişikliği için Uluslararası Adalet Divanı'ndan görüş istenmesine öncülük etti.|1980'de bağımsız oldu, daha önce Fransa ve İngiltere birlikte yönetiyordu.
Samoa|okyanusya|Apia|-171.77,-13.83|41|#ce1126,#002b7f,#ffffff|2011'de tarih çizgisinin öbür yanına geçti: orada 30 Aralık 2011 hiç yaşanmadı.|1962'de Pasifik adaları içinde ilk bağımsız olan ülke.
Fiji|okyanusya|Suva|178.44,-18.14|46|#ffffff,#62b5e5,#002868|2017'deki iklim zirvesi COP23'e başkanlık eden ilk ada ülkesi oldu.|Birleşmiş Milletler barış gücüne nüfusuna göre en çok asker veren ülkelerden.
Papua Yeni Gine|okyanusya|Port Moresby|147.15,-9.44|44|#ce1126,#000000,#fcd116|Sekiz yüzden fazla dil konuşulur, dünyada en çok.|2001 Bougainville Barış Anlaşması iç savaşı bitirdi.
Yeni Zelanda|okyanusya|Wellington|174.78,-41.29|68|#ffffff,#000000,#b9bfc9|1893'te kadınlara genel seçimde oy hakkı tanıyan ilk ülke oldu.|1987'den beri limanlarına nükleer silah ya da nükleer enerjili gemi almıyor.`;
export const ULKE = S.trim().split("\n").map((s) => { const [ad, kita, baskent, yer, guc, renk, ...dosya] = s.split("|"); return { ad, kita, baskent, yer: yer.split(",").map(Number), guc: Number(guc), renk: renk.split(","), dosya }; });
const M = new Map(ULKE.map((u) => [u.ad, u])); export const ulkeAl = (ad) => M.get(ad) || null;
export const KITA_AD = { avrupa: "Avrupa", asya: "Asya", afrika: "Afrika", kuzeyAmerika: "Kuzey Amerika", guneyAmerika: "Güney Amerika", okyanusya: "Okyanusya" };
