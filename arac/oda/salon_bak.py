"""Salon EXR'ine bakmak için: salon_bak.py <exr> <jpg> [en] · iki kare yan yana değil alt alta: gündüz ve gece"""
import sys, numpy as np, OpenEXR; from PIL import Image
def oku(f):
    D = {}; F = OpenEXR.File(f, separate_channels=True)
    for k, c in [t for p in F.parts for t in p.channels.items()]: a = k.split("."); D.setdefault(a[0], {})[a[-1]] = np.asarray(c.pixels, np.float32)
    R = {k: np.stack([v[q] for q in "RGB"], -1) for k, v in D.items() if "R" in v}; a = D.get("alfa", {}); R["alfa"] = next(iter(a.values())) if a else np.ones(next(iter(R.values())).shape[:2], np.float32); return R
def egri(x): a, b, c, d, e = 2.51, .03, 2.43, .59, .14; x = np.maximum(x, 0) * .62; return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
SAAT = {"sabah": dict(lamba=.35, gok=(.95, .98, 1.05), sabah=(1.5, 1.02, .62), ikindi=(0, 0, 0), dis=((.52, .66, .86), (.95, .80, .62))), "ogle": dict(lamba=.22, gok=(1.25, 1.27, 1.30), sabah=(0, 0, 0), ikindi=(0, 0, 0), dis=((.45, .62, .92), (.86, .90, .95))), "ikindi": dict(lamba=.55, gok=(.80, .72, .66), sabah=(0, 0, 0), ikindi=(1.7, .92, .42), dis=((.42, .48, .70), (1.05, .66, .36))), "gece": dict(lamba=1.15, gok=(.006, .010, .020), sabah=(0, 0, 0), ikindi=(0, 0, 0), dis=((.006, .012, .032), (.030, .040, .070)))}
def kar(R, s, poz=1.):
    q = SAAT[s]; h, w = R["alfa"].shape; c = sum(np.nan_to_num(R[k]) * np.array(q[k], np.float32) for k in ("lamba", "gok", "sabah", "ikindi") if k in R); y = np.linspace(0, 1, h)[:, None, None]; d = np.array(q["dis"][0]) * (1 - y * 1.6).clip(0, 1) + np.array(q["dis"][1]) * (y * 1.6).clip(0, 1); return egri((c + d * (1 - np.clip(R["alfa"], 0, 1))[..., None] * 1.1) * poz) ** (1 / 2.2)
if __name__ == "__main__":
    R = oku(sys.argv[1]); en = int(sys.argv[3]) if len(sys.argv) > 3 else R["alfa"].shape[1]; print({k: [round(float(np.percentile(v, p)), 3) for p in (50, 95, 99.9)] for k, v in R.items()}); L = [Image.fromarray((kar(R, s, 1.) * 255).astype("uint8")) for s in (sys.argv[4].split(",") if len(sys.argv) > 4 else ("ogle", "gece"))]; L = [i.resize((en, round(en * i.height / i.width)), Image.LANCZOS) for i in L]; o = Image.new("RGB", (en, sum(i.height for i in L))); y = 0
    for i in L: o.paste(i, (0, y)); y += i.height
    o.save(sys.argv[2], quality=90)
