"""Üretilen .dmg'yi baştan okur ve denetler; paketleyicinin hiçbir ara dosyasına güvenmez.
python3 -I denetle.py FORMA.dmg gecici_klasor --kabuk mac --site dist
Gerekenler: 7z, fsck.hfsplus (Ubuntu: p7zip-full hfsprogs), ds_store, mac_alias."""
import argparse, bz2, hashlib, json, lzma, os, plistlib, shutil, struct, subprocess, sys, zlib
AD, KIMLIK = 'FORMA', 'com.baranca.forma'
p = argparse.ArgumentParser()
p.add_argument('dmg')
p.add_argument('gecici')
p.add_argument('--kabuk')
p.add_argument('--site')
p.add_argument('--zemin', default='144', help='zeminin 2x sayfasının beklenen dpi değeri')
a = p.parse_args()
shutil.rmtree(a.gecici, ignore_errors=True)
os.makedirs(a.gecici)
hata = []


def bak(k, m):
    if not k:
        hata.append(m)


def oku(y):
    with open(y, 'rb') as f:
        return f.read()


oz = lambda b: hashlib.sha256(b).digest()
D = oku(a.dmg)

# 1) imaj: her parça açılır, bütün özetler yeniden hesaplanır
k = D[-512:]
bak(k[:4] == b'koly', 'koly kuyruğu yok')
dfl = struct.unpack('>Q', k[32:40])[0]
xo, xl = struct.unpack('>QQ', k[216:232])
bak(xo + xl == len(D) - 512 and dfl == xo, 'uzunluklar')
bak(zlib.crc32(D[:dfl]) == struct.unpack('>I', k[88:92])[0], 'veri özeti')
ham, ozetler, turler = bytearray(), b'', {}
AC = {0x80000005: zlib.decompress, 0x80000006: bz2.decompress, 0x80000008: lzma.decompress, 1: bytes}
for b in plistlib.loads(D[xo:xo + xl])['resource-fork']['blkx']:
    m = b['Data']
    sek, n, parca, son = struct.unpack('>Q', m[16:24])[0], struct.unpack('>I', m[200:204])[0], bytearray(), 0
    bak(m[:4] == b'mish' and len(m) == 204 + 40 * n, 'mish tablosu')
    for i in range(n):
        t, _, ss, cnt, o, l = struct.unpack('>IIQQQQ', m[204 + 40 * i:244 + 40 * i])
        if t == 0xFFFFFFFF:
            bak(i == n - 1 and ss == sek, 'bitiş kaydı')
            break
        bak(ss == son, 'parça sırası')
        son = ss + cnt
        v = bytes(cnt * 512) if t == 2 else AC[t](D[o:o + l])
        bak(len(v) == cnt * 512, 'parça boyu')
        turler[t] = turler.get(t, 0) + 1
        parca += v
    c = zlib.crc32(parca)
    bak(struct.unpack('>II', m[64:72]) == (2, 32) and c == struct.unpack('>I', m[72:76])[0], 'mish özeti')
    ozetler += struct.pack('>I', c)
    ham += parca
bak(zlib.crc32(ozetler) == struct.unpack('>I', k[360:364])[0], 'ana özet')
bak(struct.unpack('>Q', k[492:500])[0] * 512 == len(ham), 'sektör sayısı')
H = os.path.join(a.gecici, 'ham.img')
with open(H, 'wb') as f:
    f.write(ham)
print('imaj     bütün parçalar açıldı, özetler tutuyor;', len(ham) >> 20, 'MB,', {hex(t): n for t, n in turler.items()})
del ham

# 2) dosya sistemi: Apple'ın kendi denetçisi
r = subprocess.run(['fsck.hfsplus', '-n', '-f', H], capture_output=True, text=True)
bak(r.returncode == 0 and 'appears to be OK' in r.stdout, 'fsck: ' + r.stdout[-400:])
print('birim    ', r.stdout.strip().split('\n')[-1])

