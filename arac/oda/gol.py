"""MAÇ FİLMİNİN KLİPLERİ · kale arkasından goller, direkten dönen top, tribüne koşu, yayın kamerası.
python gol.py <klip> <klasör> <en> <örnek> <ilk> <son> [adım]     klip: akan frikik trivela kontra penalti uzak kanat korner ara solo rovesata alti total direk kutlama yayin
File gerçek bir ip ağı gibi hesaplanır (düğüm + ip), top ona çarpınca yavaş çekime girilir. Formalar nötr çizilir; kulüp rengi uygulamada verilsin diye maskeleri ayrı katmandadır."""
import sys, os, re, time, math, random, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
from ortak import *; import disari, yol, oyuncu; from oyuncu import poz, oyuncu as kisi, Rx, Ry, Rz, Tr, TAU
SARK, SERT, DER = 1.068, .55, .62
KL, CIK, EN, ORN, IL, SO = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); AD = int(sys.argv[7]) if len(sys.argv) > 7 else 1
G0 = disari.G0; YG = 12.; R_ = .11; FPS = 24; rg = np.random.default_rng(4)
V3 = lambda *a: np.array(a, float)
def yum(a, b, t): u = np.clip((t - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
class Yol:
    """zamana göre pürüzsüz yer: Hermite, durağan uçlu"""
    def __init__(s, *n): s.t = np.array([q[0] for q in n], float); s.p = np.array([q[1:] for q in n], float)
    def __call__(s, t):
        T, P = s.t, s.p; t = float(np.clip(t, T[0], T[-1])); i = int(np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2)); m = lambda j: (P[min(j + 1, len(T) - 1)] - P[max(j - 1, 0)]) / (T[min(j + 1, len(T) - 1)] - T[max(j - 1, 0)]); h = T[i + 1] - T[i]; u = (t - T[i]) / h; return (2 * u ** 3 - 3 * u * u + 1) * P[i] + (u ** 3 - 2 * u * u + u) * h * m(i) + (-2 * u ** 3 + 3 * u * u) * P[i + 1] + (u ** 3 - u * u) * h * m(i + 1)
class Top:
    """parça parça uçuş: (t0, p0, t1, p1, bükülme)"""
    def __init__(s, *par): s.par = par
    def __call__(s, t):
        for t0, p0, t1, p1, b in s.par:
            if t <= t1: break
        u = (t - t0) / (t1 - t0); u = max(u, 0.); p0, p1, b = map(lambda q: np.array(q, float), (p0, p1, b)); return p0 + (p1 - p0) * u + b * 4 * u * (1 - u)
# ── klipler ── koordinat: x sağ, y kaleden orta sahaya, z yer üstü. Kamera filenin arkasında, +y'ye bakar.
K = {}
K["akan"] = dict(sure=108, vur=1.02, son=1.44, top=Top((-.5, (-9, 29, .11), .55, (3.4, 27.4, .11), (0, 1.6, 1.5)), (.55, (3.4, 27.4, .11), 1.02, (2.5, 25.8, .11), (0, 0, 0)), (1.02, (2.5, 25.8, .11), 1.44, (-1.25, YG, 1.58), (.10, 0, .42))), dur=-1.42, kam=((-.75, 8.3, .92), (-1.10, 19., 1.72), 25.), od=(1.46, 14.),
    biz=[Yol((0, 7.2, 33.), (.6, 4.4, 28.2), (1.0, 2.75, 26.2), (1.5, 1.7, 24.6), (2.4, 2.8, 21.), (3.2, 6.2, 18.5)), Yol((0, -10, 31), (1, -8.2, 25.5), (2, -5.6, 21), (3.2, .2, 19.6)), Yol((0, 13.5, 34), (1, 10.6, 27.5), (2.2, 6.6, 23), (3.2, 5.4, 20.4)), Yol((0, -3, 41), (1.2, -2, 35), (3.2, 2.6, 25))],
    rak=[Yol((0, 3.6, 24.5), (.8, 4.2, 23.6), (1.3, 3.4, 23.9), (3.2, 4.2, 25)), Yol((0, -5.2, 22), (1, -4.4, 20.4), (3.2, -4.8, 19.6)), Yol((0, 8.6, 25), (1, 7.4, 22.8), (3.2, 8.8, 23.8)), Yol((0, -1.2, 30), (1, -.4, 27.4), (3.2, -1.4, 26.6))], kal=dict(x=1.15, yon=-1, t=1.13, git=1.75, zir=.95))
K["frikik"] = dict(sure=108, vur=1.10, son=1.98, top=Top((-.5, (6.2, 34.6, .11), 1.10, (6.2, 34.6, .11), (0, 0, 0)), (1.10, (6.2, 34.6, .11), 1.98, (1.80, YG, 1.66), (-2.05, 0, 1.15))), dur=2.0, kam=((1.35, 8.2, .86), (1.75, 19., 1.80), 25.), od=(2.0, 16.),
    biz=[Yol((0, 8.6, 38.6), (.35, 8.4, 38.2), (1.02, 6.45, 35.1), (1.5, 5.4, 33.6), (3.6, 6.8, 26)), Yol((0, 3.8, 36.6), (3.6, 4.2, 30)), Yol((0, -3.4, 25.6), (1.2, -3., 24.8), (2.1, -1.4, 19.8), (3.6, .4, 17.6)), Yol((0, 10.6, 24.6), (1.2, 10.2, 24), (2.2, 7.4, 19.6), (3.6, 6, 18.4))],
    rak=[Yol((0, 3.1 + i * .62, 26.1 + i * .10), (3.6, 3.1 + i * .62, 26.1 + i * .10)) for i in range(4)] + [Yol((0, -2.4, 24.2), (2.2, -2.2, 20.4), (3.6, -2.4, 19.8)), Yol((0, 11.4, 23.6), (2.2, 9.2, 19.4), (3.6, 9.4, 19.))], duvar=4, kal=dict(x=-1.05, yon=1, t=1.68, git=2.05, zir=1.20))
K["trivela"] = dict(sure=108, vur=1.05, son=1.72, top=Top((-.5, (-13.6, 33, .11), 1.05, (-9.4, 24.6, .11), (0, 0, 0)), (1.05, (-9.4, 24.6, .11), 1.72, (1.45, YG, 1.34), (-1.35, 2.3, .72))), dur=1.98, kam=((1.75, 8.2, .74), (.05, 19., 1.62), 25.), od=(1.74, 15.),
    biz=[Yol((0, -13.2, 32.2), (.5, -11.6, 28.6), (1.0, -9.75, 25.3), (1.5, -8.6, 23.2), (3.4, -3.6, 19.4)), Yol((0, 1.4, 28), (1.1, 1.0, 22), (1.9, .4, 17.8), (3.4, -1.2, 17.4)), Yol((0, 9, 32), (1.1, 6.6, 25), (3.4, 2.4, 20)), Yol((0, -6, 40), (3.4, -4.6, 27))],
    rak=[Yol((0, -7.4, 25.2), (.9, -4.6, 22.0), (1.6, -3.9, 21.3), (3.4, -4.2, 21.6)), Yol((0, -1.2, 22), (1.2, -.6, 18.9), (3.4, -.6, 18.6)), Yol((0, 5.2, 24), (1.2, 4., 20.8), (3.4, 4.6, 21))], kal=dict(x=-1.9, yon=1, t=1.42, git=1.9, zir=1.05))
K["kontra"] = dict(sure=114, vur=1.98, son=2.30, top=Top((-.5, (-9.5, 46, .11), .55, (-7.6, 34.5, .11), (0, 0, .0)), (.55, (-7.6, 34.5, .11), 1.30, (-6.4, 25.4, .11), (0, 0, 0)), (1.30, (-6.4, 25.4, .11), 1.98, (3.3, 19.4, .11), (0, 0, .05)), (1.98, (3.3, 19.4, .11), 2.30, (1.75, YG, .42), (0, 0, .10))), dur=2.0, kam=((1.45, 8.2, .62), (.85, 19., 1.34), 25.), od=(2.32, 12.),
    biz=[Yol((0, -8.9, 41), (.6, -7.9, 34.9), (1.25, -6.6, 26.3), (1.8, -5.7, 22.4), (2.6, -4.2, 19.2), (3.8, -.6, 17.6)), Yol((0, 9.4, 45), (.8, 7.4, 34), (1.5, 5.2, 25.), (1.95, 3.7, 20.2), (2.4, 2.7, 18.4), (3.8, 1.6, 17.2)), Yol((0, 1.6, 50), (1, 1, 37), (2, -.8, 27.6), (3.8, -.2, 20.6))],
    rak=[Yol((0, -2.4, 34.4), (.8, -2.8, 27.6), (1.4, -2.2, 22.4), (2.1, .8, 19.8), (3.8, 2.4, 20)), Yol((0, 4.4, 51), (1.6, 3.2, 33.5), (3.8, 2.8, 25.4)), Yol((0, -7, 52), (3.8, -4.6, 29))], kal=dict(x=-1.75, yon=1, t=2.02, git=1.75, zir=.55))
K["direk"] = dict(sure=96, vur=1.02, son=1.46, top=Top((-.5, (8, 31, .11), 1.02, (1.2, 28.4, .11), (0, 0, 0)), (1.02, (1.2, 28.4, .11), 1.46, (-1.15, YG + .10, 2.52), (.2, 0, .25)), (1.46, (-1.15, YG + .10, 2.52), 3.4, (-3.4, 25.5, 1.5), (0, 0, 4.4))), kam=((.35, 8.2, .95), (-.55, 19., 2.25), 26.), od=(1.48, 14.),
    biz=[Yol((0, 5.6, 35.4), (.6, 3., 30.8), (1.0, 1.45, 28.9), (1.6, .6, 27.2), (3.4, -.4, 24.4)), Yol((0, -8.6, 30), (1.2, -6.4, 24), (3.4, -4.6, 21.4)), Yol((0, 10.6, 30), (1.2, 8.8, 25), (3.4, 6.8, 22.6))],
    rak=[Yol((0, 1.2, 26), (1., .5, 24.8), (3.4, .9, 24)), Yol((0, -5, 24), (1.2, -4., 21.2), (3.4, -3.6, 20)), Yol((0, 6.4, 25), (1.2, 5.6, 22.2), (3.4, 5, 21))], kal=dict(x=.75, yon=-1, t=1.12, git=1.7, zir=1.40))
K["penalti"] = dict(sure=108, vur=1.30, son=1.70, top=Top((-.5, (0, 23, .11), 1.30, (0, 23, .11), (0, 0, 0)), (1.30, (0, 23, .11), 1.70, (2.2, YG, .62), (0, 0, .10))), dur=2.05, ters=1, kam=((1.20, 8.2, .70), (1.10, 19., 1.40), 24.), od=(1.72, 14.),
    biz=[Yol((0, -1.6, 28.4), (.45, -1.5, 28.1), (1.2, -.45, 23.7), (1.6, .1, 22.6), (3.4, 2.6, 19.4)), Yol((0, 6.4, 34.6), (1.3, 6., 33), (3.4, 3.4, 23)), Yol((0, -6.8, 34.4), (1.3, -6, 32.6), (3.4, -1.6, 22.4))],
    rak=[Yol((0, 3.4, 33.6), (1.3, 3.2, 32), (3.4, 3.8, 25.4)), Yol((0, -3.6, 33.8), (1.3, -3.4, 32.4), (3.4, -4.2, 25)), Yol((0, 10.4, 34), (3.4, 9, 26))], kal=dict(x=.1, yon=-1, t=1.24, git=1.1, zir=.62))
K["uzak"] = dict(sure=108, vur=.92, son=1.80, top=Top((-.5, (-9.4, 47, .11), .92, (-3.6, 40.4, .11), (0, 0, 0)), (.92, (-3.6, 40.4, .11), 1.80, (-1.6, YG, .95), (.75, 0, .95))), dur=-1.55, kam=((-1.05, 8.2, .68), (-1.15, 19., 1.50), 25.), od=(1.82, 18.),
    biz=[Yol((0, -8.6, 47.6), (.5, -5.6, 43.4), (.9, -3.85, 41.), (1.5, -3., 39.6), (3.4, -.4, 33)), Yol((0, 6.4, 34), (1.6, 5.2, 27.4), (3.4, 3.2, 21)), Yol((0, -10.6, 33), (1.6, -8.6, 26.6), (3.4, -4.4, 20.8)), Yol((0, 1.6, 28), (1.7, 1.2, 21.6), (3.4, .2, 18.4))],
    rak=[Yol((0, -2.2, 36), (.9, -2.8, 37.4), (3.4, -2, 33)), Yol((0, 2.6, 27), (1.6, 2.4, 22.6), (3.4, 1.8, 20)), Yol((0, -6.6, 28), (1.6, -5.8, 23), (3.4, -5, 21)), Yol((0, 8.6, 30), (3.4, 7.4, 24))], kal=dict(x=.6, yon=-1, t=1.46, git=1.7, zir=.70))
K["kanat"] = dict(sure=114, vur=1.96, son=2.26, top=Top((-.5, (24, 34, .11), .62, (21.5, 22.6, .11), (0, 0, 0)), (.62, (21.5, 22.6, .11), 1.96, (1.6, 19.2, 2.18), (0, 1.8, 3.4)), (1.96, (1.6, 19.2, 2.18), 2.26, (-1.4, YG, 1.30), (0, 0, .18))), dur=-1.70, kam=((-1.15, 8.2, .82), (-.75, 19., 1.62), 25.), od=(2.28, 13.), zip={0: (1.90, .46), "r0": (1.86, .30)},
    biz=[Yol((0, -4.4, 33), (1.2, -.6, 23.4), (1.85, 1.35, 19.7), (2.3, 1.1, 18.4), (3.7, -1.2, 18.6)), Yol((0, 23.8, 33), (.55, 21.7, 23.4), (1.2, 20.4, 21.6), (3.7, 12, 20)), Yol((0, -9, 34), (1.8, -5.4, 21.4), (3.7, -2.6, 18.8)), Yol((0, 5.4, 40), (3.7, 2.2, 23))],
    rak=[Yol((0, 1.2, 28), (1.2, 2, 21.4), (1.9, 2.1, 19.3), (3.7, 2.8, 20)), Yol((0, 18.6, 28), (.7, 19.6, 21.8), (3.7, 15, 21)), Yol((0, -4.6, 26), (1.8, -3.6, 19.6), (3.7, -4, 19.8))], kal=dict(x=1.6, yon=-1, t=2.02, git=1.6, zir=.80))
K["korner"] = dict(sure=114, vur=1.92, son=2.20, top=Top((-.5, (-33.6, 12.4, .11), .70, (-33.6, 12.4, .11), (0, 0, 0)), (.70, (-33.6, 12.4, .11), 1.92, (-1.3, 17.6, 2.24), (0, 3.2, 4.2)), (1.92, (-1.3, 17.6, 2.24), 2.20, (1.4, YG, 1.55), (0, 0, .12))), dur=1.62, kam=((1.15, 8.2, .90), (.75, 19., 1.72), 25.), od=(2.22, 12.), zip={0: (1.86, .52), "r0": (1.90, .34), 1: (1.98, .2)},
    biz=[Yol((0, -1.2, 26.8), (1.1, -2.6, 22.2), (1.8, -1.5, 18.1), (2.3, -.9, 17), (3.7, .6, 17.6)), Yol((0, 2.6, 25.6), (1.2, 2.6, 21), (1.9, 1.4, 17.4), (3.7, 1.8, 18.2)), Yol((0, 5.6, 24), (1.8, 5, 17.8), (3.7, 3.2, 18.4)), Yol((0, -7, 24.6), (1.8, -4.8, 18.4), (3.7, -2.4, 19))],
    rak=[Yol((0, -.8, 23.6), (1.8, -2.1, 17.7), (3.7, -2.6, 18.6)), Yol((0, 2, 22), (1.8, 2.3, 16.9), (3.7, 2.8, 17.4)), Yol((0, 4.4, 21.6), (1.8, 4.3, 17), (3.7, 4.8, 17.8)), Yol((0, -5, 20), (3.7, -4.8, 18))], kal=dict(x=-1.6, yon=1, t=1.98, git=1.55, zir=.95))
K["ara"] = dict(sure=114, vur=1.92, son=2.26, top=Top((-.5, (-4.8, 41, .11), .55, (-2.6, 37.6, .11), (0, 0, 0)), (.55, (-2.6, 37.6, .11), 1.62, (3.9, 23.6, .11), (-.8, 0, .0)), (1.62, (3.9, 23.6, .11), 1.92, (3.6, 21.6, .11), (0, 0, 0)), (1.92, (3.6, 21.6, .11), 2.26, (-.9, YG, .46), (0, 0, .10))), dur=-.80, kam=((-.80, 8.2, .64), (.25, 19., 1.36), 25.), od=(2.28, 14.),
    biz=[Yol((0, 5.4, 36.6), (.7, 5.6, 31.6), (1.5, 4.3, 24.4), (1.9, 3.9, 22.2), (2.4, 3.6, 20.6), (3.7, 4.8, 18)), Yol((0, -5.4, 41.6), (.5, -3.2, 38.4), (1.2, -2.4, 36.8), (3.7, .2, 27)), Yol((0, -10, 36), (1.8, -7, 24.6), (3.7, -2.4, 20.6))],
    rak=[Yol((0, 1.2, 31.4), (.9, 1.4, 30.6), (1.9, 2.4, 24.4), (3.7, 2, 21)), Yol((0, 4.2, 31.8), (.9, 4.8, 30.4), (1.9, 5.4, 24.6), (3.7, 5.6, 21.8)), Yol((0, -4.4, 31), (1.9, -3.4, 25.4), (3.7, -2.6, 22.4))], kal=dict(x=1.4, yon=-1, t=1.98, git=1.65, zir=.55))
_sl = [(-9.6, 52), (-8.2, 47.6), (-5.4, 43.4), (-5.8, 39), (-2.4, 35.2), (-3.2, 31.2), (.2, 27.4), (1.1, 23.6)]
K["solo"] = dict(sure=126, vur=2.56, son=2.90, top=Top((-.5, (-9.6, 52.6, .11), 0., (*_sl[0], .11), (0, 0, 0)), *[(.355 * i, (*_sl[i], .11), .355 * (i + 1), (*_sl[i + 1], .11), (0, 0, 0)) for i in range(7)], (2.485, (*_sl[7], .11), 2.56, (1.2, 23.1, .11), (0, 0, 0)), (2.56, (1.2, 23.1, .11), 2.90, (-2., YG, 1.3), (0, 0, .2))), dur=-1.72, kam=((-1.10, 8.2, .80), (-.10, 19., 1.54), 25.), od=(2.92, 18.),
    biz=[Yol((0, -10, 53.2), *[(.355 * i + .02, x + .06, y + .75) for i, (x, y) in enumerate(_sl) if i], (2.6, 1.0, 23.9), (3.1, .8, 22.2), (4.3, 3.4, 19)), Yol((0, 9, 50), (2.5, 6.4, 27), (4.3, 3.8, 21)), Yol((0, -13, 46), (2.5, -7.6, 26), (4.3, -3, 21))],
    rak=[Yol((0, -6.6, 43), (.6, -6.8, 43.2), (1.1, -7.4, 42.2), (2.2, -5, 37), (4.3, -2.4, 29)), Yol((0, -4.4, 36.4), (1.1, -4.4, 37), (1.7, -4.9, 35.8), (4.3, -2.8, 26)), Yol((0, -.4, 30), (1.7, -1.4, 30.2), (2.2, -2.4, 29), (4.3, -1.6, 23.6)), Yol((0, 5.6, 27.6), (2.2, 4.9, 24.6), (4.3, 4.4, 21.6))], kal=dict(x=1.6, yon=-1, t=2.62, git=1.7, zir=.85))
K["rovesata"] = dict(sure=114, vur=1.72, son=2.12, top=Top((-.5, (-15, 26, .11), .60, (-14.2, 23.6, .11), (0, 0, 0)), (.60, (-14.2, 23.6, .11), 1.72, (.45, 21.6, 1.92), (0, 1., 2.9)), (1.72, (.45, 21.6, 1.92), 2.12, (1.9, YG, 1.30), (0, 0, .16))), dur=1.86, kam=((1.0, 8.2, .80), (.55, 19., 1.60), 27.), od=(2.14, 14.), makas=(0, 1.72),
    biz=[Yol((0, 2.6, 28), (.9, 1.2, 23.4), (1.4, .55, 21.9), (1.75, .5, 21.8), (2.6, .5, 21.5), (3.7, .6, 21.2)), Yol((0, -15.4, 27), (.5, -14.4, 24.4), (3.7, -8, 22)), Yol((0, 11.4, 30), (1.8, 9.2, 23.4), (3.7, 6.6, 20.4)), Yol((0, -5, 32), (3.7, -1.6, 23.4))],
    rak=[Yol((0, 3.2, 23.0), (1.2, 4.2, 20.0), (1.8, 4.6, 19.0), (3.7, 4.4, 18.4)), Yol((0, -11.6, 21.6), (3.7, -8.6, 21)), Yol((0, -2, 23), (1.8, -1.6, 20.6), (3.7, -1.8, 20.2))], kal=dict(x=-1.4, yon=1, t=1.84, git=1.7, zir=.90))
_al = [(-9, 33.5, 0.), (-3.4, 30.4, .40), (3.2, 32.2, .80), (6.8, 26.4, 1.18), (1.4, 24.4, 1.54), (4.6, 20.8, 1.88)]
K["alti"] = dict(sure=120, vur=2.24, son=2.52, top=Top((-.5, (-10, 37, .11), 0., (-9, 33.5, .11), (0, 0, 0)), *[(a[2], (a[0], a[1], .11), b[2], (b[0], b[1], .11), (0, 0, .04)) for a, b in zip(_al, _al[1:])], (1.88, (4.6, 20.8, .11), 2.24, (-1.9, 18.2, .11), (0, 0, 0)), (2.24, (-1.9, 18.2, .11), 2.52, (-1.4, YG, .74), (0, 0, .12))), dur=-1.32, kam=((-.85, 8.2, .68), (-.20, 19., 1.42), 25.), od=(2.54, 14.),
    biz=[Yol((0, -8.6, 26), (1.2, -5.6, 22.6), (2.2, -2.2, 18.9), (2.7, -1.7, 17.6), (4., .4, 17.4)), Yol((0, -9.4, 34.2), (1, -7.6, 31), (4., -3, 22)), Yol((0, -4.2, 31.4), (.4, -3.6, 31.1), (1.5, 1.2, 25.1), (4., .8, 19.6)), Yol((0, 3.4, 33.6), (.8, 3.3, 32.9), (4., 2.6, 23)), Yol((0, 8.2, 29), (1.18, 7, 27), (4., 4.6, 21)), Yol((0, 6.4, 25.4), (1.88, 4.8, 21.5), (4., 2.6, 18.6))],
    rak=[Yol((0, -6, 29.6), (1, -3.6, 28), (4., -2.4, 22)), Yol((0, 1.4, 27.8), (1.2, 4.4, 26.6), (2, 3.4, 23), (4., 3, 20)), Yol((0, 0, 22.6), (1.6, 2.6, 21.6), (2.2, .8, 19.4), (4., .6, 19)), Yol((0, -4, 22), (2.2, -3.4, 20.2), (4., -3.4, 19.4))], kal=dict(x=1.4, yon=-1, t=2.28, git=1.6, zir=.60))
K["total"] = dict(K["alti"], kam=((.95, 8.2, .74), (.20, 19., 1.50), 25.), dur=1.55, top=Top((-.5, (12, 40, .11), 0., (10.4, 36, .11), (0, 0, 0)), (0., (10.4, 36, .11), .5, (3, 34, .11), (0, 0, 0)), (.5, (3, 34, .11), 1.05, (-6.6, 28.6, .11), (0, 0, 0)), (1.05, (-6.6, 28.6, .11), 1.6, (-4.4, 22.4, .11), (0, 0, 0)), (1.6, (-4.4, 22.4, .11), 2.24, (3.2, 20.4, .11), (0, 0, 0)), (2.24, (3.2, 20.4, .11), 2.52, (1.9, YG, 1.1), (0, 0, .15))), kal=dict(x=-1.2, yon=1, t=2.28, git=1.6, zir=.80),
    biz=[Yol((0, 9, 29), (1.4, 5.6, 24.4), (2.2, 3.5, 21.1), (2.7, 3.1, 19.8), (4., 1.4, 17.8)), Yol((0, 10.8, 36.8), (4., 6.8, 24)), Yol((0, 3.2, 34.8), (1.6, 1.4, 27.6), (4., .6, 20)), Yol((0, -8, 31.6), (1.05, -6.8, 29.2), (4., -4.4, 21.6)), Yol((0, -5.4, 27), (1.6, -4.6, 23.1), (4., -2.4, 18.8)), Yol((0, -.6, 40), (4., -.4, 25)), Yol((0, 14, 32), (4., 8, 20.6))])
# ── zor kazanılan hareketler: kamera sahanın içinden kaleye bakar (konum, bakış, mercek, netlik: hangi oyuncu). Kale arkasına tribün gelir ──
class Izle:
    """oyuncunun yanından giden kamera: of = (t, dx, dy, z) uzaklık, aci = (t, sağa derece, bakışın yüksekliği)"""
    def __init__(s, y, vur, of, aci): s.y, s.vur, s.of, s.aci = y, vur, of, aci
    def poz(s, t): b = s.y(min(t, s.vur)); o = s.of(t); return np.array([b[0] + o[0], b[1] + o[1], o[2]])
    def hed(s, t): p = s.poz(t); a, z = s.aci(t); a = math.radians(a); return np.array([p[0] - 12 * math.sin(a), p[1] - 12 * math.cos(a), z])
class Sabit:
    def __init__(s, poz, hed): s.poz, s.hed = poz, hed
def kah_kur(ad):
    if ad == "trivela": return Izle(K[ad]["biz"][0], 1.05, Yol((0, 1.9, 8.4, 1.0), (.6, 1.9, 8.5, .84), (1.05, 1.7, 8.7, .74), (4.4, 2.1, 7.4, .84)), Yol((0, -5, 1.4), (1.05, -6, 1.7), (1.8, -11, 1.9), (4.4, -14, 1.8))), 34., 0
    if ad == "rovesata": return Sabit(Yol((0, 6.6, 34.0, .70), (.9, 5.7, 29.8, .60), (1.4, 5.2, 27.8, .56), (2.1, 5.0, 26.9, .56), (4.4, 4.3, 25.8, .72)), Yol((0, -1.4, 19.6, 2.2), (1.4, -.5, 18.0, 2.05), (2.1, .1, 16.8, 1.9), (4.4, .6, 15.6, 1.6))), 28., 0
    if ad == "solo": return Izle(K[ad]["biz"][0], 2.56, Yol((0, .5, 8.4, 1.5), (1.4, 1.2, 8.4, 1.25), (2.2, 3.0, 8.4, .95), (2.56, 3.6, 8.4, .82), (4.7, 3.2, 7.2, .9)), Yol((0, -4, 1.1), (1.4, -6, 1.1), (2.2, 12, 1.3), (2.56, 17, 1.6), (3.2, 14, 1.8), (4.7, 13, 1.7))), 32., 0
    if ad == "alti": return Sabit(Yol((0, -4.6, 48.5, 8.8), (1.2, -2.0, 43.4, 6.8), (2.24, -.4, 34.6, 3.9), (2.8, -.7, 32.0, 2.9), (4.6, -.8, 31.0, 2.5)), Yol((0, -1.2, 30, .2), (1.2, 1.8, 24, .6), (2.24, -.8, 17., 1.3), (2.8, -.8, 14, 1.9), (4.6, -.6, 13, 1.9))), 30., None
    if ad == "total": return Sabit(Yol((0, 6.4, 52, 9.2), (1.05, 3., 46.8, 7.2), (2.24, -.6, 35.6, 4.0), (2.8, -.2, 32.6, 2.9), (4.6, 0., 31.6, 2.5)), Yol((0, 2.8, 33, .2), (1.05, -1.4, 26.5, .6), (2.24, 1.2, 17.4, 1.3), (2.8, 1.0, 14, 1.9), (4.6, .8, 13, 1.9))), 30., None
KH = kah_kur(KL) if os.environ.get("ACI", "1") == "1" else None
if KH: KH = dict(poz=KH[0].poz, hed=KH[0].hed, mm=KH[1], f=KH[2])
k = K.get(KL)
if k and "dur" in k:  # topun ağda durduğu yer kadrajdan seçilir; kale çizgisindeki yeri ve kaleci ona göre bulunur
    P_ = [list(q) for q in k["top"].par]
    for _ in range(12):
        k["top"] = Top(*map(tuple, P_)); tg = k["son"]; v0 = (k["top"](tg) - k["top"](tg - .004)) / .004; g_ = (k["top"](tg) + v0 * (1.05 + .62) / abs(v0[1]))[0]; q = list(P_[-1][3]); q[0] += (k["dur"] - g_) * .7; P_[-1][3] = tuple(q)
    c = k["kal"]; c["x"] = c["x"] if k.get("ters") else float(np.clip(q[0] - c["yon"] * (c["git"] + 1.18), -2.9, 2.9)); print("KALE ÇİZGİSİ", np.round(q, 2), "kaleci", round(c["x"], 2))
N = k["sure"] if k else (84 if KL == "kutlama" else 168)
# yavaş çekim: vuruş anında zaman ağırlaşır, file durulurken geri döner
def saat():
    t, l = 0., []; v0 = k["son"]
    for f in range(N): l.append(t); d = t - v0; y = 1. - .80 * yum(-.10, .012, d) + .55 * yum(.16, .42, d) + .25 * yum(.42, .85, d); t += y / FPS
    return np.array(l)
def fazi(p, TT):
    """koşu evresi: alınan yola göre"""
    d = .004; xy = np.array([p(t) for t in TT]); h = np.array([np.linalg.norm(p(t + d) - p(t - d)) / (2 * d) for t in TT]); v = np.array([(p(t + d) - p(t - d)) / (2 * d) for t in TT]); L = 1.25 + .40 * h; f = np.concatenate([[0], np.cumsum(np.diff(TT) * h[:-1] / L[:-1])]) * TAU; return xy, h, v, f
def egri(o, veri, kr):
    o.rotation_mode = "QUATERNION"; o.animation_data_create(); ac = bpy.data.actions.new(o.name); sl = ac.slots.new("OBJECT", o.name); o.animation_data.action = ac; o.animation_data.action_slot = sl; cb = ac.layers.new("k").strips.new(type="KEYFRAME").channelbag(sl, ensure=True)
    for yo, ix, al in [("location", j, (lambda j: lambda q: q[0][j])(j)) for j in range(3)] + [("rotation_quaternion", j, (lambda j: lambda q: q[1][j])(j)) for j in range(4)]:
        fc = cb.fcurves.new(yo, index=ix); fc.keyframe_points.add(len(veri)); c = np.empty(2 * len(veri), "f4"); c[0::2] = list(kr); c[1::2] = [al(q) for q in veri]; fc.keyframe_points.foreach_set("co", c); fc.keyframe_points.foreach_set("interpolation", [1] * len(veri)); fc.update()
def pc2(ad, veri):
    """nokta önbelleği: (kare, nokta, 3)"""
    d = f"/tmp/{KL}_{ad}_{os.getpid()}.pc2"; F, P = veri.shape[:2]
    with open(d, "wb") as f: f.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, P, 0., 1., F)); f.write(veri.astype("<f4").tobytes())
    return d
