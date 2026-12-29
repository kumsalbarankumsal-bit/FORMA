#!/bin/bash
# Paketleme araçlarını bir kez indirir ve özetini denetler. Kullanım: mac/paket/arac.sh <araç klasörü>
# Gelenler: Electron (darwin-arm64), rcodesign (ad-hoc imza), Python ortamı (pillow, ds_store, mac_alias). 7z ve fsck.hfsplus sistemden beklenir.
set -euo pipefail
A=$1; mkdir -p "$A"; cd "$A"
EL=45.8.2; EL_OZET=4b70082b29acbb746d1a0d4f20290ca7f988f2c07a29a2082b2b3b88bac79b1e
RC=0.29.0; RC_OZET=dbe85cedd8ee4217b64e9a0e4c2aef92ab8bcaaa41f20bde99781ff02e600002
al() { # adres, dosya, sha256
  if [ ! -f "$2" ] || ! echo "$3  $2" | sha256sum -c --quiet - 2>/dev/null; then echo "iniyor: $2"; curl -fsSL --retry 4 -o "$2.yarim" "$1"; echo "$3  $2.yarim" | sha256sum -c --quiet -; mv "$2.yarim" "$2"; fi
}
al "https://github.com/electron/electron/releases/download/v$EL/electron-v$EL-darwin-arm64.zip" "electron-v$EL-darwin-arm64.zip" $EL_OZET
if [ ! -x rcodesign ]; then
  B=apple-codesign-$RC-x86_64-unknown-linux-musl
  al "https://github.com/indygreg/apple-platform-rs/releases/download/apple-codesign%2F$RC/$B.tar.gz" "$B.tar.gz" $RC_OZET
  tar xzf "$B.tar.gz" "$B/rcodesign" && cp "$B/rcodesign" rcodesign && chmod +x rcodesign
fi
if ! vn/bin/python -c 'import PIL, ds_store, mac_alias' 2>/dev/null; then
  if command -v uv >/dev/null; then uv venv -q --clear vn && uv pip install -q --python vn/bin/python pillow ds_store mac_alias
  else python3 -m venv vn && vn/bin/python -m pip install -q pillow ds_store mac_alias; fi
fi
for k in 7z fsck.hfsplus; do command -v $k >/dev/null || { echo "eksik: $k (Ubuntu: apt-get install p7zip-full hfsprogs)"; exit 1; }; done
echo "araçlar hazır: $A (Electron $EL, rcodesign $RC)"
