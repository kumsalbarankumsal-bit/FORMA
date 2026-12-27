/* TİFO · küçük WebGL2 çekirdeği: matris, gölgelendirici, örnekleme tamponu, ışıma. Dış kitaplık yok. */
export const M4 = {
  carp(a, b, o = new Float32Array(16)) { for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; },
  bakis(fov, en, n, f) { const t = 1 / Math.tan(fov / 2), o = new Float32Array(16); o[0] = t / en; o[5] = t; o[10] = (f + n) / (n - f); o[11] = -1; o[14] = (2 * f * n) / (n - f); return o; },
  bak(e, c, u = [0, 1, 0]) { const z = norm([e[0] - c[0], e[1] - c[1], e[2] - c[2]]), x = norm(capraz(u, z)), y = capraz(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -ic(x, e), -ic(y, e), -ic(z, e), 1]); },
  nokta(m, p) { const w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; return [(m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w, (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w, w]; },
};
export const ic = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const capraz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const ara3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const hexRgb = (h) => { const n = parseInt(h.slice(1), 16); return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255]; };
export const yumus = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * t * (t * (t * 6 - 15) + 10); };

export function program(gl, v, f) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const sh = gl.createShader(t); gl.shaderSource(sh, "#version 300 es\nprecision highp float;\nprecision highp int;\n" + s); gl.compileShader(sh); if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(sh)); gl.attachShader(p, sh); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0; for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); if (a) { const ad = a.name.replace(/\[0\]$/, ""); u[ad] = gl.getUniformLocation(p, a.name); } }
  return { p, u };
}
export function vao(gl, prog, alanlar, idx) { const v = gl.createVertexArray(); gl.bindVertexArray(v); const tampon = {};
  for (const [ad, veri, boy, bolen] of alanlar) { const l = gl.getAttribLocation(prog.p, ad); const b = gl.createBuffer(); tampon[ad] = b; gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, veri, bolen === 2 ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW); if (l < 0) continue; gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, boy, gl.FLOAT, false, 0, 0); if (bolen) gl.vertexAttribDivisor(l, 1); }
  if (idx) { const b = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, b); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW); } gl.bindVertexArray(null); return { v, tampon }; }
export function doku(gl, yakin = true) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); const m = yakin ? gl.NEAREST : gl.LINEAR; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, m); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, m); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); return t; }

