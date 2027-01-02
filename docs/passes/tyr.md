# Tyranids: ability icons

**Built 2026-12-30, approved the same day.** Pack `tyr`, Ork rules. The abilities themselves were done before
([abilities-plan.md](../abilities-plan.md)), so were the icons of upgrades, research, stratagems and buildings
([icons-plan.md](../icons-plan.md)). This page is only about the pictures on the ability buttons.

**Since 0.7.0** the roster is another one: Gargoyles and Harpy are gone, and Trygon, Biovore and Norn are now Ravener Alpha, Barbed Strangler Carnifex and
Tyrant Guard. The tables below use the names of that day.

## Summary

- **All 28 abilities have a picture of the pack's own**, 15 on units and 13 on commanders; so have the upgrades that bring them. Before, none had.
- **17 pictures drawn:** 15 shared signs, 14 of them named in the other packs' proposals and one new, and 2 sculpts of the Tyranids' own.
  Synaptic Web takes a picture the pack had already.
- Nothing stays stock, so there is no `keep` list.
- What was seen in a match, and two things found on the way: "Seen in the game" below.

## Decision

| # | Question | Recommendation |
|---|---|---|
| 1 | Shall the ability icons of all packs be drawn like the samples: one shared set of light signs on a dark disc, with a rim that glows in the pack's colour, and a few sculpts on the same disc? This is decision 5 of the [Dark Eldar](dke.md). | **Yes.** The signs are readable at the size of the button, and cannot be mixed up with research (square, worn) or upgrades (no ground). **Answer 2026-12-30: yes, for all packs.** |

## What the buttons showed before

`tools/icon_check.py` then said: 14 ability pictures on upgrades and 14 on abilities, 19 different ones, everything else the pack's own.
It followed the Orks' tables and did not know which abilities the pack has swapped. What a match really asked for (run `abi-17-player`, all
units and commanders with their panels open) is 24 pictures:

- **15 times a unit card stands in**, for example a Trygon on the Carnifex's charge and a Gargoyle on the Hormagaunts' leap.
- **9 stock pictures:** four Space Marine, two Ork, two Necron, one Mechanicus.

## Which ability takes which sign

"Its upgrade" is the one that brings the ability, as the wargear menu shows it; it gets the same picture. "-" means the ability is there from the start, or comes with an
upgrade that has its own picture already (Brood Leader, Twin Devourers, Scything Talon).

### Units

| Unit | Ability | Before: button | Before: its upgrade | Picture |
|---|---|---|---|---|
| Termagants | Restless Brood | Space Marine | - | `abi_regrow` |
| | Spore Sac | Ork | - | `abi_grenade` |
| Hormagaunts | Leaping Assault | Gargoyle card | - | `abi_leap` |
| Rippers | Knit Flesh | Ork | - | `abi_repair` |
| Genestealers | Tearing Frenzy | Trygon card | - | `abi_frenzy` |
| Tyranid Warrior Brood, Tyranid Warriors, Neurothrope | Synaptic Web | Mechanicus | - | `synapse`, there already |
| Gargoyles | Swooping Dive | Gargoyle card | - | `abi_leap` |
| Raveners | Burrow | Necron | Ravener card | `abi_blink` |
| Zoanthropes | Mind Lance | Space Marine | Zoanthrope card | own: `mind_lance` |
| Carnifex and Norn | Battering Charge | Trygon card | - | `abi_charge` |
| Harpy | Shrill Cry | Space Marine | - | `abi_weaken` |
| Biovore | Birth Spore Mines | Swarmlord card | - | `abi_summon` |
| Lictor | Scent Trail | Space Marine | Ork | `abi_rally` |
| Trygon | Static Discharge | Necron | Trygon card | `abi_shock` (new) |
| | Undermining Charge | Trygon card | - | `abi_charge` |

### Commanders

