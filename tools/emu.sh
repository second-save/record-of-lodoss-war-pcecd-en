#!/bin/sh
# tools/emu.sh CUE OUTDIR   (env: see tools/emu.lua). Headless Mesen; backup RAM cleared unless EMU_KEEP_SAV=1.
OUT="$(mkdir -p "$2" && cd "$2" && pwd)"
[ -n "$EMU_KEEP_SAV" ] || rm -f "$HOME/Library/Application Support/Mesen2/Saves/$(basename "$1" .cue).sav"
EMU_OUT="$OUT" /Applications/Mesen.app/Contents/MacOS/Mesen --testRunner --timeout="${EMU_TIMEOUT:-600}" "$1" "$(dirname "$0")/emu.lua" >"$OUT/log.txt" 2>&1
