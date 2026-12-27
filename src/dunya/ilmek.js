/* MALZEME · dünyanın yüzeyleri: boya, ahşap, deri, çim, forma kumaşı, metal, ten. Hepsi tek gölgelendiricide, parça başına bir numarayla seçilir.
   Pürüz ekrana göre katlanır: uzaktan da yakından da temiz okunur, titreşim olmaz.
   Işık, gölge ve sis three.js'in Lambert zincirinden gelir; buradaki kod ona ilmeğin yüksekliğini, tüyünü ve parlamasını ekler. */
import { MeshLambertMaterial, MeshDepthMaterial, RGBADepthPacking, Color, DoubleSide, FrontSide, Vector2, Vector4, DataTexture } from "three";

/* doku numaraları: parça başına nitelik olarak taşınır, bir ağda hepsi yan yana durabilir */
export const DOKU = { duz: 0, orgu: 1, rib: 2, ters: 3, keten: 4, saten: 5, kece: 6, cim: 7, iplik: 8, file: 9, metal: 10, ahsap: 11, fitil: 12, deri: 13, ten: 14, kumas: 15 };

/* bütün malzemelerin paylaştığı değerler */
export const ORTAK = { uZaman: { value: 0 }, uEnAz: { value: 6.5 }, uTuy: { value: 1 }, uLup: { value: new Vector4(0, 0, 0, 0) }, uSu: { value: 0 } };
const BOS_DOKU = new DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); BOS_DOKU.needsUpdate = true;

