/* KARTPOSTAL · şehrin maketi bavuldan çıkar, kendi göğünün önünde fotoğraf çektirir. Odadaki malzemeler ve ışık sayısı aynıdır: yeni gölgelendirici derlenmez. */
import { THREE, dik, parca, kutu, yatay, ip, jakar, resimli, karis } from "../yapi.js";
import { sehirKur, gokCiz, SEHIR } from "./sehir.js";

const parl = (r) => { const c = new THREE.Color(r); return c.r * 0.3 + c.g * 0.59 + c.b * 0.11; };
export function kartSahne(M, s) {
  const sahne = new THREE.Scene(); const g = s.gok || {}, zemin = s.zemin || "#7fae6a", alt = g.alt || "#ffe9c2", ust = g.ust || "#6fb7e8"; const gece = !!g.yildiz || parl(ust) < 0.05;
  const sirt = g.sirt || [karis(alt, zemin, 0.45), karis(alt, zemin, 0.72)]; const jk = jakar(1500, 416, (x, w, h) => gokCiz(x, w, h, { ...g, sirt }));
  const gk = resimli(jk, 2.70, 0.75, { t: "orgu", il: 0.0105, golge: false, isima: gece ? 0.32 : 0.14 }); gk.position.set(0, 0.300, -0.62); sahne.add(gk);
  sahne.add(dik([parca(yatay(4.4, 2.6), "orgu", 0.0105, karis(sirt[sirt.length - 1], zemin, 0.5), { p: [0, -0.052, 0.20] }), parca(kutu(SEHIR.W + 0.03, 0.046, SEHIR.D + 0.03, 0.014, 4), "kece", 0.0046, karis(zemin, "#1a1420", 0.28), { p: [0, -0.029, 0] }), parca(ip([[-0.312, -0.016, 0.2275], [0.312, -0.016, 0.2275]], 0.0019, 2, 6), "iplik", 0.005, "#fff3dc"), parca(ip([[-0.312, -0.040, 0.2275], [0.312, -0.040, 0.2275]], 0.0019, 2, 6), "iplik", 0.005, "#fff3dc")], { golge: false }));
  const m = sehirKur(s); sahne.add(m);
  const yk = new THREE.HemisphereLight(karis(ust, "#ffffff", 0.45), karis(zemin, "#4a3426", 0.5), gece ? 1.15 : 1.0); const gn = new THREE.SpotLight(gece ? "#ffd9a6" : "#fff0d2", gece ? 14 : 13.5, 6, 0.62, 0.9, 1.5); gn.position.set(-0.85, 1.35, 1.10); gn.target.position.set(0, 0, 0); gn.castShadow = M.kalite > 0; gn.shadow.mapSize.set(1024, 1024); gn.shadow.camera.near = 0.3; gn.shadow.camera.far = 4; gn.shadow.bias = -0.0006; gn.shadow.normalBias = 0.003; gn.shadow.radius = 3;
  const gk2 = new THREE.SpotLight("#ffffff", gece ? 5 : 5.2, 5, 0.9, 0.95, 1.4); gk2.position.set(0.2, 0.9, 1.6); gk2.target.position.set(0, 0.5, -0.62); const d1 = new THREE.DirectionalLight("#ffe2b8", 0.35); d1.position.set(1.4, 0.8, 1.0); const d2 = new THREE.DirectionalLight(gece ? "#7f9cff" : "#cfe2ff", 0.45); d2.position.set(0.6, 1.2, -1.2); sahne.add(yk, gn, gn.target, gk2, gk2.target, d1, d2); for (let i = 0; i < 3; i++) { const p = new THREE.PointLight("#ffffff", 0, 1, 1.5); sahne.add(p); }
  sahne.fog = new THREE.FogExp2(new THREE.Color(karis(alt, zemin, 0.6)).getHex(), 0.03);
  return { sahne, zemin: new THREE.Color(karis(zemin, "#0c1420", 0.4)).getHex(), B: { p: [-0.12, 0.262, 0.775], b: [0.002, 0.094, -0.02], fov: 34 }, guncel() {}, temizle() { sahne.traverse((q) => { if (q.geometry) q.geometry.dispose(); }); jk.dispose(); if (gk.material && gk.material.dispose) gk.material.dispose(); if (gn.shadow.map) gn.shadow.map.dispose(); } };
}
