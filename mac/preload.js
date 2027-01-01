// FORMA · sayfa ile Mac uygulaması arasındaki dar köprü. Sayfa yalnız bu işleri yapabilir.
const { contextBridge, ipcRenderer } = require("electron"); let gizli = false; ipcRenderer.on("forma:gizli", (_e, v) => { gizli = !!v; });
contextBridge.exposeInMainWorld("formaMac", {
  surum: "86",
  durum: (p) => ipcRenderer.send("forma:durum", p),
  oyun: (cb) => { const f = (_e, o) => cb(o || null); ipcRenderer.on("forma:oyun", f); ipcRenderer.send("forma:oyunIzle", true); return () => { ipcRenderer.removeListener("forma:oyun", f); ipcRenderer.send("forma:oyunIzle", false); }; }, // öndeki oyunun adı; değilse null
  goster: () => ipcRenderer.send("forma:goster"),
  duvar: (veri, ad) => ipcRenderer.invoke("forma:duvar", veri, ad),
  bosta: () => ipcRenderer.invoke("forma:bosta"),               // klavyeye ve fareye en son kaç saniye önce dokunuldu
  uyanik: (v) => ipcRenderer.send("forma:uyanik", !!v),         // ders sürerken ekran kararmasın
  ayar: (q) => ipcRenderer.invoke("forma:ayar", q || null),     // { sayac, centik, haber, arka, bos, alt }: verilen değişir, hepsi döner
  gizli: () => gizli,                                          // pencere kapalı, uygulama arkada
  haber: (h) => ipcRenderer.send("forma:haber", h),            // çentikte açılan haber kartı
  kestirme: () => ipcRenderer.invoke("forma:kestirme"),         // forma:// düğmelerini Kestirmeler uygulamasına ekler
  on: (cb) => { const f = (_e, h) => cb(h); ipcRenderer.on("forma:eylem", f); return () => ipcRenderer.removeListener("forma:eylem", f); },
});
