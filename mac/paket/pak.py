"""Electron'un resources.pak dosyasını küçültür: geliştirici araçlarının (DevTools) ekranları boşaltılır.
Uygulama bu araçları hiç açmaz (main.js: devTools kapalı). Kimlikler yerinde kalır, yalnız içerik boşalır: aranan kaynak "yok" değil "boş" döner.
Biçim: Chromium DataPack 5 (başlık, kimlik + konum tablosu, takma ad tablosu, içerik)."""
import struct, sys


def oku(yol):
    with open(yol, 'rb') as f:
        d = f.read()
    surum, kod, say, takma = struct.unpack('<IB3xHH', d[:12])
    if surum != 5:
        raise ValueError(f'tanınmayan pak sürümü {surum}')
    o = 12
    yer = [struct.unpack('<HI', d[o + 6 * i:o + 6 * i + 6]) for i in range(say + 1)]
    o += 6 * (say + 1)
    ad = d[o:o + 4 * takma]
    return kod, [(k, d[a:b]) for (k, a), (_, b) in zip(yer, yer[1:])], ad, yer[-1][0]


def yaz(yol, kod, kayit, ad, son):
    o = 12 + 6 * (len(kayit) + 1) + len(ad)
    bas, govde = [struct.pack('<IB3xHH', 5, kod, len(kayit), len(ad) // 4)], []
    for k, v in kayit:
        bas.append(struct.pack('<HI', k, o))
        govde.append(v)
        o += len(v)
    bas.append(struct.pack('<HI', son, o))
    with open(yol, 'wb') as f:
        f.write(b''.join(bas) + ad + b''.join(govde))


def devtools_araligi(kayit):
    """DevTools kaynakları tek ve kesintisiz bir kimlik aralığıdır: yarısından çoğu brotli olan, 500'den uzun tek öbek"""
    obek = []
    for i, (k, v) in enumerate(kayit):
        if obek and k - kayit[obek[-1][-1]][0] <= 3:
            obek[-1].append(i)
        else:
            obek.append([i])
    aday = [g for g in obek if len(g) > 500 and sum(kayit[i][1][:2] == b'\x1e\x9b' for i in g) > len(g) * .8]
    if len(aday) != 1:
        raise ValueError(f'DevTools öbeği seçilemedi ({len(aday)} aday)')
    return aday[0]


def kucult(yol):
    kod, kayit, ad, son = oku(yol)
    g = set(devtools_araligi(kayit))
    once = sum(len(v) for _, v in kayit)
    yeni = [(k, b'' if i in g else v) for i, (k, v) in enumerate(kayit)]
    yaz(yol, kod, yeni, ad, son)
    # geri okuyup karşılaştır: boşaltılanlar dışında tek bayt değişmemeli
    kod2, kayit2, ad2, son2 = oku(yol)
    assert (kod2, ad2, son2) == (kod, ad, son) and kayit2 == yeni
    return len(g), once - sum(len(v) for _, v in yeni)


if __name__ == '__main__':
    print(*kucult(sys.argv[1]))