def onbellek(o, ad, veri):
    m = o.modifiers.new("pc", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = pc2(ad, veri); m.frame_start = 0; m.interpolation = "LINEAR"; m.forward_axis = "POS_Y"; m.up_axis = "POS_Z"; return m
def maske(m, ad):
    """malzemeye maske katmanı ekler"""
    n = m.node_tree.nodes.new("ShaderNodeOutputAOV"); n.aov_name = ad; n.inputs["Value"].default_value = 1.
def takim_kur(liste, tur, ilk):
    R = random.Random(21 + ilk); ten = [bpy.data.materials.get("ten%d" % i) or boya("ten%d" % i, c, .46, .05, 60, vernik=.35) for i, c in enumerate(((.42, .24, .16), (.30, .15, .09), (.10, .045, .025), (.50, .31, .22)))]; sac = [bpy.data.materials.get("sac%d" % i) or boya("sac%d" % i, c, .45, .3, 200) for i, c in enumerate(((.012, .009, .007), (.030, .017, .009), (.050, .030, .016)))]
    if tur == "kal": sac = sac[:1]  # projektör altında açık saç kel görünüyor
    fo = {"biz": (.56, .56, .56), "rak": (.56, .56, .56), "kal": (.50, .42, .04)}[tur]; F = kumas("forma" + tur, fo, 260, guc=.3); kn = kumas("corap" + tur, fo, 260, guc=.3); S_ = kumas("sort" + tur, {"biz": (.018, .020, .026), "rak": (.50, .50, .49), "kal": (.020, .020, .022)}[tur], 260, guc=.3)
    if tur != "kal": maske(F, tur); maske(kn, tur)
    kr = [bpy.data.materials.get("kra%d" % i) or boya("kra%d" % i, c, .3, .05, 60, vernik=.5) for i, c in enumerate(((.02, .02, .022), (.55, .55, .52), (.60, .16, .02)))]; return [kisi(ilk + i, F, S_, kn, R.choice(ten), R.choice(kr), R.choice(sac)) for i in range(len(liste))]
def oynat(parca, matrisler, kr):
    for ad in matrisler[0]:
        e = []
        for M_ in matrisler:
            lo, ro, _ = M_[ad].decompose()
            if e and e[-1][1].dot(ro) < 0: ro = -ro
            e.append((lo, ro))
        egri(parca[ad], e, kr)
def kollar(M_, a, ac=.5):
    """kolları havaya kaldırır: a 0..1"""
    if a <= 0: return M_
    for y, s in (("S", 1), ("G", -1)): q = M_["govde"] @ Tr(0, s * .195, .50) @ Rx(-s * ac) @ Ry(math.radians(-172)); M_["kol" + y] = M_["kol" + y].lerp(q, a); M_["on" + y] = M_["on" + y].lerp(M_["kol" + y] @ Tr(0, 0, -.29) @ Ry(math.radians(-14)), a)
    return M_
def kaleci(o, c, TT, kr):
    out = []
    for t in TT:
        u = (t - c["t"]) / .62; y = c["yon"]; hz = yum(0, 1, np.clip(u / 1.0, 0, 1)); s = min(1, max(0, (t - c["t"] + .26) / .26)); x = c["x"] + y * c["git"] * (np.clip(u, 0, 1) ** .85 if u > 0 else 0) + y * .30 * yum(0, 1, s); z = 0. if u <= 0 else (c["zir"] - .55) * 4 * .62 * min(u, 1.) * (1 - .82 * min(u, 1.)); rol = math.radians(84) * (yum(0, .62, u) if u > 0 else .12 * s) ; M_ = poz(o, 0, 0, math.pi / 2, .6 + 6 * s, 1.1 * (1 - s), 0.); hip = G0 + .96 - .14 * s * (1 - hz); kay = 1. if u < 1 else 1.
        if u >= 1: z = -.02
        T = Tr(x, YG + .85 + .12 * hz, hip - (.80 if u >= 1 else .80 * yum(.55, 1., u)) + z) @ Ry(y * rol) @ Tr(0, 0, -hip)
        hzr = 1 - yum(-.3, .1, u)
        for yy, sg in (("S", 1), ("G", -1)): q = M_["kalca"] @ Tr(0, sg * .11, -.03) @ Rx(sg * .20 * hzr) @ Ry(math.radians(-24 * hzr)); M_["ust" + yy] = M_["ust" + yy].lerp(q, hzr); M_["alt" + yy] = M_["ust" + yy] @ Tr(0, 0, -.44) @ Ry(math.radians(40 * hzr)); M_["ayak" + yy] = M_["alt" + yy] @ Tr(.035, 0, -.46) @ Ry(-math.pi / 2 + .25 * hzr); q = M_["govde"] @ Tr(0, sg * .195, .50) @ Rx(sg * (.52 * hzr + .1)) @ Ry(math.radians(-26)); M_["kol" + yy] = M_["kol" + yy].lerp(q, hzr); M_["on" + yy] = M_["kol" + yy] @ Tr(0, 0, -.29) @ Ry(math.radians(-62)) @ Rx(-sg * .25 * hzr)
        M_ = {a: T @ q for a, q in M_.items()}; M_ = kollar(M_, yum(-.25, .30, u), .10)
        for yy, sg in (("S", 1), ("G", -1)) if hz > .02 else (): M_["alt" + yy] = M_["ust" + yy] @ Tr(0, 0, -.44) @ Ry(math.radians(20 + 34 * hz * (sg * y < 0))); M_["ayak" + yy] = M_["alt" + yy] @ Tr(.035, 0, -.46) @ Ry(-math.pi / 2 + .5)
        out.append(M_)
    oynat(o, out, kr)
# ── file ──
def file_kur(TT):
    """arka + üst örtü tek ağ; yan yüzler sabit. Döner: topun yolu (kare, 3)"""
    a = .125; nx = round(7.32 / a) + 1; d1, d2 = .95, 2.05; L1, L2 = d1, math.hypot(2.44, d2 - d1); ny = round((L1 + L2) / a) + 1; X = np.linspace(-3.66, 3.66, nx); s = np.linspace(0, L1 + L2, ny); prof = np.array([(YG - q, 2.44) if q <= L1 else (YG - d1 - (q - L1) / L2 * (d2 - d1), 2.44 - (q - L1) / L2 * 2.44) for q in s]); P = np.zeros((ny, nx, 3)); P[..., 0] = X; P[..., 1] = prof[:, None, 0]; P[..., 2] = prof[:, None, 1]; P0 = P.copy(); hx, hy = 7.32 / (nx - 1) * SARK, (L1 + L2) / (ny - 1) * SARK; w = np.ones((ny, nx)); w[0] = 0; w[-1] = 0; w[:, 0] = w[:, -1] = 0; j1 = int(round(L1 / a)); w[j1, 0] = w[j1, -1] = 0
    m = .0055; W = w / m; H = 1 / 960; T0 = -1.6; kay = {}; top = k["top"]; tg = k["son"]; bp, bv = None, None; O = P.copy(); topY = []; gt = np.arange(T0, TT[-1] + .1, H); nz = rg.standard_normal((ny, nx, 3)); kf, kp, kb = [], [], []; damla = []; atl = 8; g = V3(0, 0, -9.81); direk = KL == "direk"
    # top ağa girince: kısa mesafede durur, ağ onu geri iter, sonra düşer
    v0 = (top(tg) - top(tg - .004)) / .004; p0 = top(tg); yz = lambda z: YG - d1 - (2.44 - z) / 2.44 * (d2 - d1); tc = tg
    while not direk and (p0 + v0 * (tc - tg))[1] - R_ > yz((p0 + v0 * (tc - tg))[2]): tc += .001
    pc = p0 + v0 * (tc - tg); tau = DER / max(6., abs(v0[1]))
    def ag_top(t):
        if t < tc: return p0 + v0 * (t - tg)
        q = t - tc; s_ = tau * (1 - math.exp(-q / tau)); p = pc + v0 * np.array([1.05, 1., .8]) * s_; dz = .5 * 9.81 * .72 * max(0., q - .05) ** 2; geri = float(yum(.05, .55, q)); p[1] += .30 * geri; z = p[2] - dz
        if z < R_: tb = .05 + math.sqrt(2 * (p[2] - R_) / (9.81 * .72)); r = q - tb; T1 = .34; z = R_ + (.16 * 4 * (r / T1) * (1 - r / T1) if r < T1 else .045 * 4 * ((r - T1) / .18) * (1 - (r - T1) / .18) if r < T1 + .18 else 0.); p[1] += .34 * (1 - math.exp(-r * 1.6)); p[0] += .10 * np.sign(v0[0]) * (1 - math.exp(-r * 1.6))
        return np.array([p[0], p[1], z])
    for n, t in enumerate(gt):
        V = (P - O) / H; V *= (1 - (.9 if t < -.2 else 1.35) * H * 1.6); O = P.copy(); P = P + (V * H + g * H * H + nz * .0000009 * math.sin(t * 3)) * w[..., None]
        if t >= tg and not direk: bp = ag_top(t)
        for it in range(6):
            for ek, h_ in ((1, hx), (0, hy)):
                for bs in (0, 1):
                    A = (slice(None), slice(bs, -1, 2)) if ek else (slice(bs, -1, 2), slice(None)); B = (slice(None), slice(bs + 1, None, 2)) if ek else (slice(bs + 1, None, 2), slice(None)); nA = P[A]; nB = P[B]; c_ = min(nA.shape[ek], nB.shape[ek]); nA = nA[:, :c_] if ek else nA[:c_]; nB = nB[:, :c_] if ek else nB[:c_]; wA = w[A][:, :c_] if ek else w[A][:c_]; wB = w[B][:, :c_] if ek else w[B][:c_]; d = nB - nA; u = np.sqrt((d * d).sum(-1)) + 1e-9; e = SERT * np.maximum(u - h_, 0) / u / (wA + wB + 1e-9); q = d * e[..., None]; nA += q * wA[..., None]; nB -= q * wB[..., None]
            if bp is not None:
                d = P - bp; u = np.sqrt((d * d).sum(-1)); mk = (u < R_ + .006) & (w > 0)
                if mk.any(): P[mk] += (R_ + .006 - u[mk])[:, None] * d[mk] / (u[mk][:, None] + 1e-9)
        P[..., 2] = np.maximum(P[..., 2], .006)
        if n % atl == 0: kf.append(t); kp.append(P.astype("f4").copy()); kb.append((bp if bp is not None else top(t)).copy())
    kf = np.array(kf); kp = np.array(kp); kb = np.array(kb)
    def oku_(D, t): i = np.clip(np.searchsorted(kf, t) - 1, 0, len(kf) - 2); u = np.clip((t - kf[i]) / (kf[i + 1] - kf[i]), 0, 1); return D[i] * (1 - u) + D[i + 1] * u
    KP = np.array([oku_(kp, t) for t in TT]).reshape(len(TT), -1, 3); KB = np.array([oku_(kb, t) if t >= tg and not direk else top(t) for t in TT])
    # ağ: kenarlar → ince ip
    ix = lambda j, i: j * nx + i; E = [(ix(j, i), ix(j, i + 1)) for j in range(ny) for i in range(nx - 1)] + [(ix(j, i), ix(j + 1, i)) for j in range(ny - 1) for i in range(nx)]
    ip = boya("ip", (.72, .72, .70), .5, .3, 900); me = bpy.data.meshes.new("ag"); me.from_pydata([tuple(q) for q in KP[0]], E, []); ag = bpy.data.objects.new("ag", me); bpy.context.scene.collection.objects.link(ag); ag.location.z = G0; onbellek(ag, "ag", KP); boruya(ag, ip, .0021)
    v, e = [], []
    for s_ in (-1, 1):
        nu, nv = 17, 21; b0 = len(v); sar = lambda u_, w_: -.05 * s_ * math.sin(math.pi * u_) * math.sin(math.pi * w_)
        for j in range(nv):
            for i in range(nu): u_, w_ = i / (nu - 1), j / (nv - 1); der = d2 + (d1 - d2) * w_; v.append((s_ * 3.66 + sar(u_, w_), YG - der * u_, 2.44 * w_))
        e += [(b0 + j * nu + i, b0 + j * nu + i + 1) for j in range(nv) for i in range(nu - 1)] + [(b0 + j * nu + i, b0 + (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu)]
    me = bpy.data.meshes.new("yan"); me.from_pydata(v, e, []); ya = bpy.data.objects.new("yan", me); bpy.context.scene.collection.objects.link(ya); ya.location.z = G0; boruya(ya, ip, .0021)
    # filede asılı damlalar: çarpınca savrulur
    nd = 1500; sec = rg.integers(0, KP.shape[1], nd); per = rg.random(nd); tz = np.full(nd, 9e9); ilk_v = np.zeros((nd, 3)); ilk_p = np.zeros((nd, 3)); KH = np.gradient(kp.reshape(len(kf), -1, 3)[:, sec], kf, axis=0); hiz = np.linalg.norm(KH, axis=-1); es_ = 1.6 + per * 3.5
    for q in range(nd):
        z = np.nonzero((hiz[:, q] > es_[q]) & (kf > tg - .02))[0]
        if len(z): i = z[0]; tz[q] = kf[i]; ilk_v[q] = KH[i, q] * (.55 + .5 * rg.random()) + rg.standard_normal(3) * .55; ilk_p[q] = kp[i].reshape(-1, 3)[sec[q]]
    say = nd
    if direk:  # üst direkten sıçrayan su
        nd2 = 700; c = V3(-1.15, YG + .02, 2.50); ilk_p = np.concatenate([ilk_p, c + rg.standard_normal((nd2, 3)) * (.16, .02, .012)]); an = rg.random(nd2) * 6.28; ilk_v = np.concatenate([ilk_v, np.stack([np.cos(an) * 1.6 * rg.random(nd2), -1.4 * rg.random(nd2) + .4, .3 + np.sin(an) * 1.7 * rg.random(nd2)], 1)]); tz = np.concatenate([tz, np.full(nd2, tg + .002)]); say = nd + nd2
    bo_ = np.concatenate([.0011 + .0021 * per ** 3, .0009 + .0019 * rg.random(say - nd) ** 2]); okt = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); ok = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]; DP = np.zeros((len(TT), say, 3))
    for f, t in enumerate(TT):
        asil = KP[f][sec] - np.array([0, 0, .004]); asil = np.concatenate([asil, np.repeat(np.array([[-1.15, YG, 2.50]]), say - nd, 0) if direk else np.zeros((0, 3))]); u = np.maximum(t - tz, 0)[:, None]; uc = ilk_p + ilk_v * u * (1 - .25 * np.minimum(u, 1.5)) + np.array([0, 0, -4.905]) * u * u; uc[:, 2] = np.maximum(uc[:, 2], -.02); DP[f] = np.where((t > tz)[:, None], uc, asil)
    VV = (DP[:, :, None, :] + okt[None, None] * bo_[None, :, None, None]).reshape(len(TT), -1, 3); su = M("damla"); su.set(renk=(.95, .97, 1.), puruz=.05, ior=1.33, gecir=.55, isik=(.8, .9, 1.), isikg=.10); da = nesne("damla", [tuple(q) for q in VV[0]], [tuple(6 * i + j for j in fc) for i in range(say) for fc in ok], su.m, True); da.location.z = G0; onbellek(da, "damla", VV); return KB
