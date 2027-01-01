"""Electron zip'inden imzalı FORMA.app ve .dmg üretir (Linux'ta da çalışır, Mac gerekmez).
python3 -I paket.py --zip electron-darwin-arm64.zip --kabuk mac --site dist --rcodesign rcodesign --isler /gecici/klasor --cikti FORMA.dmg

Sıra: Electron.app açılır, FORMA olur; kullanılmayan parçalar çıkar; kabuk ve site içine konur; ad-hoc imzalanır; HFS+ birimi yazılır; .dmg olur.
Uygulamanın kimliği (com.baranca.forma) ve adı (FORMA) değişmez: Mac'teki kayıt klasörü bu ada bağlıdır."""
import argparse, datetime, json, os, plistlib, re, shutil, struct, subprocess, sys, zipfile
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import hfs, pak, udif

AD, KIMLIK, IKON = 'FORMA', 'com.baranca.forma', 'forma.icns'
DILLER = {'tr', 'en'}                                                 # çatının dilleri: Türkçe ve yedek
KABUK = ('main.js', 'preload.js', 'kestirme.js', 'sayac.html', 'sayac-kopru.js', 'centik.js', 'centik.html', 'centik-kopru.js', 'arka.js', 'oyun.js', 'package.json', 'trayTemplate.png', 'trayTemplate@2x.png')


def zipten(z, hedef):
    """Yalnız Electron.app; bağlar bağ, çalıştırılabilirler çalıştırılabilir kalır; dışarı taşan yol kabul edilmez"""
    with zipfile.ZipFile(z) as f:
        for b in f.infolist():
            ad = b.filename
            if not ad.startswith('Electron.app/'):
                continue
            assert '..' not in ad.split('/') and not ad.startswith('/'), ad
            yol, mod = os.path.join(hedef, ad), b.external_attr >> 16
            if ad.endswith('/'):
                os.makedirs(yol, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(yol), exist_ok=True)
            v = f.read(b)
            if mod & 0o170000 == 0o120000:
                hd = v.decode()
                assert not hd.startswith('/') and '..' not in hd.split('/'), hd
                os.symlink(hd, yol)
                continue
            with open(yol, 'wb') as d:
                d.write(v)
            os.chmod(yol, 0o755 if mod & 0o111 else 0o644)


def plist(yol, f):
    with open(yol, 'rb') as d:
        p = plistlib.load(d)
    f(p)
    with open(yol, 'wb') as d:
        plistlib.dump(p, d, sort_keys=True)


def kaldir(*yollar):
    for y in yollar:
        if os.path.isfile(y):
            os.remove(y)


