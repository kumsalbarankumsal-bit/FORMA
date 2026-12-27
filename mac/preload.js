// FORMA · sayfa ile Mac uygulaması arasındaki dar köprü. Sayfa yalnız bu dört işi yapabilir.
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("formaMac", {
  surum: "74",
  durum: (p) => ipcRenderer.send("forma:durum", p),
  goster: () => ipcRenderer.send("forma:goster"),
  on: (cb) => { const f = (_e, h) => cb(h); ipcRenderer.on("forma:eylem", f); return () => ipcRenderer.removeListener("forma:eylem", f); },
});
