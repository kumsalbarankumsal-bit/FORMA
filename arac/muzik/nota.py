#!/usr/bin/env python3
"""NOTA PAKETLERİ · uygulamanın kendi piyanosunda ve yaylılarında çaldığı eserler.
Piyano: MAESTRO v3.0.0 (Hawthorne ve ark., 2019; CC BY-NC-SA 4.0), konser piyanistlerinin gerçek icralarının tuş ve pedal kaydı. Besteciler kamu malı.
Yaylılar: J. S. Bach koralleri (JSB-Chorales-dataset, 16'lık ızgara). Kullanım: python3 nota.py <kaynak klasörü> <public/ses/nota> <src/dunya/veri/nota.json>
Biçim: her nota [değişken boy ms farkı, perde, vuruş, değişken boy süre/8 ms]; parçalar peş peşe, yerleri json'da."""
import sys, os, re, csv, json, zipfile, struct
S = [ # küme, besteci (arama), başlık (arama), besteci (yazı), ad (yazı)
 ("gece","Chopin",r"Nocturne Op\. 9 No\. 2","Chopin","Noktürn, op. 9 no. 2"),("gece","Debussy",r"^SuiteBergamasque","Debussy","Suite bergamasque"),("gece","Schubert",r"Op\. 90 No\. 3 in G-flat Major","Schubert","Impromptu, op. 90 no. 3"),("gece","Chopin",r"^Berceuse","Chopin","Ninni, op. 57"),("gece","Brahms",r"Six Pieces.*118","Brahms","Altı parça, op. 118"),
 ("gece","Debussy",r"pas sur la neige","Debussy","Karda ayak izleri"),("gece","Chopin",r"Op\. 27 No\. 2 in D-flat","Chopin","Noktürn, op. 27 no. 2"),("gece","Schumann",r"Arabesque","Schumann","Arabesk, op. 18"),("gece","Liszt",r"Un Sospiro","Liszt","Un sospiro"),("gece","Tchaikovsky",r"^The Seasons","Çaykovski","Mevsimler, op. 37a"),("gece","Chopin",r"C-Sharp Minor, Op\. Posth","Chopin","Noktürn, do diyez minör"),
 ("gece","Janáček",r"^In the Mists$","Janáček","Sislerin içinde"),("gece","Debussy",r"I, \"Reflets","Debussy","Sudaki yansımalar"),("gece","Schubert",r"Op\. 142 No\. 3","Schubert","Impromptu, op. 142 no. 3"),("gece","Chopin",r"Op\. 62,? No\. 1","Chopin","Noktürn, op. 62 no. 1"),("gece","Brahms",r"Intermezzos Op\. 119","Brahms","İntermezzolar, op. 119"),("gece","Schumann",r"Romances Op","Schumann","Romanslar, op. 28"),
 ("gece","Debussy",r"Pagodas","Debussy","Pagodalar"),("gece","Chopin",r"Op\. 9, No\. 3","Chopin","Noktürn, op. 9 no. 3"),("gece","Scriabin",r"Left Hand, Op\. 9","Skryabin","Sol el için prelüd ve noktürn"),("gece","Schubert",r"Mueller und der Bach","Schubert","Değirmenci ve dere"),("gece","Liszt",r"Villa d'Este","Liszt","Villa d'Este'nin fıskiyeleri"),("gece","Chopin",r"Op\. 15,? No\. 2","Chopin","Noktürn, op. 15 no. 2"),
 ("gece","Debussy",r"^Prelude No\. 7, Book II","Debussy","Ay ışığında teras"),("gece","Brahms",r"16 Waltzes","Brahms","On altı vals, op. 39"),("gece","Chopin",r"Op\. 32 No\. 2","Chopin","Noktürn, op. 32 no. 2"),("gece","Schumann",r"Fr.he","Schumann","Şafak şarkıları, op. 133"),("gece","Rachmaninoff",r"Op\. 23,? No\. 4","Rahmaninov","Prelüd, op. 23 no. 4"),("gece","Chopin",r"Op\. 55 No\. 2","Chopin","Noktürn, op. 55 no. 2"),
 ("gece","Schubert",r"Moment Musical Op\. 94 No\. 1","Schubert","Müzik anı, op. 94 no. 1"),("gece","Debussy",r"Image \(Book II\)","Debussy","Görüntüler, ikinci kitap"),("gece","Chopin",r"Mazurkas, Op\. 17","Chopin","Mazurkalar, op. 17"),("gece","Albéniz",r"Evocacion","Albéniz","Evocación"),("gece","Tchaikovsky",r"Meditation","Çaykovski","Meditasyon"),("gece","Liszt",r"Au bord","Liszt","Bir pınarın başında"),("gece","Chopin",r"Op\. 62, No\. 2","Chopin","Noktürn, op. 62 no. 2"),("gece","Chopin",r"^Barcarolle","Chopin","Barkarol, op. 60"),("gece","Scriabin",r"Op\. 11, No\. 13-24","Skryabin","Prelüdler, op. 11"),("gece","Brahms",r"Fantasien","Brahms","Fanteziler, op. 116"),("gece","Grieg",r"Op\. 38 No\. 7","Grieg","Lirik parça, op. 38 no. 7"),("gece","Grieg",r"Op\. 12 No\. 2","Grieg","Lirik parça, op. 12 no. 2"),
 ("bach","Bach",r"French Suite No\. 5","Bach","Fransız süiti no. 5"),("bach","Scarlatti",r"K\. 208","Scarlatti","Sonat, K. 208"),("bach","Bach",r"WTC II, BWV 870","Bach","Prelüd ve füg, do majör"),("bach","Bach",r"^Partita No\. 1","Bach","Partita no. 1"),("bach","Scarlatti",r"K\. 87","Scarlatti","Sonat, K. 87"),("bach","Bach",r"F-sharp Major, WTC I","Bach","Prelüd ve füg, fa diyez majör"),("bach","Bach",r"A-flat Major, WTC I, BWV 862","Bach","Prelüd ve füg, la bemol majör"),("bach","Scarlatti",r"K\. 213","Scarlatti","Sonat, K. 213"),
 ("bach","Bach",r"Italian Concerto","Bach","İtalyan konçertosu"),("bach","Bach",r"B Major, WTC I, BWV 868","Bach","Prelüd ve füg, si majör"),("bach","Scarlatti",r"K\. 466","Scarlatti","Sonat, K. 466"),("bach","Bach",r"B-flat Minor, WTC I, BWV 867","Bach","Prelüd ve füg, si bemol minör"),("bach","Bach",r"A Major, WTC I, BWV 864","Bach","Prelüd ve füg, la majör"),("bach","Scarlatti",r"K\. 132","Scarlatti","Sonat, K. 132"),("bach","Bach",r"C-Sharp Minor, WTC I, BWV 849","Bach","Prelüd ve füg, do diyez minör"),("bach","Bach",r"B Major, WTC II, BWV 892","Bach","Prelüd ve füg, si majör (II)"),
 ("bach","Handel",r".","Händel","Klavsen süiti"),("bach","Scarlatti",r"K\. 197","Scarlatti","Sonat, K. 197"),("bach","Bach",r"C-sharp Major, WTC I, BWV 848","Bach","Prelüd ve füg, do diyez majör"),("bach","Bach",r"^Partita No\. 4","Bach","Partita no. 4"),("bach","Bach",r"A Minor, WTC II, BWV 889","Bach","Prelüd ve füg, la minör"),("bach","Scarlatti",r"K\. 27","Scarlatti","Sonat, K. 27"),("bach","Bach",r"A Major, WTC II, BWV 888","Bach","Prelüd ve füg, la majör (II)"),("bach","Bach",r"English Suite no\. 3","Bach","İngiliz süiti no. 3, prelüd"),("bach","Scarlatti",r"K\. 9","Scarlatti","Sonat, K. 9"),("bach","Bach",r"C Minor, WTC II, BWV 871","Bach","Prelüd ve füg, do minör"),("bach","Bach",r"G-sharp Minor, WTC I","Bach","Prelüd ve füg, sol diyez minör"),("bach","Scarlatti",r"K\. 513","Scarlatti","Sonat, K. 513"),("bach","Bach",r"Overture in the French","Bach","Fransız uvertürü"),
 ("salon","Mozart",r"K 330","Mozart","Sonat, K. 330"),("salon","Haydn",r"XVI:23","Haydn","Sonat, fa majör"),("salon","Beethoven",r"Andante favori","Beethoven","Andante favori"),("salon","Mozart",r"K\. 333, I","Mozart","Sonat, K. 333"),("salon","Haydn",r"XVI:48","Haydn","Sonat, do majör"),("salon","Beethoven",r"Op\. 90$","Beethoven","Sonat no. 27, op. 90"),("salon","Mozart",r"K 332","Mozart","Sonat, K. 332"),("salon","Schubert",r"Op\. 90 No\. 2 in E","Schubert","Impromptu, op. 90 no. 2"),("salon","Haydn",r"XVI:24","Haydn","Sonat, re majör"),("salon","Beethoven",r"Op\. 78$","Beethoven","Sonat no. 24, op. 78"),("salon","Mozart",r"K\. 576 \(Complete\)","Mozart","Sonat, K. 576"),("salon","Beethoven",r"Op\. 28, I","Beethoven","Sonat no. 15, op. 28"),
 ("salon","Haydn",r"Hob\. XVI:32","Haydn","Sonat, si minör"),("salon","Mozart",r"K280","Mozart","Sonat, K. 280"),("salon","Beethoven",r"Bagatelles","Beethoven","Bagateller, op. 126"),("salon","Schubert",r"Op\. 90 No\. 4","Schubert","Impromptu, op. 90 no. 4"),("salon","Mozart",r"K\. 570","Mozart","Sonat, K. 570"),("salon","Haydn",r"XVI:49","Haydn","Sonat, mi bemol majör"),("salon","Beethoven",r"Op\. 14 No\. 2","Beethoven","Sonat no. 10, op. 14"),("salon","Clementi",r".","Clementi","Sonat"),("salon","Mozart",r"K\.311","Mozart","Sonat, K. 311"),("salon","Beethoven",r"Op\. 110 \(Complete\)","Beethoven","Sonat no. 31, op. 110"),("salon","Haydn",r"XVI:31","Haydn","Sonat, mi majör"),("salon","Mozart",r"K\. 511","Mozart","Rondo, la minör"),
]
def midi_oku(b):
    n, tpq = struct.unpack(">HH", b[10:14]); p = 14; ol = []; tempo = []
    for _ in range(n):
        L = struct.unpack(">I", b[p + 4:p + 8])[0]; q = p + 8; son = q + L; p = son; t = 0; st = 0
        while q < son:
            v = 0
            while True:
                c = b[q]; q += 1; v = v << 7 | c & 127
                if c < 128: break
            t += v
            if b[q] & 128: st = b[q]; q += 1
            if st == 255:
                tur = b[q]; q += 1; v = 0
                while True:
                    c = b[q]; q += 1; v = v << 7 | c & 127
                    if c < 128: break
                if tur == 0x51: tempo.append((t, int.from_bytes(b[q:q + v], "big")))
                q += v
            elif st in (0xF0, 0xF7):
                v = 0
                while True:
                    c = b[q]; q += 1; v = v << 7 | c & 127
                    if c < 128: break
                q += v
            else:
                k = 1 if st & 0xF0 in (0xC0, 0xD0) else 2; ol.append((t, st & 0xF0, b[q], b[q + 1] if k == 2 else 0)); q += k
    tempo = sorted(tempo) or [(0, 500000)]; ol.sort(key=lambda x: (x[0], x[1] == 0x90)); out = []; ti = 0; bt = 0; bms = 0.0; tp = 500000
    for t, *r in ol:
        while ti < len(tempo) and tempo[ti][0] <= t: bms += (tempo[ti][0] - bt) * tp / tpq / 1000; bt = tempo[ti][0]; tp = tempo[ti][1]; ti += 1
        out.append((bms + (t - bt) * tp / tpq / 1000, *r))
    return out
