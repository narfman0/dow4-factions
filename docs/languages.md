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