| Commander | Ability | Before: button | Before: its upgrade | Picture |
|---|---|---|---|---|
| Hive Tyrant | Hive Will | Space Marine | Hive Tyrant card | `abi_rally` |
| | Mind Shriek | Space Marine | Hive Tyrant card | `abi_weaken` |
| | Living Hail | Hive Tyrant card | - | `abi_volley` |
| | Scything Sweep | Hive Tyrant card | the same | `abi_sweep` |
| Broodlord | Unseen Approach | Necron | Swarmlord card | `abi_blink` |
| | Brood Fury | Broodlord card | the same | `abi_rally` |
| | Crushing Grip | Broodlord card | the same | `abi_strike` |
| | Whirling Claws | Broodlord card | - | `abi_sweep` |
| Swarmlord | Rising Frenzy | Broodlord card | the same | `abi_rally` |
| | Birth Spore Mines | Swarmlord card | the same | `abi_summon` |
| | Devour | Swarmlord card | the same | `abi_devour` |
| | Numbing Roar | Swarmlord card | the same | `abi_weaken` |
| Neurothrope | Mind Storm | Space Marine | Zoanthrope card | own: `mind_storm` |

The commanders' lasting bonuses (Living Shield, Run Them Down, Brood Bond, Hardened Broods and so on) have their pictures already.

### Buildings

The game's tables give two buildings an ability with a picture: the Synapse Spire (its boost while *Unleash the Hive Mind* runs) and the Ripper
Burrow (its Spore Mines). Neither has a button: both were selected in the test match and
their panels show none. They have `abi_rally` and `abi_summon`, as in the Dark Eldar and Daemons proposals, so that nothing stock is left.

## The pictures

| Sign | Shows | Here on |
|---|---|---|
| `abi_leap` | arc with landing mark | Leaping Assault, Swooping Dive |
| `abi_rally` | raised blade with rays | Hive Will, Scent Trail, Brood Fury, Rising Frenzy, the Synapse Spire |
| `abi_charge` | wedge breaking a line | Battering Charge, Undermining Charge |
| `abi_blink` | figure, faded and solid | Burrow, Unseen Approach |
| `abi_weaken` | broken blade in a ring | Shrill Cry, Mind Shriek, Numbing Roar |
| `abi_summon` | figure stepping out of a gate | Birth Spore Mines (Biovore, Swarmlord), the Ripper Burrow |
| `abi_sweep` | blade in a circle | Scything Sweep, Whirling Claws |
| `abi_strike` | blade through a plate | Crushing Grip |
| `abi_frenzy` | three quick strokes | Tearing Frenzy |
| `abi_volley` | fan of shots | Living Hail |
| `abi_devour` | jaws around a drop | Devour |
| `abi_regrow` | figure rising out of a broken shell | Restless Brood |
| `abi_grenade` | grenade | Spore Sac |
| `abi_repair` | the research sign's tool | Knit Flesh |
| **`abi_shock`** (new) | lightning striking outwards in a ring | Static Discharge |