def notalar(ol):
    acik, bek, N, ped = {}, {}, [], False
    def bitir(n, t):
        if n in acik: i = acik.pop(n); N[i][3] = t - N[i][0]
        if n in bek: i = bek.pop(n); N[i][3] = t - N[i][0]
    for t, st, a, v in ol:
        if st == 0x90 and v: bitir(a, t); acik[a] = len(N); N.append([t, a, v, 0])
        elif st == 0x80 or st == 0x90:
            if a in acik:
                if ped: bek[a] = acik.pop(a)
                else: i = acik.pop(a); N[i][3] = t - N[i][0]
        elif st == 0xB0 and a == 64:
            y = v >= 60
            if ped and not y:
                for n in list(bek): i = bek.pop(n); N[i][3] = t - N[i][0]
            ped = y
    son = max(x[0] for x in N) + 3000
    for n in list(acik) + list(bek): bitir(n, son)
    t0 = N[0][0]; return [(t - t0, n, v, max(40, d)) for t, n, v, d in N]
def vb(v): 
    o = [v & 127]; v >>= 7
    while v: o.insert(0, v & 127 | 128); v >>= 7
    return bytes(o)
def paketle(N):
    o = bytearray(); son = 0
    for t, n, v, d in sorted(N): m = int(round(t)); o += vb(m - son) + bytes([n, v]) + vb(min(16383, max(1, int(round(d / 8))))); son = m
    return bytes(o)
