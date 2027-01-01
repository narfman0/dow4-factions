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

- **Shape:** Kaitech's sculpt "Space Alien Big N", mesh and baked textures of `norn.glb` only (33,965 triangles, colour 1024). Its own skeleton, weights and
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

**In no download yet.** The kit holds no licence file and its page could not be read; another kit of the same maker says "for Personal Use Only. No Destribution". Until
Kaitech agrees, or the owner decides otherwise knowing that, nothing of the sculpt goes into a public zip, repository or viewer.
`tools/package_pack.py` therefore builds the Tyranid zip without him as long as the sculpt has no `"ship": true` in `tools/dow2.json`:

| | without `ship` (now) | with `"ship": true` |
|---|---|---|
| model, textures, card, cut-out, his voice set | left out | in |
| button at the Hive Cyst, lists of the computer player | none | as in `pack/` |
| README, CREDITS | no word of him | roster, ability, credit to Kaitech |
| the unit's id, numbers, ability and name | stay known, sold nowhere; looks and sounds like the Tyrant Guard | the Norn Emissary |

The id stays because a saved game with an id that the pack does not know cannot be loaded at all ([saved-games.md](../saved-games.md)). What README and CREDITS
say about him stands there as `<!-- with norn_emissary: ... -->`, so the repository's pages do not show it; the packer shows it or takes it out.
**On the day he ships:** set `"ship": true` (only with the owner's word), take the comment marks out of README.md and CREDITS.md, then the picture for the gallery.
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