def boruya(o, mal, r):
    """kenarları ince boruya çevirir"""
    g = bpy.data.node_groups.new("boru", "GeometryNodeTree"); g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = g.nodes.new; gi, go, mc, cm, cc, sm = n("NodeGroupInput"), n("NodeGroupOutput"), n("GeometryNodeMeshToCurve"), n("GeometryNodeCurveToMesh"), n("GeometryNodeCurvePrimitiveCircle"), n("GeometryNodeSetMaterial"); cc.inputs["Resolution"].default_value = 5; cc.inputs["Radius"].default_value = r; sm.inputs["Material"].default_value = mal; L = g.links.new; L(gi.outputs[0], mc.inputs[0]); L(mc.outputs[0], cm.inputs[0]); L(cc.outputs[0], cm.inputs[1]); L(cm.outputs[0], sm.inputs[0]); L(sm.outputs[0], go.inputs[0]); o.modifiers.new("boru", "NODES").node_group = g
def yagmur(TT, kut, n=9000):
    """düşen damlalar: tek nesne, zamana göre iner"""
    x0, x1, y0, y1, h = kut; H = 9.2 * (TT[-1] + .2) + h; q = np.stack([rg.uniform(x0, x1, n), y0 + (y1 - y0) * rg.random(n) ** 1.5, rg.uniform(0, H, n)], 1); r = .0011 + .0011 * rg.random(n); okt = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 2.2), (0, 0, -2.2)], float); v = (q[:, None] + okt[None] * r[:, None, None]).reshape(-1, 3); ok = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]; m = M("yagmur"); m.set(renk=(.9, .95, 1.), puruz=.2, gecir=.4, ior=1.33, isik=(.75, .88, 1.), isikg=.16); o = nesne("yagmur", [tuple(p) for p in v], [tuple(6 * i + j for j in f) for i in range(n) for f in ok], m.m, True); kr = range(-1, len(TT) + 1); t_ = np.concatenate([[TT[0] * 2 - TT[1]], TT, [TT[-1] * 2 - TT[-2]]]); egri(o, [(Vector((.35 * t, -.25 * t, G0 - 9.2 * t)), Quaternion()) for t in t_], kr)
