"""Tribün sesleri · Gregor Quendel'in gerçek kayıtlarından (CC BY 4.0) uygulamanın parçalarını hazırlar.
Yapılan değişiklikler: kesme, üst üste bindirme, hız/perde kaydırma, eşitleme, düzey ayarı, döngüye çevirme.
Çalıştır:  python3 arac/ses/tribun.py <kaynak klasörü> <çıktı klasörü>"""
import sys, os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; rg = np.random.default_rng(11); K, C = sys.argv[1], sys.argv[2]; os.makedirs(C, exist_ok=True)
db = lambda x: 10 ** (x / 20); rms = lambda x: np.sqrt((x ** 2).mean()) + 1e-9
def al(ad): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{K}/{ad}.mp3', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, '<f4').reshape(-1, 2).astype(float)
def hiz(x, h): n = int(len(x) / h); t = np.arange(n) * h; i = np.minimum(t.astype(int), len(x) - 2); f = (t - i)[:, None]; return x[i] * (1 - f) + x[i + 1] * f
def bukul(x, h0, h1): h = np.linspace(h0, h1, len(x)); t = np.cumsum(h); t = t[t < len(x) - 2]; i = t.astype(int); f = (t - i)[:, None]; return x[i] * (1 - f) + x[i + 1] * f
def suz(x, tip, f, n=2): return sosfilt(butter(n, f, tip, fs=SR, output='sos'), x, axis=0)
def kes(x, a, b, gir=.05, cik=.3): y = x[int(a * SR):int(b * SR)].copy(); g, c = int(gir * SR), int(cik * SR); y[:g] *= np.linspace(0, 1, g)[:, None] ** 1.5; y[-c:] *= np.linspace(1, 0, c)[:, None] ** 1.5; return y
def duz(x, sn=1.6, guc=.85):
    """yavaş düzey eşitleme: kalabalık sönmeden akar"""
    w = int(sn * SR); e = np.sqrt(np.maximum(fftconvolve((x ** 2).mean(1), np.hanning(w) / np.hanning(w).sum(), 'same'), 1e-12)); h = np.median(e); return x * ((h / np.maximum(e, h * .08)) ** guc)[:, None]
def ekle(y, x, t, v=1.0, ters=False):
    i = int(t * SR); n = min(len(x), len(y) - i)
    if n > 0: y[i:i + n] += (x[:n, ::-1] if ters else x[:n]) * v
def dongu(x, sn, gec=3.0):
    n, g = int(sn * SR), int(gec * SR); y = x[:n + g].copy(); a = np.sin(np.linspace(0, np.pi / 2, g))[:, None]; b = np.cos(np.linspace(0, np.pi / 2, g))[:, None]; y[:g] = y[:g] * a + y[n:n + g] * b; return y[:n]
def tini(x):
    """kayıt uzaktan alınmış: gövdeyi aşağı kaydırılmış kopyası, havayı da kendi üst bandı tamamlar"""
    ust = suz(np.tanh(suz(x, 'bandpass', (1400, 4200)) * 6) / 6, 'highpass', 3000); return x + suz(x, 'highpass', 2200) * 1.3 + ust * 1.1
