# Thousand Sons: abilities and icons

**Approved, built and tested on 2026-12-30**, not in a release yet; it needs a shared plugin newer than 0.4.7. Pack `tso`, Space Marine rules. What
came out of it, and what differs from the plan: [Result](#result). Below that stands the proposal as approved. Method, limits and icon style:
[abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). What all five Chaos packs share is settled in the [Chaos Space
Marines' page](csm.md); it is listed here, but explained there. Other shared names come from the [World Eaters](wea.md), [Death Guard](dgu.md),
[Daemons](dae.md) and [Guard](gua.md) pages.

## Result

**As approved, except where it says so here.** The bought weapons and the Herald in front of the Screamers (decisions 2 and 3) came last:
The owner said yes to all of them on 2026-12-30 ([picture sheet](models.md), numbers 45 to 52), and they are in the pack since `fbd4b83`; none was refused.

| | |
|---|---|
| Abilities | all 10 new and 3 swapped ones are in, with own names and texts, and each was seen working |
| Computer player | used every one of them by itself or had it always on |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the matches showed (`--census`); 97 pictures, 16 of them sculpted for this pack |
| Names | the table "Names left over" is in; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem |
| Prices | up as approved: Possessed and Heralds 10 % |
| Simulator | +3 % (±1) against all four stock factions, before +4 %; the stock Space Marines stand at +4 %. It counts Veil of Fate, but not Warp-Knit Flesh or anything used by hand, so Crimson King's Command is not in the number |

**Different from the plan:**

- **Crimson King's Design does not shorten the others' waiting times.** The game has code for that bonus on one unit, on a whole player and by unit
  type, but none for an area round somebody. The fallback named below is in: 10 % more damage dealt and 10 % less taken within 25 m, as Abaddon has it.
- **The leader of the Screamers** is a Herald on his disc (decision 2), with the names *Herald: Warp Lance* and *Herald: Witchfire* and their pictures.
- **Cabal Doombolt keeps its 540.** The squad of three fires one bolt together, not three: the Orks it hit lost 560 health, some of it to ordinary fire.
- **Magnus and the Lord of Change cast without trouble:** both start the spell in the air where they stand.
- **Rubric Marines have six places in the panel**, as the main squad of the Chaos Space Marines, where the sixth was tried with mouse and key.
- **98 pictures instead of 102:** some things share one.

**Kept as approved: Crimson King's Command, 80 % less damage taken.** It stood at 60 % on `main` for a quarter of an hour (1cf8c37), because the log showed `x0.00`
near Magnus and that was taken for "no damage at all". It is not: shares of damage taken add up, here to 100 % with Crimson King's Design and Veil of Fate
(10 % each), but the game lets at least 10 % of every blow through. Measured in `tsopass-least` with single blows of 200 on five kinds of unit and Magnus
while the log said x0.00: every one lost exactly 20 health, whatever the armour (3 to 9) and with the armour pierced or not. The setting itself reads 0.1.
Orks that shot at the Predator in that state took about 60 health off it. The Command alone already brings a unit with 7 or more armour down to that
minimum against weapons that pierce no armour; what the two auras add during the Command is at most the step from 20 % to 10 %.

**Seen in the game** (runs in `out/runs/`, film and pictures in `out/passes/tso/`; plugin `89dabea0`, commit e869832, but for the last run; no plugin fault in any
of them). The pack on `main` has the same `pack/` folder as ebca3ae, the one `tsopass-film`, `-ai` and `-final` played:

- `tsopass-film`: 16 scenes, each new and swapped ability, Whispered Secrets and Burning Sigil once by a player's order; all 13 active ones started. By the log:
  Warp Discharge took about 450 health from each of three squads, Crimson Storm 1050 from one and wiped out a second, unhurt one
  (1200), Bolt of Change 740 from one; Warp Step went 28 m; under False Visions Orks went about 3.5 m a second instead of 6. Film: `film/film.mp4`.
- `tsopass-panels`: every unit and commander with its buttons, wargear, the research of four buildings, the tooltips of the abilities. Played on a
  trial copy with the models that wait for the owner. `panels1.jpg` to `panels3.jpg`, `menus1.jpg`, `buildings.jpg`.
- `tsopass-ai`: the computer player, won after 67 s of play (it was given one or more of each unit). It used all but Hollow Armour and Warp Discharge.
- `tsopass-final`: the computer player again: Hollow Armour 6 times, Warp Discharge 4, Crimson Storm 4. Under Crimson King's Command the shares came to
  x0.00 on nearly every unit. The commanders' menus, Curse of Chaos and Warp Sight (`menus2.jpg`).
- `tsopass-final2`: pack 1cf8c37, with the Command at 60 %, since taken back. Scarabs from the Warp in the bar.
- `tsopass-least`: the measurement above, on **the final pack**. Plugin `94a8bedd`: c26d933 with the new test order `hit` (one blow through the game's own
  damage rules, the health before and after in the log); nothing else in the plugin differs. Script: `least.sh`.
- 90 of the 97 pictures were shown in these runs. Not seen: Havoc Launcher (no unit has it), the first and third stage of the points, and the four for a
  commander's bonus on the squad he joins.

**Weak spots:**

- During the Command nearly everybody near Magnus and a Herald stands at the game's minimum: 10 % of every blow, for 15 s, every 45 s. Three kinds get there with
  the Command alone: Khopesh Rubricae in Hollow Armour, tanks in smoke (both 35 % less, 8 s), and **hidden units** as long as they stay hidden: Cultists,
  Cabal Sorcerers and the Tzeentch Sorcerer (30 % less). The auras, Hollow Armour, smoke or hiding are wasted on them for that time; nobody becomes invulnerable. The
  Cabal Sorcerers were measured at x0.00 and lost their 10 %; for the others it follows from the numbers.
- Hollow Armour, Warpfire Bolts and Braced Fire show no effect on the unit.
- Warp Discharge is a bright green flash and False Visions a red burst: stock effects, their colour cannot be changed.
- Warp-Knit Flesh started when the Possessed were hurt to 28 %; how much it heals was measured only in the Chaos Space Marines' pass, same numbers
  (500 health in 10 s).
- Not measured: whether Cabal Sorcerers are seen after a Doombolt, and the 10 % more damage of the Design. Nobody clicked a button with a mouse.

## Summary

- **The idea behind it:** sorcerers lead, empty suits of armour obey. What charged or threw grenades like a Space Marine casts a spell instead.
- **New (10):** Rubric Marines *Warpfire Bolts*, Khopesh Rubricae *Hollow Armour*, Cabal Sorcerers *Cabal Doombolt*, Havocs *Braced Fire*, Scarab
  Occult Terminators *Warp Step*, Sorcerous Dreadnought *Warp Discharge*, Predator and Vindicator *Smoke Launchers*, Possessed *Warp-Knit Flesh*
  (passive), Heralds of Tzeentch *Veil of Fate* (passive), Magnus *Crimson King's Design* (passive).
- **Swapped (3):** Magnus *Crimson Storm*, Lord of Change *Bolt of Change*, Deceiver *False Visions*.
- **Kept:** Cultists, Screamers, Land Raider, everything of the Scarab Occult Lord, Exalted Sorcerer and Tzeentch Sorcerer; some get a better name.
- **The player loses:** the charges of Magnus and the Lord of Change, and the Deceiver's grenades. Stealth stays where it is.
- **Icons:** 102 pictures, only 16 of them drawn for this pack. The rest is shared or taken over from the Chaos Space Marines, Daemons and Guard in
  this pack's colours. No Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Magnus, the greatest sorcerer of all, cannot cast a single spell: he has a charge, a war cry and his blade. The Lord of Change can buy a charge too. Give both a spell in its place? | **Yes.** It is the worst misfit in the pack. Magnus then reaches out to 50 m, but has to walk to the enemy. The computer player never uses the Lord of Change's charge; the spell has a setting it does use. |
| 2 | An Aspiring Sorcerer on foot leads the Screamers and glides through the air with them. Put a Herald on his disc in his place? | **Yes.** No new art, the model is in the pack; only a table entry. Nobody has seen it: you get a picture first. |
| 3 | Show the bought weapon? | **Yes,** together with the Chaos Space Marines' decision 3: Terminators, Dreadnought and Lord have the same source models. Two more here: the Deceiver's autocannon and the plasma pistol of the squads' sorcerers. Both are in the source models, the autocannon with a firing clip of its own: a conversion, no new art. You get pictures first. |
| 4 | Raise prices for what the two new passive abilities add? | **Possessed and Heralds 10 % up, by judgement.** The simulator has the pack at +5 % (stock Space Marines +4 %), real fights at +4 % (±10). With both raises it says +4 %, still without the new abilities. It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. **Pink Horrors** have model, numbers and name, but no
building makes them: that is the Chaos Space Marines' decision 4, for all ten packs. This pack would gain most from it.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks. **CSM** = the same name and numbers as in the Chaos
Space Marines proposal.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Cultists | "Shroud of Shadow": unseen from a distance | yes | Keep. |
| | bought, one of two: "Cultists Comms Array" (+8 % Cabal Power) or "Fleshchange" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Praise the Changer. |
| Rubric Marines | "Frag Grenades"; "Champion: Overcharged Plasma" with one of the leader's weapons | yes | Keep. The second is renamed Overcharged Shot. |
| | nothing of their own | - | **New: Warpfire Bolts.** 8 s of +20 % damage and +4 armour penetration, cd 40. In the place of the CSM's Dark Bargain: there is nobody left in the armour to strike one. |
| Khopesh Rubricae | only the leader's plasma shot | - | **New: Hollow Armour.** 8 s of -35 % damage taken, cd 45. They are slow and have to reach the enemy alive. Those traded for Screamers lose it. |
| Screamers of Tzeentch | "Jump Pack Assault", 50 m, cd 25 | the effect fits, the name does not | Keep, renamed Swoop, as the Daemons' Furies. |
| Possessed | nothing | - | **New, passive: Warp-Knit Flesh** (CSM). Badly hurt, the squad heals up to 500 health within 10 s, at most every 100 s. |
| Cabal Sorcerers | "Shroud of Shadow" | yes: they hide behind illusions | Keep. |
| | nothing else | - | **New: Cabal Doombolt.** One strong psychic hit (540) on a target within 50 m, cd 30. A smaller version of the Exalted Sorcerer's. |
| Havocs | nothing | - | **New: Braced Fire** (CSM). 10 s of +35 % attack rate and +3 armour penetration, but 60 % slower. cd 40. |
| Scarab Occult Terminators | nothing | - | **New: Warp Step** (CSM). Gone, and there again within 45 m, cd 60. |
| Heralds of Tzeentch | nothing | - | **New, passive: Veil of Fate.** Thousand Sons within 20 m take 10 % less damage. Several count once. Name and numbers as in the Daemons pack, where the Lord of Change has it. |
| Sorcerous Dreadnought | "Frag Launcher", or "Plasma Destroyer Overcharge" with the plasma cannon | yes | Keep. |
| | nothing else | - | **New: Warp Discharge.** Area damage 56 within 15 m, vehicles stopped 4 s, cd 45. In the place of the CSM's Fire Frenzy: a sorcerer sits in there, not a madman. |
| Deceiver | "Frag Launcher" | no | **Swap: False Visions.** Enemies within 25 m: -30 % speed, -15 % damage for 8 s, cd 45. In the place of the CSM's Claw Rush. |
| Chaos Predator, Chaos Vindicator | nothing | - | **New: Smoke Launchers** (CSM). 8 s of -35 % damage taken, cd 45. |
| Chaos Land Raider | "Frag Launcher", "Plasma Destroyer Overcharge" | yes | Keep. |
| Pink Horrors | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Splitting Flesh: [flamer-squads.md](flamer-squads.md). |

Possessed and Heralds have no upgrade slots, so their passive abilities have no button. The units' descriptions will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Magnus the Red | "Daemonic Charge": 52 m, three charges | no | **Swap: Crimson Storm.** Warp lightning, area damage 160 at up to 50 m, cd 35 (decision 1). |
| | "Daemonic Roar": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | the effect fits, the name does not: he does not roar, he commands | Keep, renamed Crimson King's Command. |
| | nothing passive | - | **New, passive: Crimson King's Design.** Thousand Sons within 25 m deal 10 % more damage, and their abilities are ready 30 % sooner. The approved name; the bonus it belonged to works only in a campaign mission. |
| Scarab Occult Lord | "Dark Glory": +75 % melee damage within 30 m for 10 s | the effect fits | Keep, renamed Call to Slaughter (CSM). |
| | "Lord's Retinue", "Retinue: Hardened", "Warp-Fed Wards", "Ensorcelled Plate", "Warp-Charged Blade", "Crushing Doom", "Warp Withdrawal", "Fire Overwatch" | yes | Keep. |
| Exalted Sorcerer | "Doombolt", "Doombolt: Warp Lightning", "Chains of Torment", "Warp Shield", "Warptime", "Sorcerer's Coven", "Coven: Warp Fury" | yes | Keep. He is what the whole pack should feel like. |
| Lord of Change | "Dark Zeal": charge, 50 m, cd 30, bought | no | **Swap: Bolt of Change.** Warp lightning, area damage 80 at up to 50 m, cd 25, for the same price. As in the Daemons pack (decision 1). |
| | "Threads of Fate", "Aura of Dread" | yes | Keep. |
| | "Dark Sermon", "Litany of Despair", "Litany of Slaughter", "Litany of Wrath", "Litany of Defiance", "Bloodied Fervour", "Bearer's Congregation" | the effects fit, the names do not: a greater daemon reads no litanies and bears no icon | Keep, renamed Whispered Secrets, Fate Denied, Talons of Change, Winged Onslaught, Death Foreseen, Thread Cut Short, Court of Change. |
| Tzeentch Sorcerer | "Shroud of Shadow", "Warband: Shrouded", "Dark Omen", "Mark for Death", "Victory Foreseen" | yes | Keep. |
| | "Killing Shot", "Killing Shot: Honed" | half: a shot, no spell | Keep: he carries a pistol, and the donor's whole set hangs on it. |
| | "Blight Charge": a hidden mine | the effect fits, the name is Nurgle's | Keep, renamed Burning Sigil. |
| | "Champion's Warband" | the effect fits, the name does not: he is no champion | Keep, renamed Seer's Warband. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. Taken over from the CSM without a line of their
own: Bound Daemon, Warpfire Pistol, Hexfire Guns, Plasma Cannon: Overcharge, Missile Launcher, and the corrected texts of Warp Lightning and the
Lord's damage bonus (here Warp-Charged Blade).

| Where | Now | New | Why |
|---|---|---|---|
| Leader of Rubric Marines and Khopesh Rubricae | Champion: ...; Skull Champion: ... | Aspiring Sorcerer: Khopesh and Plasma Pistol; Aspiring Sorcerer: Khopesh and Hand Flamer | that is who he is, and he carries a khopesh; skulls are Khorne's |
| Leader of the Screamers | Raptor Champion: ... | Herald: Warp Lance; Herald: Witchfire | no Raptors here; with decision 2, else the two names above |
| Leader of the Cabal Sorcerers | Noise Champion: Sonic Carbine | Cabal Leader: Witchfire | a Noise Marine weapon. Fast, against infantry: the Guard's Psyker calls the same Witchfire |
| Cabal Sorcerers' upgrade, against vehicles | Blastmasters | Warp Lances | the same; also the Guard's name |
| Upgrade that turns Khopesh Rubricae into Screamers | Raptor Chainswords | Call the Screamers | its text will say that the pack takes the squad's place |
| Lord of Change's weapon | Accursed Crozius | Staff of Change | that is what he carries |
| Tzeentch Sorcerer's gun | Champion's Bolter | Sorcerer's Bolt Pistol | the same |
| Khopesh Rubricae's description | Can equip Jump Packs | Can be traded for Screamers | |
| Magnus' description | Unstoppable in melee | Mightiest of sorcerers | with decision 1 |
| Role of the Cabal Sorcerers | Sniper Infantry | Psyker Infantry | |
| Role of Screamers, Heralds | Jump Infantry; Melee Infantry | Flying Daemons; Daemon Cavalry | the second as the World Eaters' Bloodcrushers |
| Role of the Deceiver (both weapons) | ... Walker | ... Daemon Engine | as in the Daemons proposal |
| Research, Heralds' melee damage | Biker Chainblades | Bladed Discs | no bikes here |
| Stratagem, reinforcements | Scarab Occult Terminators Reinforcements | Scarabs from the Warp | clumsy |

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Warpfire Bolts, Cabal Doombolt, Warp Step, Braced Fire, Warp Discharge, False
  Visions, Veil of Fate, Crimson Storm, Bolt of Change.
- **Not tried yet:** Hollow Armour, Smoke Launchers and Warp-Knit Flesh (as the CSM proposal says), and Magnus' shorter waiting times for others. If
  that does not work, the CSM's numbers for Abaddon take its place: 10 % more damage dealt, 10 % less taken.
- **Cabal Doombolt** is made for one caster. If all three of the squad cast it, each gets a third. The test also shows whether they are seen
  afterwards, as after a normal attack.
- **Spells are refused in melee** to whoever can be held there: the Cabal Sorcerers have to step back first. Magnus and the Lord of Change cannot
  be held.
- **Magnus' gesture:** his model has a casting clip, but the spell may not call it. Then he casts standing still, until the clip is tied to it.
- **The computer player** does not buy Magnus, so the test has to put him on the field.
- **The Lord of Change** moves like a bike and only Heralds can join him, because his donor rides one. Here that fits.
- **On your machine:** your better Terminator, Dreadnought and Aspiring Sorcerer from Space Marine 2 have no second weapon; the pack's own model
  would stand beside them. Your Herald is a sorcerer on a disc, and he would lead the Screamers.
- **Looks:** the buffs on oneself show no effect of their own, except the Smoke Launchers ([abilities-plan.md](../abilities-plan.md#smoke-30-december)), and False Visions shows the red ring of its stock ability,
  no visions.
- **Considered, left out:** calling Screamers through the Lord of Change (the Bolt fits him better, and the pack is strong enough); a healing or
  regrowing passive for the Rubrics (it would work unasked and cost price); a spell in place of the Tzeentch Sorcerer's Killing Shot.

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "CSM" = the Chaos Space Marines' sculpt in this pack's
colours, "shared" = drawn once for all packs.

**Look:** deep blue armour, bright gold trim, turquoise, bone, and a cyan glow that turns violet. Stratagem sky: black to deep blue with violet
and pink fire.

### Upgrades: 49 pictures, 13 own

| Group | CSM | Own |
|---|---|---|
| Points (6), buildings (3), tanks (4), Rubric Marines (3), Havocs (1) | all 17 | - |
| Leaders of squads (2) | - | khopesh with plasma pistol, khopesh with hand flamer |
| Scarab Occult Terminators (2), Dreadnought (2), Deceiver (2) | all 6 | - |
| Cabal Sorcerers (2) | - | warp lance, witchfire; the Screamers' Herald takes the same two |
| Scarab Occult Lord (6) | three weapons | bonuses: Warp-Fed Wards, Ensorcelled Plate, Warp-Charged Blade |
| Exalted Sorcerer (1) | staff | - |
| Lord of Change (6) | Aura of Dread | staff of change; bonuses: Talons of Change, Winged Onslaught, Death Foreseen, Thread Cut Short |
| Tzeentch Sorcerer (9) | three bolt pistols, five bonuses | Victory Foreseen |

The fiftieth open upgrade, *Shroud of Shadow*, takes the sign `abi_stealth`.

### Research: 19 pictures from 16 signs, all shared

The same 19 as all ten Space Marine packs, listed in the [CSM proposal](csm.md). Only three names differ: Burning Ambition (`contempt`), Warded Flesh
(`health`), Bladed Discs (`melee`).

### Stratagems: 6 pictures, 1 own

Heldrake Strike, Warp Storm, Dark Favour, Curse of Chaos and Warp Sight are the CSM's. Own: Scarabs from the Warp, a crested Scarab Occult helmet.

### Abilities: 28 pictures, 2 own

15 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Shroud of Shadow |
| `abi_regrow` | figure rising out of a broken one | Fleshchange |
| `abi_income` | the research sign's drop | Praise the Changer |
| `abi_grenade` | grenade | Frag Grenades, Frag Launcher |
| `abi_shot` | muzzle flash | all overcharged shots, Killing Shot |
| `abi_missile` | missile, nose up | Havoc Launcher (in the tables, no unit has it now) |
| `abi_strike` | blade through a plate | Warpfire Bolts |
| `abi_frenzy` | three quick strokes | Braced Fire |
| `abi_leap` | arc with landing mark | Swoop, Call the Screamers |
| `abi_blink` | figure, faded and solid | Warp Step, Warp Withdrawal |
| `abi_screen` | shield in a haze | Hollow Armour, Smoke Launchers, Warp Shield, Fate Denied |
| `abi_weaken` | broken blade in a ring | False Visions, Crushing Doom |
| `abi_rally` | raised blade with rays | Crimson King's Command, Call to Slaughter, Whispered Secrets |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Burning Sigil |

- **9 from the CSM:** Doombolt (also Cabal Doombolt), Doombolt: Warp Lightning, Chains of Torment, Lord's Retinue, Retinue: Hardened, Warptime,
  Sorcerer's Coven, Coven: Warp Fury, Court of Change (their Bearer's Congregation).
- **1 from the Daemons:** Bolt of Change. **1 from the Guard:** Warp Discharge (their Psychic Storm, the same effect).
- **2 own:** Crimson Storm (a single eye in lightning), Threads of Fate (threads running through a hand). Crimson King's Design takes the picture of
  Threads of Fate if the panel shows it.

Ground for the signs: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