`abi_shock` fits every burst around the unit that stops vehicles. The Guard, Eldar, Inquisition and Thousand Sons proposals share one sculpt for
that (the Guard's *Psychic Storm*); they could take the sign instead.

2 own sculpts:

- **Mind Lance**: a zoanthrope's swollen head from the side, a beam leaving its brow.
- **Mind Storm:** the same head from the front, lightning on all sides.

**Colours:** sign in bone, rim in the light violet of the pack's trim light, sculpts in the pack's purple, bone and green glow as on the upgrades.

## Seen in the game

Runs `abicons-02` and `abicons-03` on `ai`: a human slot, every unit spawned, the upgrades bought by order, each panel photographed, the wargear
menus of the three commanders who have one opened. All panels on one page: `out/runs/abicons-03/panels.png`.

- Every ability button shows its new picture, and so does every upgrade that brings an ability. No stock ability picture and no unit card
  was asked for; `tools/icon_check.py --census` on both runs: 0 open, no fault. [seen]
- `abicons-03` ran the plugin built from the commit "Ability icons: 15 shared signs on a disc ..." on top of `48044e2` (DLL sha256 `616cc173...`)
  and the pack as pushed; after it only documents changed. `abicons-02` was the same without the last transport fix (`5f231a84...`).
- The orders of the test and the script for the page: `out/passes/tyr-abilities/panels-run.py` and `panels-page.py`, a start for the next pack.
- An earlier run, `abicons-01`, was started without the pack's models by mistake. It shows the icons beside Orks and proves nothing more.

Found on the way, both older than the pictures:

- **The Tyranid Warriors have no button for Synaptic Web.** The ability runs (the game lists it as executing), but it sits in their sixth place, and the panel
  shows five. The Tyranid Warrior Brood and the Neurothrope show it.
- **The Termagants' sixth picture (Restless Brood) lies over a stance button**, the lowest of the three at the right edge, once the squad has
  its leader and the Spore Sac. Seen in `abi-17-player` already.

Both fixed for all packs on 2026-12-30, with pictures at 1920 x 1080 and 2560 x 1440: [unit-panel.md](../unit-panel.md).

Not proven: with a release zip.

## The Norn Emissary (for 0.8.0, task #88)

A new unit, `unit_tyr_norn_emissary`, model `norn_emissary`. The key `norn` stays the Tyrant Guard, which the Carnifex' melee upgrade brings.

- **Shape:** Kaitech's sculpt "Space Alien Big N", mesh and baked textures of `norn.glb` only (33,965 triangles; pictures 2048 since 0.9.0, 1024 in 0.8.0). Its own skeleton, weights and
  17 clips are never read. `tools/dow2_sculpt.py` works out new weights from the shape (14 closed pieces: limbs, hips and tail along a chain of bones, the rest on one bone each) and puts it on
  Retribution's Swarmlord skeleton with the bone swords' joints; the clips are the Swarmlord's (`melee_blade`), turned into no other pose, only moved with
  the joints. Tyrant Guard, Carnifex and Hive Tyrant lack joints for four arms and a tail. Its flesh and shell take the pack's colours, the claws stay red.
- **Size and gait:** 8.0 m; the run clip's planted foot makes 3.68 m/s at that size, the unit walks 4.7 m/s, so the clip runs at 1.27 times.
- **Numbers:** sold by the Hive Cyst for 750 requisition and 90 power, 40 s, 15 population, 104 requisition a minute. Donor: the melee Deff Dread;
  14,400 health, armour 7, damage 1.6 times, speed 0.85 times, class Monster, no gun.
- **Ability:** Singular Purpose, the squig's bite: 12 m, every 40 s, kills a member and heals it. Not the Battering Charge of the Carnifex.
- **Computer player:** list `emissary` in `pack/ai.json`, mostly in the late army "beasts".
- **Strength** (simulator, 300 fights per opponent and tier): +2.7 % with it, +2.5 % without, chance 1.0. Build orders won: hard 45 %, medium 52 %,
  insane 52 %, with an error of 1 (the page in docs/ai says 48, 54, 54 for the order without it). For the same money two Carnifexes beat it, two Barbed Stranglers do not.

The owner has seen the film and keeps unit and sculpt as they are (2026-12-31).

**He ships from 0.8.0 on,** the owner's decision (`"ship": true` in `tools/dow2.json`), credited to Kaitech as the maker; README and CREDITS name him. Mesh and textures are in the zip only,
not in a repository or the public viewer. Without that key `tools/package_pack.py` builds the Tyranid zip without him:

| | without `ship` | with `"ship": true` (now) |
|---|---|---|
| model, textures, card, cut-out, his voice set | left out | in |
| button at the Hive Cyst, lists of the computer player | none | as in `pack/` |
| the unit's id, numbers, ability and name | stay known, sold nowhere; looks and sounds like the Tyrant Guard | the Norn Emissary |

The id stays because a saved game with an id that the pack does not know cannot be loaded at all ([saved-games.md](../saved-games.md)).
Text of README and CREDITS about a sculpt that is held back can stand there as `<!-- with <model>: ... -->`: the packer shows it or takes it out. Open: his picture in the README's gallery.
A player who makes the art again from Retribution has no sculpt: the finished model of the download stays.

Seen in the game (2026-12-31, plugin `b71e50c9...`, runs under `out/runs/`):

- Bought at the Hive Cyst, 750 and 90 taken; card, panel, tooltip; walked, fought, used the ability (+799 health), died and lay there: `norn08-3`, `norn08-film`.
- A computer player on hard, given 700 and 90 every 30 s, bought one after 2 min 20 s and used the ability three times: `norn08-ai`, won, 0 plugin faults.
- From a trial zip: the 0.6.0 save with the historical Norn loads, that one is the Tyrant Guard; a Norn Emissary put beside it is saved and loaded too: `norn08-load`.
- Both zips (`tools/package_pack.py`, 0.7.0 numbers, plugin `7eb1f476...`), checked file by file: none of the 218 withdrawn files, no STL, no GLB. Without him 890 files, none
  of them his; `ai.json`, README and CREDITS equal those from before he existed. With him 930 files.
- The zip without him, a match of computer players (`norn08-without`): won, no error line, none bought.
- A save made with him (two on the field, a third being made at the Hive Cyst; zip with him, `norn08-save`), loaded into the zip without him (`norn08-without-load`): it loads and
  plays on. All three are there with their name, 14,400 health and ability, and look like Tyrant Guards; the third is finished. The Hive Cyst's menu has no button
  for him. Saved and loaded once more there. On the
  commit after the rebase (plugin `0bea27c1...`, `norn08-without-load2`) a loaded one used Singular Purpose: done, 40 s of cooldown. 0 error lines in all of these.

Seen on the way: in such a loaded battle the Hive Cyst of the save would still take an order for him (the test gave one, without the menu); a player has no button for it.

Not proven: a computer player buying it without gifts, the other colour schemes, paired kills by eye. Like every walker of the Orks it ends with the donor's explosion.

## Tyrant Guard and Warriors with talons, Carnifex with claws (for 0.9.0, task #85)

**State on 2027-01-01:** built, tested and on `main` for 0.9.0, no release. Agreed on 2026-12-31; names, red talons, the Guard's size, the claws (old saves included) and both abilities approved by the owner on 2027-01-01 ("Yes to all"). All three are other builds of Retribution
creatures the pack has already; models come from the local conversion (`tools/dow2.json`) and are in the zip.

| | What it is | Where, price | Numbers against its donor | Ability |
|---|---|---|---|---|
| **Tyrant Guard**, 3 (up to 6) | slow melee wall, 3.0 m each | Hive Cyst, 400 + 40, 25 s | Meganobz: health x1.5, armour +1, speed x0.8, damage x0.55, armour piercing -2, no gun | **Guardian Organism:** Tyranids within 20 m take 25 % less damage for 10 s, every 45 s |
| **Tyranid Warriors (Talons)**, 4 (up to 7) | fast melee, four scythes, no gun; `rare` armour, blood-red talons | Spawning Pool, 360 + 40, 20 s | Meganobz: one more man, health x0.5, armour -2, speed x1.25, damage x0.6, armour piercing -1, no gun | **Adrenal Surge:** 40 % faster, 20 % more damage for 8 s, every 40 s; and the Synaptic Web of the other Warriors |
| **Carnifex, Crushing Claws** | the Carnifex himself, gun gone; upgrade "Crushing Claws" in place of "Call a Tyrant Guard" | his upgrade, 90 (was 180), normal time (was x1.5) | melee Deff Dread: health x1.3 (was 1.6), damage x1.4 (was 1.3), speed x1.05 | Battering Charge, as before |

- **The double price is gone** because it paid for another creature with a quarter more health. Now he has the health of every Carnifex (x1.3).
- **Ids:** `unit_tyr_tyrant_guard`, `unit_tyr_warrior_talons` are new. The clawed Carnifex keeps `unit_tyr_deffdread_melee`, so a Tyrant Guard in a save of 0.8.0 is a Carnifex with claws after loading.
  Model key `norn` stays the Tyrant Guard (scale 1.2 -> 0.8); new keys `warrior_talons` and `carnifex_claws`.
- `"cast"` in `tools/dow2.json`: a clip for an ability (here the Guard ducks behind its shell) is converted too.

**Balance** (`dow4-balance`, `battle.py pack tyr`, chance about +-1): whole faction +4 before, +4 after (late armies +8 -> +6). Armies of nothing but one squad, late, against the four stock factions, % stronger for the same money:

| Squad | % |
|---|---|
| Carnifex / with claws and the price of them | +66 / +57 (the Tyrant Guard he became before: +51) |
| Tyranid Warriors with guns (Spawning Pool) | +31 |
| **Tyrant Guard** | +18 |
| Genestealers | +5 |
| **Warriors with talons** | -3 |

So neither replaces the Carnifex or the Genestealers. The abilities are not in these figures.

**Seen in matches** (script `tools/tyr_squads_test.sh`; last run `tyrnew-3`, plugin `c34bf99e...` built from `c5838d5`; nothing in `plugin/` was changed for these; the deaths were repaired after them):

- Player (`tyrnew-1`, `tyrnew-2`, `tyrnew-3`): both squads in their building's menu with card and tooltip, bought by order at the price above, came out, grew to 6 and 7 at veteran level 3 and 6, used their ability (damage taken by Guard
  and Warriors x0.90 -> x0.65, of which the Synaptic Web is 0.10; speed 5.6 -> 7.9), struck and killed Orks. A Carnifex bought his claws for 90 and broke a Deff Dread. The clawed Carnifex falls with his own death; how the two squads fall: "Deaths" below.
