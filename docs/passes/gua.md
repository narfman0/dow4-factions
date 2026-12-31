# Imperial Guard: abilities and icons

Pack `gua`, Adeptus Mechanicus rules. Proposal and approval ("yes" to every recommendation) 2026-12-30. **Built and tested in matches on
2026-12-30**, not in a release yet; it needs a shared plugin newer than 0.4.7. What came out of it: [Result](#result). Method, limits and icon
style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). The proposal was worked out from the pack's tables, its models
and the game's data (Patch 2), without a match. Shared things have the names of the [Dark Eldar](dke.md), [Daemons](dae.md) and [Tau](tau.md)
proposals; the Tau ride the same Mechanicus units.

## Result

| | |
|---|---|
| Abilities | all 9 new and 7 swapped ones are in, with own names and texts, and each was used in a match. What was measured and what not stands below |
| Computer player | uses every one of them. Castellan, Commissar, Chimera and Basilisk were put on the map for it: it does not build them |
| Names | the table "Names left over" is in; `tools/text_check.py`: 0 names, 0 texts, 0 slips |
| Icons | `tools/icon_check.py`: 0 open. 77 own pictures, 63 of them seen in a match; the rest are the game's own Guard ones, listed under `keep` |
| Prices | unchanged. Simulator, against all four stock factions: -2 % (+-1) before and after. It counts *Fresh Recruits* (it works unasked), not the abilities on a button |
| Models | none new or changed |

**Different from the plan:**

- **Terrifying Visions** and **Psychic Storm** keep the place and the equipment of the donor's two abilities; only what they do is swapped.
- **The pictures of the game** needed one addition for all packs: `icons` in `units.json` also takes a picture by its key (`atlas$$name`).
- **Plugin change for all packs:** a weapon that only an ability fires is no longer copied when a unit's `damage` or `ap` is scaled. The ability
  looks for its weapon by the game's id and would find none in the copy. Such a weapon now keeps the game's damage. In the test no ability
  missed its weapon (`failed to find its SharedAimBoneWeapon`: 0).
- **Six places in the WARGEAR row** on Shock Troops, Infantry Platoon, Heavy Weapons Team and Armoured Sentinels: the row is drawn at 84 %. It
  fits and can be read, with the menu open too, and also when the Commissar has joined and the squad's row stands under his.
