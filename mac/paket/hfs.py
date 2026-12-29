"""HFS+ birimi yazar (salt okunur kullanım için, tek geçişte, parçasız). Biçim: Apple TN1150."""
import os, stat, struct, time

BLOK = 4096
EPOK = 2082844800                      # 1904 ile 1970 arası saniye
yukari = lambda n, k: (n + k - 1) // k * k
bloklar = lambda n: (n + BLOK - 1) // BLOK

class Dugum:
    __slots__ = ('ad', 'yol', 'tur', 'mod', 'boy', 'veri', 'cocuk', 'cnid', 'ust', 'blok', 'bayrak')
    def __init__(s, ad, tur, yol=None, mod=0o755, veri=None):
        s.ad, s.tur, s.yol, s.mod, s.veri, s.cocuk, s.cnid, s.ust, s.blok, s.boy, s.bayrak = ad, tur, yol, mod, veri, [], 0, None, 0, len(veri or b''), 0

def tara(yol, ad):
    """Diskteki ağacı okur; simgesel bağlar bağ olarak kalır"""
    st = os.lstat(yol)
    if stat.S_ISLNK(st.st_mode): d = Dugum(ad, 'bag', yol, 0o755, os.readlink(yol).encode()); d.boy = len(d.veri); return d
    if stat.S_ISDIR(st.st_mode): d = Dugum(ad, 'klasor', yol, 0o755); d.cocuk = [tara(os.path.join(yol, a), a) for a in os.listdir(yol)]; return d
    d = Dugum(ad, 'dosya', yol, 0o755 if st.st_mode & 0o111 else 0o644); d.boy = st.st_size; return d

def ad16(a):
    assert a.isascii() and len(a) < 256 and ':' not in a, a
    return a.encode('utf-16-be')
sira = lambda a: [ord(c) for c in a.lower()]          # yalnız ASCII adlar: büyük küçük harf ayrımı yok

