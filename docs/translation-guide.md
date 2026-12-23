# Translation guide (Record of Lodoss War, PC Engine CD)

## Names (official English spellings)
Characters: パーン Parn · ディードリット Deedlit (ディード Deed) · エト Etoh · スレイン Slayn · ギム Ghim · ウッドチャック Woodchuck (ウッド Wood) ·
カーラ Karla · ベルド Beld · ファーン Fahn · カシュー Kashue · アシュラム Ashram · ウォート Wort · ニース Neese · レイリア Leylia · フィアンナ Fianna ·
シーリス Shiris · オルソン Orson · セシル Cecil · シャダム Shadam · ジェスター Jester · エレーナ Elena · バグナード Wagnard · モート Moat · テシウス Tessius ·
ラスター Raster · アモスン Amosun · ジェナート Genart · スレイン・スターシーカー Slayn Starseeker · リアラ Liala · ナルディア Naldia · アズモ Azmo · ブラムド Bramd ·
シューティングスター Shooting Star · ナース Narse · エイブラ Abram · マイセン Mycen
Places: ロードス Lodoss · アラニア Alania · カノン Kanon · ヴァリス Valis · フレイム Flaim · モス Moss · マーモ Marmo · ライデン Raiden · ザクソン Zaxon ·
ターバ Tarba · アラン Allan · ノービス Norvis · ロイド Roid · ブレード Blade · ルード Rood · ペルセイ Persei · アダン Adan · ヒルト Hilt · ダークタウン Dark Town ·
ハイランド Highland · 帰らずの森 Forest of No Return · 風と炎の砂漠 Desert of Wind and Flame · 白竜山脈 White Dragon Mountains · 火竜山 Fire Dragon Mountain ·
ルノアナ湖 Lake Runoana · 静寂の湖 Lake of Silence · 渇きの川 River of Thirst · 暗黒の島 Dark Island · 氷竜 Ice Dragon · 賢者の学院 Academy of Sages ·
風の部族 Wind Tribe · 炎の部族 Flame Tribe · 石の王国 Kingdom of Stone · 鏡の森 Mirror Forest · 最も深き迷宮 Deepest Labyrinth
Gods: ファリス Pharis · マーファ Marfa · マイリー Myrii · ラーダ Rada · チャ・ザ Cha Za · ファラリス Phalaris · カーディス Kardis
Terms: 灰色の魔女 Grey Witch · 英雄戦争 War of Heroes · 聖騎士 Holy Knight · 暗黒皇帝 Dark Emperor · 傭兵王 Mercenary King · 六英雄 Six Heroes ·
支配の王錫 Scepter of Domination · 魂の水晶球 Soul Crystal Ball · 真実の鏡 Mirror of Truth · 知識の額冠 Circlet of Knowledge · 生命の杖 Staff of Life ·
古代王国 ancient kingdom (Kastuul カストゥール) · 古代語魔法 ancient magic / sorcery · 精霊魔法 spirit magic · 神聖魔法 holy magic · 暗黒魔法 dark magic ·
竜牙兵 Dragon Tooth Warrior · 一行 the party · 冒険者 adventurer · 村長 village chief · 妖魔 demi-human / monster · 上位古代語 High Ancient
Stats stay as in the game: LP, MP, GP, EP, レベル Lv / Level.
Monster, spell and item names in katakana are English loanwords from Sword World: write the English word (スリープクラウド Sleep Cloud,
ファイアボルト Fire Bolt, キュアインジャリー Cure Injury, バスタードソード Bastard Sword, ワーウルフ Werewolf, ウィル・オー・ウィスプ Will-o'-Wisp).

## Style
- Natural, concise English fantasy prose. No honorifics (-san, -sama, -dono: drop them; 陛下 = "His Majesty"/"Your Majesty").
- Speaker lines `パーン「…」` become `Parn: "..."`. 『…』 becomes "...".
- ASCII only. Allowed punctuation: `. , ! ? ' " : ; - ( ) / & % * + =`. Never use `# $ @ \ ^ _ [ ] { } | ~ < >` except inside the tags below
  (a leading `#` on an item name is a game marker: keep it). `…` becomes `...`, full-width digits/letters become ASCII.

## Tags (copy them exactly, in the same order)
`\n` line break · `<p>` new page (wait for a button, then clear) · `<w>` wait · `<c>` clear · `<n>` normal colour · `<h>` highlight colour · `<xx>` other control byte.
- Text is re-wrapped automatically at 28 characters per line, 3 lines per window. Keep a `\n` only where the Japanese break separates things
  (a title line and its body, list entries, a speaker change). Drop breaks that only wrap a sentence, and drop full-width padding spaces.
- A string that starts with a particle (の, は, が, を, に, と, で...) or `<n>` is a fragment printed right after a name or a number:
  write it so it reads well after that name/number, starting with a space if English needs one (`の毒が消えた` -> ` is no longer poisoned`).
- A string that ends with a tag or mid-sentence is followed by a name/number: keep the same join point.

## Length
Each entry has `max`: the number of characters available. `hard: true` means the English MUST be at most `max` characters
(tags count 1, `<p>` counts 2); abbreviate if needed. Without `hard`, `max` is a target: stay near it, shorter is better.
`hw: true` entries are 8x8 list labels (item, spell, place names): at most `max` characters, no line breaks.
If an entry is clearly not text (random kanji, binary garbage), translate it as `null`.

## Consistency rules (second pass)

These settle the points where translators diverged. They override anything above.

- **The game wraps words by itself.** Never use `\n` just to wrap a sentence; keep `\n` only where the Japanese starts a new sentence, speaker or list line on purpose.
- **Battle and system fragments** that follow a name printed by the game (`は…`, `が…`, `の…`, `を…`): past tense, start with a space, no final period: ` attacked`, ` bit`, ` cast a spell`, ` was defeated`, ` took <h>12<n> damage`. Possessive fragments start with `'s `.
- **Place announcements** (`ザクソンです`): the bare name with a period: `Zaxon.` Never `It's Zaxon.`
- **Speaker labels**: `Name: "..."`. Generic speakers: Man, Woman, Old Man, Old Woman, Boy, Girl, Youth, Soldier, Knight, Guard, Merchant, Traveler, Craftsman, Hunter, Fisherman, Mercenary, Priest, Mage, Villager, Barkeep (マスター), Innkeeper (宿屋), Elder (村長/長老).
- **Names**: Kadomos (カドモス), Marney (マーニー), Naba (ナバ), Terrin (テラリン), Lydia (リディア), Ares (アレス), Riala (リアラ), Dragon Breath / Dragon Scale / Dragon Wing (towns), Shadow City, Dark Town, Shining Tree, Blade, Rood, Roid, Adan, Tower of Flame, Forest of No Return, Alecrast.
- **Terms**: Demon War (魔神戦争), demon (魔神), Gem of Kast (カストの輝石), tournament (武闘大会), Mercenaries of Dawn (暁の傭兵団), shaman (精霊使い), Dragon Tooth Warrior (竜牙兵), Rune Staff, Rapier of Frau, ancient kingdom of Kastuul, holy magic / spirit magic / ancient magic / dark magic, Lv, LP, MP, GP, EP.
- **Lists and descriptions agree**: an item, spell or monster named in a sentence uses the same English name as its list entry written in full (`Bastard Sword`, not the abbreviated list form).
- **Characters**: only letters, digits, space and `. , ! ? ' " - : ( ) +`. No `;`, `*`, `=`, `#`, `/`, `&`, `%` in full-width strings (half-width list strings may keep a leading `#`).