- Computer player: `tyrnew-ai`, with the lists of `pack/ai.json` as they are, bought the Warriors twice, three Carnifexes and the claws, and used Adrenal Surge. It did not buy the Guard. `tyrnew-ai2`, the same match with the Guard's
  weight raised from 1 to 8 for the test, bought it twice and used its ability. In both, slot 1 was given extra money; the other Tyranid player without it bought none of the new units in 12 minutes.
- Save of the released 0.8.0 zip (`tyrnew-oldsave`, loaded in `tyrnew-load`): one finished Tyrant Guard, one Carnifex whose upgrade was being grown, one without. All three load; the Guard is a clawed Carnifex with the right card and panel and fights, the half-grown one
  is finished, the third can buy the claws, and a new Tyrant Guard squad is sold in that same game. The 0.8.0 save with the Norn Emissary loads too.
- **Found, older than this task:** a Carnifex, with either weapon, still dies in the walker's orange fireball. The pack's rule for a green burst (`blasts`, `expl_ork_*_destruction`) never takes hold: the log says `aoe_expl_ork_deffdread_destruction stays as it is (no effect)`, in earlier runs and for other packs too. The fireball comes from somewhere else. Not touched here.
- **Deaths** (repaired after the review, 2027-01-01). In `tyrnew-2` and `tyrnew-3` orange Ork armour burst out of falling Guards and Warriors with talons, and in `tyrnew-3` five of six Guards left no body. Both are
  older faults of the plugin, shared by every pack: the Warriors with guns did the same in the old way (`fall-old`). Worst on these squads, because the Meganob is hung with seven pieces of armour. Repaired for all
  packs: no piece of the donor is drawn, each model falls at once instead of after a second, and always leaves its body. `fall-3` (plugin `ee2af605...`): Guards 9 of 9, Warriors with talons 12 of 12, Warriors with
  guns 9 of 9. How and what is proven: [sync-kills.md](../sync-kills.md), "Deaths outside a paired move".