from mathutils import Quaternion
def cizgiler():
    """sahayı kaleye göre yeniden çizer"""
    for o in [o for o in bpy.data.objects if re.match(r"^(c|orta|dk|ust|file)(\.\d+)?$", o.name)]: bpy.data.objects.remove(o)
    cim, cz = bpy.data.materials["cim"], bpy.data.materials["cizgi"]; d = lambda x0, x1, y0, y1, z, m, a="cz": nesne(a, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, False); d(-70, 70, -30, 6, G0, cim, "cim2"); z = G0 + .004; b = .06
    d(-34, 34, YG - b, YG + b, z, cz); [d(x - b, x + b, YG, 84, z, cz) for x in (-34, 34)]; d(-34, 34, 64.5 - b, 64.5 + b, z, cz)
    for g, u in ((9.16, 5.5), (20.16, 16.5)): d(-g, g, YG + u - b, YG + u + b, z, cz); [d(s * g - b, s * g + b, YG, YG + u, z, cz) for s in (-1, 1)]
    d(-.11, .11, YG + 10.89, YG + 11.11, z, cz); a0 = math.asin(5.5 / 9.15); boru("yay", [(9.15 * math.cos(a), YG + 11 + 9.15 * math.sin(a), G0 - .02) for a in np.linspace(a0, math.pi - a0, 24)], .065, cz); boru("ortayay", [(9.15 * math.cos(i * math.pi / 24), 64.5 + 9.15 * math.sin(i * math.pi / 24), G0 - .02) for i in range(48)], .065, cz, True); boya_ = boya("direkb", (.74, .75, .74), .22, .05, 30, .25, (.3, .3, .3), .6)
    [silindir("direk", .06, 2.46, boya_, (s * 3.66, YG, G0), pah=.004, n=40) for s in (-1, 1)]; silindir("ustd", .06, 7.44, boya_, (-3.72, YG, G0 + 2.44), (0, math.pi / 2, 0), .004, 40); [boru("gergi", [(s * 3.66, YG - .95, G0 + 2.44), (s * 4.1, YG - 3.6, G0 + 2.30)], .003, boya_) for s in (-1, 1)]
    # karşı kale, uzakta
    [silindir("direk2", .06, 2.44, boya_, (s * 3.66, 82, G0), n=12) for s in (-1, 1)]; silindir("ust2", .06, 7.32, boya_, (-3.66, 82, G0 + 2.44), (0, math.pi / 2, 0), n=12)