const TAM = `out vec2 v; void main(){ vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2); v = p; gl_Position = vec4(p*2.-1., 0., 1.); }`;
/* sahne → çoklu örnekleme → doku → parlak geçiş → iki yönlü bulanıklık → ekran */
export function isima(gl, { ornek = 4, acik = true } = {}) {
  const pPar = program(gl, TAM, `in vec2 v; out vec4 o; uniform sampler2D t; uniform float esik; void main(){ vec3 c = texture(t, v).rgb; float l = max(c.r, max(c.g, c.b)); o = vec4(c * smoothstep(esik, 1.0, l), 1.); }`);
  const pBul = program(gl, TAM, `in vec2 v; out vec4 o; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = texture(t, v).rgb * .227; vec2 a = d * 1.385, b = d * 3.231; c += (texture(t, v + a).rgb + texture(t, v - a).rgb) * .316; c += (texture(t, v + b).rgb + texture(t, v - b).rgb) * .0703; o = vec4(c, 1.); }`);
  const pSon = program(gl, TAM, `in vec2 v; out vec4 o; uniform sampler2D t, b1, b2; uniform float guc, zaman, koyu; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ vec4 s = texture(t, v); vec3 c = s.rgb + (texture(b1, v).rgb * .55 + texture(b2, v).rgb * .75) * guc; vec2 q = v - .5; c *= 1. - koyu * dot(q, q) * 1.35; if (koyu > .1) c = c / (1. + max(vec3(0.), c - .82) * .55); c += (h(v * 917. + fract(zaman)) - .5) * .018; o = vec4(c, s.a); }`);
  const S = { w: 0, h: 0 }; const hedef = (w, h) => { const t = doku(gl, false); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; };
  const sil = () => { if (!S.w) return; gl.deleteFramebuffer(S.ms); gl.deleteRenderbuffer(S.rc); gl.deleteRenderbuffer(S.rd); for (const x of [S.a, S.b, S.c, S.d, S.e]) { gl.deleteFramebuffer(x.f); gl.deleteTexture(x.t); } };
  const bosVao = gl.createVertexArray();
  return { boyut(w, h) { if (S.w === w && S.h === h) return; sil(); S.w = w; S.h = h; const n = Math.min(ornek, gl.getParameter(gl.MAX_SAMPLES)); S.ms = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, S.ms); S.rc = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, S.rc); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.RGBA8, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, S.rc);
      S.rd = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, S.rd); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, S.rd);
      S.a = hedef(w, h); const q = Math.max(2, w >> 2), r = Math.max(2, h >> 2); S.b = hedef(q, r); S.c = hedef(q, r); S.d = hedef(Math.max(2, w >> 4), Math.max(2, h >> 4)); S.e = hedef(Math.max(2, w >> 4), Math.max(2, h >> 4)); gl.bindFramebuffer(gl.FRAMEBUFFER, null); },
    basla() { gl.bindFramebuffer(gl.FRAMEBUFFER, S.ms); gl.viewport(0, 0, S.w, S.h); },
    bitir({ esik = 0.78, guc = 0.8, koyu = 0.5, zaman = 0 } = {}) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, S.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, S.a.f); gl.blitFramebuffer(0, 0, S.w, S.h, 0, 0, S.w, S.h, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.bindVertexArray(bosVao); gl.activeTexture(gl.TEXTURE0);
      const ciz = (p, kay, hed, f) => { gl.useProgram(p.p); gl.bindFramebuffer(gl.FRAMEBUFFER, hed ? hed.f : null); gl.viewport(0, 0, hed ? hed.w : S.w, hed ? hed.h : S.h); gl.bindTexture(gl.TEXTURE_2D, kay.t); if (f) f(p.u); gl.drawArrays(gl.TRIANGLES, 0, 3); };
      if (acik) { ciz(pPar, S.a, S.b, (u) => gl.uniform1f(u.esik, esik)); ciz(pBul, S.b, S.c, (u) => gl.uniform2f(u.d, 1 / S.b.w, 0)); ciz(pBul, S.c, S.b, (u) => gl.uniform2f(u.d, 0, 1 / S.b.h)); ciz(pBul, S.b, S.d, (u) => gl.uniform2f(u.d, 1 / S.d.w, 0)); ciz(pBul, S.d, S.e, (u) => gl.uniform2f(u.d, 0, 1 / S.d.h)); ciz(pBul, S.e, S.d, (u) => gl.uniform2f(u.d, 1.5 / S.d.w, 0)); }
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, S.b.t); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, S.d.t); gl.activeTexture(gl.TEXTURE0); ciz(pSon, S.a, null, (u) => { gl.uniform1i(u.t, 0); gl.uniform1i(u.b1, 1); gl.uniform1i(u.b2, 2); gl.uniform1f(u.guc, acik ? guc : 0); gl.uniform1f(u.koyu, koyu); gl.uniform1f(u.zaman, zaman); }); gl.bindVertexArray(null); },
    sil };
}
export const KALITE = { ultra: { dpr: 2, ornek: 4, isima: true, fps: 60 }, yuksek: { dpr: 1.6, ornek: 4, isima: true, fps: 60 }, dengeli: { dpr: 1, ornek: 2, isima: false, fps: 30 }, pil: { dpr: 1, ornek: 2, isima: false, fps: 0 } };
/* tek döngü: görünmeyen ya da gizli sahne çizmez; kare süresi uzarsa çözünürlük kendiliğinden düşer */
export function dongu(canvas, ayar, ciz) {
  let id = 0, acik = true, gorunur = true, son = 0, dt = 0, yok = false, oran = Math.min(ayar.dpr, window.devicePixelRatio || 1), topla = 0, say = 0, kirli = true; const ara = ayar.fps ? 1000 / ayar.fps - 3 : 0;
  const boy = () => { const r = canvas.getBoundingClientRect(); const z = canvas.offsetWidth ? r.width / canvas.offsetWidth : 1; const w = Math.max(2, Math.round(r.width * oran)), h = Math.max(2, Math.round(r.height * oran)); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } return { w, h, cw: r.width, ch: r.height, z: z || 1 }; };
  const f = (t) => { if (yok) return; id = 0; if (!acik || !gorunur || document.hidden) return; if (ayar.fps || kirli) { if (t - son >= ara || kirli) { dt = Math.min(0.05, (t - son) / 1000 || 0.016); if (ayar.fps === 60 && son && t - son < 200) { topla += t - son; if (++say === 40) { const o = topla / 40; if (o > 30 && oran > 0.75) oran = Math.max(0.75, oran * 0.82); topla = 0; say = 0; } } son = t; const surer = ciz(t / 1000, dt, boy()); kirli = !!surer; } } if (ayar.fps || kirli) id = requestAnimationFrame(f); };
  const kalk = () => { if (!id && !yok) id = requestAnimationFrame(f); }; const io = typeof IntersectionObserver !== "undefined" ? new IntersectionObserver((e) => { gorunur = e[e.length - 1].isIntersecting; if (gorunur) { kirli = true; kalk(); } }) : null; if (io) io.observe(canvas); const gz = () => { if (!document.hidden) { son = 0; kirli = true; kalk(); } }; document.addEventListener("visibilitychange", gz); const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(() => { kirli = true; kalk(); }) : null; if (ro) ro.observe(canvas); kalk();
  return { iste() { kirli = true; kalk(); }, ac(v) { acik = v; if (v) { kirli = true; kalk(); } }, yok() { yok = true; if (id) cancelAnimationFrame(id); if (io) io.disconnect(); if (ro) ro.disconnect(); document.removeEventListener("visibilitychange", gz); } };
}