def kazanc(N, sn):
    """Eserler arası gürlük farkı kapanır: notaların gücünden ortalama düzey kestirilir (ölçümle tutturuldu, sapma ±1,3 dB), eksik ya da fazlanın %85'i geri verilir."""
    import math
    e = 0
    for t, n, v, d in N: tau = 0.8 * 2 ** (-(n - 48) / 18); e += 10 ** ((v - 64) * 0.27 / 10) * tau * (1 - math.exp(-d / 1000 / tau))
    return round(10 ** (((1.2 - 10 * math.log10(e / sn)) * 0.85) / 20), 2)
def main():
    K, C, J = sys.argv[1:4]; os.makedirs(C, exist_ok=True); R = list(csv.DictReader(open(os.path.join(K, "maestro.csv")))); Z = zipfile.ZipFile(os.path.join(K, "maestro.zip")); say = {}; P = {"gece": bytearray(), "bach": bytearray(), "salon": bytearray()}; L = {k: [] for k in P}; eks = []
    for k, bs, re_, by, ad in S:
        c = [x for x in R if bs in x["canonical_composer"] and "/" not in x["canonical_composer"] and re.search(re_, x["canonical_title"])]
        if not c: eks.append((bs, re_)); continue
        en = None
        for x in c[:6]:
            N = notalar(midi_oku(Z.read("maestro-v3.0.0/" + x["midi_filename"]))); vo = sum(n[2] for n in N) / len(N)
            if en is None or vo < en[0]: en = (vo, N, x)
        vo, N, x = en; b = paketle(N); sn = max(n[0] + n[3] for n in N) / 1000; L[k].append([by, ad, round(sn), len(P[k]), len(b), kazanc(N, sn)]); P[k] += b
    for k in P: open(os.path.join(C, k + ".bin"), "wb").write(P[k]); print(k, len(L[k]), "eser", round(sum(q[2] for q in L[k]) / 3600, 2), "saat", round(len(P[k]) / 1e6, 2), "MB", "kazanç", [q[5] for q in L[k]])
    print("bulunamayan", eks)
    # koraller: dört ses, 16'lık ızgara; aynı perdede tutulan nota tek yaydır
    D = json.load(open(os.path.join(K, "JSB-Chorales-dataset", "Jsb16thSeparated.json"))); o = bytearray(); KO = []; gor = set()
    for bol in ("train", "valid", "test"):
        for p in D[bol]:
            iz = str(p[:32]); 
            if iz in gor or not 96 <= len(p) <= 420: continue
            gor.add(iz); N = []
            for s in range(4):
                i = 0
                while i < len(p):
                    n = p[i][s]; j = i + 1
                    while j < len(p) and p[j][s] == n and j - i < 16: j += 1
                    if n and n > 0: N.append((i, s, int(n), j - i))
                    i = j
            b = bytearray(); son = 0
            for i, s, n, u in sorted(N): b += vb(i - son) + bytes([s, n, u]); son = i
            KO.append([len(p), len(o), len(b)]); o += b
    open(os.path.join(C, "koral.bin"), "wb").write(o); print("koral", len(KO), round(sum(q[0] for q in KO) * 60 / 66 / 4 / 3600, 2), "saat", round(len(o) / 1e3), "KB")
    json.dump({"eser": L, "koral": KO}, open(J, "w"), ensure_ascii=False, separators=(",", ":"))
main()