def isiklar(I):
    [setattr(l, "hide_render", True) for l in I["safak"]]
    for o in I["gece"]: o.data.energy *= 3.
    a = alan("dolgu", (0, 40, G0 + 46), (0, 100, G0 + 12), 90, 20, 20000, (.42, .58, 1.)); a.visible_camera = False
def arka_tribun():
    """karşı tribünün aynısını kalenin arkasına koyar (kopya değil, aynı ağın ikinci yeri) ve çimi kameranın gezdiği yere yayar"""
    c = bpy.data.collections.new("arka"); bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.hide_render or o.name.startswith(("pkasa", "pl", "tabela", "sis")): continue
        b = [(o.matrix_world @ Vector(q))[1] for q in o.bound_box]
        if min(b) > 83.5 and max(b) < 132: c.objects.link(o)
    e = bpy.data.objects.new("arkaT", None); bpy.context.scene.collection.objects.link(e); e.instance_type = "COLLECTION"; e.instance_collection = c; e.matrix_world = Matrix.Translation((0, 85.5, 0)) @ Matrix.Rotation(math.pi, 4, "Z"); print("arka tribün", len(c.objects), flush=True)
    no = bpy.data.objects.get("nokta")
    if no: n = len(no.data.vertices); q = np.empty(n * 3, "f4"); no.data.vertices.foreach_get("co", q); q = q.reshape(n, 3); P_ = np.array([KH["poz"](t)[:2] for t in np.linspace(0, 4, 60)]); H_ = np.array([KH["hed"](t)[:2] for t in np.linspace(0, 4, 60)]); i_ = rg.integers(0, 60, n); d_ = H_[i_] - P_[i_]; d_ /= np.linalg.norm(d_, axis=1, keepdims=True); r_ = .9 + 24 * rg.random(n) ** 1.45; y_ = rg.uniform(-.80, .80, n) * r_; xy = P_[i_] + d_ * r_[:, None] + np.stack([-d_[:, 1], d_[:, 0]], 1) * y_[:, None]; q[:, :2] = xy; q[:, 2] = q[:, 2].max(); ko = q[:, 1] < 4; q[ko, 1] = 4 + rg.random(int(ko.sum())) * 30; no.data.vertices.foreach_set("co", q.ravel()); no.data.update()
