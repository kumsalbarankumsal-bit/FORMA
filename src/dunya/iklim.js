/* ŞEHRİN HAVASI · haftanın şehrinde bugün hava nasıl. Gerçek tahmin değildir: o şehrin bu aydaki olağan iklimine göre güne bir kez, tohumlu seçilir.
   Masanın camı, tribünün sesi ve koltukların rengi buradan gelir. Saf hesap. */
import { tohumla } from "./turnuva.js";
/* [yağış olasılığı ×4 mevsim], [derece ×4 mevsim], kar, sis; mevsim: kış, bahar, yaz, güz (kuzeye göre) */
const SINIF = {
  kuzey: [[0.60, 0.50, 0.46, 0.58], [5, 10, 17, 11], 1, 0.14], orta: [[0.46, 0.44, 0.44, 0.40], [2, 11, 21, 10], 1, 0.16], kara: [[0.36, 0.36, 0.30, 0.30], [-3, 10, 24, 10], 1, 0.08],
  akdeniz: [[0.48, 0.32, 0.09, 0.38], [10, 15, 27, 18], 0, 0.05], col: [[0.05, 0.04, 0.01, 0.02], [20, 29, 36, 29], 0, 0], tropik: [[0.14, 0.42, 0.58, 0.55], [27, 28, 26, 27], 0, 0.03],
  muson: [[0.05, 0.24, 0.78, 0.34], [20, 29, 29, 27], 0, 0.10], guney: [[0.34, 0.36, 0.38, 0.36], [24, 18, 12, 18], 0, 0.07], bati: [[0.30, 0.14, 0.02, 0.08], [14, 17, 23, 20], 0, 0.10],
  yaylaG: [[0.64, 0.24, 0.05, 0.26], [12, 11, 8, 12], 0, 0.05], yaylaK: [[0.06, 0.22, 0.64, 0.34], [14, 18, 18, 16], 0, 0.06], bozkir: [[0.28, 0.30, 0.03, 0.12], [3, 16, 28, 15], 1, 0.03], buz: [[0.60, 0.48, 0.44, 0.58], [0, 4, 11, 4], 1, 0.08] };
const YER = { kuzey: "ypres liverpool dublin sheffield middlesbrough hamburg gdansk", orta: "viyana zagreb berlin paris zurih bern lyon", kara: "pristine kiev tiraspol erivan seul pekin", akdeniz: "tunus beyrut roma barselona coimbra istanbul napoli ev", col: "cidde portsaid hartum bagdat", tropik: "monrovia benin akra kigali sansalvador portauprince abidjan dakar", muson: "dakka kalkuta thimphu", guney: "robben saopaulo buenosaires rio montevideo santiago", bati: "losangeles", yaylaG: "lapaz", yaylaK: "meksiko", bozkir: "tahran kabil", buz: "reykjavik" };
const SEHIR_SINIF = Object.fromEntries(Object.entries(YER).flatMap(([k, l]) => l.split(" ").map((id) => [id, k])));
const HAL = { acik: "açık hava", bulut: "bulutlu", cise: "ince yağmur", yagmur: "yağmurlu", saganak: "sağanak", kar: "kar yağıyor", sis: "sisli", toz: "sıcak ve tozlu" };
/* camda ne olur: yağmur, kar, sis, dışarının sıcaklığı */
const CAM = { acik: [0, 0, 0], bulut: [0, 0, 0.12], cise: [0.55, 0, 0.08], yagmur: [1, 0, 0], saganak: [1.32, 0, 0.1], kar: [0.18, 0.85, 0.1], sis: [0.3, 0, 0.85], toz: [0, 0, 0.35] };
export function sehirHava(s, gun) {
  if (!s || !gun) return null; const [ol, der, kar, sis] = SINIF[SEHIR_SINIF[s.id] || "orta"]; const ay = Number(gun.slice(5, 7)), m = Math.floor((ay % 12) / 3); const r = tohumla(`iklim|${s.id}|${gun}`); const a = r(), b = r(), c = r(); const derece = Math.round(der[m] + (b - 0.5) * 8);
  let id = "acik"; if (a < ol[m]) id = kar && derece <= 1 ? "kar" : c < 0.34 ? "cise" : c < 0.82 ? "yagmur" : "saganak"; else if (c < sis) id = "sis"; else if (SEHIR_SINIF[s.id] === "col" && c > 0.6) id = "toz"; else if (c > 0.5) id = "bulut";
  const [yg, kr, si] = CAM[id]; return { id, ad: HAL[id], derece, yg, kr, si, yazi: `${HAL[id]}, ${derece} derece` };
}
/* şehrin kıtası: tribünün davulları ve radyo bundan seçilir */
export function kitaBul(yer) { if (!yer) return "avrupa"; const [x, y] = yer; if (x < -30) return y > 12 ? "kuzey" : "guney"; if (y < -8 && x > 105) return "okyanus"; if (x > 34.4 && y < 46 && !(x < 52 && y < 12)) return "asya"; return y < 37.2 ? "afrika" : "avrupa"; }
