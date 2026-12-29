"""Ham disk imajını sıkıştırılmış .dmg yapar (UDIF: koly kuyruğu, mish tablosu). Parçalar 1 MB."""
import base64, lzma, os, struct, zlib, bz2
from concurrent.futures import ProcessPoolExecutor

SEK, PARCA = 512, 2048                                   # sektör boyu, parça başına sektör
TIP = {'zlib': 0x80000005, 'bz2': 0x80000006, 'lzma': 0x80000008}
def sik(a):
    yol, bas, boy, tur = a
    with open(yol, 'rb') as f: f.seek(bas); v = f.read(boy)
    if not v.strip(b'\0'): return None, zlib.crc32(v), len(v)
    c = zlib.compress(v, 9) if tur == 'zlib' else bz2.compress(v, 9) if tur == 'bz2' else lzma.compress(v, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC32, preset=6)
    return c if len(c) < len(v) else v, zlib.crc32(v), len(v)
def birlestir(a, b, n):
    """CRC32 birleştirme: iki parçanın özetinden bütünün özeti (zlib crc32_combine)"""
    if n == 0: return a
    carp = lambda M, v: __import__('functools').reduce(lambda s, i: s ^ M[i] if v >> i & 1 else s, range(32), 0)
    kare = lambda M: [carp(M, M[i]) for i in range(32)]
    tek = [0xEDB88320] + [1 << i for i in range(31)]; cift = kare(tek); tek = kare(cift)
    while True:
        cift = kare(tek)
        if n & 1: a = carp(cift, a)
        n >>= 1
        if not n: break
        tek = kare(cift)
        if n & 1: a = carp(tek, a)
        n >>= 1
        if not n: break
    return a ^ b
ozet = lambda c: struct.pack('>III', 2, 32, c) + bytes(124)
def paketle(ham, cikti, tur='bz2', isci=4):
    boy = os.path.getsize(ham); assert boy % SEK == 0; sek = boy // SEK; isler = [(ham, i * SEK, min(PARCA * SEK, boy - i * SEK), tur) for i in range(0, sek, PARCA)]
    kos, of, c_ham, c_dos, s = [], 0, 0, 0, 0
    with open(cikti, 'wb') as f, ProcessPoolExecutor(isci) as ex:
        for v, c, n in ex.map(sik, isler, chunksize=4):
            c_ham = birlestir(c_ham, c, n) if s else c; ns = n // SEK
            if v is None:
                if kos and kos[-1][0] == 2: kos[-1][2] += ns
                else: kos.append([2, s, ns, of, 0])
            else: kos.append([TIP[tur] if len(v) < n else 1, s, ns, of, len(v)]); f.write(v); c_dos = zlib.crc32(v, c_dos); of += len(v)
            s += ns
        kos.append([0xFFFFFFFF, sek, 0, of, 0])
        mish = struct.pack('>4sIQQQII', b'mish', 1, 0, sek, 0, PARCA + 8, 0xFFFFFFFE) + bytes(24) + ozet(c_ham) + struct.pack('>I', len(kos)) + b''.join(struct.pack('>IIQQQQ', t, 0, a, b, o, l) for t, a, b, o, l in kos)
        b64 = lambda b: base64.encodebytes(b).decode()
        kayit = lambda ad, no, ver, cf='': f'<dict>\n<key>Attributes</key>\n<string>0x0050</string>\n{cf}<key>Data</key>\n<data>\n{b64(ver)}</data>\n<key>ID</key>\n<string>{no}</string>\n<key>Name</key>\n<string>{ad}</string>\n</dict>\n'
        adi = 'whole disk (Apple_HFS : 0)'
        xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0">\n<dict>\n<key>resource-fork</key>\n<dict>\n<key>blkx</key>\n<array>\n'
               + kayit(adi, 0, mish, f'<key>CFName</key>\n<string>{adi}</string>\n') + '</array>\n<key>plst</key>\n<array>\n' + kayit('', 0, bytes(1032)) + '</array>\n</dict>\n</dict>\n</plist>\n').encode()
        f.write(xml); ana = zlib.crc32(struct.pack('>I', c_ham))
        koly = struct.pack('>4sIIIQQQQQII', b'koly', 4, 512, 1, 0, 0, of, 0, 0, 1, 1) + os.urandom(16) + ozet(c_dos) + struct.pack('>QQ', of, len(xml)) + bytes(120) + ozet(ana) + struct.pack('>IQ', 1, sek) + bytes(12); assert len(koly) == 512, len(koly); f.write(koly)
    return {'boy': os.path.getsize(cikti), 'ham': boy, 'crc': c_ham}