const BAS_V = /* glsl */`
attribute vec2 aK; attribute vec4 aT;
varying vec2 vK; varying vec4 vT; varying vec3 vOP; varying vec3 vON; varying vec3 vWP;
uniform float uZaman;
#ifdef ORNEK_ISIK
attribute float aIsik;
#endif
`;
const BAS_F = /* glsl */`
varying vec2 vK; varying vec4 vT; varying vec3 vOP; varying vec3 vON; varying vec3 vWP;
uniform float uZaman, uEnAz, uTuy, uSu; uniform vec4 uOru; uniform vec4 uOruS; uniform vec2 uKBoy; uniform sampler2D uJak; uniform float uJakVar; uniform float uIsima;
vec3 gYon; float gParlak, gSert, gTuy, gMetal, gCila, gTen;
float hs1(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hs2(vec2 p){ vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float gur(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hs1(i), hs1(i + vec2(1, 0)), f.x), mix(hs1(i + vec2(0, 1)), hs1(i + vec2(1, 1)), f.x), f.y); }
struct Doku { vec2 g; float ao; vec2 c; float tel; vec2 yon; };
/* düz örgü: her ilmek iki kollu bir V, kollar bükümlü iplik */
Doku orgu(vec2 p, float px, float derin){
  Doku o; float cx = floor(p.x), fx = p.x - cx - .5, ax = abs(fx), sx = fx < 0. ? -1. : 1.; const float K = 1.05, A = .262, B = .70;
  float yy = p.y - ax * K, r = floor(yy), f = yy - r - .5, u = (ax - .25) / A;
  float v0 = f / B, d0 = u * u + v0 * v0, f1 = f > 0. ? f - 1. : f + 1., v1 = f1 / B, d1 = u * u + v1 * v1;
  float h0 = d0 < 1. ? sqrt(1. - d0) : 0., h1 = d1 < 1. ? sqrt(1. - d1) - .10 : 0.; float rr = r; float v = v0, h = h0; if (h1 > h0) { v = v1; h = h1; rr = f > 0. ? r + 1. : r - 1.; }
  float ih = 1. / max(h, .32); float gu = -u * ih, gv = -v * ih; o.g = vec2((gu / A * .34 - gv * K / B * .5) * sx, gv / B * .5) * .92;
  o.ao = smoothstep(-.05, .78, h); o.c = vec2(cx + .5, rr + .5 + .25 * K);
  float bk = smoothstep(7., 20., px), yk = smoothstep(34., 90., px); float fz = (v * 2.3 + u * sx * 1.25) * 7.2; float t = sin(fz); o.tel = t * bk * mix(1., .75, yk); o.g += vec2(sx * .75, .5) * cos(fz) * .22 * bk;
  if (yk > .01) { float l = gur(vec2(v * 5. + u * sx * 3.2, (u * 9. - v * sx * 2.) * 2.2) + rr * 7. + cx * 3.), l2 = gur(vec2(v * 9. + u * sx * 6., u * 34. - v * 7.) + cx); o.tel += ((l - .5) * .9 + (l2 - .5) * 1.1) * yk; o.g += vec2((l2 - .5) * .5, (l - .5) * .25) * yk; } o.yon = normalize(vec2(sx * .72, 1.)); return o; }
/* ters örgü: kaydırılmış yatay boncuklar */
Doku ters(vec2 p, float px){ Doku o; float r = floor(p.y), kx = p.x + mod(r, 2.) * .5, cx = floor(kx); vec2 f = vec2(kx - cx - .5, p.y - r - .5); vec2 q = f / vec2(.62, .52); float d = dot(q, q), h = d < 1. ? sqrt(1. - d) : 0.; o.g = -q / max(h, .35) * vec2(.8, 1.); o.ao = smoothstep(0., .7, h); o.c = vec2(cx + .5 - mod(r, 2.) * .5, r + .5); float bk = smoothstep(8., 22., px); o.tel = sin((f.x * 2. + f.y * 3.) * 9.) * bk; o.yon = vec2(1, 0); return o; }
/* keten: alttan üstten geçen düz iplikler */
Doku keten(vec2 p, float px){ Doku o; vec2 i = floor(p), f = p - i - .5; float par = mod(i.x + i.y, 2.); float en = par > .5 ? f.x : f.y, boy = par > .5 ? f.y : f.x; float e = en / .5, b = boy / .5; float h = sqrt(max(0., 1. - e * e)) * (1. - .34 * b * b); float ih = 1. / max(h, .4); float ge = -e * ih * .62, gb = -b * .55; o.g = par > .5 ? vec2(ge, gb) : vec2(gb, ge); o.ao = mix(.5, 1., smoothstep(0., .72, h)); o.c = i + .5; float bk = smoothstep(9., 24., px); o.tel = sin((boy * 3. + en * 2.) * 9.) * .7 * bk; o.yon = par > .5 ? vec2(0, 1) : vec2(1, 0); return o; }
/* saten nakış: yan yana sıkı iplikler, ışığı boyuna tutar */
Doku saten(vec2 p, float px){ Doku o; float x = p.x + .16 * sin(p.y * .31 + floor(p.x) * 1.7) ; float cx = floor(x), f = x - cx - .5, e = f / .52, h = sqrt(max(0., 1. - e * e)); o.g = vec2(-e / max(h, .4) * .7, .0); float kisa = hs1(vec2(cx, 3.)); o.g.y += (kisa - .5) * .18; o.ao = mix(.55, 1., smoothstep(0., .7, h)); o.c = vec2(cx + .5, floor(p.y * .125) * 8. + 4.); float bk = smoothstep(7., 18., px); o.tel = sin(p.y * 2.4 + f * 7. + kisa * 9.) * .5 * bk; o.yon = vec2(0, 1); return o; }
/* keçe: liflerin rastgele yattığı, dokumasız kumaş */
Doku kece(vec2 p, float px){ Doku o; float bk = smoothstep(2., 9., px); vec2 q = p * vec2(.9, 1.3); float a = gur(q), b = gur(q + vec2(.35, 0)), c = gur(q + vec2(0, .35)); vec2 w = vec2(p.x * .43 + p.y * 1.9, p.y * .37 - p.x * 1.7); float l = gur(w * 1.7), l2 = gur((w + vec2(.2, .1)) * 1.7); o.g = (vec2(a - b, a - c) * 2.2 + vec2(l - l2) * 1.1) * bk; o.ao = 1. - (.16 * (1. - a) + .10 * (1. - l)) * bk; o.c = floor(p) + .5; o.tel = (l - .5) * 1.2 * bk; o.yon = normalize(vec2(1., .4)); return o; }
/* çim: kesilmiş ilmek havı */
Doku cimen(vec2 p, float px){ Doku o; vec2 i = floor(p), f = p - i; float en = 9.; vec2 ec = i, ed = vec2(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 n = vec2(x, y); vec2 c = n + .5 + (hs2(i + n) - .5) * .8; vec2 q = f - c; float d = dot(q, q); if (d < en) { en = d; ec = i + n; ed = q; } } vec2 eg = hs2(ec + 7.) - .5; o.g = -ed * 1.5 + eg * .75; o.ao = mix(1., .42, smoothstep(.02, .42, en)); o.c = ec + .5; o.tel = sin(atan(ed.y, ed.x) * 5. + eg.x * 9.) * smoothstep(9., 22., px) * .8; o.yon = normalize(eg + vec2(.001)); return o; }
/* bükümlü iplik: aK = (boy, çevre 0..1) */
Doku iplik(vec2 p, float cev, float px){ Doku o; float ev = p.x * .62 + cev * 3.; float r = floor(ev), f = ev - r - .5, e = f / .5, h = sqrt(max(0., 1. - e * e)); o.g = vec2(-e / max(h, .4) * .62, -e / max(h, .4) * .42); o.ao = smoothstep(-.1, .72, h); o.c = vec2(r, 0); float bk = smoothstep(6., 18., px); o.tel = sin(p.x * 5. - cev * 26.) * .8 * bk; o.g += vec2(.12, .2) * cos(p.x * 5. - cev * 26.) * bk; o.yon = vec2(1, .25); return o; }
/* spor kumaşı: minik delikli file */
Doku filek(vec2 p, float px){ Doku o; float r = floor(p.y * 1.1547), kx = p.x + mod(r, 2.) * .5; vec2 f = vec2(fract(kx) - .5, (fract(p.y * 1.1547) - .5) * .866); float d = length(f); float bk = smoothstep(3., 9., px); float cuk = smoothstep(.36, .12, d); o.g = f / max(d, .05) * smoothstep(.40, .24, d) * smoothstep(.06, .2, d) * .9 * bk; o.ao = 1. - cuk * .62 * bk; o.c = vec2(floor(kx) + .5, (r + .5) / 1.1547); vec2 m = p * 3.; o.tel = sin(m.x * 6.283) * sin(m.y * 6.283) * .5 * smoothstep(12., 30., px); o.yon = vec2(0, 1); return o; }
Doku fitil(vec2 p, float px){ Doku o; float cx = floor(p.x), f = p.x - cx - .5, e = f / .5, h = sqrt(max(0., 1. - e * e)); float n = gur(p * vec2(6., 3.)); o.g = vec2(-e / max(h, .35) * .75, (n - .5) * .7); o.ao = smoothstep(-.12, .8, h) * (.88 + .12 * n); o.c = vec2(cx + .5, floor(p.y) + .5); o.tel = (n - .5) * .8 * smoothstep(5., 14., px); o.yon = vec2(0, 1); return o; }
Doku ahsap(vec2 p, float px){ Doku o; float n = gur(vec2(p.x * .13, p.y * 1.1)), m = gur(vec2(p.x * .5, p.y * 7.)); float s = sin((p.y + n * 5.) * 2.1); o.g = vec2(0, (m - .5) * .35); o.ao = .80 + .12 * s + .16 * m; o.c = floor(p) + .5; o.tel = 0.; o.yon = vec2(1, 0); return o; }
Doku deri(vec2 p, float px){ Doku o; vec2 i = floor(p), f = p - i; float en = 9., iki = 9.; vec2 ed = vec2(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 n = vec2(x, y); vec2 q = f - n - .5 - (hs2(i + n) - .5) * .9; float d = dot(q, q); if (d < en) { iki = en; en = d; ed = q; } else if (d < iki) iki = d; } float k = smoothstep(0., .16, sqrt(iki) - sqrt(en)); o.g = -ed * .55 * k; o.ao = mix(.72, 1., k); o.c = i + .5; o.tel = 0.; o.yon = vec2(1, 0); return o; }
/* düz yüzeyler: boya, sıva, kumaş. Yakından bakınca ince bir pürüz, uzaktan tertemiz */
Doku yuzey(vec2 p, float px, float pu){ Doku o; float bk = smoothstep(2., 9., px); float a = gur(p), b = gur(p + vec2(.4, 0)), d = gur(p + vec2(0, .4)); o.g = vec2(a - b, a - d) * pu * bk; o.ao = 1. - (1. - a) * .08 * pu * bk; o.c = p; o.tel = 0.; o.yon = vec2(1, 0); return o; }
Doku dokuma(vec2 p, float px, float pu){ Doku o; float bk = smoothstep(10., 26., px); vec2 q = p * 6.2832; o.g = vec2(cos(q.x) * sin(q.y * .5), cos(q.y) * sin(q.x * .5)) * pu * bk * .35; o.ao = 1. - .06 * bk * pu * (sin(q.x) * sin(q.y) * .5 + .5); o.c = p; o.tel = 0.; o.yon = vec2(0, 1); return o; }
Doku sec(int t, vec2 p, float cev, float px){
  if (t == 1 || t == 15) return dokuma(p, px, .55); if (t == 2) { Doku o = dokuma(p, px, .4); float w = p.x * 1.5708; o.g.x -= sin(w) * cos(w) * .8; o.ao *= .82 + .18 * abs(cos(w)); return o; }
  if (t == 3) return yuzey(p * .7, px, .55); if (t == 4 || t == 12) return dokuma(p, px, .8); if (t == 6) return yuzey(p * 1.3, px, .5); if (t == 7) return cimen(p, px); if (t == 9) return filek(p, px); if (t == 11) return ahsap(p, px); if (t == 13) return deri(p, px);
  Doku o; o.g = vec2(0); o.ao = 1.; o.c = p; o.tel = 0.; o.yon = vec2(1, 0); return o; }
/* cilalı metalin gördüğü oda: üstte uzun lamba, yanda pencere, altta masa */
vec3 odaYansi(vec3 r, vec3 g){ float u = r.y * .5 + .5; vec3 c = mix(vec3(.20, .17, .15), vec3(.52, .60, .74), smoothstep(.1, .9, u)); c += vec3(1.6, 1.25, .85) * smoothstep(.80, .97, r.y) * smoothstep(.75, .2, abs(r.x)); c += vec3(.45, .62, .95) * smoothstep(.62, .95, -r.x * .8 + r.y * .25); c += vec3(.55, .36, .2) * smoothstep(-.25, -.75, r.y) * .35;
  /* bakanın arkasındaki duvar: iki dik ışık kutusu, aralarında sıcak alacakaranlık */
  float on = smoothstep(.10, .90, g.z), ku = smoothstep(.20, .30, abs(g.x + .06)) * smoothstep(.62, .48, abs(g.x + .06)) * smoothstep(-.42, -.18, g.y) * smoothstep(.72, .50, g.y); c += vec3(1., .80, .55) * on * (.30 + 1.15 * ku) * smoothstep(-.75, .1, g.y); return c; }
`;

