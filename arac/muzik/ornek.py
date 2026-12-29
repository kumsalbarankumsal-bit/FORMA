#!/usr/bin/env python3
"""ÇALGI PAKETLERİ · açık lisanslı enstrüman kayıtlarından uygulamanın çaldığı küçük paketleri kurar.
Her çalgı tek dosyadır (peş peşe dizilmiş sesler); hangi nota nerede, src/dunya/veri/calgi.json söyler.
Kullanım: python3 ornek.py <kaynak klasörü> <public/ses/calgi> <src/dunya/veri/calgi.json> [çalgı,çalgı] [--ses]
Kaynaklar (kaynak klasöründe git kopyaları): SalamanderGrandPiano, jlearman.jRhodes3d, dsmolken.double-bass, virtuosity_drums, karoryfer.swirly-drums, VSCO-2-CE, VCSL, blanket"""
import sys, os, re, glob, json, subprocess
import numpy as np
SR = 44100
def oku(f, kanal):
    h = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", str(kanal), "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(h, np.float32).reshape(-1, kanal).astype(np.float64)
def kirp(x, sn, son, on=0.004, esik=0.012):
    """baştaki sessizliği at, istenen boya indir, kuyruğu doğal sönümle bitir"""
    m = np.abs(x).max(1); t = m.max(); i = int(np.argmax(m > t * esik)); x = x[max(0, i - int(on * SR)):]; n = min(len(x), int(sn * SR)); x = x[:n].copy()
    g = min(n, int(son * SR)); u = np.linspace(0, 1, g); x[n - g:] *= ((np.cos(np.pi * u) + 1) / 2)[:, None]; a = min(n, int(0.002 * SR)); x[:a] *= np.linspace(0, 1, a)[:, None]; return x
NOTA = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
def midi(ad):
    m = re.match(r"([a-gA-G])(#|b)?(-?\d)$", ad); return NOTA[m[1].lower()] + {"#": 1, "b": -1, None: 0}[m[2]] + 12 * (int(m[3]) + 1)
def perde(x):
    """temel frekans (yarım ses): adlandırmadaki oktav farkını yakalamak için"""
    y = x.mean(1); b = int(0.35 * SR); y = y[b:b + 32768] if len(y) > b + 32768 else y[-32768:]; y = y * np.hanning(len(y)); F = np.fft.rfft(y, 1 << 18); a = np.fft.irfft(np.abs(F) ** 1.0); f = SR / (1 << 18); lo, hi = int(SR / 2200), int(SR / 26)
    k = lo + int(np.argmax(a[lo:hi])); 
    for bol in (2, 3, 4):
        if k // bol > lo and a[k // bol - 2:k // bol + 3].max() > 0.88 * a[k]: k = k // bol; break
    return 69 + 12 * np.log2(SR / k / 440)
def liste(K):
    g = lambda p: sorted(glob.glob(os.path.join(K, p))); L = {}
    P = []
    for f in g("SalamanderGrandPiano/Samples/*.flac"):
        m = re.match(r"([A-G]#?\d)v(\d+)\.flac", os.path.basename(f))
        if m: n = midi(m[1]); P.append((n, 0 if m[2] == "5" else 1, f, max(1.8, 8.0 - (n - 21) * 0.07), 0.45))
    L["piyano"] = (2, sorted(P), 4)
    L["rodos"] = (1, sorted((int(os.path.basename(f)[2:5]), 0 if f.endswith("_2.flac") else 1, f, max(2.2, 5.6 - (int(os.path.basename(f)[2:5]) - 29) * 0.05), 0.5) for f in g("jlearman.jRhodes3d/jRhodes3d-mono/*.flac")), 5)
    L["bas"] = (1, sorted((midi(re.match(r"pizz_([a-g]b?\d)_", os.path.basename(f))[1]), {"p": 0, "m": 1}[os.path.basename(f)[-6]] + (2 if f[-5] == "b" else 0), f, 2.3, 0.6) for f in g("dsmolken.double-bass/pizz/pizz_*.wav")), 5)
    L["vibrafon"] = (1, sorted((12 + midi(re.match(r"Vibes_soft_([A-G]\d)_v(\d)", os.path.basename(f))[1]), int(re.search(r"_v(\d)_", f)[1]) - 1, f, 4.4, 0.55) for f in g("VCSL/Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/*.wav") if "_v2_" in f), 5)
    Y = []
    for i, (p, kac) in enumerate([("VSCO-2-CE/Strings/Cello Section/susvib/*_v1_1.wav", 0), ("VSCO-2-CE/Strings/Viola Section/susvib/*_v1_1.wav", 1), ("VSCO-2-CE/Strings/Violin Section/susVib/*_v1.wav", 2)]):
        for f in g(p): Y.append((12 + midi(re.search(r"_([A-G]#?\d)_v", f)[1]), kac, f, 6.2, 0.16))
    L["yayli"] = (2, sorted(Y, key=lambda q: (q[1], q[0])), 6)
    D = []; ek = lambda ad, l, sn: D.extend((ad, i, f, sn, 0.4) for i, f in enumerate(l)); V = "virtuosity_drums/Samples/lofi/"
    ek("lkick", g(V + "kick/lofi_kick_snoff_vl2_rr[12].flac") + g(V + "kick/lofi_kick_snoff_vl3_rr[12].flac"), 0.6); ek("lsnare", [f for n in (10, 13, 16, 19) for f in g(V + f"snare/lofi_snare_center_vl{n}.flac")], 0.7); ek("lyan", [f for n in (6, 8, 10, 12) for f in g(V + f"snare/lofi_snare_crossstick_vl{n}.flac")], 0.45)
    ek("lhat", g(V + "hh/lofi_hh_closed_vl1_rr[1234].flac") + g(V + "hh/lofi_hh_closed_vl2_rr[12].flac"), 0.32); ek("lacik", g(V + "hh/lofi_hh_open_vl1_rr[12].flac"), 0.9); ek("lride", g(V + "ride/lofi_ride_ride_vl1_rr[1234].flac"), 1.7)
    W = "karoryfer.swirly-drums/Samples/"; ek("fride", g(W + "ride/ride_vl[35]_rr[123].wav"), 2.4); ek("fayak", g(W + "hat_foot/hh_foot_vl[35]_rr[12].wav"), 0.45); ek("ftak", g(W + "snare_main/snare_hit_vl[36]_rr[12]_top.wav"), 0.5); ek("fdon", g(W + "snare_stir/stir_dl[12]_skin_rr[1234].wav"), 2.2); ek("fkick", g(W + "kick_buzz/*_vl[25]_rr[12].wav"), 0.6)
    L["davul"] = (1, D, 4); return L
