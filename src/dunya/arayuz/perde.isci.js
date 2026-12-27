/* perdenin işçisi: ana iş parçacığı dünyayı kurarken örgü durmasın */
import { perdeKur } from "./perdeciz.js";
let P = null;
self.onmessage = (e) => { const q = e.data; if (q.kur) P = perdeKur(q.tuval, q.kur, () => self.postMessage("bitti")); else if (P && q.oran != null) P.oran(q.oran); else if (P && q.bitir) P.bitir(); };
