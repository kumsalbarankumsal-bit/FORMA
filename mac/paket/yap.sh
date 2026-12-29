#!/bin/bash
# FORMA · tek komutla Apple Silicon DMG: site derlenir, uygulamanın içine konur, imzalanır, DMG olur, baştan açılıp denetlenir. Mac gerekmez.
# Kullanım: mac/paket/yap.sh <kaynak kopya> <çıktı klasörü>
# İsteğe bağlı ortam: FORMA_ARAC araçların klasörü; DERLE derlemeyi saran komut (kilit); DERLEME=0 hazır dist/ kullanılır; SIKISTIR=lzma daha küçük (Mac'te denenmedi); ISCI sıkıştırma işçisi
set -euo pipefail
B=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); K=$(cd "$1" && pwd); mkdir -p "$2"; C=$(cd "$2" && pwd)
A=${FORMA_ARAC:-$HOME/.cache/forma-paket}; G=$C/.isler; mkdir -p "$G"; bas=$SECONDS
V=$(python3 "$B/surum.py" "$K") || { [ "${SURUM_SERBEST:-0}" = 1 ] || exit 1; }
bash "$B/arac.sh" "$A"
if [ "${DERLEME:-1}" = 1 ]; then echo "site derleniyor"; (cd "$K" && ${DERLE:-} npm run build > "$G/derleme.log" 2>&1) || { tail -30 "$G/derleme.log"; exit 1; }; grep -E "built in" "$G/derleme.log" || true; fi
# derlenmiş site kabuğun yanına (mac/site): hem paket buradan alır hem "electron mac" ile elde denenir
python3 -I - "$K/dist" "$K/mac/site" <<'P'
import os, shutil, sys
a, b = sys.argv[1:]
assert os.path.isfile(a + '/index.html'), 'dist/ yok: önce derle'
if os.path.isdir(b): shutil.rmtree(b)
def bagla(x, y):
    try: os.link(x, y)
    except OSError: shutil.copyfile(x, y)
shutil.copytree(a, b, copy_function=bagla)
P
D=$C/FORMA-$V-Apple-Silicon.dmg; EK=(); [ "${TAM:-0}" = 1 ] && EK+=(--tam)
nice -n 5 "$A/vn/bin/python" -I "$B/paket.py" --zip "$A/electron-v45.8.2-darwin-arm64.zip" --kabuk "$K/mac" --site "$K/mac/site" --rcodesign "$A/rcodesign" --isler "$G/paket" --cikti "$D" --sikistir "${SIKISTIR:-bz2}" --isci "${ISCI:-2}" "${EK[@]}"
(cd "$C" && sha256sum "$(basename "$D")" > "$(basename "$D").sha256" && cat "$(basename "$D").sha256")
echo "denetleniyor"
nice -n 5 "$A/vn/bin/python" -I "$B/denetle.py" "$D" "$G/denet" --kabuk "$K/mac" --site "$K/dist" | tee "$C/denetim.txt"
test "${PIPESTATUS[0]}" = 0
echo "HAZIR $D ($((SECONDS - bas)) sn)"