def paketle(a, surum):
    kok = os.path.join(a.isler, 'uyg')
    shutil.rmtree(kok, ignore_errors=True)
    os.makedirs(kok)
    zipten(a.zip, kok)
    U = os.path.join(kok, AD + '.app')
    os.rename(os.path.join(kok, 'Electron.app'), U)
    C = os.path.join(U, 'Contents')
    R, F = os.path.join(C, 'Resources'), os.path.join(C, 'Frameworks')

    # ana uygulama
    os.rename(os.path.join(C, 'MacOS', 'Electron'), os.path.join(C, 'MacOS', AD))
    kaldir(os.path.join(R, 'default_app.asar'), os.path.join(R, 'electron.icns'))
    shutil.copy(os.path.join(BURASI, IKON), os.path.join(R, IKON))
    for d in os.listdir(R):
        if d.endswith('.lproj') and d != 'tr.lproj':
            shutil.rmtree(os.path.join(R, d))
    os.makedirs(os.path.join(R, 'tr.lproj'), exist_ok=True)
    with open(os.path.join(R, 'tr.lproj', 'InfoPlist.strings'), 'wb') as d:
        d.write(f'CFBundleName = "{AD}";\nCFBundleDisplayName = "{AD}";\n'.encode())

    def ana(p):
        for k in [k for k in p if k.endswith('UsageDescription')] + ['ElectronAsarIntegrity', 'NSAppTransportSecurity']:
            p.pop(k, None)
        p.update(CFBundleDisplayName=AD, CFBundleName=AD, CFBundleExecutable=AD, CFBundleIdentifier=KIMLIK, CFBundleIconFile=IKON,
                 CFBundleShortVersionString=surum, CFBundleVersion=surum, CFBundleDevelopmentRegion='tr', CFBundleLocalizations=['tr'],
                 LSApplicationCategoryType='public.app-category.education', NSHumanReadableCopyright='Baranca',
                 CFBundleURLTypes=[{'CFBundleURLName': KIMLIK, 'CFBundleURLSchemes': ['forma'], 'CFBundleTypeRole': 'Viewer'}],   # forma://mola gibi adresler
                 LSAppNapIsDisabled=True,                             # pencere arkadayken seans sayacı, düdük ve hatırlatma gecikmesin
                 NSAppleEventsUsageDescription='Haftanın afişini masaüstü resmin yapmak için kullanılır. Yalnız sen düğmeye basınca çalışır.')
    plist(os.path.join(C, 'Info.plist'), ana)

    # yardımcı süreçler
    for d in sorted(os.listdir(F)):
        m = re.fullmatch(r'Electron Helper( \(\w+\))?\.app', d)
        if not m:
            continue
        ek = m[1] or ''
        yeni = f'{AD} Helper{ek}'
        H = os.path.join(F, yeni + '.app')
        os.rename(os.path.join(F, d), H)
        os.rename(os.path.join(H, 'Contents/MacOS', f'Electron Helper{ek}'), os.path.join(H, 'Contents/MacOS', yeni))

        def yrd(p):
            for k in [k for k in p if k.endswith('UsageDescription')]:
                p.pop(k)
            p.update(CFBundleDisplayName=yeni, CFBundleName=yeni, CFBundleExecutable=yeni, CFBundleShortVersionString=surum, CFBundleVersion=surum,
                     CFBundleIdentifier=f'{KIMLIK}.helper' + (f'.{ek.strip(" ()")}' if ek else ''))
        plist(os.path.join(H, 'Contents/Info.plist'), yrd)

    # çatıdan çıkanlar: öbür diller, geliştirici araçlarının ekranları, yazılımsal ekran kartı (Apple Silicon'da Metal hep var)
    A = os.path.join(F, 'Electron Framework.framework/Versions/A')
    FR = os.path.join(A, 'Resources')
    for d in os.listdir(FR):
        if d.endswith('.lproj') and d[:-6] not in DILLER:
            shutil.rmtree(os.path.join(FR, d))
    if not a.tam:
        n, b = pak.kucult(os.path.join(FR, 'resources.pak'))
        kaldir(os.path.join(A, 'Libraries/libvk_swiftshader.dylib'), os.path.join(A, 'Libraries/vk_swiftshader_icd.json'))
        print(f'çatı küçüldü: {n} geliştirici kaynağı ({b / 1e6:.1f} MB) ve yazılımsal ekran kartı çıktı')

    # bizim dosyalar
    uy = os.path.join(R, 'app')
    os.makedirs(uy)
    for f in KABUK:
        shutil.copyfile(os.path.join(a.kabuk, f), os.path.join(uy, f))
    assert os.path.isfile(os.path.join(a.site, 'index.html')), 'site derlenmemiş: ' + a.site
    shutil.copytree(a.site, os.path.join(uy, 'site'), ignore=shutil.ignore_patterns('.DS_Store', '*.map'))
    for k, ds, fs in os.walk(U):
        for d in ds + fs:
            y = os.path.join(k, d)
            assert d.isascii(), 'ad yalnız ASCII olmalı: ' + y
            if not os.path.islink(y):
                os.chmod(y, 0o755 if os.path.isdir(y) or os.stat(y).st_mode & 0o111 else 0o644)
    for k, _, fs in os.walk(uy):                                      # siteden gelen hiçbir dosya çalıştırılabilir olmasın
        for f in fs:
            os.chmod(os.path.join(k, f), 0o644)

    r = subprocess.run([a.rcodesign, 'sign', U], capture_output=True, text=True)
    if r.returncode:
        sys.exit('imza: ' + (r.stdout + r.stderr)[-3000:])
    with open(os.path.join(a.isler, 'imza.log'), 'w') as d:
        d.write(r.stdout + r.stderr)
    return U


def ikon_kucuk(b):
    """Birim simgesi: 1024'lük kopya olmadan (uygulamanın kendi simgesinde durur)"""
    o, p = 8, []
    while o < len(b):
        t, n = b[o:o + 4], struct.unpack('>I', b[o + 4:o + 8])[0]
        if t not in (b'TOC ', b'ic10'):
            p.append(b[o:o + n])
        o += n
    g = b''.join(p)
    return b'icns' + struct.pack('>I', len(g) + 8) + g


def zemin(yol, gecici):
    """Kurulum penceresinin zemini: tek dosyada 1x (72 dpi) ve 2x (144 dpi). Finder ekrana göre seçer; 2x 144 dpi yazılmazsa iki kat büyük sanılır"""
    from PIL import Image
    b = Image.open(yol).convert('RGB')
    assert b.size == (1680, 1200), b.size
    k, t = b.resize((840, 600), Image.LANCZOS), os.path.join(gecici, 'arka.tiff')
    k.save(t, save_all=True, append_images=[b], dpi=(72, 72), compression='tiff_lzw')
    d = bytearray(open(t, 'rb').read())
    o = struct.unpack('<I', d[4:8])[0]
    n = struct.unpack('<H', d[o:o + 2])[0]
    o = struct.unpack('<I', d[o + 2 + 12 * n:o + 6 + 12 * n])[0]      # ikinci sayfa
    for i in range(struct.unpack('<H', d[o:o + 2])[0]):
        e, tur, _, v = struct.unpack('<HHII', d[o + 2 + 12 * i:o + 14 + 12 * i])
        if e in (282, 283):
            assert tur == 5
            d[v:v + 8] = struct.pack('<II', 144, 1)
    return bytes(d)