const LAMBERT_F = /* glsl */`
varying vec3 vViewPosition;
struct LambertMaterial { vec3 diffuseColor; float specularStrength; };
void RE_Direct_Lambert(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight) {
  float nl = dot(geometryNormal, directLight.direction), w = saturate((nl + .22) / 1.22); w *= w * .35 + .65; vec3 I = w * directLight.color;
  float nv = saturate(dot(geometryNormal, geometryViewDir)), tuy = pow(1. - nv, 2.6) * gTuy * uTuy;
  reflectedLight.directDiffuse += I * BRDF_Lambert(material.diffuseColor) * (1. - gMetal); if (gTen > .5) reflectedLight.directDiffuse += directLight.color * vec3(.30, .085, .045) * saturate(.55 - abs(nl - .12)) * .55 * material.diffuseColor;
  reflectedLight.directDiffuse += directLight.color * (saturate(nl * .6 + .4)) * tuy * mix(vec3(1.), material.diffuseColor, .55) * .10;
  if (gParlak > .001) { vec3 H = normalize(directLight.direction + geometryViewDir); float th = dot(gYon, H), an = pow(max(0., 1. - th * th), gSert * .5), iz = pow(saturate(dot(geometryNormal, H)), gSert); float s = iz * smoothstep(-.05, .3, nl); reflectedLight.directDiffuse += directLight.color * s * gParlak * mix(vec3(.32), material.diffuseColor, .65); } }
void RE_IndirectDiffuse_Lambert(const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight) {
  reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert(material.diffuseColor) * (1. - gMetal);
  float nv = saturate(dot(geometryNormal, geometryViewDir)); reflectedLight.indirectDiffuse += irradiance * pow(1. - nv, 3.) * gTuy * uTuy * mix(vec3(1.), material.diffuseColor, .5) * .05; }
#define RE_Direct RE_Direct_Lambert
#define RE_IndirectDiffuse RE_IndirectDiffuse_Lambert
`;

