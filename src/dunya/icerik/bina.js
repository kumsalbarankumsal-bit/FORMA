/* KULÜP BİNASI · altmış eski ekranın yaşadığı on iki oda. Ekran kimliği "sekme" ya da "sekme:alt" (App.jsx FM_NAV ile aynı).
   Odaların ve eşyaların görüntüdeki yerleri arac/oda/bina.py "veri" çıktısından gelir; hesap saftır, yalnız gösterir. */
import YER from "../veri/bina.json";
export const ODALAR = {
  yonetim: ["Başkanlık katı", "Künye, kasa defteri, transfer dosyaları", ["kulup:kunye", "kulup:td", "kulup:finans", "kulup:transfer", "kulup:tesis", "kulup:veri"]],
  muze: ["Kupa müzesi", "İlk günden beri kazandığın her şey", ["muze", "kupalar", "koleksiyon", "arsiv"]],
  kutuphane: ["Kütüphane", "Kitapların, kaynakların, kelimelerin", ["kitaplik", "kelime", "dunya", "yazi", "kaynakca"]],
  dinlenme: ["Dinlenme odası", "Uyku, alışkanlık, müzik, sevdiklerin", ["uyku", "rutin", "muzik", "sevdiklerim", "sozler"]],
  taktik: ["Taktik odası", "Bugünün antrenmanı, haftanın kapanışı", ["taktik", "bugun", "kapanis", "motivasyon"]],
  analiz: ["Analiz merkezi", "Konu haritası, tekrarlar, ölçümler", ["konu", "kuyruk", "anlatma", "bakim", "dinleme", "kulup:olcum", "sistem"]],
  kasa: ["Kasa dairesi", "Paketler, sandık, çark, envanter", ["paket", "sandik", "envanter", "guc", "tezgah"]],
  hocalar: ["Hocalar odası", "Ekin, lig tablosu, Boğaziçi Yolu", ["nate", "kulup:antrenor", "yol", "ustalik", "lig", "meydan", "kulup:ekip"]],
  soyunma: ["Soyunma odası", "Takımın, oyuncu kartın, sosyal medya", ["kadro", "profil", "sosyal"]],
  tunel: ["Tünel", "Maç merkezi, hızlı maç, turnuvalar", ["mac", "mac:hizli", "turnuva"]],
  pano: ["Giriş holü", "Duyurular, görevler, teslimler", ["ajanda", "teslim", "sayim", "gorevler", "gorev", "etkinlik", "bulten", "lobi"]],
  magaza: ["Kulüp mağazası", "Sezon bileti, kulüp kimliği", ["sezon", "magaza", "kulup:kimlik"]],
};
/* binada soldan sağa, üst kattan alta */ export const KATLAR = [["yonetim", "muze", "kutuphane", "dinlenme"], ["taktik", "analiz", "kasa", "hocalar"], ["soyunma", "tunel", "pano", "magaza"]]; export const ODA_SIRA = KATLAR.flat(); export const BINA_YER = YER;
const EKRAN_ODA = Object.fromEntries(Object.entries(ODALAR).flatMap(([o, q]) => q[2].map((e) => [e, o])));
export const ekranKod = (s, a) => (a && EKRAN_ODA[`${s}:${a}`] ? `${s}:${a}` : EKRAN_ODA[s] ? s : EKRAN_ODA[`${s}:${a}`] ? `${s}:${a}` : null);
export const odaBul = (s, a) => EKRAN_ODA[ekranKod(s, a)] || (s === "kulup" ? "yonetim" : null);
/* eşyanın kutusu; çark ve sandık aynı ekrana açılır */ const ES = { kuyruk: ["kuyruk"], sandik: ["sandik", "cark"] };
export const kutular = (oda, e) => (ES[e] || [e]).map((k) => (YER.esya[oda] || {})[k]).filter(Boolean);
const FAZ = (n, a) => `${n} ${a}`;
/* odaların canlı hâli: { ekran: [yazı, bekliyor mu] }; bekleyeni olan odanın ışığı yanar */
export function binaDurum({ d, od, bugun, yard = {}, mac, ad }) {
  const o = {}, koy = (k, f) => { try { const q = f(); if (q) o[k] = q; } catch (e) {} }; const b = (od && od.bildirim) || {};
  koy("paket", () => (b.paket ? [FAZ(b.paket, "paket açılmayı bekliyor"), 1] : od && ["Sıradaki paket çalışarak gelir", 0])); koy("sandik", () => (b.sandik ? ["Sandık açılmaya hazır", 1] : b.cark ? [FAZ(od.cark.hak, "çark hakkın var"), 1] : null));
  koy("sezon", () => (b.sezon ? [FAZ(b.sezon, "ödül toplanmayı bekliyor"), 1] : null)); koy("gorevler", () => (b.gorev ? [FAZ(b.gorev, "görevin ödülü hazır"), 1] : null)); koy("etkinlik", () => (b.etk ? [FAZ(b.etk, "etkinlik ödülü hazır"), 1] : null)); koy("yol", () => (b.yol2 ? [FAZ(b.yol2, "ödül hazır"), 1] : null));
  koy("kuyruk", () => (b.vade ? [FAZ(b.vade, "madde tekrar bekliyor"), 1] : ["Bekleyen tekrar yok", 0])); koy("kelime", () => { const n = yard.kelime(); return n ? [FAZ(n, "kelime tekrar bekliyor"), 1] : null; });
  koy("ajanda", () => { const l = (d.gorevler || []).filter((g) => !g.bitti), n = l.filter((g) => !g.tarih || g.tarih <= bugun).length; return n ? [FAZ(n, "iş bugün seni bekliyor"), 1] : l.length ? [FAZ(l.length, "açık iş, hiçbiri bugüne değil"), 0] : null; });
  koy("teslim", () => { const t = yard.teslim().find((q) => q.kod !== "bitti" && q.kalan >= 0); return t ? [`${t.ad}: ${t.kalan === 0 ? "bugün" : `${t.kalan} gün`}`, t.kalan <= 7 || t.gecikme > 0 ? 1 : 0] : null; });
  koy("kapanis", () => { const g = new Date(bugun + "T12:00:00").getDay(); if (g !== 0) return null; const l = (d.kapanislar || []).slice(-1)[0]; return l && l.tarih && l.tarih >= yard.haftaBas ? null : ["Bugün pazar, haftayı kapat", 1]; });
  koy("mac", () => { if (!mac || mac.tatil) return null; return [`${ad} ${mac.biz}–${mac.onlar} ${mac.rakip.ad}`, mac.durum === "canli" ? 1 : 0]; });
  koy("kadro", () => [FAZ((d.oyuncular || []).length, "oyuncu"), 0]); koy("koleksiyon", () => [`${od.koleksiyon.kart} / ${od.koleksiyon.kartToplam} kart`, 0]); koy("kupalar", () => [`${od.kupa.sayi} / ${od.kupa.toplam} kupa`, 0]); koy("muze", () => { const n = ((d.arsiv || {}).kupalar || []).length; return n ? [FAZ(n, "kupa müzede"), 0] : null; });
  koy("kitaplik", () => { const k = (d.kitaplar || []).find((q) => q.durum === "okunuyor"); return k ? [`Okuduğun: ${k.ad}`, 0] : null; }); koy("uyku", () => { const u = (d.uyku || []).find((q) => q && q.tarih === bugun); return u && u.sure ? [`Bu gece ${String(Math.round(u.sure * 10) / 10).replace(".", ",")} saat uyudun`, 0] : null; });
  return o;
}
export const odaOzet = (oda, dr) => { const l = ODALAR[oda][2].map((e) => dr[e] && [e, ...dr[e]]).filter(Boolean); const b = l.filter((q) => q[2]); return { bekle: b.length, yazi: b.length ? b[0][1] : l.length ? l[0][1] : "", l }; };
