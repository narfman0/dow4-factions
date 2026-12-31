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
