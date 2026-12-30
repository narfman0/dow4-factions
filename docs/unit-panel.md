# The WARGEAR row of the unit panel: more than five places

Written 2026-12-30. Marks: **[game]** seen in a match, **[data]** read in the game's data, **[code]** read in the game's code.

## What the game does

The row is filled from the unit's upgrade slots, in their order, bought or not **[code]**, `UpgradeSlotSection.SetUpgradeSlotsForEntity`:

| Slot type | Places in the row |
|---|---|
| `Single`, `Managed`, `Immutable` | 1 |
| `Loadout`: a squad's leader and what he brings, a commander's weapon | 2 |
| `Double`: two slots of the same tag in one double button | 2 together |
| `AttachBuff`: what a commander gives the squad he joins | 0, no button |

- It stops at **five buttons**. A sixth is left out without a word; its ability works all the same.
- It does not count places. The row is 670 units wide, five times 120 and the gaps. With a leader's slot among five buttons it is six places wide, and the
  last button lies over the lowest stance button.
- No unit of the game's own skirmish has more than five places: 188 units counted, at most 5 **[data]**. Last Stand units have up to eight; that mode fills
  the row by another method, which is not touched.
- Hotkeys exist for ten slots: F G H J K, then the same with Ctrl **[data]**. The slots of a commander who has joined start at the sixth, whatever the squad has.
- The row below belongs to that commander, so it cannot take the overflow.

So the two faults were one: **Tyranid Warriors** have six slots of one place (the sixth was left out), **Termagants** five slots with a leader's among them.

## What the plugin does

`plugin/PanelRow.cs`, for every pack, nothing to set:

- The game makes up to ten buttons. The five is a number inside a compiled method where no hook reaches, so this one byte is changed in memory when the
  game starts, and only when the code around it is what we know. In another build of the game it is left alone and the log says so.
- A row that is wider than five places is drawn smaller as a whole, so that it ends where it always did: six places at 84 % of the size, seven at 72 %. The
  commander's row does the same for itself. Rows of five places or fewer are not touched.
- The buttons are kept in the order of the game's list. The game moves them itself while others come and go, and in a row of six the last two (or more)
  could end up changed over: seen in run `panel6-01`, and the log of `panel6-06` names each time it was put right.
- While a commander is with the squad, the squad's sixth and later slots have no hotkey (they would share Ctrl+F with his first); a click works.

Not chosen: a second line in the panel (the commander's row is there), and moving abilities without a click elsewhere (the button is the only
place that tells the player what the unit has, and an ability with a click can be the sixth too).

## The check

`tools/pack_check.py <pack repo>`, section 9, names every unit with more than five places and lists its slots; more than ten is called a fault. It works from
`units.json` alone, no match needed: `tools/panel_slots.json` holds the slots of the game's units, `tools/panel_places.py` adds and takes away what the pack
does (`abilities` with `give`, `stealth`, `drop`). An ability that comes `by` an upgrade takes no place of its own. A match with `Census=true` writes the
plugin's own count, `debug/panel_<id>.tsv`; `tools/panel_places.py <pack repo> <that file>` compares the two.

For a faction pass: **all commanders have five places already**, and so have many squads (Intercessors, Choppa and Shoota Boyz, Meganobz, Skitarii,
Kastelans, Kataphron Breachers), so one more ability or Stealth makes a row of six there. That is allowed. Beyond seven the pictures get hard to read.

Today, 2026-12-30, over all packs: two kinds of unit, both Tyranid, with six places each: Tyranid Warriors and Termagants.

## Proven

Runs in the main checkout's `out/runs/`, made by `tools/panel_test.sh`; plugin checksum in each `build.txt`. Before and after on one page:
`panel6-06/before-after.png`.

| Run | What | Seen |
|---|---|---|
| `panel6-06` | 1920 x 1080, the Tyranid pack as it is, final code (`c5ed9aff...`) | Warriors and Termagants before and after their upgrades, with the wargear menu open and with a Hive Tyrant in the squad: every picture there and in order, all three stance buttons free |
| `panel6-07` | 2560 x 1440, final code, a trial pack whose Warrior Brood has seven places | the same, and seven buttons in one row |
| `panel6-04` | 3440 x 1440, the build before (`fa0bdee1...`, without the order fix) | the same picture |
| `panel6-05` | the Space Marine panel: a trial Chaos pack, six places in the squad's row and in the commander's (`fa0bdee1...`) | both rows end before the stance buttons |

- Rows of five or fewer (Hormagaunts, Warrior Brood, Hive Tyrant) are drawn at full size as before.
- The check and the plugin count the same for all 54 Tyranid units, with the pack as it is and with the trial one.

## Not proven

- The hotkeys of the sixth place and later (Ctrl+F and on) were not pressed, and the sixth button was not clicked: both sixth abilities in use today are passive.
- The panels for Necron and Adeptus Mechanicus rules were not looked at with six places. The row has the same path and size in their files **[data]**.
- A second person's machine, a release zip, an online match. The change is in the picture only, no order or number of the battle depends on it.