def zipla():
    """tribün ayakta: herkes kendi evresinde zıplar, kollar inip kalkar"""
    for i in range(7):
        o = bpy.data.objects["seyirci%d" % i]; g = bpy.data.node_groups.new("zip", "GeometryNodeTree"); g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = g.nodes.new; L = g.links.new; gi, go, sp, st, ps, wn, sx, cm = n("NodeGroupInput"), n("NodeGroupOutput"), n("GeometryNodeSetPosition"), n("GeometryNodeInputSceneTime"), n("GeometryNodeInputPosition"), n("ShaderNodeTexWhiteNoise"), n("ShaderNodeSeparateXYZ"), n("ShaderNodeCombineXYZ")
        def mt(op, a, b=0.):
            d = n("ShaderNodeMath"); d.operation = op
            for j, v in enumerate((a, b)): d.inputs[j].default_value = v if isinstance(v, (int, float)) else 0; (not isinstance(v, (int, float))) and L(v, d.inputs[j])
            return d.outputs[0]
        L(ps.outputs[0], sx.inputs[0]); kx = mt("FLOOR", mt("ADD", mt("MULTIPLY", sx.outputs[0], 2.), .5)); ky = mt("FLOOR", mt("DIVIDE", mt("SUBTRACT", sx.outputs[1], 87.9), .82)); c2 = n("ShaderNodeCombineXYZ"); L(kx, c2.inputs[0]); L(ky, c2.inputs[1]); L(c2.outputs[0], wn.inputs["Vector"]); f = mt("ADD", mt("MULTIPLY", st.outputs[0], mt("ADD", mt("MULTIPLY", wn.outputs[0], 3.), 13.)), mt("MULTIPLY", wn.outputs[0], 40.)); y = mt("MULTIPLY", mt("ABSOLUTE", mt("SINE", mt("MULTIPLY", f, .5))), .26); L(y, cm.inputs[2]); L(gi.outputs[0], sp.inputs[0]); L(cm.outputs[0], sp.inputs["Offset"]); L(sp.outputs[0], go.inputs[0]); o.modifiers.new("zip", "NODES").node_group = g