def yaz(ad, y, hedef, dng=False, kbps=112):
    y = suz(y, 'highpass', 70); y = y * db(hedef) / rms(suz(y, 'highpass', 200)); a = np.abs(y); y = np.where(a > .6, np.sign(y) * (.6 + .36 * np.tanh((a - .6) / .36)), y)
    if dng: p = int(.30 * SR); y = np.vstack([y[-p:], y, y[:p]])
    h = f'{C}/{ad}.wav'; from scipy.io import wavfile; wavfile.write(h, SR, (np.clip(y, -1, 1) * 32767).astype('int16')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', h, '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-map_metadata', '-1', f'{C}/{ad}.mp3'], check=True); os.remove(h); print(f'{ad}: {len(y) / SR:.1f} sn, {os.path.getsize(f"{C}/{ad}.mp3") // 1024} KB, tepe {20 * np.log10(np.abs(y).max()):.1f}, rms {20 * np.log10(rms(y)):.1f}')
G = {k: al(v) for k, v in dict(r1='01-strong-cheering-strong-rhythmic', r2='02-strong-cheering-soft-rhythmic', c1='03-strong-cheering-1', s1='05-soft-cheering-1', s2='06-soft-cheering-2', h1='09-ambience-and-cheering', h2='10-ambience', tam='11-full-recording').items()}
# 1 · dolu tribün: sakin bölümler farklı perdelerde üst üste, durmadan akar
def yatak(parcalar, sn, kat, seed):
    r = np.random.default_rng(seed); y = np.zeros((int((sn + 4) * SR), 2))
    for h, v in kat:
        t = -r.uniform(0, 6)
        while t < sn + 4:
            x = parcalar[r.integers(len(parcalar))]; x = hiz(x, h * r.uniform(.985, 1.015)); g = int(1.6 * SR); x = x.copy(); x[:g] *= np.linspace(0, 1, g)[:, None]; x[-g:] *= np.linspace(1, 0, g)[:, None]
            if t < 0: x = x[int(-t * SR):]; ekle(y, x, 0, v, r.random() < .5)
            else: ekle(y, x, t, v, r.random() < .5)
            t += max(0, t * 0) + len(x) / SR - 1.6
    return y
T = G['tam']; sakin = [duz(G['h2'][int(4 * SR):int(31 * SR)]), duz(G['h1'][int(3 * SR):int(12 * SR)]), duz(T[int(6 * SR):int(13 * SR)]), duz(T[int(162 * SR):int(186 * SR)]), duz(G['h1'][int(20 * SR):int(33 * SR)])]; sakin = [x / rms(x) * .1 for x in sakin]
yaz('tribun', dongu(tini(duz(yatak(sakin, 40, ((.74, .75), (.84, .8), (.93, .9), (1, 1), (1.05, .8), (1.10, .5)), 3), 3, .6)), 40), -21, True)
# 2 · ayağa kalkmış tribün
cos = [T[int(a * SR):int(b * SR)] for a, b in ((14, 22), (40, 47), (66, 76), (104, 114), (116, 126), (138, 150), (196, 210))]; cos = [duz(x, 1.2, .9) for x in cos]; cos = [x / rms(x) * .1 for x in cos]
yaz('cosku', dongu(tini(duz(yatak(cos, 26, ((.76, .8), (.88, .9), (1, 1), (1.06, .8)), 5), 2, .7)), 26), -18, True)
# 3 · ritimli tezahürat: aynı bölüm küçük gecikmelerle büyür, tempo korunur
def buyut(x, kat): 
    y = np.zeros((len(x) + int(.2 * SR), 2))
    for t, v, trs in kat: ekle(y, x, t, v, trs)
    return y
for ad, x, v in (('tezahurat1', kes(G['r1'], 11, 37, 1.8, 3.5), -19), ('tezahurat2', kes(G['r2'], 8, 27, 1.8, 3.5), -19)):
    y = buyut(duz(x, 2.2, .7), ((0, 1, 0), (.028, .8, 1), (.061, .6, 0), (.093, .4, 1))); b = yatak(sakin, len(y) / SR - 4, ((.8, 1), (.95, 1)), 9)[:len(y)]; e = np.ones(len(y)); g = int(2 * SR); e[:g] = np.linspace(0, 1, g); e[-g:] = np.linspace(1, 0, g); yaz(ad, tini(y / rms(y) + .30 * b / rms(b) * e[:, None]), v)
# 4 · gol patlaması: en dik yükselişler hizalanır, üst üste biner
def basla(x, esik=.35): e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(4410) / 4410, 'same')); t = np.argmax(e); j = t; m = e[t]; 
def tepeli(x, on, son):
    e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(8820) / 8820, 'same')); t = int(np.argmax(e)); j = t
    while j > 0 and e[j] > e[t] * .30: j -= 200
    return kes(x, max(0, j / SR - on), min(len(x) / SR, j / SR + son), .02, 3.0)
gl = [G['c1'], G['r2'][:int(16 * SR)], G['r1'][:int(16 * SR)], T[int(60 * SR):int(80 * SR)], T[int(98 * SR):int(116 * SR)], T[int(134 * SR):int(152 * SR)], T[int(192 * SR):int(214 * SR)]]
for no, (ix, kat) in enumerate((((0, 2, 4, 5), (1, .86, .94, .78)), ((1, 3, 6, 0), (1, .82, .92, .74)), ((5, 0, 1, 3), (1, .88, .80, .95)))):
    y = np.zeros((int(12.5 * SR), 2))
    for q, (i, h) in enumerate(zip(ix, kat)): x = tepeli(gl[i], .12, 11.5); x = hiz(x, h); ekle(y, x / np.abs(x).max(), .02 + q * .05, (1, .85, .75, .65)[q], q % 2)
    c = yatak(cos, 9, ((.85, 1), (1, 1)), 20 + no)[:len(y)]; e = np.interp(np.arange(len(y)) / SR, (0, .25, 1.0, 5, 12), (0, .5, 1, .7, 0)); y = tini(y / np.abs(y).max() + .8 * c / np.abs(c).max() * e[:, None]); s = int(3.5 * SR); y[-s:] *= np.linspace(1, 0, s)[:, None] ** 1.4; yaz(f'gol{no + 1}', y, -15, kbps=128)
# 5 · kaçan pozisyon: tribün yükselir, perdesi düşerek söner
for no, (x, a) in enumerate(((G['s2'], 7.0), (G['s1'], 7.6), (T, 106.0))):
    y = np.zeros((int(3.4 * SR), 2))
    for h, v in ((1, 1), (.9, .8), (.8, .6)): q = bukul(kes(x, a, a + 3.2, .10, .2), h * 1.05, h * .74); ekle(y, q, .02, v, h < .95)
    e = np.interp(np.arange(len(y)) / SR, (0, .18, .7, 1.5, 3.3), (0, .8, 1, .45, 0)); yaz(f'vah{no + 1}', tini(y) * e[:, None], -17)
# 6 · kısa coşku ve uzun alkışlı sönüş
yaz('hey1', tini(kes(G['s2'], 1.6, 7.6, .4, 2.6)), -18); yaz('hey2', tini(kes(G['s1'], 6.5, 13.5, .5, 3)), -18); yaz('bitis', tini(kes(T, 137, 153, .5, 5)), -17)