- **Texts** (same review): Hardened Chitin works on the tag `Type_Infantry`; the Tyrant Guard is heavy infantry like the Warriors, so it is named among the exceptions. README: the Warriors with talons have the Synaptic Web too.
- Not seen: a computer player buying the Guard without help, an online match, the other colour schemes.

## Old One Eye on sale

A player could not recruit him, and nobody ever could: his stand-in is the Orks' Squigosaur (`unit_ork_alphasquiguniq`), a boss of the campaign that no building of the game sells, and the pack had no `offers` entry for him.
README gallery and mod page listed him all the same.

- **A unit of his own,** `unit_tyr_old_one_eye`, on the melee Deff Dread like the Norn Emissary. The Squigosaur itself is no base for a sale: it counts as a commander (`IsHeroUnit`, `Type_Hero`), names the Beastboss' unit as its base unit, and
  has neither population nor upkeep. `unit_tyr_alphasquiguniq_*` stays known for saved games, sold nowhere.
- **Numbers:** Hive Cyst, 650 requisition and 70 power, 35 s, 10 population, 76 requisition a minute, `"limit": 1`. Against the donor: health x1.9, armour +1, damage x1.5, speed x0.95, class Monster. Ability: the Carnifex' Battering Charge.
- **Strength** (simulator, late, armies of nothing but him): +41 %, below the Norn Emissary (+47) and the Carnifex (+65). Whole faction +3.7 without, +4.7 with him, late +6.5 and +8.6 (chance 0.6 and 0.9). The simulator does not know the limit of one,
  so this is the upper end.
- **Computer player:** list `oldone` in `pack/ai.json`, mostly in the late army "beasts".
- Model, card and voice are those he had; `tools/dow2_voices.json` gives the new id his voice. Test: `tools/old_one_eye_test.sh`.
- **Not run in the game yet** (the owner had it pushed without a test run, 2027-01-02). Checked offline only: `pack_check.py`, `lang_check.py`, `test_retribution.py`, the simulator. Unseen: the button in the Hive Cyst's menu, the refusal of a second one,
  the charge, his fall, a computer player buying him.
