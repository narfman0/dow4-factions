# Tyranids: ability icons, proposal

Written 2026-12-30 for the owner's approval. Pack `tyr`, Ork rules. The abilities themselves are done and approved
([abilities-plan.md](../abilities-plan.md)), so are the icons of upgrades, research, stratagems and buildings
([icons-plan.md](../icons-plan.md)). This page is only about the pictures on the ability buttons. **None of them is in the pack yet.**

## Summary

- **28 abilities have a button**, 15 on units and 13 on commanders. None shows a picture of its own today.
- **17 pictures to draw:** 15 shared signs, 14 of them already in the other packs' proposals and one new, and 2 sculpts of the Tyranids' own.
  Synaptic Web takes a picture the pack has already.
- **Three samples are drawn:** `abi_leap`, `abi_rally` and the sculpt for Mind Lance; the two signs in the Dark Eldar's colours as well.
- Nothing is to stay stock, so there is no `keep` list.

## Decision

| # | Question | Recommendation |
|---|---|---|
| 1 | Shall the ability icons of all packs be drawn like the samples: one shared set of light signs on a dark disc, with a rim that glows in the pack's colour, and a few sculpts on the same disc? This is decision 5 of the [Dark Eldar](dke.md). | **Yes.** The signs are readable at the size of the button, and cannot be mixed up with research (square, worn) or upgrades (no ground). |

## What the buttons show today

`tools/icon_check.py` on `main` of today: 14 ability pictures on upgrades and 14 on abilities, 19 different ones, everything else is the pack's own.
The tool follows the Orks' tables and does not know which abilities the pack has swapped. What a match really asked for (run `abi-17-player`, all
units and commanders with their panels open) is 24 pictures:

- **15 times a unit card stands in**, for example a Trygon on the Carnifex's charge and a Gargoyle on the Hormagaunts' leap.
- **9 stock pictures:** four Space Marine, two Ork, two Necron, one Mechanicus.

## Which ability takes which sign

"Its upgrade" is the one that brings the ability, as the wargear menu shows it; it gets the same picture. "-" means the ability is there from the start, or comes with an
upgrade that has its own picture already (Brood Leader, Twin Devourers, Scything Talon).

### Units

| Unit | Ability | Today: button | Today: its upgrade | Picture |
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

| Commander | Ability | Today: button | Today: its upgrade | Picture |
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
Burrow (its Spore Mines). Neither picture was asked for in any run so far and the game has no text for them, so probably nobody
sees them. They get `abi_rally` and `abi_summon`, as in the Dark Eldar and Daemons proposals, so that nothing stock is left.

## The pictures

| Sign | Shows | Here on |
|---|---|---|
| `abi_leap` (sample) | arc with landing mark | Leaping Assault, Swooping Dive |
| `abi_rally` (sample) | raised blade with rays | Hive Will, Scent Trail, Brood Fury, Rising Frenzy, the Synapse Spire |
| `abi_charge` | wedge breaking a line | Battering Charge, Undermining Charge |
| `abi_blink` | figure, faded and solid | Burrow, Unseen Approach |
| `abi_weaken` | broken blade in a ring | Shrill Cry, Mind Shriek, Numbing Roar |
| `abi_summon` | figure stepping out of a gate | Birth Spore Mines (Biovore, Swarmlord), the Ripper Burrow |
| `abi_sweep` | blade in a circle | Scything Sweep, Whirling Claws |
| `abi_strike` | blade through a plate | Crushing Grip |
| `abi_frenzy` | three quick strokes | Tearing Frenzy |
| `abi_volley` | fan of shots | Living Hail |
| `abi_devour` | jaws around a drop | Devour |
| `abi_regrow` | figure rising out of a broken one | Restless Brood |
| `abi_grenade` | grenade | Spore Sac |
| `abi_repair` | the research sign's tool | Knit Flesh |
| **`abi_shock`** (new) | lightning striking outwards in a ring | Static Discharge |

`abi_shock` fits every burst around the unit that stops vehicles. The Guard, Eldar, Inquisition and Thousand Sons proposals share one sculpt for
that (the Guard's *Psychic Storm*); they could take the sign instead.

2 own sculpts:

- **Mind Lance** (sample): a zoanthrope's swollen head from the side, a beam leaving its brow.
- **Mind Storm:** the same head from the front, lightning on all sides.

**Colours:** sign in bone, rim in the light violet of the pack's trim light, sculpts in the pack's purple, bone and green glow as on the upgrades.

## The samples

One page: large and at 46 pixels, the size of the button at 1080p, beside a research and an upgrade icon, and laid by hand into photographs of three
unit panels. It shows parts of the game's own screen, so it is not in this repository: `out/passes/tyr-abilities/samples.png` on `ai`. The
code that draws them lies beside it as `draw-abilities.patch` (for `tools/icons/`) until the answer is there. No match was run with the samples.

## To watch when building

- `pack/icons.json` takes each ability and its upgrade by id, not by picture: Unseen Approach and Birth Spore Mines share one Ork picture. The
  plugin can do that already, also for abilities of the pack's own (`abi_tyr_...`). [code]
- `tools/icon_check.py` cannot: it would report every `abi_tyr_...` entry as unknown, and does not count ability pictures as open. Both need a small
  addition, or it cannot prove the task's "Done when".
- Then one match with every panel open, as in `abi-17-player`, with the buy menus of the commanders.
