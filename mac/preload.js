// FORMA · sayfa ile Mac uygulaması arasındaki dar köprü. Sayfa yalnız bu işleri yapabilir.
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("formaMac", {
  surum: "84",
  durum: (p) => ipcRenderer.send("forma:durum", p),
  goster: () => ipcRenderer.send("forma:goster"),
  duvar: (veri, ad) => ipcRenderer.invoke("forma:duvar", veri, ad),
  bosta: () => ipcRenderer.invoke("forma:bosta"),               // klavyeye ve fareye en son kaç saniye önce dokunuldu
  uyanik: (v) => ipcRenderer.send("forma:uyanik", !!v),         // ders sürerken ekran kararmasın
  ayar: (q) => ipcRenderer.invoke("forma:ayar", q || null),     // küçük sayaç penceresi
  kestirme: () => ipcRenderer.invoke("forma:kestirme"),         // forma:// düğmelerini Kestirmeler uygulamasına ekler
  on: (cb) => { const f = (_e, h) => cb(h); ipcRenderer.on("forma:eylem", f); return () => ipcRenderer.removeListener("forma:eylem", f); },
});