t0 = time.time(); S = None
if k:
    disari.SIRA = 40; disari.KULE = 40.; disari.YAPRAK = 130000 if not KH else 150000; disari.CIM = 9.4; disari.YEN = (6.4, .80); disari.DIR = ((-47., 128), (47., 129), (-46, -6), (46, -6)); disari.SKOR = (-14., 14., G0 + 26., G0 + 34., 113.)
    if KH: disari.SU = 0.
    if KH and KH["f"] is None: disari.YAPRAK = 0  # yukarıdan bakan kamera: yaprak ve su birikintisi göz yorar
    if KH: disari.SIRA = 24; disari.DIR = ((-47., 128), (47., 129), (-25, -28), (25, -28))
    I = disari.kur(); yol.kalabalik(); cizgiler(); isiklar(I); S = bpy.context.scene; TT = saat(); kr = list(range(-1, N + 1)); T_ = np.concatenate([[TT[0] * 2 - TT[1]], TT, [TT[-1] * 2 - TT[-2]]]); KB = file_kur(TT); print("file hazır", round(time.time() - t0, 1), "son t", round(TT[-1], 2), "top", KB[-1].round(2), flush=True)
    import mekan_top; tp = mekan_top.top((0, 0, 0), R_, (0, 0, 0), (.70, .69, .64), (.02, .02, .024)); B_ = np.concatenate([[KB[0] * 2 - KB[1]], KB, [KB[-1]]]); ro = Matrix.Identity(3); v_ = []
    for i, p in enumerate(B_): q = Vector(B_[min(i + 1, len(B_) - 1)] - p); e = (ro).to_quaternion(); v_.append((Vector((p[0], p[1], G0 + p[2])), -e if v_ and v_[-1][1].dot(e) < 0 else e)); w_ = .62 if p[2] > .3 else 1.; ro = (Matrix.Rotation(-q.y / R_ * w_, 3, "X") @ Matrix.Rotation(q.x / R_ * w_, 3, "Y")) @ ro
    egri(tp, v_, kr); no = 0
    for tur in ("biz", "rak"):
        L_ = k[tur]; G_ = takim_kur(L_, tur, no); no += len(L_)
        for i, p in enumerate(L_):
            xy, h, v, fz = fazi(p, T_); fz = fz + i * 1.9 + (0 if tur == "biz" else 1); out = []; bk = None; goL = KL != "direk"
            for j, t in enumerate(T_):
                tb = B_[j][:2] - xy[j]; hd = math.atan2(v[j][1], v[j][0]); td = math.atan2(tb[1], tb[0]); w_ = float(np.clip(h[j] / 2.2, 0, 1)); a = math.atan2(math.sin(hd) * w_ + math.sin(td) * (1 - w_), math.cos(hd) * w_ + math.cos(td) * (1 - w_)); bk = a if bk is None else bk + ((a - bk + math.pi) % TAU - math.pi) * .35; d = (t - k["vur"]) * 24; vr = (-math.exp(-((d + 5) / 2.6) ** 2) * .55 + math.exp(-((d - 1) / 3.0) ** 2) * .95) if tur == "biz" and i == (1 if KL == "kontra" else 0) and "zip" not in k and "makas" not in k else 0.; dv = tur == "rak" and i < k.get("duvar", 0); zp = .34 * max(0, 1 - ((t - k["vur"] - .42) / .27) ** 2) if dv else 0
                M_ = poz(G_[i], xy[j][0], xy[j][1], bk if not dv else math.radians(74), fz[j], h[j] if vr < .2 else h[j] * .6, 0., vr)
                zz = k.get("zip", {}).get(i if tur == "biz" else "r%d" % i)
                if zz: zp = zz[1] * max(0., 1 - ((t - zz[0]) / .30) ** 2)
                if tur == "biz" and k.get("makas", (9,))[0] == i:
                    u = t - k["makas"][1]; hv = max(0., 1 - (u / .42) ** 2); a_ = math.radians(118) * float(yum(-.44, .02, u)) ; yr = float(yum(.10, .40, u)); kl_ = Vector((xy[j][0], xy[j][1], G0 + .98 + .42 * hv - .80 * yr)); D_ = Matrix.Translation(kl_) @ Rz(math.pi / 2) @ Ry(-a_ + math.radians(28) * yr) @ Rz(-math.pi / 2) @ Matrix.Translation(-Vector((xy[j][0], xy[j][1], G0 + .98))); M_ = poz(G_[i], xy[j][0], xy[j][1], math.pi / 2, .9, 1.2, 0., float(math.exp(-((u) / .12) ** 2)) * 1.1) if u > -.40 else M_; M_ = {q: D_ @ m_ for q, m_ in M_.items()} if u > -.44 else M_
                if zp > 0: M_ = {q: Tr(0, 0, zp) @ m_ for q, m_ in M_.items()}
                if tur == "biz" and goL and k.get("makas", (9,))[0] != i: M_ = kollar(M_, float(yum(.30 + i * .11, .62 + i * .12, t - k["son"])), .42)
                if tur == "biz" and not goL: M_ = kollar(M_, float(yum(.25, .55, t - k["son"])) * .78, .55)
                out.append(M_)
            oynat(G_[i], out, kr)
    kl = takim_kur([0], "kal", 60)[0]; kaleci(kl, k["kal"], T_, kr); yagmur(TT, (-9, 9, 8.6, 34, 9) if not KH else (-16, 16, 4, 56, 11), 12000 if not KH else 30000)
    if KH:
        for q in bpy.data.materials["cim"].node_tree.nodes:  # ters ışıkta düz çim ağarmasın
            if q.type == "BSDF_PRINCIPLED": i_ = q.inputs["Specular IOR Level"]; [q.id_data.links.remove(l) for l in list(i_.links)]; i_.default_value = .02
        bpy.data.objects["dolgu"].data.energy *= 2.2; arka_tribun(); c = S.camera; c.data.lens = KH["mm"]; c.data.clip_start = .03; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 1.4; v_ = []; od_ = []
        for j, t in enumerate(T_):
            t = float(t); u = t - k["son"]; sr = .02 * math.exp(-max(u, 0) * 5) * (u > 0); p = Vector(KH["poz"](t)) + Vector((sr * math.sin(u * 95) + .02 * math.sin(t * 5.1), 0, G0 + .025 * math.sin(t * 7.3) + sr * math.cos(u * 83))); h_ = Vector(KH["hed"](t)) + Vector((0, 0, G0)); v_.append((p, (h_ - p).to_track_quat("-Z", "Y"))); b = B_[j]; tp_ = float(np.linalg.norm(np.array(p)[:2] - b[:2])); oy = float(np.linalg.norm(np.array(p)[:2] - k["biz"][KH["f"]](t)[:2])) if KH["f"] is not None else tp_; w_ = float(yum(k["vur"] + .04, k["son"], t)); od_.append(oy * (1 - w_) + tp_ * w_)
        egri(c, v_, kr)
        for f, q in zip(kr, od_): c.data.dof.focus_distance = max(1.5, q); c.data.dof.keyframe_insert("focus_distance", frame=f)
    c = S.camera; (px, py, pz), (hx_, hy_, hz_), mm = k["kam"] if not KH else ((0, 0, 0), (0, 0, 0), KH["mm"]); c.data.lens = mm; c.data.clip_start = .03; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 1.0 if not KH else 1.4; v_ = []
    for t in (T_ if not KH else ()): u = t - k["son"]; sr = .012 * math.exp(-max(u, 0) * 5) * (u > 0); p = Vector((px + .16 * yum(0, 3.4, t) * (1 if px < 0 else -1) + sr * math.sin(u * 95), py - .10 * yum(-.1, .5, u), G0 + pz + .03 * math.sin(t * 1.3) + sr * math.cos(u * 83))); h_ = Vector((hx_, hy_, G0 + hz_)); v_.append((p, (h_ - p).to_track_quat("-Z", "Y")))
    if not KH: egri(c, v_, kr)
    for f, t in (zip(kr, T_) if not KH else ()): o_, uz = k["od"]; b = B_[min(f + 1, len(B_) - 1)]; ya_ = max(1.2, b[1] - py) if t > o_ - .30 else uz; ya_ = uz + (max(1.1, float(b[1]) - py + .05) - uz) * float(yum(o_ - .32, o_ + .02, t)); ya_ = ya_ if KL != "direk" else uz + (4.0 - uz) * float(yum(o_ - .32, o_, t)); c.data.dof.focus_distance = ya_; c.data.dof.keyframe_insert("focus_distance", frame=f)
