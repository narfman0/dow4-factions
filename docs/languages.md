# The packs in every language of the game (#149)

Ordered by the owner on 2027-01-01, after a player had asked. Text only, voices stay English. How to correct a translation or add a pack:
[developer guide, "Other languages"](pack-authoring.md#other-languages).

## What there is

- `plugin/Lang.cs`: looks at the game's language before every text and takes the pack's translation of it (`pack/lang/<code>.json`). `plugin/Say.cs` and
  `plugin/lang/`: the plugin's own messages. English goes the old way, untouched.
- 15 packs and the plugin in 12 languages: 6,119 texts a language, made of 3,479 different lines and phrases.
- `tools/lang_check.py` (check, hand out, put in), `tools/lang/<code>.json` (word lists), `tools/lang_test.sh`, `lang_left.py`, `lang_sheet.py` (tests in the game).

## How the texts were made

By machine: one translator per language with the game's own 1,200 names and phrases in front of him, then a second reader who had not written it. The second
reader changed between 57 (French) and 208 lines (German), nearly all of them names. **No native speaker has read any of it.** Names without an
established form in a language are our own choice; the least certain ones are those of the Votann, the Adeptus Custodes and the Dark Eldar.

## Decisions

- **Borrowed texts are translated whole**, not by exchanging words: cases and genders break that.
- **The key is the English text**, so a changed text falls back to English instead of showing an old translation.
- **The mark of an altar on the map is handed to the game as a key**, not as a finished text: every player reads it in his own language, and the
  command is the same for all.
- **Korean uses the official names of 2026** (친취, 코온, 티라니드) instead of the older ones of fans and games (젠취, 코른, 타이라니드). The game itself names none of them.
- **The drawn word over the meter of the Ork-donor packs** (BIOMASS and the like) is a picture and stays English, as the game's own WAAAGH! does.
- **Seven faction names are shorter in the lobby than elsewhere** ("Marines del Caos"), because its closed box cuts long ones off. The checker warns of it.

## The unit panel: words behind the picture (#151)

The panel draws the unit's picture (`cards/cut`) over the end of its name, its role and its lines. It breaks a line at its own right edge, not where the picture
begins. The game's own factions have the same in German and Russian: their lines run under the filmed portrait too, but there the letters still shine through, and through
our pictures they do not (seen with the Warboss, the Castellan Knight and the Skitarii Vanguard).

- **How much room there is:** 140 to 250 pixels of 1920, depending on the unit's outline at that height. `tools/panel_lines.py` computes it from the picture and from the
  letter widths of the game's fonts (`tools/panel_font.json`), without the game. The edge of the last letter under a sword's point or a few hairs does not count.
- **The lines and the role are shorter wording**, in the language files. Of the units' lines the packs take unchanged from the game, those too long got our own wording too.
  Where one wording occurs in several units, all have it. Guard's sixteen texts that were whole sentences are three short points now, in English as well.
- **The name gets smaller instead of covered** (`plugin/PanelName.cs`): the game does that at the panel's edge, for our units it is now done where the picture begins. So the
  units keep their names. Down to 55 % of the usual size; only four names in Japanese and in Russian were still too long and lost a word.
- `tools/lang_check.py` warns of a line "behind the picture". It needs the pictures (`out/cards/cut`) and says so when they are missing.

| Lines behind a picture, all 15 packs, computed | en | de | es | fr | it | ja | ko | pl | pt | ru | tr | zh |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| before (names, roles and lines) | 64 | 292 | 296 | 293 | 242 | 87 | 90 | 400 | 314 | 480 | 352 | 8-9 |
| now | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Seen in the game (2027-01-02, `tools/lang_test.sh panel`): 282 panels, for each of the 15 packs in German, Russian, Polish, Turkish and Japanese the unit with the longest line, the
one with the least room, the longest name and the longest role. The end of every line was read out of the game beside the picture's place: the computed widths are right to
3 pixels, nothing but the edge of a last letter is touched. Five lines at that edge were shortened after it and looked at again, as were two faults of the names (the first panel
of a battle, a name in two lines). Not seen in the game: the other seven languages, which are computed only; no native speaker has read the shorter lines either.

**English (#152).** #151 had left 62 lines there. Two of those were measured with the game's words in place of the pack's (the meter's name, a unit's); three roles the game
itself gives (`Anti-Armour Infantry`) and one of our own were at the edge as well. All are shorter now: 0 lines, names and roles behind a picture in English, computed for the 15 packs.

| Was | Is | | Was | Is |
|---|---|---|---|---|
| Good / Excels versus all targets | Good / Excels versus all foes | | Can jump over obstacles | Jumps over obstacles |
| Good versus heavy armour | Breaks heavy armour | | Cannot engage in melee | Cannot fight in melee |
| Excels versus heavy armour | Destroys heavy armour | | Cannot fire while moving | Must stop to fire |
| Effective at short range | Effective up close | | Can supercharge weapon | Can supercharge gun |
| Anti-Armour Infantry (role) | Anti-Tank Infantry | | Free at maximum Biomass | Free at full Biomass |

- The rest are lines of single units (`git log -p pack/names.json`, 2027-01-02). In a pack that needed the shorter wording all its units have it; packs that did not need it keep the
  game's. Texts of upgrades and abilities are as they were, they have no picture beside them.
- **The translations are the same to the letter:** the English text is their key, so they were moved to the new one (15,480 texts in 12 languages compared, none differs).
- A line the pack took from the game unchanged is now an entry of its own in `names.json`, `unit_<pack>_..._description`.
- `tools/lang_check.py` looks at English too (`en-GB`), and `tools/package_pack.py` says when a line is covered, in any language.
- **Seen in the game** (2027-01-02, one run, `tools/lang_test.sh panel` with `LANGS=en-GB`): 71 panels of the 15 packs, among them in each pack the tightest unit for every new line.
  Every line read as in the files, no word covered; at most one column of pixels of a last letter is. The computed widths were right to 2 pixels.

## Seen in the game (2027-01-02)

| What | Result |
|---|---|
| Battle with Eldar, Tyranids and T'au (one pack per donor) in de, ja, ko, ru, tr, zh-CN, zh-TW | about 25,000 texts per pack and language read back out of the game: none in English, none about the donor. Panels and tooltips photographed: every letter drawn |
| Lobby with 14 packs (without the Tyranids) in all 12 languages | 16,550 texts each: all as in the files. Faction names and the open list photographed |
| English with the old and the new plugin | the same for every key of the three packs, also after seven other languages and back |
| Lobby codes with and without `pack/lang/`, in German and in Japanese (four packs, offline) | the same |
| Language changed through the game's setting during a battle | the texts follow |

- French and Polish were seen in a battle with the T'au on the commit that was handed over (`f23fb86`).
- **Not seen in a battle:** Spanish, Italian and Brazilian Portuguese. They were seen in the lobby.
- **Not seen:** a real online match between two languages; the Army Painter's own screen; most of the long descriptions (read back as text, not looked at).
- **The game keeps some labels through a change of language:** the production buttons of a running battle and the faction boxes of an open lobby, for its
  own factions too. They are right in the next battle or lobby. The tests renew them for their pictures; the plugin does not for players.
