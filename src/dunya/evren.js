/* EVREN · mekânların denetleyicisi. Masa, dünya, soyunma odası, zirve salonu, kupa koridoru, final gecesi ve maç aynı tuvalde yaşar; aralarında yürünür.
   React yalnız "şuraya git" der; geçiş, bekleme ve ışık buradadır. */
import { Motor, gsap } from "./motor.js";
import { macKur } from "./sahne/mac.js";
import { kureKur } from "./sahne/kure.js";
import { masaKur } from "./sahne/masa.js";
import { yerKur } from "./sahne/yer.js";
import { geceKur } from "./sahne/gece.js";
import { YER } from "./yerVeri.js";
const bek = (ms) => new Promise((r) => setTimeout(r, ms));
/* sahne başına görüntü ayarı */
const AYAR = { masa: { par: 0.85, kar: 1, vig: 0.16, gren: 0.01, doy: 1.05, acik: 0 }, kure: { par: 0.8, kar: 1.04, vig: 0.12, gren: 0.006, doy: 1.02, acik: 0 }, yer: { par: 0.72, kar: 1, vig: 0.18, gren: 0.01, doy: 1.04, acik: 0 } };
export const MEKAN = ["masa", "kure", "soyunma", "zirve", "koridor", "gece"];
export class Evren {
  constructor(tuval, { kalite = 2, az = false, v, ses }) {
    const m = (this.m = new Motor(tuval, { kalite })); m.gsap = gsap; m.rig.az = az; m.rig.el = 0; this.az = az; this.v = v; this.ses = ses || (() => {}); this.mesgul = 0; this.durak = "masa"; this.yer = {}; this._bek = {};
    m.ekle("masa", (M) => masaKur(M, v)); m.ekle("kure", (M) => kureKur(M, v.kure)); for (const k in YER) m.ekle(k, (M) => yerKur(M, YER[k].veri, YER[k])); m.ekle("gece", (M) => geceKur(M));
    const k = (this.kara = document.createElement("div")); k.className = "uc-kara"; k.setAttribute("aria-hidden", "true"); k.style.cssText = "position:absolute;inset:0;background:#030406;opacity:0;pointer-events:none;"; tuval.after(k); this._ac("masa");
  }
  /* sahneyi kurar ve kamerasını koyar; perdenin arkasında çağrılır */
  _ac(ad) { const m = this.m; const s = m.ac(ad); m.rig.el = ad === "kure" && !this.az ? 0.5 : 0; m.rig.don.a = m.rig.don.e = 0; m.rig.don.r = 1; m.rig.kay.x = m.rig.kay.y = 0; Object.assign(m.a, AYAR[ad] || AYAR.yer); m.rig.koy(s.kam()); if (ad === "masa") this.masa = s; else if (ad === "kure") { this.kure = s; this.kureKay(); if (!this._kb && !this.az) { this._kb = 1; s.basla(false); } } else this.yer[ad] = s; if (s.saat) { const h = new Date(); s.saat(this._h == null ? h.getHours() + h.getMinutes() / 60 : this._h); } this.sahneAd = ad; m.uyan(2500); return s; }
  /* bir mekânın sahnesi: ilk istekte kurulur, resimleri gelince döner */
  async al(ad) { const s = this.m.al(ad); if (ad === "masa") this.masa = s; else if (ad === "kure") this.kure = s; else this.yer[ad] = s; if (s.hazir) await s.hazir(); return s; }
  karart(v, sn) { const k = this.kara; if (this.az || !sn) { k.style.transition = "none"; k.style.opacity = v; return Promise.resolve(); } k.style.transition = `opacity ${sn}s ${v ? "cubic-bezier(.5,0,.8,.4)" : "cubic-bezier(.2,.6,.3,1)"}`; k.style.opacity = v; return bek(sn * 1000); }
  /* yürüyüş: önce bulunduğun yerde öne doğru adım, karanlık, yeni yerin ışığı */
  async git(ad, { hemen } = {}) {
    if (!MEKAN.includes(ad)) ad = "masa"; this.durak = ad; if (this.film || this._gec) return this._gec; if (this.sahneAd === ad) return;
    this._gec = (async () => { try { let ilk = true; while (this.sahneAd !== this.durak && !this.film) { const h = this.durak; const hz = this.al(h); if (ilk && !hemen) { const e = this.m.sahne; if (e && e.G && e.G.b && !this.az) { gsap.killTweensOf(e.G); gsap.to(e.G, { b: e.G.b * 0.86, duration: 0.5, ease: "power2.in", onUpdate: () => { this.m.uyan(300); } }); } await this.karart(1, 0.36); } ilk = false; await Promise.race([hz, bek(9000)]); if (h !== this.durak) continue; const s = this._ac(h); if (s.gir) s.gir(this.az); else if (s.G && s.G.b && !this.az) { const b = s.G.b; s.G.b = b * 0.93; gsap.to(s.G, { b, duration: 1.5, ease: "power3.out", onUpdate: () => this.m.uyan(400) }); } await bek(this.az ? 30 : 60); } } finally { this._gec = null; this.karart(0, 0.7); this.m.uyan(2500); this.dinle && this.dinle(this.sahneAd); } })(); return this._gec;
  }
  kureKay() { const m = this.m, dar = m.w < 760 || m.w < m.h; m.rig.kay.x = 0; m.rig.kay.y = dar ? 0.06 : 0.0; }
  yaz(v) { this.v = v; const K = this.kure; if (K && v.kure) { const k = JSON.stringify(v.kure.konular.map((q) => [q.guc, q.sogur])); if (k !== this._kk0) { this._kk0 = k; K.konuYaz(v.kure.konular); } const y = JSON.stringify([v.kure.sehir, v.kure.onceki]); if (y !== this._kk1) { this._kk1 = y; K.sehirYaz(v.kure.onceki, v.kure.sehir, v.kure.vurgu); K.bak(...v.kure.sehir, 4); } } }
  saat(h) { this._h = h; for (const s of [this.kure, this.masa, ...Object.values(this.yer)]) if (s && s.saat) s.saat(h); this.m.uyan(); }
  boyut() { const s = this.m.sahne; if (!s) return; if (s === this.kure) { this.m.rig.koy(s.kam()); this.kureKay(); } else if (s.boyut) s.boyut(); this.m.uyan(); }
  hareket(az) { this.az = az; this.m.rig.az = az; this.m.rig.el = !az && this.sahneAd === "kure" ? 0.5 : 0; }
  /* ── MAÇ FİLMİ ── */
  async mac(v, cb) { if (this.film || this.mesgul) return null; this.mesgul = 1; const m = this.m; if (this._gec) await this._gec; await this.karart(1, 0.45); m.ekle("mac", (M) => macKur(M, v)); const S = m.ac("mac"); m.rig.el = this.az ? 0 : 1; m.rig.kay.x = m.rig.kay.y = 0; m.rig.don.a = m.rig.don.e = 0; m.rig.don.r = 1; S.film.cb = cb || {}; S.film.kur({}); this.film = S; this.sahneAd = "mac"; this.karart(0, 0.8); return S; }
  async macKapat() { const m = this.m; if (!this.film) { this.mesgul = 0; return; } const S = this.film; await this.karart(1, 0.4); m.lup.r = 0; this.film = null; this.mesgul = 0; this.sahneAd = null; await this.al(this.durak); this._ac(this.durak); S.temizle && S.temizle(); delete m.sahneler.mac; this.karart(0, 0.7); }
  basla() { this.m.basla(); } durdur(v) { this.m.durdu = !!v; if (!v) this.m.uyan(); }
  bitir() { try { gsap.globalTimeline.getChildren(true, true, true).forEach((t) => t.kill()); } catch (e) {} this.kara.remove(); this.m.bitir(); }
}
export { gsap };