# 3) aç
A = os.path.join(a.gecici, 'ac')
r = subprocess.run(['7z', 'x', '-y', '-snld', '-o' + A, H], capture_output=True, text=True)
e = [s for s in (r.stdout + r.stderr).split('\n') if 'ERROR' in s and 'Uygulamalar' not in s]
bak(not e, '7z: ' + '; '.join(e[:4]))
K = os.path.join(A, AD)
U = os.path.join(K, AD + '.app')
C = os.path.join(U, 'Contents')
l = subprocess.run(['7z', 'l', '-slt', H, AD + '/Uygulamalar'], capture_output=True, text=True).stdout
bak('Symbolic Link = /Applications' in l or 'Size = 13' in l, 'Uygulamalar bağı: ' + l[-300:])        # 7-Zip kök bağını bilerek çıkarmaz


# 4) imza: her Mach-O'nun sayfa özetleri, her paketin mühür dosyası
def makho(y):
    with open(y, 'rb') as f:
        return f.read(4) in (b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe')


mimari = set()


def imza(y, bilgi=None, muhur=None):
    d = oku(y)
    mimari.add({0x0100000C: 'arm64', 0x01000007: 'x86_64'}.get(struct.unpack('<I', d[4:8])[0], 'tanınmayan'))
    o, cs = 32, None
    for _ in range(struct.unpack('<I', d[16:20])[0]):
        c, l = struct.unpack('<II', d[o:o + 8])
        if c == 0x1D:
            cs = struct.unpack('<II', d[o + 8:o + 16])
        o += l
    if not cs:
        hata.append('imzasız ' + y)
        return None
    s = d[cs[0]:cs[0] + cs[1]]
    bak(s[:4] == bytes.fromhex('fade0cc0'), 'imza üst bloğu ' + y)
    sl = {}
    for i in range(struct.unpack('>I', s[8:12])[0]):
        t, of = struct.unpack('>II', s[12 + 8 * i:20 + 8 * i])
        sl[t] = s[of:of + struct.unpack('>I', s[of + 4:of + 8])[0]]
    cd = sl[0]
    _, fl, ho, io, ns, nc, lim, hs, ht, _, ps = struct.unpack('>IIIIIIIBBBB', cd[8:40])
    bak(ht == 2 and hs == 32 and lim == cs[0], 'özet türü ' + y)
    sb = 1 << ps
    for i in range(nc):
        bak(oz(d[i * sb:min(lim, (i + 1) * sb)]) == cd[ho + 32 * i:ho + 32 * i + 32], f'sayfa {i} {y}')
    yuva = lambda q: cd[ho - 32 * q:ho - 32 * q + 32] if q <= ns else None
    if bilgi:
        bak(yuva(1) == oz(oku(bilgi)), 'Info.plist mührü ' + y)
    if muhur:
        bak(yuva(3) == oz(oku(muhur)), 'CodeResources mührü ' + y)
    for q, v in sl.items():
        if q in (2, 5, 7):
            bak(yuva(q) == oz(v), f'yuva {q} {y}')
    return {'kimlik': cd[io:cd.index(b'\0', io)].decode(), 'bayrak': fl, 'cd': oz(cd)[:20]}


ic = {}


def paket(icerik, exe, bilgi):
    m = os.path.join(icerik, '_CodeSignature/CodeResources')
    q, R, gor = imza(exe, bilgi, m), plistlib.loads(oku(m))['files2'], set()
    for ad, v in R.items():
        y = os.path.join(icerik, ad)
        gor.add(ad)
        v = v if isinstance(v, dict) else {'hash2': v}
        if 'symlink' in v:
            bak(os.path.islink(y) and os.readlink(y) == v['symlink'], 'bağ mührü ' + y)
        elif 'cdhash' in v:
            bak(v.get('requirement', '').lower() == 'cdhash h"' + v['cdhash'].hex() + '"', 'gereklilik ' + ad)
            ic[y] = v['cdhash']
        elif 'hash2' in v:
            bak(os.path.isfile(y) and oz(oku(y)) == v['hash2'], 'dosya mührü ' + y)
    for k2, ds, fs in os.walk(icerik):
        r2 = os.path.relpath(k2, icerik)
        if '_CodeSignature' in r2 or any(r2 == b or r2.startswith(b + '/') for b, v in R.items() if isinstance(v, dict) and 'cdhash' in v):
            continue
        for f in fs + [x for x in ds if os.path.islink(os.path.join(k2, x))]:
            b, y = os.path.normpath(os.path.join(r2, f)), os.path.join(k2, f)
            if b in gor or os.path.samefile(y, exe) or b in ('Info.plist', 'PkgInfo') or os.path.basename(b) == '.DS_Store' or 'locversion.plist' in b:
                continue
            hata.append('mühürsüz ' + os.path.relpath(y, U))
    return q, R


F, cdh = os.path.join(C, 'Frameworks'), {}
for d in sorted(os.listdir(F)):
    y = os.path.join(F, d)
    if d.endswith('.framework'):
        v = os.path.join(y, 'Versions/A')
        bak(os.readlink(os.path.join(y, 'Versions/Current')) == 'A', 'Current bağı ' + d)
        cdh[d], _ = paket(v, os.path.join(v, d[:-10]), os.path.join(v, 'Resources/Info.plist'))
        for b, _, fs in os.walk(v):
            for f in fs:
                z = os.path.join(b, f)
                if not os.path.islink(z) and makho(z) and z != os.path.join(v, d[:-10]):
                    imza(z)
    elif d.endswith('.app'):
        i = plistlib.loads(oku(os.path.join(y, 'Contents/Info.plist')))
        cdh[d], _ = paket(os.path.join(y, 'Contents'), os.path.join(y, 'Contents/MacOS', i['CFBundleExecutable']), os.path.join(y, 'Contents/Info.plist'))
        bak(i['CFBundleIdentifier'] == cdh[d]['kimlik'] and i['CFBundleIdentifier'].startswith(KIMLIK + '.helper'), 'yardımcı kimliği ' + d)
I = plistlib.loads(oku(os.path.join(C, 'Info.plist')))
X = os.path.join(C, 'MacOS', I['CFBundleExecutable'])
q, R = paket(C, X, os.path.join(C, 'Info.plist'))
for b, v in R.items():
    if 'cdhash' in v:
        d = os.path.basename(b)
        bak(d in cdh and v['cdhash'] == cdh[d]['cd'], 'iç paket mührü ' + b)
bak({os.path.basename(b) for b, v in R.items() if 'cdhash' in v} == set(cdh), 'iç paket listesi')
for y, h in ic.items():
    if os.path.isfile(y):
        bak(imza(y)['cd'] == h, 'iç kod mührü ' + y)
bak(q['bayrak'] & 2, 'ana imza ad-hoc değil')
print('imza     ', q['kimlik'], 'ad-hoc,', len(R), 'mühür,', len(cdh), 'iç paket, mimari', sorted(mimari))
bak(mimari == {'arm64'}, 'mimari ' + str(mimari))

# 5) kimlik, sürüm, çalıştırma izinleri
bak(I['CFBundleIdentifier'] == KIMLIK == q['kimlik'], 'kimlik ' + I['CFBundleIdentifier'])
bak(I['CFBundleName'] == I['CFBundleDisplayName'] == I['CFBundleExecutable'] == AD, 'ad')
for b, _, fs in os.walk(U):
    for f in fs:
        z = os.path.join(b, f)
        if not os.path.islink(z) and makho(z) and not z.endswith('.dylib') and '.framework/Versions/A/' + f not in z:
            bak(os.stat(z).st_mode & 0o111, 'çalıştırma izni ' + z)
S = os.path.join(C, 'Resources/app')
P = json.loads(oku(os.path.join(S, 'package.json')))
bak(P['version'] == I['CFBundleShortVersionString'] == I['CFBundleVersion'], 'sürümler: ' + P['version'] + ' / ' + I['CFBundleShortVersionString'])
bak(P.get('productName') == AD and P.get('name') == 'forma', 'package.json adı değişmiş: kayıt klasörü bu ada bağlı')
print('uygulama ', I['CFBundleIdentifier'], I['CFBundleShortVersionString'], '| en düşük macOS', I['LSMinimumSystemVersion'])


# 6) içerik: site ve kabuk kaynakla bayt bayt aynı, eksiği fazlası yok
def liste(kok):
    return {os.path.relpath(os.path.join(b, f), kok): os.path.join(b, f) for b, _, fs in os.walk(kok) for f in fs}


ic_site = liste(os.path.join(S, 'site'))
if a.site:
    kay = {y: z for y, z in liste(a.site).items() if not y.endswith('.map') and os.path.basename(y) != '.DS_Store'}
    bak(set(kay) == set(ic_site), f'site listesi: eksik {sorted(set(kay) - set(ic_site))[:5]}, fazla {sorted(set(ic_site) - set(kay))[:5]}')
    fark = [y for y in kay if y in ic_site and oku(kay[y]) != oku(ic_site[y])]
    bak(not fark, 'site dosyası farklı: ' + ', '.join(fark[:5]))
    print('site     ', len(ic_site), 'dosya,', round(sum(os.path.getsize(y) for y in ic_site.values()) / 1e6, 1), 'MB', '' if fark or set(kay) != set(ic_site) else '(kaynakla aynı)')
if a.kabuk:
    for f in ('main.js', 'preload.js', 'kestirme.js', 'sayac.html', 'sayac-kopru.js', 'centik.js', 'centik.html', 'centik-kopru.js', 'arka.js', 'oyun.js', 'package.json', 'trayTemplate.png', 'trayTemplate@2x.png'):
        bak(oku(os.path.join(S, f)) == oku(os.path.join(a.kabuk, f)), 'kabuk dosyası farklı: ' + f)
html = oku(ic_site['index.html']).decode()
import re
for y in re.findall(r'(?:src|href)="\./([^"]+)"', html):
    bak(y in ic_site, 'index.html bulunmayan dosya istiyor: ' + y)

# 7) kurulum penceresi: yer, zemin, simge
from ds_store import DSStore
from mac_alias import Alias
with DSStore.open(os.path.join(K, '.DS_Store'), 'r') as d:
    w = d['.']['bwsp']['WindowBounds']
    al = Alias.from_bytes(d['.']['icvp']['backgroundImageAlias'])
    y = {n: d[n]['Iloc'] for n in (AD + '.app', 'Uygulamalar')}
bak(al.target.posix_path in ('/.arka.tiff', b'/.arka.tiff'), 'zemin yolu')
t = oku(os.path.join(K, '.arka.tiff'))
o, sayfa = struct.unpack('<I', t[4:8])[0], []
while o:
    n = struct.unpack('<H', t[o:o + 2])[0]
    e = {x[0]: x for x in (struct.unpack('<HHII', t[o + 2 + 12 * i:o + 14 + 12 * i]) for i in range(n))}
    sayfa.append((e[256][3] & 0xFFFF, e[257][3] & 0xFFFF, struct.unpack('<I', t[e[282][3]:e[282][3] + 4])[0]))
    o = struct.unpack('<I', t[o + 2 + 12 * n:o + 6 + 12 * n])[0]
bak(sayfa == [(840, 600, 72), (1680, 1200, int(a.zemin))], 'zemin sayfaları ' + str(sayfa))
ik = oku(os.path.join(C, 'Resources', I['CFBundleIconFile']))
bak(ik[:4] == b'icns' and struct.unpack('>I', ik[4:8])[0] == len(ik), 'uygulama simgesi')
vk = oku(os.path.join(K, '.VolumeIcon.icns'))
bak(vk[:4] == b'icns' and struct.unpack('>I', vk[4:8])[0] == len(vk), 'birim simgesi')
print('pencere  ', w, y, 'zemin', sayfa)

print('BOY      %.2f MB' % (len(D) / 1e6))
print('SHA-256  ', hashlib.sha256(D).hexdigest())
print('HATA:\n' + '\n'.join(hata[:30]) if hata else 'TEMİZ')
sys.exit(bool(hata))
