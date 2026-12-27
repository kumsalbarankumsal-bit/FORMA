/* YAPI · parçaları kesip diken yardımcılar. Her parça { g: geometri, tur, ilmek, renk, isik, parlak } olarak hazırlanır, dik() hepsini tek ağa diker. */
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { kumas, DOKU } from "./ilmek.js";
export { THREE, DOKU, kumas };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const PI = Math.PI, TAU = PI * 2;
export const kis = (v, a, b) => Math.max(a, Math.min(b, v)); export const kar = (a, b, t) => a + (b - a) * t; export const yum = (a, b, v) => { const t = kis((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const rast = (s = 7) => () => (s = (s * 16807) % 2147483647) / 2147483647;
const rnk = new THREE.Color();
export const renkCoz = (r) => { rnk.set(r); return [rnk.r, rnk.g, rnk.b]; };
export const karis = (a, b, t) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();

/* geometriye kumaş koordinatı ver: f(i, x, y, z, u, v) → [k, l]; verilmezse yüzeyin yönüne göre metre */
export function kumasla(g, f) { const n = g.attributes.position.count, a = new Float32Array(n * 2), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < n; i++) { const r = f ? f(i, p.getX(i), p.getY(i), p.getZ(i), uv ? uv.getX(i) : 0, uv ? uv.getY(i) : 0) : [-9999, 0]; a[i * 2] = r[0]; a[i * 2 + 1] = r[1]; } g.setAttribute("aK", new THREE.BufferAttribute(a, 2)); return g; }

/* ── temel biçimler ── */
export const kutu = (w, h, d, r = Math.min(w, h, d) * 0.16, n = 3) => kumasla(r > 0 ? new RoundedBoxGeometry(w, h, d, n, r) : new THREE.BoxGeometry(w, h, d));
export const silindir = (r1, r2, h, n = 32, acik = false) => { const g = new THREE.CylinderGeometry(r1, r2, h, n, 1, acik); const R = Math.max(r1, r2); return kumasla(g, (i, x, y, z, u) => { const ust = Math.abs(g.attributes.normal.getY(i)) > 0.9; return ust ? [x, z] : [u * TAU * R, y + h / 2]; }); };
export const kure = (r, n = 28, m = 20, f0 = 0, f1 = TAU, t0 = 0, t1 = PI) => kumasla(new THREE.SphereGeometry(r, n, m, f0, f1, t0, t1), (i, x, y, z, u, v) => [u * TAU * r, v * PI * r]);
export const halka = (R, r, n = 48, m = 12, yay = TAU) => kumasla(new THREE.TorusGeometry(R, r, m, n, yay), (i, x, y, z, u, v) => [u * yay * R, v]);
export const donel = (nokta, n = 40, yay = TAU) => { const pts = nokta.map((p) => new THREE.Vector2(p[0], p[1])); let L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + pts[i].distanceTo(pts[i - 1])); const R = Math.max(...nokta.map((p) => p[0])); const g = new THREE.LatheGeometry(pts, n, 0, yay); return kumasla(g, (i, x, y, z, u) => [u * yay * R, L[i % pts.length]]); };
export const levha = (w, h, nx = 1, ny = 1) => kumasla(new THREE.PlaneGeometry(w, h, nx, ny), (i, x, y, z, u, v) => [u * w, v * h]);
export const yatay = (w, d, nx = 1, ny = 1) => { const g = levha(w, d, nx, ny); g.rotateX(-PI / 2); return g; };
export const egri = (nokta, kapali = false, gerg = 0.5) => new THREE.CatmullRomCurve3(nokta.map((p) => (Array.isArray(p) ? V(...p) : p)), kapali, "catmullrom", gerg);
/* ip: noktalardan bükümlü iplik. aK = (boy / yarıçap birimi, çevre) */
export const ip = (nokta, r = 0.004, n = 64, m = 8, kapali = false) => { const c = nokta.getPointAt ? nokta : egri(nokta, kapali); const L = c.getLength(); const g = new THREE.TubeGeometry(c, n, r, m, kapali); return kumasla(g, (i, x, y, z, u, v) => [u * L, v]); };
export const sekil = (s, kal = 0.01, pah = 0.002, n = 12, seg = 2) => kumasla(new THREE.ExtrudeGeometry(s, { depth: kal, bevelEnabled: pah > 0, bevelThickness: pah, bevelSize: pah, bevelSegments: seg, curveSegments: n }), (i, x, y) => [x, y]);
export const yuvar = (w, h, r) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; r = Math.min(r, w / 2, h / 2); s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s; };
export const cokgen = (nk) => { const s = new THREE.Shape(); nk.forEach((p, i) => (i ? s.lineTo(p[0], p[1]) : s.moveTo(p[0], p[1]))); s.closePath(); return s; };

