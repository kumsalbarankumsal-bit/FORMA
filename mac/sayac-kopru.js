// küçük sayaç penceresinin köprüsü: durumu alır, üç işi bildirir
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("sayac", { al: (cb) => ipcRenderer.on("sayac:durum", (_e, o) => cb(o)), is: (ad) => ipcRenderer.send("sayac:is", String(ad)) });