def main():
    K, C, J = sys.argv[1:4]; sec = [a for a in sys.argv[4:] if not a.startswith("--")]; os.makedirs(C, exist_ok=True); yer = json.load(open(J)) if os.path.exists(J) else {}
    for ad, (kn, L, q) in liste(K).items():
        if sec and ad not in sec[0].split(","): continue
        par, Y, t = [], [], 0.0; isr = np.zeros((int(0.25 * SR), kn)); isr[int(0.1 * SR):int(0.1 * SR) + 24] = 0.8; par.append(isr); t = 0.25; kay = {}
        for n, kat, f, sn, son in L:
            x = kirp(oku(f, kn), sn, sn * son if ad != "yayli" else 0.9, esik=0.012 if ad != "yayli" else 0.02); tp = np.abs(x).max(); 
            if isinstance(n, int) and ad != "davul": 
                p = perde(x); kay.setdefault(kat, []).append(p - n)
            rms = np.sqrt((x[int(0.6 * SR):int(2.6 * SR)] ** 2).mean()) if ad == "yayli" else np.sqrt((x[:int(0.4 * SR)] ** 2).mean()); par += [x / tp * 0.72, np.zeros((int(0.07 * SR), kn))]; Y.append([n, kat, round(t, 4), round(len(x) / SR, 3), round(float(tp / 0.72), 4), round(float(20 * np.log10(rms + 1e-9)), 1)]); t += len(x) / SR + round(0.07 * SR) / SR
        # örnek sınırlarında kayma birikmesin: başlangıçlar gerçek örnek sayısından yazılır
        b = 0; i = 0; bas = []
        for k, p in enumerate(par): bas.append(b); b += len(p)
        for i, y in enumerate(Y): y[2] = round(bas[1 + 2 * i] / SR, 5)
        # ses gücü: çalgı içindeki doğal fark korunur, genel düzey eşitlenir. Yaylıda her nota aynı güçtedir; davulda her parça kendi içinde
        nr = [10 ** (y[5] / 20) for y in Y]
        for i, y in enumerate(Y):
            if ad == "yayli": k = 0.10 / nr[i]
            elif ad == "davul": k = 0.72 / max(z[4] for z in Y if z[0] == y[0]) / 0.72 * 0.9
            else: k = 0.10 / float(np.median([v for v, z in zip(nr, Y) if z[1] == max(q[1] for q in Y if q[1] < 2)]))
            y[4] = round(y[4] * k, 4); y.pop()
        W = np.concatenate(par).astype(np.float32); c = os.path.join(C, ad + ".mp3"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(kn), "-i", "-", "-c:a", "libmp3lame", "-q:a", str(q), "-map_metadata", "-1", c], input=W.tobytes(), check=True)
        for kat, l in kay.items(): o = np.median(l); print(f"  {ad} kat {kat}: ad ile perde farkı ortanca {o:+.2f}", [round(v, 1) for v in l][:14])
        ak = [round(float(np.median(l)), 2) for l in kay.values()]; yer[ad] = {"kn": kn, "ak": ak[0] if ak else 0, "sn": round(len(W) / SR, 2), "l": Y}; print(ad, len(Y), "ses", round(len(W) / SR), "sn", round(os.path.getsize(c) / 1e6, 2), "MB, kazanç", min(y[4] for y in Y), max(y[4] for y in Y))
    json.dump(yer, open(J, "w"), separators=(",", ":"))
main()