- The Alpha Khymera (Dark Eldar) and the Alpha Flesh Hound (Daemons) stood on the same Squigosaur and were not for sale either; they are since 2027-01-02: [dae.md](dae.md), [dke.md](dke.md).

## Up close: no picture smaller than its source (for 0.9.0, task #122)

Every model already has Retribution's most detailed mesh; what was lost up close was lost in our conversion. Repaired in `tools/retribution.py`, `tools/pack_dow2.py` and `tools/dow2_glb.py`:

- Normal and mask maps stopped at 1024 while the colour went to 2048. They now have the same limit, `--maxtex`.
- `pack_dow2.py` run by itself stopped at 1024 for everything (the Norn Emissary of 0.8.0 fits that). Its defaults are now the installer's, 2048.
- Where a model's pictures are laid into one (`lay_out`), a wide picture could land in a place half its width. Now every picture gets at least its own size; only the border of 2 points on each side comes off.

Measured in the finished files against the source, normal map of the largest part (decibel; +6 halves the error):

| Model | size of its place, before -> now (source) | dB before -> now |
|---|---|---|
| Carnifex, Barbed Strangler Carnifex | 510 x 1022 -> 1020 x 2044 (1024 x 1024) | 29.9 -> 34.7 |
| Hive Tyrant, Swarmlord | 510 x 1022 -> 1020 x 2044 (1024 x 1024) | 28.8 -> 33.7 |
| Old One Eye, body / claws | 510 x 510 -> 1020 x 1020 (1024 x 1024) / 254 x 510 -> 1020 x 508 (1024 x 512) | 28.4 -> 33.1 / 27.6 -> 34.4 |
| HQ | 510 x 1022 -> 2044 x 1020 (2048 x 1024) | 24.7 -> 32.0 |
| Norn Emissary | 1024 -> 2048 (2048) | 20.9 -> 29.6 |
| **Ravener, Ravener Alpha**, lower claws (colour and maps) | 252 x 508 -> 508 x 252 (512 x 256) | 26.8 -> 30.0 |

- **Nine models changed, not the seven of the task.** The Raveners had the same fault on their lower claws, and the rule "no picture smaller than its source" repairs them too. They need no more memory.
- The other 23 are the same byte for byte. In the nine, mesh, weights, clips, bounds and `.json` are the same; only pictures and their places on the sheet differ.
- Graphics memory: +8 MB each for six models, +10 MB for the Norn Emissary with its paint picture +2: 60 MB with all seven on the field.
- `tools/test_dow2_paint.py` fails when a picture gets less than its source; with `DOW2_GAME` and `DOW2_REPO` set it checks the real pictures of every model.

Seen in the game (2027-01-01, `tyrclose-1` and `tyrclose-2`, high settings, plugin `0e7fbda4...`, 0 plugin faults): before and now one after the other on the same spot, in the same pose, from the same camera.

- **Norn Emissary: clearly sharper.** The ridges and grooves of the carapace are there; before they were smooth.
- HQ: somewhat crisper. The two stood on different donor buildings, so the light on them is not quite the same.
- Carnifex and Old One Eye: fine scratches on the shell, only when looked for. Hive Tyrant and Ravener: no difference to be seen.
- At the normal game camera: no difference on any of them. The coarse outlines stay, they come from the small meshes.

Not seen in the game: Swarmlord, Barbed Strangler Carnifex and Ravener Alpha (checked in the files only); a full match; the other colour schemes.

## Up close: a denser mesh near the camera (task #124; kept aside by #127, not in 0.9.0)

**State on 2027-01-01:** the switch is in the plugin and on (`CloseUpModels` under `[General]`), but no pack has a model for it, so it loads and does nothing. The Hormagaunt of our own made for it is
in **no pack and no download**. The owner liked it ("Yes to all"), and it was on `main` for about an hour; then he decided: "lets keep these new sculpts aside and build up to the whole faction before
swapping". So 0.9.0 shows Retribution's meshes close up as well, and the own ones come in together, when every creature has one.

**Where it is.** On `ryza`, `~/workspace/dow4-own-art/tyranids/hormagaunt/`: `NOTES.md` there has the steps and the patches that switch it on, for both repositories; the converter's copy of the mesh is
`~/.local/share/dow4-nids/hormagaunt~near`.

