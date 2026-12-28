/* FİNAL GECESİ · santra noktasından dolu tribün. Tribündeki her telefon ışığı, bu haftaki temponla yaşanabilecek bir final: kehribar olanlar hedefini tutturduğun geceler.
   Koltukların yeri çizimdeki kameradan hesaplanır, bu yüzden ışıklar gerçek insanların elinde durur. */
import * as THREE from "three";
import { gsap } from "gsap";
import { yerKur } from "./yer.js";
import V from "../veri/gece.json";
const dar = (a) => (a < 0.8 ? { mx: 0.5, my: 0.52, b: 0.9 } : { mx: 0.5, my: 0.5, b: 0.985 });
export function geceKur(M) {
  const O = yerKur(M, V, { dosya: "gece", sicak: 1.15, kA: 0.62, kB: 0.9, salin: 0.006, dinlen: dar, yazilar: [{ q: V.ekran[0], w: 1800, h: 540, tur: "isik", guc: 1.5 }] });
  /* koltuklar */ const K = V.kamera, yer = [], R = (n) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
  for (let i = 0; i < V.sira; i++) for (let k = 0; k < 226; k++) { if (k % 38 < 3) continue; const n = i * 226 + k; const x = -56.5 + k * 0.5 + (R(n) - 0.5) * 0.24, y = V.ty + i * V.dr + 0.05, z = V.tz + (i + 1) * V.yk + 1.02 + R(n + 0.5) * 0.34; const w = K[12] * x + K[13] * y + K[14] * z + K[15]; const u = (K[0] * x + K[1] * y + K[2] * z + K[3]) / w, v = (K[4] * x + K[5] * y + K[6] * z + K[7]) / w; if (u < -1.02 || u > 1.02 || v < -1 || v > 1) continue; yer.push([u * 0.5 + 0.5, v * 0.5 + 0.5, n]); }
  const N = yer.length, g = new THREE.BufferGeometry(); const P = new Float32Array(N * 3), S = new Float32Array(N), A0 = new Float32Array(N), A1 = new Float32Array(N); yer.forEach((q, i) => { P[i * 3] = q[0]; P[i * 3 + 1] = q[1]; S[i] = R(q[2] + 3.3); }); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("s", new THREE.BufferAttribute(S, 1)); const a0 = new THREE.BufferAttribute(A0, 1), a1 = new THREE.BufferAttribute(A1, 1); g.setAttribute("a0", a0); g.setAttribute("a1", a1);
  const U = { z: O.U.z, mk: O.U.mk, bo: O.U.bo, goz: O.U.goz, u: { value: 1 }, ac: { value: 0 }, px: { value: 6 }, sec: { value: -1 }, sy: { value: new THREE.Vector2() } };
  const nok = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `attribute float s, a0, a1; uniform vec2 mk, bo, goz, sy; uniform float z, u, ac, px, sec; varying vec3 r; varying float g;
      void main(){ vec2 p = (position.xy - mk) / bo; float q = smoothstep(s * .7, s * .7 + .3, u); float v = mix(a0, a1, q); float iyi = smoothstep(.4, .6, v); float yan = smoothstep(position.x * .75 + s * .15, position.x * .75 + s * .15 + .08, ac);
        p.x += .0011 / bo.x * sin(z * (.8 + s * .9) + s * 40.) * iyi; float goster = (iyi * (.72 + .28 * sin(z * (1.1 + s) + s * 60.)) + (1. - iyi) * .20 * step(s, .85)) * yan; bool bu = sec > -.5 && distance(position.xy, sy) < .0006; r = mix(vec3(.42, .60, 1.) * .8, vec3(1., .60, .20) * 1.65, iyi) * goster; g = 1.; if (bu) { r = vec3(1., .92, .78) * 3.2; g = 0.; }
        r += vec3(1.) * step(.985, s) * iyi * yan * .8 * pow(.5 + .5 * sin(z * 2.1 + s * 900.), 24.); gl_Position = vec4(p * 2., 0., 1.); gl_PointSize = px / bo.x * (bu ? 5. : 1.2 + iyi * 1.5); }`,
    fragmentShader: `varying vec3 r; varying float g; void main(){ float d = length(gl_PointCoord - .5) * 2.; float c = exp(-d * d * 7.) * 1.4 + exp(-d * d * 60.) * 2.2 * g + (1. - g) * smoothstep(.16, .06, abs(d - .72)) * 1.2; gl_FragColor = vec4(r * c * step(d, 1.), 1.); }` })); nok.frustumCulled = false; nok.renderOrder = 3; O.sahne.add(nok);
  const g0 = O.guncel; O.guncel = (dt, t) => { g0(dt, t); U.px.value = (M.rt ? M.rt.width : M.w) * 0.0040; };
  let ilk = 1; O.N = N;
  O.veri = (top, hedef) => { for (let i = 0; i < N; i++) { const q = U.u.value; const s = S[i] * 0.7; const k = Math.max(0, Math.min(1, (q - s) / 0.3)); A0[i] = A0[i] + (A1[i] - A0[i]) * (ilk ? 1 : k); A1[i] = top[i % top.length] >= hedef ? 1 : 0; if (ilk) A0[i] = A1[i]; } ilk = 0; a0.needsUpdate = a1.needsUpdate = true; gsap.killTweensOf(U.u); if (M.rig.az) U.u.value = 1; else { U.u.value = 0; gsap.to(U.u, { value: 1, duration: 0.9, ease: "none", onUpdate: () => M.uyan(300) }); } M.uyan(1500); };
  /* ışıklar açılır: önce karanlık, sonra tribün soldan sağa yanar */
  O.gir = (az) => { O.yak([az ? 0.72 : 0], { sure: 0 }); if (az) { U.ac.value = 1; O.yak([0.72], { sure: 0 }); return; } U.ac.value = 0; M.uyan(5200); gsap.killTweensOf(U.ac); gsap.to(U.ac, { value: 1, duration: 2.6, ease: "power1.inOut", delay: 0.4, onUpdate: () => M.uyan(300) }); setTimeout(() => O.yak([0.72], { sure: 1.6 }), 900); };
  /* ekrandaki noktaya en yakın ışık */
  O.bul = (x, y) => { const m = U.mk.value, b = U.bo.value, u = (x / M.w - 0.5) * b.x + m.x, v = (0.5 - y / M.h) * b.y + m.y; let en = -1, ed = 1e9; const ky = M.h / M.w / b.x * b.y; for (let i = 0; i < N; i++) { const dx = P[i * 3] - u, dy = (P[i * 3 + 1] - v) * ky * (b.x / b.y); const d = dx * dx + dy * dy; if (d < ed) { ed = d; en = i; } } return Math.sqrt(ed) * M.w / b.x < 16 ? en : -1; };
  O.sec = (i) => { U.sec.value = i; if (i >= 0) U.sy.value.set(P[i * 3], P[i * 3 + 1]); M.uyan(600); };
  O.konum = (i) => { const m = U.mk.value, b = U.bo.value; return [((P[i * 3] - m.x) / b.x + 0.5) * M.w, (0.5 - (P[i * 3 + 1] - m.y) / b.y) * M.h]; };
  const t0 = O.temizle; O.temizle = () => { t0 && t0(); g.dispose(); nok.material.dispose(); }; return O;
}
