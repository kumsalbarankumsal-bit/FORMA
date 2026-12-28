/* ELÇİ KADRO (20) · her dersin oyuncusu o kıtadaki elçin. Ne dediği gerçek kayda göre: son iki haftada kaç gün uğradığın, hangi şehrin ışığı titrediği. */
import { FORMA_NO, FORMA_AD } from "./evrenVeri.js";
import { KITA } from "./icerik/kitalar.js";
import { dersIliski } from "./yolculuk.js";
const SOZ = [
  "Kapıyı henüz açmadılar hocam. Beş dakika uğrasan aralık bırakırlar.",
  "Selam veriyorlar ama masaya oturmuyorlar. Bu hafta iki kısa ziyaret havayı değiştirir.",
  "Görüşmeler başladı. Bizi dinliyorlar, arayı açmayalım.",
  "Artık bizi havaalanında karşılıyorlar. Böyle iki hafta daha, ittifak imzalanır.",
  "İttifak sağlam. Tribünde senin atkını taşıyorlar.",
];
export function elci(H, did, konular) { const il = dersIliski(H, did), sog = (konular || []).filter((k) => k.did === did && k.sogur).sort((a, b) => a.guc - b.guc)[0]; const ad = FORMA_AD[did] || did;
  return { no: FORMA_NO[did], ad, kita: KITA[did].ad, unvan: il.kat >= 4 ? "Büyükelçin" : il.kat >= 2 ? "Elçin" : "Temsilcin", iliski: il, soz: SOZ[il.kat] + (sog ? ` ${sog.sehir} tarafında bir ışık titriyor, önce oraya bakalım.` : "") }; }