elif KL == "kutlama":
    disari.SIRA = 34; disari.KULE = 36.; disari.YAPRAK = 90000; disari.CIM = 42.2; disari.YEN = (2.4, .80); disari.DIR = ((-47., 124), (47., 125), (-64, 4), (64, 4)); disari.SKOR = (-14., 14., G0 + 22., G0 + 30., 113.); I = disari.kur(); yol.kalabalik(); isiklar(I); zipla(); S = bpy.context.scene; TT = np.arange(N) / FPS * .72; kr = list(range(-1, N + 1)); T_ = np.concatenate([[-.03], TT, [TT[-1] + .03]]); L_ = [Yol((0, .6, 53), (1.2, .1, 61.5), (3, -.6, 74.)), Yol((0, 4.6, 50.6), (1.2, 3.0, 59.4), (3, 1.0, 72.6)), Yol((0, -4.8, 51.4), (1.2, -3.6, 59.6), (3, -2.2, 72.8)), Yol((0, 8.4, 54), (1.2, 6.2, 61), (3, 2.6, 73.6)), Yol((0, -8.6, 55.4), (1.2, -6.6, 62), (3, -3.8, 74)), Yol((0, 1.8, 47.6), (1.2, 1.6, 55.8), (3, .4, 70.6))]; G_ = takim_kur(L_, "biz", 0)
    for i, p in enumerate(L_):
        xy, h, v, fz = fazi(p, T_); out = []
        for j, t in enumerate(T_): M_ = poz(G_[i], xy[j][0], xy[j][1], math.atan2(v[j][1], v[j][0]), fz[j] + i * 1.7, h[j], 0.); a = (.55, .96, .9, .98, .92, .96)[i] * float(yum(-.3 + i * .09, .2 + i * .09, t)); ac = (1.1, .4, .5, .35, .55, .42)[i]; out.append(kollar(M_, a, ac))
        oynat(G_[i], out, kr)
    fr = random.Random(4)
    for i in range(9):
        x_, r_ = fr.uniform(-34, 34), fr.randrange(3, 26); q = Vector((x_, 88. + r_ * .82 + .1, G0 + 1.1 + (r_ + 1) * .47 + 2.05)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.07, location=q, segments=12, ring_count=8); bpy.context.object.data.materials.append(isiyan("mesale%d" % i, (1., .30, .08), 1500.)); al_ = alan("mesaleI", q + Vector((0, -.3, .2)), q, .2, 0, 2600, (1., .34, .10), "POINT")
        for g_ in range(-1, N + 1, 2): al_.data.energy = 2600 * fr.uniform(.65, 1.3); al_.data.keyframe_insert("energy", frame=g_)
    yagmur(TT, (-12, 12, 42, 72, 10), 14000); c = S.camera; c.data.lens = 40; c.data.clip_start = .03; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 1.2; c.data.dof.focus_distance = 17.; v_ = []
    for t in T_: p = Vector((.9 - .25 * t, 41.6 + 1.9 * t, G0 + .34 + .10 * t)); v_.append((p, (Vector((.2, 88, G0 + 6.4)) - p).to_track_quat("-Z", "Y")))
    egri(c, v_, kr)
else:  # yayın kamerası: aynı maç, tribünden, topu izleyen uzun mercek
    disari.SIRA = 22; disari.KULE = 26.; disari.SU = 0.; I = disari.kur(); yol.kalabalik(); isiklar(I); oyuncu.kur_mac(40, IL, SO); S = bpy.context.scene; TT = np.arange(N) / FPS; yagmur(TT, (-30, 30, -6, 70, 26), 16000); c = S.camera; c.data.lens = 66; c.data.clip_start = .1; kr = list(range(-1, N + 1)); tz_ = oyuncu.yumusat(oyuncu.TOP[:, :2], 5); v_ = []
    for m_, tk in (("formaBiz", "biz"), ("formaRakip", "rak")): mt = bpy.data.materials[m_]; maske(mt, tk); b_ = [q for q in mt.node_tree.nodes if q.type == "MIX" and not q.inputs[6].is_linked]; [setattr(q.inputs[6], "default_value", (.56, .56, .56, 1)) for q in b_]
    for f in kr: q = tz_[(f + 40) % oyuncu.N]; p = Vector((q[0] * .10, -30, G0 + 19)); v_.append((p, (Vector((q[0] * .90, 45.5 + (q[1] - 46) * .55, G0 + 1.4)) - p).to_track_quat("-Z", "Y")))
    egri(c, v_, kr)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('tabela')]
oyuncu.ayar(EN, ORN); S.render.resolution_y = round(EN * 9 / 16 / 2) * 2; S.render.motion_blur_shutter = .46; S.cycles.volume_max_steps = 24; vl = S.view_layers[0]
# havadaki nem çizimde değil, uzaklık katmanından sonradan eklenir (film.py)
if bpy.data.objects.get("sis"): bpy.data.objects["sis"].hide_render = True
vl.use_pass_mist = True; ms_ = S.world.mist_settings; ms_.use_mist = True; ms_.start = 10. if KL != "yayin" else 60.; ms_.depth = 120.; ms_.falloff = "LINEAR"; SK = int(os.environ.get('SEK', 3)); S.cycles.max_bounces = SK; S.cycles.diffuse_bounces = min(2, SK); S.cycles.glossy_bounces = min(2, SK)
for q in ("biz", "rak"): a = vl.aovs.add(); a.name = q; a.type = "VALUE"
f_ = S.render.image_settings
try: f_.media_type = "MULTI_LAYER_IMAGE"
except Exception: pass
f_.file_format = "OPEN_EXR_MULTILAYER"; f_.color_depth = "16"; os.makedirs(CIK, exist_ok=True); import json; json.dump({'sure': round(N / FPS, 3), **({'vur': round(float(np.searchsorted(TT, k['vur'])) / FPS, 3), 'an': round(float(np.searchsorted(TT, k['son'] + .008)) / FPS, 3)} if k else {})}, open(CIK + '/yer.json', 'w')); print("KURULDU", round(time.time() - t0, 1), flush=True); os.makedirs(CIK, exist_ok=True); oyuncu.cek(CIK, IL, SO, AD)