const RENK_F = /* glsl */`
  int tur = int(vT.x + .5); float parca = vT.y;
  vec3 yn = abs(normalize(vON)); vec2 k = vK; if (vK.x < -9e3) k = yn.y > max(yn.x, yn.z) ? vOP.xz : (yn.x > yn.z ? vec2(vOP.z, vOP.y) : vOP.xy); float cev = vK.y;
  float da = length(dFdx(vOP)), db = length(dFdy(vOP)); float mpp = pow(max(da, db), .62) * pow(min(da, db) + 1e-7, .38);
  float L = log2(max(uEnAz * mpp / parca, 1e-4)), kat = clamp(floor(L), 0., 7.), gec = L < 0. ? 0. : smoothstep(.05, .62, L - floor(L)); if (L > 7.) gec = 0.;
  float s1 = parca * exp2(kat), px1 = s1 / mpp; Doku dk = sec(tur, k / s1, cev, px1); vec2 orta = dk.c * s1;
  if (gec > .002) { float s2 = s1 * 2.; Doku d2 = sec(tur, k / s2, cev, px1 * 2.); dk.g = mix(dk.g, d2.g, gec); dk.ao = mix(dk.ao, d2.ao, gec); dk.tel = mix(dk.tel, d2.tel, gec); if (gec > .5) orta = d2.c * s2; }
  float ince = smoothstep(4.5, 15., px1); dk.g *= mix(.52, 1., ince); float dog = tur == 7 || tur == 9 ? 1. : 0.; dk.ao = mix(mix(mix(1., .80, dog), dk.ao, .58), dk.ao, ince);
  float uzak = smoothstep(7.5, 5., L); dk.g *= mix(.35, 1., uzak); dk.ao = mix(mix(1., .86, dog), dk.ao, uzak);
  if (uOru.w > .5) { float sy = floor((vWP.y - uOru.x) / uOru.z) * uOru.z; float ac = fract(atan(vWP.z - uOruS.y, vWP.x - uOruS.x) / 6.28318 + uOruS.w); float e = uOru.y - ac * uOruS.z - hs1(vec2(floor(ac * 260.), 1.)) * uOru.z * .8 * step(uOruS.z, 0.); if (sy > e) discard; totalEmissiveRadiance += vec3(1., .82, .55) * smoothstep(uOru.z * 2.5, 0., e - sy) * .4; }
  if (uJakVar > .5) { vec2 ju = k / uKBoy; ju = clamp(ju, vec2(.001), vec2(.999)); vec4 j = textureGrad(uJak, ju, dFdx(k) / uKBoy * .8, dFdy(k) / uKBoy * .8); diffuseColor.rgb *= j.rgb; diffuseColor.a *= j.a; if (diffuseColor.a < .35) discard; totalEmissiveRadiance += j.rgb * uIsima; }
  float rs = hs1(floor(orta / s1) + 11.); bool ipli = tur == 7; bool kum = tur == 1 || tur == 2 || tur == 4 || tur == 6 || tur == 9 || tur == 12 || tur == 15; if (tur == 11) { float n1 = gur(vec2(k.x * 2.1, k.y * 26.)), n2 = gur(vec2(k.x * .7 + 3., k.y * 7.)); diffuseColor.rgb *= .80 + .26 * n1 + .20 * n2; }
  if (ipli) diffuseColor.rgb *= .93 + .14 * rs; diffuseColor.rgb *= mix(1., dk.ao, tur == 11 ? 1. : .82) * (1. + dk.tel * .13);
  if (ipli) { float ld = dot(diffuseColor.rgb, vec3(.3, .6, .1)); diffuseColor.rgb = mix(vec3(ld), diffuseColor.rgb, 1. + (1. - dk.ao) * .55); }
  gTen = tur == 14 ? 1. : 0.; gTuy = ipli ? .8 : kum ? .30 : gTen * .5; gMetal = tur == 10 ? 1. : 0.; float tb = tur == 5 ? .30 : tur == 8 ? .10 : tur == 11 ? .14 : tur == 13 ? .22 : tur == 9 ? .10 : tur == 14 ? .16 : tur == 3 ? .03 : 0.; gParlak = max(vT.w, tb); gCila = (tur == 0 || tur == 13 || tur == 5 || tur == 11) && vT.w > .01 ? 1. : 0.; gSert = gCila > .5 ? (tur == 11 ? 60. : 110.) : tur == 5 ? 46. : tur == 10 ? 90. : tur == 14 ? 18. : 22.;
`;
const NORMAL_F = /* glsl */`
  { vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 t0 = dFdx(k), t1 = dFdy(k); if (tur == 8) { t0.y *= .3; t1.y *= .3; }
    vec3 Nn = normal, q1p = cross(q1, Nn), q0p = cross(Nn, q0); vec3 TT = q1p * t0.x + q0p * t1.x, BB = q1p * t0.y + q0p * t1.y; float dt = max(dot(TT, TT), dot(BB, BB)); float sc = dt == 0. ? 0. : inversesqrt(dt); TT *= sc; BB *= sc;
    float kop = length(t0) + length(t1); float say = kop > mpp * 14. ? 0. : 1.; normal = normalize(Nn - (TT * dk.g.x + BB * dk.g.y) * .62 * say); gYon = normalize(TT * dk.yon.x + BB * dk.yon.y + 1e-5); }
`;
const SON_F = /* glsl */`
  if (gMetal > .5) { vec3 Vv = normalize(vViewPosition); vec3 Rg = reflect(-Vv, normal), R = inverseTransformDirection(Rg, viewMatrix); float fr = pow(1. - saturate(dot(normal, Vv)), 4.); reflectedLight.directDiffuse += odaYansi(R, Rg) * mix(diffuseColor.rgb, vec3(1.), fr * .7) * .85; }
  if (gCila > .5) { vec3 Vv = normalize(vViewPosition); vec3 Rg = reflect(-Vv, normal), R = inverseTransformDirection(Rg, viewMatrix); float fr = .045 + .55 * pow(1. - saturate(dot(normal, Vv)), 4.); reflectedLight.directDiffuse += odaYansi(R, Rg) * fr * gParlak; }
  totalEmissiveRadiance += diffuseColor.rgb * vT.z;
`;

