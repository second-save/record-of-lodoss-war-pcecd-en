# Record of Lodoss War (PC Engine CD): English translation

Unofficial English fan translation of **Record of Lodoss War** (ロードス島戦記, PC Engine Super CD-ROM², Hudson Soft,
1992): the English text and the tools that build the patch.

![The intro, a talk in Zaxon and a battle, in English](docs/img/gameplay.gif)

| | |
|---|---|
| ![Title screen](docs/img/title.png) | ![Dialogue](docs/img/dialogue.png) |
| ![Town](docs/img/town.png) | ![Camp menu](docs/img/camp.png) |
| ![Battle](docs/img/battle.png) | ![Battle](docs/img/battle2.png) |
| ![Intro cast](docs/img/cast.png) | ![Staff roll](docs/img/staffroll.png) |

**Trailer:** [youtu.be/C-DTMzfc5DY](https://youtu.be/C-DTMzfc5DY)

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository
holds no game data: you need your own dump of the Japanese disc.

**Found a bug?** [Report it](../../issues/new): untranslated text, typos, overflow, crashes.

All the text is in English, but the game has **not been played from start to finish**: the opening, the first
town, shops, the camp menu, the world map, battles and the ending were checked in an emulator, the rest by tools.

The sequel is at [record-of-lodoss-war-ii-pcecd-en](https://github.com/second-save/record-of-lodoss-war-ii-pcecd-en).

## Translation status

| Part | Status |
|---|---|
| Dialogue, narration, place descriptions | English |
| Menus, items, spells, shops, battle and system messages | English |
| Monster and world encyclopedia entries | English, not checked on screen |
| Party names in the side panel (drawn as tiles) | English |
| Intro cast (drawn as sprites) | English |
| Ending staff roll | English, names given name first |
| Copyright screen (a picture) | English |
| Title screen | Already in Latin letters in the original |
| Kanji logo card in the intro | Left as is: it carries "RECORD OF LODOSS WAR" under the kanji |
| Voiced scenes | Japanese voice, no subtitles (the original shows no text there) |

Names follow the official English releases of the franchise (Parn, Deedlit, Etoh, Slayn, Ghim, Woodchuck, Karla,
Kashue, Fahn, Beld, Ashram, Wort, Neese...). Honorifics are dropped. See `docs/translation-guide.md`.

## Known issues

- Battle lines are terse ("Wolf. 5 damage", "Parn. Resisted"): the game builds them from fixed pieces.
- Item, spell and monster names are cut to the width of their windows ("Lt Mace", "Sp.Barrier").
- On the copyright screen the company names are in small letters, and Tokyo Broadcasting System reads "TBS".
- In the intro cast two neighbouring names trade places (the screens cannot hold more sprites than they had).
- Some staff-roll name readings are best guesses.
- The disc holds older copies of some text in an area the game was never seen reading; they are still Japanese.

## Patching

The release zip holds two xdelta patches and a `README.txt` with the steps: Track 2 is the data track and Track 6
is its spare copy, so both are patched. Put the results in place of the original tracks and load the original
`.cue`. A single-`.bin` dump or a CHD won't work.

Base image (BIN/CUE, 6 tracks), the tracks the patches apply to:

| Track | File | Size | SHA-1 |
|---|---|---|---|
| 2 | Record of Lodoss War (Japan) (Track 2).bin | 45,464,160 | 2a2ecfcf2ef66f4ab306fb1520570a6beeda4422 |
| 6 | Record of Lodoss War (Japan) (Track 6).bin | 45,113,712 | 7485a3adbfb0958e27a97d2b043e7d2e6c531e01 |

The other tracks' SHA-1 are in `rom.sha1`. Tested in Mesen 2. Start from a cold boot: savestates made on the
Japanese disc keep the old text.

## What's here

| Path | What it is |
|---|---|
| `script/en.json` | The English text, keyed by a hash of the original string. Translation fixes go here. |
| `docs/translation-guide.md` | Names, terms and style rules. |
| `tools/build.py` | Builds the patched tracks: `extract.py` finds the strings, `insert.py` lays the English out, `kernel.py` patches the text engine (small font, word wrap, name tiles), `credits.py` does the staff roll, the intro cast and the copyright screen. |
| `tools/emu.sh`, `tools/emu.lua` | Headless Mesen 2 harness used for the checks. |
| `tools/release.sh` | Makes the xdelta patches. |

## Building from source

Needs Python 3 (with Pillow for the contact sheets only), `xdelta3` for the release step, and the original disc.

    ORIG="/path/to/folder with the .cue" python3 tools/build.py    # -> build/disc/
    ORIG="/path/to/folder with the .cue" tools/release.sh 1.0      # -> release/

## Credits

- Hacking, translation and testing: Second Save.
- Made with extensive AI assistance (Anthropic's Claude) for reverse engineering, tools, translation and review.
  Corrections are very welcome.

If you enjoy it: [ko-fi.com/second_save](https://ko-fi.com/second_save)

*Record of Lodoss War* belongs to Group SNE, Kadokawa, Hudson Soft (now Konami) and its other rights holders.
This is an unofficial, non-commercial fan work, not affiliated with or endorsed by them. No pre-patched images,
please.

## Licence

Tools and docs: MIT (see LICENSE). The game itself is not included.
