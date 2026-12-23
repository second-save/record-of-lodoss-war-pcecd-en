#!/bin/sh
# tools/release.sh VERSION: xdelta patches for the two data tracks + PATCHING.txt -> release/*.zip (run tools/build.py first)
set -eu
cd "$(dirname "$0")/.."
N='Record of Lodoss War (Japan)'; ORIG="${ORIG:-../$N/$N}"; V="$1"; OUT="release/Record_of_Lodoss_War_PCECD_EN_v$V"
rm -rf "$OUT" "$OUT.zip"; mkdir -p "$OUT"
for t in 2 6; do
  xdelta3 -e -9 -f -B "$(stat -f %z "$ORIG/$N (Track $t).bin")" -s "$ORIG/$N (Track $t).bin" "build/disc/$N (Track $t).bin" "$OUT/track$t.xdelta"
done
{ cat docs/PATCHING.txt; echo; echo "Patched tracks (SHA-1):"; (cd build/disc && shasum "$N (Track 2).bin" "$N (Track 6).bin"); } > "$OUT/README.txt"
(cd release && zip -q -r "$(basename "$OUT").zip" "$(basename "$OUT")") && ls -la "$OUT" "$OUT.zip"