def agac(kayitlar, dugum, enanahtar, nitelik, anahtar_boy):
    """B ağacı: kayitlar = sıralı [(anahtar bayt, veri bayt)]"""
    nod = []                                            # 0 başlık, sonra yapraklar, sonra dizinler
    def paketle(kay, tur, kat):
        cik, bir, boy = [], [], 14 + 2
        for a, v in kay:
            r = a + v; assert len(r) % 2 == 0
            if bir and boy + len(r) + 2 > dugum: cik.append(bir); bir, boy = [], 14 + 2
            bir.append(r); boy += len(r) + 2
            if len(bir) == 1: bir_ilk.append(a)
        if bir: cik.append(bir)
        return [(tur, kat, b) for b in cik]
    bir_ilk = []; yap = paketle(kayitlar, -1, 1); kat, ilk, no = 1, bir_ilk, 1; hepsi = [(no + i, *y) for i, y in enumerate(yap)]; no += len(yap); say = len(yap); son = [h[0] for h in hepsi]
    while len(son) > 1:
        kat += 1; bir_ilk = []; d = paketle([(a, struct.pack('>I', n)) for a, n in zip(ilk, son)], 0, kat); y = [(no + i, *q) for i, q in enumerate(d)]; no += len(y); hepsi += y; son, ilk = [q[0] for q in y], bir_ilk
    top = max(no + 2, bloklar(BLOK) * BLOK // dugum); top = yukari(top * dugum, max(BLOK, dugum)) // dugum
    kom = {}
    for k in range(1, kat + 1):
        s = [h[0] for h in hepsi if h[2] == k]
        for i, n in enumerate(s): kom[n] = (s[i + 1] if i + 1 < len(s) else 0, s[i - 1] if i else 0)
    cik = bytearray(top * dugum)
    kok = son[0] if kayitlar else 0
    bas = struct.pack('>HIIIIHHIIHIBBI', kat if kayitlar else 0, kok, len(kayitlar), 1 if kayitlar else 0, say if kayitlar else 0, dugum, enanahtar, top, top - no if kayitlar else top - 1, 0, BLOK, 0, 0, nitelik) + bytes(64)
    assert len(bas) == 106; dolu = no if kayitlar else 1; harita = bytearray(dugum - 256)
    for i in range(dolu): harita[i >> 3] |= 0x80 >> (i & 7)
    assert top <= len(harita) * 8
    def yaz(n, tur, k, kay):
        f, b = kom.get(n, (0, 0)); d = bytearray(struct.pack('>IIbBHH', f, b, tur, k, len(kay), 0)); of = []
        for r in kay: of.append(len(d)); d += r
        of.append(len(d)); d += bytes(dugum - len(d) - 2 * len(of)); d += b''.join(struct.pack('>H', o) for o in reversed(of)); assert len(d) == dugum; cik[n * dugum:(n + 1) * dugum] = d
    yaz(0, 1, 0, [bas, bytes(128), bytes(harita)])
    if kayitlar:
        for n, tur, k, kay in hepsi: yaz(n, tur, k, kay)
    return bytes(cik)

def catal(boy, blok): n = bloklar(boy); return struct.pack('>QII', boy, 0, n) + struct.pack('>II', blok if n else 0, n) + bytes(56)

def yaz(cikti, kok, ad, zaman=None, bos=64, once=None):
    """kok: Dugum('klasor'). once(kok, zaman): kimlikler dağıtılınca, yerleşimden önce çağrılır"""
    z = int(zaman or time.time()); hz = z + EPOK; yerel = hz; kok.ad = ad; kok.cnid = 2; no = [16]; hep = [kok]
    def gez(k):
        k.cocuk.sort(key=lambda c: sira(c.ad))
        for c in k.cocuk: c.ust = k; c.cnid = no[0]; no[0] += 1; hep.append(c)
        for c in k.cocuk:
            if c.tur == 'klasor': gez(c)
    gez(kok)
    if once: once(kok, z)
    dosyalar = [d for d in hep if d.tur != 'klasor']
    def kur(yer):
        kay = []
        for d in hep:
            ust = 1 if d is kok else d.ust.cnid; n = ad16(d.ad); k = struct.pack('>HIH', 6 + len(n), ust, len(n) // 2) + n
            tur = {'klasor': stat.S_IFDIR, 'dosya': stat.S_IFREG, 'bag': stat.S_IFLNK}[d.tur]; izin = struct.pack('>IIBBHI', 501, 20, 0, 0, tur | d.mod, 1 if d.tur != 'klasor' else 0); tar = struct.pack('>IIIII', hz, hz, hz, hz, 0)
            bay = d.bayrak                               # Finder bayrakları: 0x4000 görünmez, 0x0400 kendi simgesi var
            if d.tur == 'klasor': v = struct.pack('>hHII', 1, 0, len(d.cocuk), d.cnid) + tar + izin + struct.pack('>hhhhHhhH', 0, 0, 0, 0, bay, 0, 0, 0) + bytes(16) + struct.pack('>II', 0, 0); assert len(v) == 88
            else:
                tip = b'slnkrhap' if d.tur == 'bag' else bytes(8); v = struct.pack('>hHII', 2, 2, 0, d.cnid) + tar + izin + tip + struct.pack('>HhhH', bay, 0, 0, 0) + bytes(16) + struct.pack('>II', 0, 0) + catal(d.boy, yer.get(id(d), 0)) + bytes(80); assert len(v) == 248
            kay.append(((ust, sira(d.ad)), k, v)); t = struct.pack('>hhIH', 3 if d.tur == 'klasor' else 4, 0, ust, len(n) // 2) + n
            kay.append(((d.cnid, []), struct.pack('>HIH', 6, d.cnid, 0), t))
        kay.sort(key=lambda q: q[0]); return agac([(k, v) for _, k, v in kay], 8192, 516, 6, 0)
    kat_boy = len(kur({})); uz = agac([], 4096, 10, 2, 0)
    veri = sum(bloklar(d.boy) for d in dosyalar); top = 0; hb = 1
    while True:                                          # bit haritası kendi boyunu da taşır
        yeni = 1 + hb + bloklar(len(uz)) + bloklar(kat_boy) + veri + bos + 1; h2 = bloklar((yeni + 7) // 8)
        if h2 == hb: top = yeni; break
        hb = h2
    b_har, b_uz = 1, 1 + hb; b_kat = b_uz + bloklar(len(uz)); s = b_kat + bloklar(kat_boy); yer = {}
    for d in dosyalar:
        if d.boy: yer[id(d)] = s; s += bloklar(d.boy)
    kat = kur(yer); assert len(kat) == kat_boy; dolu = s
    har = bytearray(hb * BLOK); tam = dolu >> 3; har[:tam] = b'\xff' * tam
    for i in list(range(tam * 8, dolu)) + [top - 1]: har[i >> 3] |= 0x80 >> (i & 7)
    ds = len(dosyalar); ks = len(hep) - 1 - ds; tekil = os.urandom(8)
    vh = struct.pack('>HHIIIIIIIIIIIIIIIIIQ', 0x482B, 4, 0x100, 0x31302E30, 0, yerel, hz, 0, hz, ds, ks, BLOK, top, top - dolu - 1, dolu, 65536, 65536, no[0], 1, 1)
    vh += struct.pack('>IIIIII', 0, 0, 2, 0, 0, 0) + tekil + catal(hb * BLOK, b_har) + catal(len(uz), b_uz) + catal(len(kat), b_kat) + bytes(160); assert len(vh) == 512, len(vh)
    with open(cikti, 'wb') as f:
        f.truncate(top * BLOK); f.seek(1024); f.write(vh); f.seek(b_har * BLOK); f.write(har); f.seek(b_uz * BLOK); f.write(uz); f.seek(b_kat * BLOK); f.write(kat)
        for d in dosyalar:
            if not d.boy: continue
            f.seek(yer[id(d)] * BLOK); v = d.veri if d.veri is not None else open(d.yol, 'rb').read(); assert len(v) == d.boy, d.yol; f.write(v)
        f.seek(top * BLOK - 1024); f.write(vh)
    return {'boy': top * BLOK, 'zaman': z, 'tekil': tekil, 'dosya': ds, 'klasor': ks, 'dugum': hep}
