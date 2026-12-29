// çentik penceresinin köprüsü: durumu alır, düğmeleri bildirir
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("centik", { al: (cb) => ipcRenderer.on("centik:durum", (_e, o) => cb(o)), is: (ad, v) => ipcRenderer.send("centik:is", String(ad), v && typeof v === "object" ? { w: Number(v.w), h: Number(v.h) } : null) });