/* örülme eşiği: bir maketin bütün parçaları aynı eşiği paylaşır. e = (taban y, eşik, sıra boyu, açık) · s = (merkez x, z, sarmal yüksekliği, başlangıç açısı) */
let oruNo = 1; export const oruKur = (sira = 0.006) => ({ kim: oruNo++, e: { value: new Vector4(0, 1e4, sira, 0) }, s: { value: new Vector4(0, 0, 0, 0) } });
/* kumas({ renk, cift, saydam, jak, kboy, isima, oru, kose, koseAnahtar }) → malzeme
   jak: ilmek ilmek işlenecek resim (doku) · kboy: o resmin kumaştaki boyu (m) · oru: ortak {value: Vector4(taban, eşik, sıra, açık)} · kose: tepe noktası hareketi */
export function kumas(o = {}) {
  const m = new MeshLambertMaterial({ color: new Color(o.renk || "#ffffff"), side: o.cift ? DoubleSide : FrontSide, vertexColors: o.vc !== false, transparent: !!o.saydam, opacity: o.opak == null ? 1 : o.opak, fog: o.sis !== false, depthWrite: o.derinlik !== false });
  const u = { uOru: (o.oru && o.oru.e) || { value: new Vector4(0, 1e4, 0.02, 0) }, uOruS: (o.oru && o.oru.s) || { value: new Vector4(0, 0, 0, 0) }, uKBoy: { value: o.kboy ? new Vector2(o.kboy[0], o.kboy[1]) : new Vector2(1, 1) }, uJak: { value: o.jak || BOS_DOKU }, uJakVar: { value: o.jak ? 1 : 0 }, uIsima: { value: o.isima || 0 }, ...(o.u || {}) };
  m.userData.u = u; const kose = o.kose || "", bas = o.koseBas || "", son = o.renkSon || "", basF = o.basF || "";
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, ORTAK, u);
    s.vertexShader = (o.ornekIsik ? "#define ORNEK_ISIK\n" : "") + s.vertexShader.replace("#include <common>", "#include <common>\n" + BAS_V + bas).replace("#include <begin_vertex>", `#include <begin_vertex>
      vec3 oSc = vec3(1.);
      #ifdef USE_INSTANCING
      oSc = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz));
      #endif
      vOP = position * oSc; vON = normal; vK = aK; vT = aT;
      #ifdef USE_INSTANCING_COLOR
      if (aT.w < -.5) vColor.rgb = color;
      #endif
      #ifdef ORNEK_ISIK
      vT.z += aIsik;
      #endif
      ${kose}
    `).replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\n { vec4 wq = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n wq = instanceMatrix * wq;\n#endif\n vWP = (modelMatrix * wq).xyz; }");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + BAS_F + basF).replace("#include <lights_lambert_pars_fragment>", LAMBERT_F).replace("#include <color_fragment>", "#include <color_fragment>\n" + RENK_F + son).replace("#include <normal_fragment_maps>", NORMAL_F).replace("#include <aomap_fragment>", SON_F);
  };
  const anahtar = "ilmek" + (o.ornekIsik ? "i" : "") + (o.koseAnahtar || "") + kose.length + "_" + bas.length + "_" + son.length + "_" + basF.length; m.customProgramCacheKey = () => anahtar;
  /* gölge de aynı hareketi yapsın */
  if (kose) { const g = new MeshDepthMaterial({ depthPacking: RGBADepthPacking }); g.onBeforeCompile = (s) => { Object.assign(s.uniforms, ORTAK, u); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec2 aK; attribute vec4 aT; varying vec2 vK; varying vec4 vT; varying vec3 vOP, vON, vWP; uniform float uZaman;\n" + bas).replace("#include <begin_vertex>", "#include <begin_vertex>\n vec3 objectNormal = normal; vec3 oSc = vec3(1.); vK = aK; vT = aT;\n" + kose); }; g.customProgramCacheKey = () => anahtar + "g"; m.userData.golge = g; }
  return m;
}