**How a pack gets one.** `tools/dow2.json` names the level (`"levels"` of the model: from which size on, and the checksum of its files). `pack_dow2.py` makes it with the model, from the mesh folder
`<model>~near` beside the sculpts (`~/.local/share/dow4-nids`). The unit card and its cut-out are then drawn from the dense mesh. A player who converts for himself has no such folder: the level that
came with the download stays. The packer stops when a listed level is missing or any other is there, and `tools/test_levels_pack.py` also fails when the table lists one that the owner has not released.

**Seen while it was in the pack** (0 plugin faults in all three):

- `hg-match` (plugin `f8b720e6...`): a whole match of computer players, won, with the camera zoomed in from the start to the end: up to 48 dense ones at a time, about 2,100 changes of mesh, 0.05 ms a frame at most for choosing.
- `hg-save` (same plugin, `tools/save_test.sh tyr`): bought and placed Hormagaunts, zoomed in and out, saved, loaded, zoomed again, leader upgrade and leap, 200 s more of play. 15 of 15 dense before the save and 31 in view after
  it, in the same colours; what slot 1 has and may do is the same before and after.
- `hg-final`: the merged plugin (`fb7d9551...`) once more, two squads zoomed in, in a fight and back out.

**Seen after it was taken out** (`nohorm-1`, plugin `f3c6cb19...`, 0 plugin faults): two squads at the normal camera, at 25 m and at 11 m: Retribution's Hormagaunts at every distance, the 0.8.0 picture in the panel. The log
says "no model with levels" and counts no change of mesh. The packer stops with the approved Hormagaunt still in `out/override`, and goes through without it (965 files, none of a level).

**The switch** (`plugin/Levels.cs`, rule in `plugin/LevelRules.cs`). A model may have further meshes, denser ones shown *above* a share of the screen's height and thinner ones shown
*below* one, as many as wanted. #81 measured thinner ones for the swarm: [no gain](../swarm-performance.md), none is in the pack. One renderer changes its mesh on the same bones, so the pose cannot jump. Back to the coarser mesh it goes
only at 85 % of the size at which the finer one came. Every level has a `.paint` of its own. With the switch off, or for a model without `levels`, nothing is loaded or done.
#79 has a switch of its own for thinner
meshes (`plugin/Lod.cs` on its branch `building-performance`, `Lod.Group` and `Lod.Swap`); it was read first and not used here, because its levels share the model's pictures and joint order, while
this mesh has pictures and colours of its own, and because it has no slack at the border. `Lod.Swap` changes the mesh in the same way. Its finding fits: triangles cost next to nothing.

**The model.** 13,995 triangles against 2,260, pictures 2048, from our own written description through Tripo (HD 3.5, two jobs, 60 credits by the public price list; the tools do not show
what was charged). No picture or mesh of anyone else's went into the generator. Afterwards it was bent into the rest pose of Retribution's skeleton, measured against today's mesh,
which also served to match size and colours. Skeleton and clips stay Retribution's, and so does Relic's credit. Height 2.08 against 2.07.

**Army colours:** mean colour of flesh and shell, all nine schemes worked out with the plugin's own sum: at most 2.3 of 255 away from today's. Seen in the game in Leviathan's
own colours, Behemoth and Kraken.

**Where it changes:** at 8 % of the screen's height, about 39 m from the camera. The game's camera goes from 7 to 130 m and starts at 100 m, where a gaunt takes up 3 %.

**Time of a frame** (1920 x 1080, medium, Radeon RX 5600 XT; runs `hg-1` and `hg-2`, off - on - on - off, 4 s each, mean in ms):

| | switch off | on | dense ones on the screen |
|---|---|---|---|
| 90 standing, normal camera | 17.1 | 17.4 | 0 |
| 90 standing, 30 m | 16.4 | 15.5 | 69 |
| fight, 30 m | 21.9 | 22.1 | 63 to 81 |
| fight, normal camera | 24.3 | 23.6 | 0 |

That is `hg-2`; `hg-1` says the same. Two measurements of the same thing differ by up to 4 ms in the fight and 2 ms standing, so a cost below that would not show. The choosing itself takes 0.1 ms
a frame for 90 models. Not measured: a weaker graphics card, high settings, several dense units at once.

**While zooming** (`hg-3`): compared picture by picture, the change cannot be seen. The one jump in that film, at the end of the way in, is the game's own camera tilting up at its nearest point.