- **No smoke was to be seen** from the Smoke Launchers. It is there since the evening of 30 December: [abilities-plan.md](../abilities-plan.md#smoke-30-december).

**Found in the test and repaired:**

- **Three buttons showed a unit card:** the Basilisk's gun, and the emplacement's flamer and plasma refits. The gun has a picture of its own now, the
  refits take the game's Guard flamer and plasma gun. `tools/icon_check.py` cannot see such a case: an upgrade under `drop` counts as gone, but a
  weapon the unit starts with is still shown; and it lists by picture, so two upgrades that share one hide each other.
- **The test order `attach` could stop a match** (`plugin/PlayerOrders.cs`): given to a commander whose squad had already joined him by his button, it tied
  the two in a ring and the simulation died without a word. It does nothing now when one of them is joined. Only a test can give that order.

**Seen in the game** (runs in `out/runs/`, film and pictures in `out/passes/gua/`):

- `guapass-film1` (plugin `c2c684ff`): 11 scenes by order; all 11 abilities started. Thick Skulls and Smoke Launchers bring the damage taken to x0.65, Stand
  Fast! to x0.75. The Basilisk's salvo comes down on the squad it is aimed at. A Lance Charge of five riders took 140 of 1400 health from one mob, with
  the shots around it in that number.
- `guapass-ai1` (same plugin): the computer player with every unit; won after 122 s of play. Uses: For Cadia! 7, Stand Fast! 7, Overcharged Shot 6, Target
  Spotted 10, Overwatch 9, Suppressing Fire 6, Storm Assault 4, Thick Skulls 4, Smoke Launchers 6, Lance Charge 6, Frag Grenades 9, Fresh Recruits 29,
  Earthshaker Salvo 4, Psychic Storm 4, Terrifying Visions 3. Targets of Target Spotted take x1.15.
- `guapass-final` (plugin `db228afa`): panels, tooltips and menus of every unit and building. Castellan and Commissar join by their own button. Lead by
  Example takes the Shock Troops from x0.85 to x0.75, Stand Fast! on top to x0.50. The x0.85 is the Lord General's
  Voice of Command, which does reach the pack's squads. An Infantry Platoon cut from 20 men to 7 had 10 again after 30 s, with nobody giving an order.
- `guapass-short` (plugin `b413cc33`, pack `2c699c5`): the three repaired pictures; For Cadia! lifts the Ogryns from 4.8 to 6.0 m per second; Frag Grenades, the
  Rogal Dorn's cannon and Overcharged Shot by order.

No plugin fault in any of the four. `guapass-panels1` and `guapass-last` are the two matches that stood still on the `attach` order.

**Not proven:** how hard a full squad's Lance Charge hits; Iron Discipline's protection from psychic attacks (it starts, but nobody attacked that way);
the +15 % damage of For Cadia! and Lead by Example, the slowing by Suppressing Fire and Overwatch and Overwatch's faster fire were not
measured. 14 own pictures were not on screen in these matches, most of them second and third steps.

**Not this pass:** every pack's cards stand on the same purple ground (`tools/make_cards.py`), which looks foreign in the Guard's green build menu.

## Summary

- **New (9):** Shock Troops *Frag Grenades*, Infantry Platoon *Fresh Recruits* (passive), Heavy Weapons Team *Suppressing Fire*, Kasrkin *Storm
  Assault*, Ogryns *Thick Skulls*, Rough Riders *Lance Charge*, Scout Sentinel *Target Spotted*, Armoured Sentinels *Overwatch*, Leman Russ family
  and Chimera *Smoke Launchers*.
- **Swapped (7):** Basilisk *Earthshaker Salvo*, Castellan *For Cadia!* and *Lead by Example*, Commissar *Stand Fast!* and *Iron Discipline*,
  Primaris Psyker *Terrifying Visions* and *Psychic Storm*.
- **Kept:** Enginseer, Rogal Dorn, Baneblade, everything of the Lord General, all other abilities of the Psyker; some get a better name.
- **Found on the way, by the game's data:** the orders of Castellan and Commissar reach none of the pack's squads, and the Basilisk's button
  fires a gun it does not have. The swaps repair both.
- **The player loses:** the Psyker's fast repair of vehicles. The Enginseer still repairs.
- **Icons:** 77 new pictures. 24 upgrades and 5 stratagems drawn for this pack, 24 research signs, 24 for abilities (14 of them shared by all
  packs). Nine pictures the game has for its own Guard are used as they are. No Mechanicus picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Castellan and Commissar have the same two abilities from the campaign, and neither helps your squads. Give each two of his own? | **Yes.** The Castellan drives the men forward, the Commissar makes them hold. That also gives a reason to buy both. |
| 2 | Shall the Commissar shoot one of his own men to steady the rest? | **Not now.** No stock ability does it, so it would be new plugin code. *Stand Fast!* does his job without it. |
| 3 | The Psyker heals tanks and buildings (*Mending Trance*), three times as fast as the Enginseer. Swap that for a spell that weakens enemies? | **Yes.** Repair is no psyker's work. The Tyranids' Hive Tyrant has the same spell, seen working. |
| 4 | Rough Riders are invisible from a distance until they attack, like the donor's assassins. Keep that? | **Yes**, renamed Outriders: ambush and charge go well together. Taking it away needs a small plugin addition. |
| 5 | The game has pictures of its own for Guard weapons and larger squads, in green metal and gold. Use them instead of drawing ours? | **Yes.** They fit, and ours will be drawn to match them. Three of them need a small plugin addition, else I draw those three. |
| 6 | Raise prices for the new abilities? | **No, unless the simulator says so.** It has the Guard at -2 % (stock Orks +2 %, their donor 0). Only *Fresh Recruits* works unasked on an ordinary squad; if it lifts the pack above +2 %, the Platoon pays for it. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Cadian Shock Troops | nothing | - | **New: Frag Grenades.** The Space Marines' throw, 25 m, area damage 35, a krak grenade against vehicles. cd 30. |
| Cadian Infantry Platoon | nothing | - | **New, passive: Fresh Recruits.** Lost members come back one by one, free (one per 9 s). |
| Heavy Weapons Team | nothing | - | **New: Suppressing Fire.** Enemies within 45 m: -30 % speed, -15 % damage for 8 s, cd 45. |
| Kasrkin | nothing | - | **New: Storm Assault.** 8 s of +25 % damage and +4 armour penetration, cd 40. |
| Ogryns | nothing | - | **New: Thick Skulls.** 8 s of -35 % damage taken, cd 45. |
| Rough Riders | nothing to use | - | **New: Lance Charge.** Charge up to 35 m, knocks enemies down, cd 35. |
| | "Stealth": unseen from a distance | half | Keep, renamed Outriders (decision 4). |
| | "Ride Through", passive: -10 % melee damage taken | yes | Keep. |
| Scout Sentinel | nothing | - | **New: Target Spotted.** Enemies within 50 m take 15 % more damage for 10 s, cd 45. Several count once. As the Tau's Markerlights. |
| Armoured Sentinels | "Hold the Line", passive: -20 % damage taken | yes | Keep, with a text that says so. |
| | "Overwatch": in the tables, but nothing in this pack can switch it on | - | **New under that name:** 10 s of +35 % attack rate, but 60 % slower. cd 40. |
| Leman Russ, Vanquisher, Hydra | nothing | - | **New: Smoke Launchers.** 8 s of -35 % damage taken, cd 45. |
| Chimera | nothing | - | **New: Smoke Launchers**, the same. |
| Rogal Dorn | "Oppressor Cannon Shot": one shot of the big gun, cd 20 | yes | Keep. |
| Basilisk | the same "Oppressor Cannon Shot", but it has no such gun | no | **Swap: Earthshaker Salvo.** The donor's own salvo, which this vehicle does carry: 16 small shells at one target, 70 m, cd 20. |
| Baneblade | "Baneblade Cannon Overcharge": one heavy shot, cd 25 | the effect fits, the name does not | Keep, renamed High-Explosive Shell. |
| | "Hunter-Killer Missile": missiles over 150 m, cd 90 | yes | Keep, renamed Hunter-Killer Missiles. |
| Techpriest Enginseer | "Field Repair", joining Armoured Sentinels | yes | Keep. |
| Servo-Skull | sent out by the Psyker for 45 s, uncovers fog and hidden units | yes | Keep. |

### Officers

Bought at the Infantry Barracks, both can join a Cadian squad.

| Officer | Now | Fits? | Proposal |
|---|---|---|---|
| Cadian Castellan | "Voice of Command": +100 % damage, -20 % damage taken for 20 s, but only for units the game counts as its own Guard. The pack's squads count as Mechanicus. | the name yes, the effect is lost | **Swap: For Cadia!** Guard within 25 m: +20 % speed, +15 % damage for 10 s, cd 45. |
| | "Ork War Veteran", passive: something against Orks, from the campaign | no | **Swap, passive: Lead by Example.** The squad he has joined deals 15 % more and takes 10 % less damage. |
| Commissar | the same "Voice of Command" | the same | **Swap: Stand Fast!** Guard within 25 m take 25 % less damage for 10 s, cd 50. |
| | the same "Ork War Veteran" | no | **Swap, passive: Iron Discipline.** The squad he has joined resists psychic attacks and status effects. |
| | "Supercharge Plasma Gun": one strong shot, cd 40 | the effect fits, the name does not | Keep, renamed Overcharged Shot: he carries a pistol. |

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Lord General | "First Rank, Fire!": one unit gets +3 armour, +3 armour penetration, +30 % attack rate for 30 s | yes | Keep. |
| | "Voice of Command": Guard within 20 m deal 25 % more and take 15 % less damage | yes | Keep. With decision 1 he is the only one with that name. |
| | "Command Squad", "Larger Command Squad", "Aimed Volleys", "Veteran Instructors", "First Rank, Fire!: Extra Charges" | yes | Keep. |
| Primaris Psyker | "Psychic Storm": stops vehicles around him for 4 s, next to no damage to anybody else, cd 80 | half | **Swap, name kept:** area damage 70 within 15 m, vehicles stopped 4 s, cd 60. |
| | "Mending Trance": heals vehicles and buildings fast | no | **Swap: Terrifying Visions.** Enemies within 30 m deal 35 % less damage for 10 s, cd 50 (decision 3). |
| | "Mind Lash": a switch, he deals 40 % more and takes 30 % more damage | the effect fits, the name does not | Keep, renamed Open to the Warp. |
| | "Servo-Skull", "Prescience", "Warp-Charged Strikes", "Warp Flame", "Iron Will" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Mechanicus word any more. These are wrong for what they stand on:

| Where | Now | New | Why |
|---|---|---|---|
| Lord General's guns | Bolt Pistol, Relic Bolter, Plasma Gun | Wrist Bolter, Wrist Storm Bolter, Wrist Plasma Gun | his gun sits on his forearm |
| Lord General, stronger in melee | Power Sword | Lightning Claw | that is what he carries on the other hand |
| Psyker's second gun, fast, against infantry | Laspistol | Witchfire | he carries only his staff and throws lightning |
| Psyker's third gun, long range, against heavy armour | Plasma Pistol | Warp Lance | the same |
| Castellan's description | plasma pistol and power sword | plasma pistol and chainsword | that is what he carries |
| Psyker's description | Adaptable explorator, Can fit additional weaponry | Sanctioned battle psyker, Lengthens a squad's range | the donor's words |
| Stratagem: less damage taken, enemies near your units are hurt | Inspired Volley | Not One Step Back | no volley in it |
| Role of Leman Russ, Vanquisher, Hydra | ... Walker | Battle Tank, Tank Hunter, Anti-Aircraft Tank | they have tracks |
| Role of the Baneblade | Super-Heavy Walker | Super-Heavy Tank | |
| Role of the Armoured Sentinels | Elite Constructs | Heavy Walkers | |
| Role of the Basilisk | Vehicle | Artillery | |
| Text of the research Spotter Range | Auger Vision | Spotter Vision | the donor's word; Tau have the same place |
| Label in a tooltip | Relay Production Costs | Vox Relay Production Costs | the donor's word; Tau have the same place |

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Fresh Recruits, Suppressing Fire, Storm Assault, Overwatch, For Cadia!,
  Terrifying Visions, Psychic Storm.
- **Not tried yet:** Target Spotted (more damage taken, laid on enemies), Thick Skulls, Smoke Launchers and Stand Fast! (less damage taken), Lead by
  Example and Iron Discipline on an officer, Frag Grenades on another faction's squad.
- **Lance Charge:** each rider may land his own hit of 150, as with the Dark Eldar's Reavers. If a full squad hits too hard, it gets the leap's
  numbers instead.
- **The two faults above** are read from the data (the order's buff asks for the game's Guard; the gun is not on the Basilisk's vehicle), not seen
  in a match. The first test run shows them before anything is changed.
- **Officers joining a squad** is in the tables, but no log of a run shows it yet. Two of the new abilities hang on it, so it gets tested first.
- **The computer player never builds** Castellan, Commissar, Chimera or Basilisk. The test puts them beside its base to see it use their
  abilities. Teaching it to buy them is a task of its own.
- **Chimera:** the pack takes every upgrade off it, which would take the smoke off again. That entry has to name the upgrades instead.
- **Looks:** the buffs on oneself show no effect of their own, so there is **no smoke to see** from the Smoke Launchers unless a fitting stock
  effect turns up. The Basilisk's salvo may look like rockets.
- **Outriders** hangs on an upgrade that belongs to Space Marine units as well; the same small plugin addition as for the Tau's Kroot.
- **Considered, left out:** the campaign's Grenade Barrage for the Platoon's grenade launchers. It asks for the game's own model, and the pack
  uses a copy with other numbers.

## Icons

From `tools/icon_check.py`: 66 open pictures (27 show a unit card in place of the upgrade or research, 1 a card as stratagem, 36 are the
Mechanicus', 2 the game's own Guard ones), and the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" =
drawn once for all packs, coloured per pack.

**Look:** olive green metal, brass and gold trim, dark steel, a cold white-blue glow: the look of the game's own Guard pictures. Stratagem sky:
gunsmoke grey to burning orange.

### Upgrades: 24 pictures, own, from 19 sculpts

| Group | Pictures |
|---|---|
| Points (6) | Listening Post I to III: one post with stage marks; Plasma Generator I to III: one generator with stage marks |
| Emplacements (2) | heavy bolter, lascannon |
| Tanks (3) | battle cannon, Vanquisher cannon, Hydra autocannons |
| Heavy Weapons Team (1) | lascannon (the emplacement's sculpt) |
| Lord General (6) | weapons: wrist bolter, wrist storm bolter, wrist plasma gun, lightning claw; bonuses: Aimed Volleys, Extra Charges |
| Primaris Psyker (6) | weapons: force staff alone, with a lash, with witchfire, with a lance of light; bonuses: Warp-Charged Strikes, Warp Flame |

Three more open upgrades, *Field Repair*, *Psychic Storm* and *Terrifying Visions*, take the picture of their ability.

### Research: 24 pictures, all shared

The same 24 as the Tau need, with the same signs:

| Sign | Here on |
|---|---|
| `price_squad` (with one to three marks) | Enginseer Detachment I to III |
| `price_building` | Prefabricated Defences |
| `resource` | Efficient Logistics |
| `ranged` | Cadian Marksmanship |
| `veteran` | Veteran Regiments |
| `health` | Scout Sentinel Refit |
| `guard` | Ogryn Ration Bonus |
| `repair` | Munitorum Repair Crews, Vehicle Repair Crews |
| `vision` (new with the Tau) | Spotter Range |
| `cover` (new with the Tau) | Dug In |
| `attack_all` (new with the Tau) | Battle Hymns |
| `ranged_heavy` (new with the Tau) | Vehicle Weapon Calibration |
| `more` (new with the Tau) | the nine researches for larger squads |

`more` takes the outline of the unit. The Guard's five: Cadian, gun crew, Ogryn, rider, Sentinel.

### Stratagems: 5 pictures, own

| Stratagem | Subject |
|---|---|
| Earthshaker Barrage | shells coming down on a trench line |
| Not One Step Back | regimental banner over helmets |
| Smoke Barrage | tank half hidden in smoke |
| Gun Platform Drop | Valkyrie with a gun slung under it |
| Baneblade Deployment | Baneblade, nose on |

### Abilities: 24 pictures

14 shared signs. 12 have the names and subjects of the other proposals, two are new:

| Sign | Shows | Here on |
|---|---|---|
| `abi_grenade` | grenade | Frag Grenades |
| `abi_regrow` | figure rising out of a broken one | Fresh Recruits |
| `abi_charge` | wedge breaking a line | Lance Charge |
| `abi_strike` | blade through a plate | Storm Assault |
| `abi_frenzy` | three quick strokes | Overwatch |
| `abi_screen` | shield in a haze | Thick Skulls, Smoke Launchers, Stand Fast!, Hold the Line |
| `abi_weaken` | broken blade in a ring | Suppressing Fire, Terrifying Visions |
| `abi_rally` | raised blade with rays | First Rank, Fire!, For Cadia! |
| `abi_volley` | fan of shots | Earthshaker Salvo |
| `abi_missile` | missile, nose up | Hunter-Killer Missiles |
| `abi_repair` | the research sign's tool | Field Repair |
| `abi_stealth` | hooded figure, half drawn | Outriders |
| **`abi_shot`** (new) | muzzle flash | High-Explosive Shell, Overcharged Shot; fits every overcharged shot of a gun |
| **`abi_mark`** (new) | figure in a target ring | Target Spotted; fits every ability that marks an enemy |

10 own: Psychic Storm, Servo-Skull, and in a hexagon as lasting bonuses: Command Squad (also Lead by Example), Larger Command Squad, Veteran
Instructors, Voice of Command, Prescience, Open to the Warp, Iron Will, Iron Discipline. Ground for the others: the dark disc with a glowing rim
from the Dark Eldar proposal.

### Keep

- **Nine pictures the game made for its own Guard** (decision 5), on 11 places:

| Picture | On |
|---|---|
| plasma gun | Shock Troops (there already), Kasrkin |
| grenade launcher | Infantry Platoon (there already) |
| flamer | Kasrkin |
| multilaser | Scout Sentinel |
| missile launcher | Scout Sentinel, Armoured Sentinels |
| plasma cannon | Armoured Sentinels |
| winged skull with one or two marks | larger squads I and II, all units |
| firing cannon | Rogal Dorn, Oppressor Cannon Shot |

Multilaser, missile launcher and plasma cannon hang on no upgrade of the game, which is why they need the plugin addition.

- **Buildings:** all nine in the build menu show the pack's own cards already.
- **Nothing of the Mechanicus'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