/* ── dikiş: parça listesi → tek ağ ── */
const MT = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
export const mat = (p = [0, 0, 0], r = [0, 0, 0], o = 1) => { const s = Array.isArray(o) ? V(...o) : V(o, o, o); return new THREE.Matrix4().compose(Array.isArray(p) ? V(...p) : p, new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), s); };
/* parça: { g, t: tür adı, il: ilmek boyu (m), c: renk ya da (x,y,z,i)→renk, is: ışık, pr: parlaklık, p, r, o, m: matris } */
export function birlestir(l) {
  let nV = 0, nI = 0; for (const q of l) { nV += q.g.attributes.position.count; nI += q.g.index ? q.g.index.count : q.g.attributes.position.count; }
  const P = new Float32Array(nV * 3), N = new Float32Array(nV * 3), K = new Float32Array(nV * 2), T = new Float32Array(nV * 4), C = new Float32Array(nV * 3), I = nV > 65535 ? new Uint32Array(nI) : new Uint16Array(nI); let v = 0, k = 0; const a = V(), nm = new THREE.Matrix3();
  for (const q of l) { const g = q.g, n = g.attributes.position.count, pm = q.m || mat(q.p, q.r, q.o); nm.getNormalMatrix(pm); const ters = pm.determinant() < 0; const os = V().setFromMatrixScale(pm), sk = (os.x + os.y + os.z) / 3; const po = g.attributes.position, no = g.attributes.normal, ka = g.attributes.aK, sabit = typeof q.c === "function" ? null : renkCoz(q.c || "#ffffff"), tur = DOKU[q.t] == null ? 1 : DOKU[q.t], il = q.il || 0.02, is = q.is || 0, pr = q.pr || 0; const iplik = tur === 8;
    for (let i = 0; i < n; i++) { a.fromBufferAttribute(po, i); const c = sabit || renkCoz(q.c(a.x, a.y, a.z, i)); const kx = ka ? ka.getX(i) : -9999, ky = ka ? ka.getY(i) : 0; a.applyMatrix4(pm); P.set([a.x, a.y, a.z], (v + i) * 3); a.fromBufferAttribute(no, i).applyMatrix3(nm).normalize(); N.set([a.x, a.y, a.z], (v + i) * 3); K.set(kx < -9e3 ? [-9999, 0] : [kx * sk, iplik ? ky : ky * sk], (v + i) * 2); T.set([tur, il, is, pr], (v + i) * 4); C.set(c, (v + i) * 3); }
    if (g.index) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { I[k++] = v + ix[i]; I[k++] = v + ix[i + (ters ? 2 : 1)]; I[k++] = v + ix[i + (ters ? 1 : 2)]; } } else for (let i = 0; i < n; i += 3) { I[k++] = v + i; I[k++] = v + i + (ters ? 2 : 1); I[k++] = v + i + (ters ? 1 : 2); } v += n; }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.BufferAttribute(N, 3)); g.setAttribute("aK", new THREE.BufferAttribute(K, 2)); g.setAttribute("aT", new THREE.BufferAttribute(T, 4)); g.setAttribute("color", new THREE.BufferAttribute(C, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); return g;
}
export const parca = (g, t, il, c, ek = {}) => ({ g, t, il, c, ...ek });
let ortakMlz = new Map();
/* aynı ayardaki malzemeler paylaşılır: tek program, az çizim */
export const ortakKumas = (o = {}) => { const k = JSON.stringify([o.cift, o.saydam, o.opak, o.oru ? o.oru.kim : 0]); if (!ortakMlz.has(k)) ortakMlz.set(k, kumas(o)); return ortakMlz.get(k); };
export function dik(l, o = {}) { const m = new THREE.Mesh(birlestir(l), o.mlz || ortakKumas(o)); m.castShadow = o.golge !== false; m.receiveShadow = o.alir !== false; if (m.material.userData.golge) m.customDepthMaterial = m.material.userData.golge; return m; }
/* çoklu: aynı parçadan n tane */
export function coklu(l, n, o = {}) { const g = birlestir(l); let isk = null; if (o.isik) { isk = new THREE.InstancedBufferAttribute(new Float32Array(n), 1); g.setAttribute("aIsik", isk); } const mlz = o.mlz || kumas({ ...o, ornekIsik: !!o.isik }); const m = new THREE.InstancedMesh(g, mlz, n); if (o.renk) m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3); m.castShadow = o.golge !== false; m.receiveShadow = o.alir !== false; if (mlz.userData.golge) m.customDepthMaterial = mlz.userData.golge; const c = new THREE.Color(), S = V(1, 1, 1), W = V();
  m.yaz = (i, { p, r, o: s, q, c: rn, is }) => { if (p) { if (q) Q.copy(q); else Q.setFromEuler(E.set(...(r || [0, 0, 0]))); if (s == null) S.set(1, 1, 1); else if (Array.isArray(s)) S.set(...s); else S.set(s, s, s); m.setMatrixAt(i, MT.compose(W.set(p[0], p[1], p[2]), Q, S)); } if (rn) m.setColorAt(i, c.set(rn)); if (is != null && isk) { isk.array[i] = is; } };
  m.bitir = () => { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; if (isk) isk.needsUpdate = true; m.computeBoundingSphere(); return m; }; return m; }