**Checks:** `tools/levels_check.sh` (the rule, without the game), `tools/levels_test.sh` and `tools/levels_film.py` (films and times). Those games ran with plugin `ca997378...` (commit `07a5bed`); `hg-1` with the
build before the last rebase. Run `hg-off`: same pack, switch off, no level loaded, 0 plugin faults.

**Not tried:** a level *below* in the game (only its rule is checked), a weaker graphics card, an online match (only the picture changes, nothing of the simulation).

## Up close: the Termagant (task #126, the first of three)

**State on 2027-01-01:** made and seen in the game, **in no pack and no download.** Like the Hormagaunt it is kept aside until the whole faction can be swapped (the owner, 2027-01-01).
Everything about it lies on `ryza` in `~/workspace/dow4-own-art/tyranids/termagant/` (README there: the commands in order; `show/`: film and sheets; `final/`: the mesh folder).

**The model.** 16,398 triangles against 2,659, pictures 2048, from our own written description through Tripo: the creature with empty hands and its weapon as two models (HD 3.5, 60 credits by the
public price list; the tools do not show what was charged). On Retribution's skeleton, with its clips. Of the faults of the Hormagaunt trial: the head carries a helmet of plates with a tall comb of
five, the rib cage is open with dark hollows behind the ribs, and every arm has an upper arm, a forearm and a hand of its own. The hose from the weapon arm to the shoulder is there too. Height 2.23
against 2.07: the comb.

**Army colours:** mean colour of flesh and shell in all nine schemes, worked out with the plugin's own sum, on what can be seen: at most 4.2 of 255 away from today's.

**In the game** (`tg-2`, plugin `a785fedf...`, commit `edd9646`, 0 plugin faults): standing, close up, running, fighting, dying, scheme Kraken, and the game's own camera zooming in and out. Behemoth was
filmed in `tg-1`, with the plates of the back still flatter; in `tg-2` that squad had walked out of the picture.

**Different from today's, for the owner to judge:** the face is longer and the teeth are fewer and pale instead of grey; the plates of the back are narrower, with two rows of spikes instead of one
broad saw-tooth; the eyes do not shine.

**Not tried:** the time of a frame with many of them (the Hormagaunt's 14,000 triangles cost nothing that could be measured), a whole match, a saved game, the card made from it.

**When the faction is swapped:** the five files of `final/` named in `tools/dow2_level.py` (`FILES`) to `~/.local/share/dow4-nids/termagant~near`, `"levels"` for `termagant` in `tools/dow2.json`, then as for the Hormagaunt: conversion, card,
README and CREDITS of the pack, one match and one saved game on the merged plugin.

## Own models: Genestealer and Broodlord (task #126, for the Cult first)

**[owner]** 2027-01-01: the models of our own stay aside until the whole faction can be swapped at once; Genestealer and Broodlord come first, because they become the Purestrains and the Patriarch of the
Genestealer Cults; the other Tyranids follow after the Cult and the Krieg.

**State on 2027-01-01:** both made, **in no pack and no download, seen in Blender only, not in a match.** On `ryza` in `~/workspace/dow4-own-art/tyranids/` (README there: all units in order with their
triangles, how the next one is made, what is open for the swap); film and sheets in `group1/`.

| | Today | Ours | What is different |
|---|---|---|---|
| Genestealer | 3,112 triangles | 15,999 | one row of eleven tall spines from neck to hips, bare ribs, violet muscle on the limbs, black talons; the trunk is leaner |
| Broodlord | 3,326 | 21,999 | a heavier body of his own with a violet shell on the back and a ridged skull; today he is the Genestealer with blades. Blades as today |
| the same with claws | - | 22,000 | for the Patriarch: his own claw hands instead of the blades |

- Same skeleton and clips as today's (Retribution's Genestealer): standing, running, the melee moves and both deaths were looked at side by side, no torn skin seen.
- Army colours: mean of flesh and shell at most 11 of 255 away from today's in all nine schemes, worked out with the plugin's own sum. The Broodlord shows more shell than today (29 % of the surface against 13 %).
- From our own descriptions through Tripo, 90 credits by the public price list for the two (360 for all Tyranids so far, unused tries and the unfinished Warrior included).
- The Ripper is made too (7,000 triangles against 413) and has not been shown yet; for the Warrior the Tripo models are there.
- **Not tried:** a match, the time of a frame, cards, a saved game.
