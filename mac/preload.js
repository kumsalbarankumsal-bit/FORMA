// FORMA · sayfa ile Mac uygulaması arasındaki dar köprü. Sayfa yalnız bu beş işi yapabilir.
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("formaMac", {
  surum: "81",
  durum: (p) => ipcRenderer.send("forma:durum", p),
  goster: () => ipcRenderer.send("forma:goster"),
  duvar: (veri, ad) => ipcRenderer.invoke("forma:duvar", veri, ad),
  on: (cb) => { const f = (_e, h) => cb(h); ipcRenderer.on("forma:eylem", f); return () => ipcRenderer.removeListener("forma:eylem", f); },
});