# Finder penceresi: konumlar arka.mjs ile aynı
KONUM = {AD + '.app': (218, 214), 'Uygulamalar': (582, 214)}


def pencere(z, arka, gecici):
    from ds_store import DSStore
    from mac_alias import Alias
    from mac_alias.alias import VolumeInfo, TargetInfo, ALIAS_KIND_FILE, ALIAS_FIXED_DISK
    t, v, ad = datetime.datetime.fromtimestamp(z, datetime.timezone.utc), f'/Volumes/{AD}', arka.ad
    al = Alias()
    al.target = TargetInfo(ALIAS_KIND_FILE, ad.encode(), 2, arka.cnid, t, b'\0\0\0\0', b'\0\0\0\0')
    al.volume = VolumeInfo(AD.encode(), t, b'H+', ALIAS_FIXED_DISK, 0, b'\0\0')
    al.target.folder_name = AD.encode()
    al.volume.posix_path = v.encode()
    al.target.posix_path = b'/' + ad.encode()
    al.target.carbon_path = AD.encode() + b':' + ad.encode()
    al.target.cnid_path = []
    y = os.path.join(gecici, 'ds')
    kaldir(y)
    with DSStore.open(y, 'w+') as d:
        d['.']['vSrn'] = ('long', 1)
        d['.']['bwsp'] = {'ShowStatusBar': False, 'WindowBounds': '{{240, 160}, {800, 528}}', 'ContainerShowSidebar': False, 'PreviewPaneVisibility': False,
                          'SidebarWidth': 180, 'ShowTabView': False, 'ShowToolbar': False, 'ShowPathbar': False, 'ShowSidebar': False}
        d['.']['icvp'] = {'viewOptionsVersion': 1, 'backgroundType': 2, 'backgroundColorRed': 1.0, 'backgroundColorGreen': 1.0, 'backgroundColorBlue': 1.0,
                          'gridOffsetX': 0.0, 'gridOffsetY': 0.0, 'gridSpacing': 100.0, 'arrangeBy': 'none', 'showIconPreview': True, 'showItemInfo': False,
                          'labelOnBottom': True, 'textSize': 13.0, 'iconSize': 128.0, 'scrollPositionX': 0.0, 'scrollPositionY': 0.0, 'backgroundImageAlias': al.to_bytes()}
        d['.']['icvl'] = (b'type', b'icnv')
        for k, p in KONUM.items():
            d[k]['Iloc'] = p
        for i, k in enumerate(('.arka.tiff', '.VolumeIcon.icns', '.DS_Store', '.fseventsd', '.Trashes')):
            d[k]['Iloc'] = (150 + i * 130, 900)                       # gizli dosyaları gösteren biri için pencerenin altı
    with open(y, 'rb') as f:
        return f.read()


def imaj(a, U):
    D = hfs.Dugum
    kok, u = D('', 'klasor'), hfs.tara(U, AD + '.app')
    bag = D('Uygulamalar', 'bag', veri=b'/Applications')
    with open(os.path.join(BURASI, IKON), 'rb') as f:
        ik = D('.VolumeIcon.icns', 'dosya', mod=0o644, veri=ikon_kucuk(f.read()))
    arka = D('.arka.tiff', 'dosya', mod=0o644, veri=zemin(os.path.join(BURASI, 'arka.webp'), a.isler))
    ds = D('.DS_Store', 'dosya', mod=0o644, veri=b'')
    for d in (arka, ik, ds):
        d.bayrak = 0x4000                                             # Finder'da görünmez
    kok.bayrak = 0x0400                                               # birimin kendi simgesi var
    kok.cocuk = [u, bag, arka, ik, ds]

    def once(_, z):
        ds.veri = pencere(z, arka, a.isler)
        ds.boy = len(ds.veri)
    ham = os.path.join(a.isler, 'ham.img')
    b = hfs.yaz(ham, kok, AD, once=once)
    r = udif.paketle(ham, a.cikti, a.sikistir, a.isci)
    os.remove(ham)
    print(os.path.basename(a.cikti), 'ham', b['boy'] // 1048576, 'MB, dmg', round(r['boy'] / 1e6, 2), 'MB,', b['dosya'], 'dosya,', b['klasor'], 'klasör')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for k in ('zip', 'kabuk', 'site', 'rcodesign', 'isler', 'cikti'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--sikistir', default='bz2', choices=('bz2', 'zlib', 'lzma'), help='bz2: v82 ile aynı, Mac\'te denenmiş; lzma: yaklaşık %%8 küçük, denenmemiş')
    p.add_argument('--isci', type=int, default=2)
    p.add_argument('--tam', action='store_true', help='çatıdan hiçbir şey çıkarma')
    a = p.parse_args()
    os.makedirs(a.isler, exist_ok=True)
    with open(os.path.join(a.kabuk, 'package.json'), encoding='utf8') as f:
        surum = json.load(f)['version']
    imaj(a, paketle(a, surum))
