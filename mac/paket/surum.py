"""Sürüm numarası tek yerden.
python3 surum.py <depo kökü>                                bakar: her yerde aynı mı? Sürümü yazar, uyuşmazsa 1 ile çıkar
python3 surum.py <depo kökü> --yaz 83 "Gece Treni" 1229     hepsini birden değiştirir (numara, ad, ay+gün)
Dokunduğu yerler: package.json, package-lock.json, mac/package.json, src/App.jsx (SURUM, YAPIM_ID, YAPIM_NO), public/sw.js (KAP), README.md başlığı."""
import json, os, re, sys
K = sys.argv[1]
yol = lambda y: os.path.join(K, y)


def oku(y):
    with open(yol(y), encoding='utf8') as f:
        return f.read()


def yaz(y, s):
    with open(yol(y), 'w', encoding='utf8') as f:
        f.write(s)
    print('yazıldı ', y)


def degis(y, *cift):
    s = eski = oku(y)
    for desen, yeni, kac in cift:
        s, n = re.subn(desen, lambda m, yeni=yeni: m[1] + yeni + m[2], s, count=kac, flags=re.M)
        if n != kac:
            sys.exit(f'{y}: {desen!r} {n} kez bulundu, {kac} bekleniyordu')
    if s != eski:
        yaz(y, s)


if '--yaz' in sys.argv:
    no, ad, gun = sys.argv[sys.argv.index('--yaz') + 1:][:3]
    assert re.fullmatch(r'\d+', no) and re.fullmatch(r'\d{4}', gun) and '"' not in ad
    v = no + '.0.0'
    degis('package.json', (r'^(  "version": ")[^"]*(")', v, 1))
    degis('package-lock.json', (r'^(  "version": ")[^"]*(")', v, 1), (r'^(      "version": ")[^"]*(")', v, 1))        # kök paket: en üstteki iki satır
    degis('mac/package.json', (r'("version": ")[^"]*(")', v, 1), (r'("surumAdi": ")[^"]*(")', ad, 1))
    degis('src/App.jsx', (r'^(const SURUM = ")[^"]*(")', f'v{no} · {ad}', 1), (r'^(const YAPIM_ID = ")[^"]*(")', f'TD-{no}-{gun}', 1), (r'^(const YAPIM_NO = )\d+(;)', no, 1))
    degis('public/sw.js', (r'(const KAP = ")[^"]*(")', f'forma-v{no}-1', 1))
    degis('README.md', (r'(# FORMA \(v)\d+(\))', no, 1))

m = json.loads(oku('mac/package.json'))
v, S = m['version'], {}
no = v.split('.')[0]
kilit = json.loads(oku('package-lock.json'))
app = oku('src/App.jsx')
S['package.json'] = json.loads(oku('package.json'))['version']
S['package-lock.json'] = kilit['version']
S['package-lock.json (kök paket)'] = kilit['packages']['']['version']
S['App.jsx SURUM'] = re.search(r'^const SURUM = "v(\d+)', app, re.M)[1]
S['App.jsx YAPIM_ID'] = re.search(r'^const YAPIM_ID = "TD-(\d+)', app, re.M)[1]
S['App.jsx YAPIM_NO'] = re.search(r'^const YAPIM_NO = (\d+)', app, re.M)[1]
S['App.jsx sürüm adı'] = v if re.search(r'^const SURUM = "v\d+ · ([^"]+)"', app, re.M)[1] == m['surumAdi'] else m['surumAdi'] + ' değil'
S['public/sw.js KAP'] = re.search(r'forma-v(\d+)', oku('public/sw.js'))[1]
kotu = [f'{k}: {x}' for k, x in S.items() if x not in (v, no)]
print(v)
if kotu:
    print(f'SÜRÜM UYUŞMUYOR: mac/package.json {v}, ama ' + '; '.join(kotu), file=sys.stderr)
    sys.exit(1)