/* ── tuvalden jakar: yazı, arma, desen → ilmek ilmek kumaşa ── */
export function jakar(w, h, ciz, { yakin = false } = {}) { const t = document.createElement("canvas"); t.width = w; t.height = h; const x = t.getContext("2d"); ciz(x, w, h); const d = new THREE.CanvasTexture(t); d.colorSpace = THREE.SRGBColorSpace; d.anisotropy = 4; d.generateMipmaps = !yakin; d.minFilter = yakin ? THREE.LinearFilter : THREE.LinearMipmapLinearFilter; d.magFilter = THREE.LinearFilter; d.tuval = t; d.x = x; d.yenile = (f) => { f(x, w, h); d.needsUpdate = true; }; return d; }
/* tek yüzlü resimli kumaş · kboy/kay: aynı resmin bir gözünü kullanmak için (resmin bütün boyu, bu parçanın kayması) */
/* düz bir şekli kumaş levhası yapar: ilmekler şeklin kendi düzleminde sayılır */
const sekilLevha = (s, w, h) => { const g = new THREE.ShapeGeometry(s, 10), p = g.attributes.position, k = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { k[i * 2] = p.getX(i) + w / 2; k[i * 2 + 1] = p.getY(i) + h / 2; } g.setAttribute("aK", new THREE.BufferAttribute(k, 2)); return g; };
export function resimli(jak, w, h, o = {}) { const g = o.sekil ? sekilLevha(o.sekil, w, h) : levha(w, h, o.nx || 1, o.ny || 1); const l = birlestir([{ g, t: o.t || "orgu", il: o.il || 0.01, c: "#ffffff", is: 0, pr: o.pr || 0 }]); const kay = o.kay || [0, 0]; l.attributes.aK.array.forEach((_, i, a) => { a[i] = g.attributes.aK.array[i] + kay[i % 2]; }); const m = new THREE.Mesh(l, o.mlz || kumas({ jak, kboy: o.kboy || [w, h], cift: o.cift !== false, isima: o.isima || 0, oru: o.oru, kose: o.kose, koseBas: o.koseBas, koseAnahtar: o.koseAnahtar, u: o.u })); m.castShadow = o.golge !== false; m.receiveShadow = true; if (m.material.userData.golge) m.customDepthMaterial = m.material.userData.golge; return m; }
export const FONT = (kalin, boy, en = 100) => `${kalin} ${boy}px "Anybody Variable", "Anybody", system-ui, sans-serif`;

/* tek kullanımlık temizlik */
export const birak = (g) => g.traverse((q) => { if (q.geometry) q.geometry.dispose(); if (q.material && !([...ortakMlz.values()].includes(q.material))) { (Array.isArray(q.material) ? q.material : [q.material]).forEach((m) => { const j = m.userData.u && m.userData.u.uJak.value; if (j && j.isCanvasTexture && !j.kalici) j.dispose(); m.dispose(); }); } });
