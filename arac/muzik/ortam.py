#!/usr/bin/env python3
"""ORTAM SESLERİ · dikişsiz döngüler. Kaynak: Blanket uygulamasının ses klasörü (rafaelmardojai/blanket; sesler CC0, kamu malı ya da CC BY; bkz. public/ses/KAYNAK.txt).
Kullanım: python3 ortam.py <kaynak/blanket/data/resources/sounds> <public/ses/ortam>. Dosyanın iki ucunda 0,30 sn pay vardır; döngü payın içinden kesilir (ses.js: PAY)."""
import sys, os, subprocess
import numpy as np
SR, PAY = 44100, 0.30
L = [("yagmur-cam", "rain.ogg", 6, 46, -27), ("somine", "fireplace.ogg", 1, 40, -29), ("kafe", "coffee-shop.ogg", 2, 48, -28), ("gece-bahce", "summer-night.ogg", 1, 40, -32), ("dalga", "waves.ogg", 2, 52, -27), ("ruzgar", "wind.ogg", 2, 48, -28), ("kus", "birds.ogg", 2, 46, -31), ("dere", "stream.ogg", 2, 40, -28), ("firtina", "storm.ogg", 2, 52, -27)]
K, C = sys.argv[1:3]; os.makedirs(C, exist_ok=True)
for ad, f, bas, sn, rms in L:
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(K, f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64); top = len(x) / SR
    X = min(3.0, top * 0.12); sn = min(sn, top - X - 0.1); bas = min(bas, max(0, top - sn - X - 0.05)); a, n, k = int(bas * SR), int(sn * SR), int(X * SR); s = x[a:a + n + k].copy(); u = np.linspace(0, 1, k)[:, None]
    d = s[:n].copy(); d[:k] = s[:k] * np.sqrt(u) + s[n:n + k] * np.sqrt(1 - u); d -= d.mean(0); d *= 10 ** (rms / 20) / np.sqrt((d ** 2).mean()); t = np.abs(d).max()
    if t > 0.85: d = np.tanh(d / 0.85) * 0.85 if t > 1.4 else d * 0.85 / t
    p = int(PAY * SR); w = np.concatenate([d[-p:], d, d[:p]]).astype(np.float32); c = os.path.join(C, ad + ".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame", "-q:a", "6", "-map_metadata", "-1", c], input=w.tobytes(), check=True); print(ad, "kaynak", round(top), "sn, döngü", round(sn), "sn, tepe", round(float(np.abs(w).max()), 2), round(os.path.getsize(c) / 1e6, 2), "MB")
