# Tau Empire: abilities and icons

Pack `tau`, Mechanicus rules. Proposal and approval ("yes" to every recommendation) 2026-12-30. **Built and tested in matches on 2026-12-30**, not in
a release yet; it needs a shared plugin newer than 0.4.7. What came out of it stands first, the proposal below it as it was approved. Method, limits
and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Shared things have the names of the
[Dark Eldar](dke.md) and [Daemons](dae.md) proposals.

## Result

**As approved, except where it says so here.** Every unit is either marked "Keep" in the table below or has its new ability.

| | |
|---|---|
| Abilities | all 8 new and 2 swapped ones are in, with own names and texts, and each was seen working |
| Computer player | uses every one of them, and the kept ones of the Hammerhead and the Riptide |
| Icons | 88 pictures; `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the match showed (`--census`). 75 of the 88 were shown in the runs |
| Names | the table "Names left over" is in; `tools/text_check.py`: 0 slips |
| Tables | `tools/pack_check.py`: no problem; `tools/selftest.py`: 321 of 321 |
| Prices | unchanged. Simulator, run again on the finished pack: +2 % (±1) against all four stock factions, as before. It counts no ability on a button |
| Models | none new. The Hammerhead's two models changed places |

![Wargear of the Commander, the Ethereal and the Crisis Battlesuits; research; turret upgrades](https://raw.githubusercontent.com/narfman0/dow4-tau/main/docs/panels.jpg)

**Different from the plan:**

- **The escort stays Fire Warriors** (decision 1 was overtaken). *Drone Escort* is therefore called *Bodyguard*, *Added Bodyguards* keeps its name, and
  the icons show Fire Warriors, not drones.
- **The Hammerhead's Seeker Missile** had lost its weapon through the pack's damage factor, as the code reads. Fixed for all packs in the Imperial
  Guard's pass; it now fires, with the stock damage, without the tank's +15 %.
- **Roles:** Piranha and Sky Ray are called skimmers, no longer walkers.
- **Trample** deals a quarter of the stock charge's damage, as the Dark Eldar's Razor Pass had to be cut too.
- **Markerlights and the new self buffs** use rules for the computer player that worked for the Dark Eldar or the Tyranids, not `melee_damage`.

**Found in the test and repaired, for all packs:** Markerlights did nothing. The computer player used them 12 times and no enemy took more damage.
The game passes over a buff that counts once (`"stack": false`) when the whole buff carries a certain mark, which the ability it is copied from does.
The plugin now puts the mark where the game's own auras have it (`7515fbc`, `plugin/Abilities.cs`). The Imperial Guard's Target Spotted and the
Daemons' Corroding Fog are built the same way.

**Seen in the game** (runs in `out/runs/`, film and pictures in `out/passes/tau/`; no plugin fault in any of them):

| Run | Plugin | What |
|---|---|---|
| `taupass-panels` | `0ad0198d` | Every unit and both commanders with their buttons, the ability tooltips, eight wargear menus, three stratagems. Six places in a row fit, with the menu open too |
| `taupass-ai` | `0ad0198d` | Computer player, won after 234 s. It was given one of each unit, and the Ethereals' equipment by order; the use was its own: Markerlights 12 times, Nova Charge 10, Diving Strike 8, Photon Grenades, Jet Pack Jump, Missile Salvo, Storm of Fire and Calm of Tides 6 each, Braced Fire and Seeker Missile Strike 4, Trample 3, Hit and Run and Seeker Missile 2 |
| `taupass-film` | `0ad0198d` | Twelve abilities by a player's order, all started. The battlesuits' jump was left out by a mistake in the test script, and is in the next run |
| `taupass-final` | `0d7d81a6` | After the repair: jump and Markerlights, both Hammerheads, the Piranha's speed, the other two stratagems, research of the headquarters and barracks, turret upgrades |
| `taupass-final2` | `6438cfe3` | The same once more on the state that was pushed, because another pack's change to the same file had come in |

Measured in these runs:

- **Markerlights:** all three enemy squads took 1.15 times the damage, for 10 s. **Calm of Tides:** 0.7 times, for every Tau unit in reach.
- **Hit and Run:** 13.1 m/s instead of 9.3, and 0.75 times the damage taken.
- **Jet Pack Jump** 30 m and **Diving Strike** 35 m, to the place ordered; the jump works on the suits, so the Necron fallback was not needed.
- **Target Lock** switches no gun off, neither on the flamer nor on the fusion blaster suits: the game looks for the guns by the Mechanicus' names and the
  pack's have their own. The text "Increases all damage dealt" is right. The suits lose the Shield Generator's protection with it, as they should.
- **Hammerhead:** the ion cannon has the short thick barrel, the railgun the long rails, on the field and in the panel.
- **Kroot Fieldcraft** shows its own name, text and picture.

**Not proven:** the strength of Photon Grenades, Storm of Fire, Braced Fire and Missile Salvo in a fight (their numbers are set by the log, not measured);
Switch Support System with a Builder Drone inside the suits; that several Pathfinder squads count once. Not shown on screen: the pictures of *Bodyguard*
and *Shared Sight*, of the Plasma Generator's three stages, Listening Post I and III, Builder Drone Detachment III and the second stage of five squad researches.
Nobody clicked a button with a mouse. No dead copies of vehicles were looked for (task #52).

**Weak spots:** Photon Grenades and Markerlights are a bright red burst on every enemy in reach, a stock effect whose colour cannot be changed. The buffs on
oneself show nothing on the unit, and jumping units glide in their pose. No stratagem was used in these runs, only its picture
and place looked at: that they work is task #54.

**The matches again:** `tools/pass_test_tau.sh film|panels|ai|final`.

## Summary

- **New (8):** Fire Warriors *Photon Grenades*, Pathfinders *Markerlights*, Vespid *Diving Strike*, Crisis Battlesuits *Jet Pack Jump*, Krootox
  *Trample*, Broadsides *Braced Fire*, Piranha *Hit and Run*, Sky Ray *Missile Salvo*.
- **Swapped (2):** the Ethereal's *Storm of Fire* and *Calm of Tides* now help the army around him, not only himself.
- **Kept:** Kroot, Builder Drone, Hammerhead, Riptide, everything of the Tau Commander, all other abilities of the Ethereal.
- **The player loses:** the Ethereal's shock wave that stops vehicles, and his switch for more damage dealt and taken.
- **Put right:** several weapons have the wrong name for what they do. The Hammerhead's railgun is the one for infantry, its ion cannon the one for
  tanks; the Commander's burst cannon and fusion blaster are the wrong way round too.
- **Icons:** 88 pictures. 37 upgrades and 5 stratagems drawn for this pack, 24 research signs (8 signs exist, 5 are new), 22 for abilities. No
  Mechanicus picture stays, nor the one Space Marine picture on the Kroot.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | The Commander's two bodyguards fight but are invisible: drawn as Fire Warriors they stood inside his battlesuit. Draw them as drones at his shoulders? | **Yes.** The ability is called Drone Escort already, and the drone model exists. Only a table entry, but nobody has seen it: you get a picture first. Else they stay invisible. **Overtaken 2026-12-30:** the owner wants the Fire Warriors; they are visible again and stand clear of him (`docs/requests.md`, "The Tau Commander's escort"). |
| 2 | The Ethereal's shock wave stops vehicles for 4 s. Swap it, and his damage switch, for two auras that strengthen Tau near him? | **Yes.** He is a leader, not a weapon. The pack then has no way to stop vehicles; its railguns and missiles deal with them. |
| 3 | Hammerhead: exchange names and models of its two guns, so that the railgun is the one against vehicles? | **Yes.** No new art, both models exist. New Hammerheads then roll out with the ion cannon, and the railgun is the upgrade. |
| 4 | Raise prices for the new abilities? | **No.** The simulator has Tau at +2 % (stock Orks +2 %, their donor 0), real fights at -3 % (±8). It cannot count abilities somebody has to use, and none of the new ones works unasked. It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Fire Warrior Strike Team | nothing | - | **New: Photon Grenades.** Enemies within 30 m: -20 % speed, -20 % damage for 6 s, cd 45. |
| Pathfinders | nothing | - | **New: Markerlights.** Enemies within 50 m take 15 % more damage for 10 s, cd 45. Several count once. |
| Kroot Carnivores | "Stealth": unseen from a distance | yes | Keep, renamed Kroot Fieldcraft. |
| | "Hunter's Reflexes", passive: -10 % melee damage taken | yes | Keep. |
| Vespid Stingwings | nothing | - | **New: Diving Strike.** Jump onto the enemy, 35 m, cd 30. |
| Builder Drone | "Field Repair", joining Crisis Battlesuits | yes | Keep. |
| | "Switch Support System" (bought): changes the suits it has joined from Shield Generator to Target Lock | yes | Keep. |
| Crisis Battlesuits | nothing to use | - | **New: Jet Pack Jump.** 40 m, to any place or onto the enemy, cd 35. |
| | "Shield Generator" (-20 % damage taken) or "Target Lock" (+30 % damage dealt, by its text standing still) | yes | Keep. |
| Krootox Riders | nothing | - | **New: Trample.** Charge up to 30 m, knocks enemies down, cd 35. |
| Broadside Battlesuits | nothing | - | **New: Braced Fire.** 10 s of +35 % attack rate and +3 armour penetration, but 60 % slower. cd 40. |
| Piranha | nothing | - | **New: Hit and Run.** 6 s of +40 % speed and -25 % damage taken, cd 35. As the Dark Eldar's Hellions. |
| Sky Ray | nothing | - | **New: Missile Salvo.** 8 s of +35 % attack rate, cd 40. |
| Hammerhead | "Seeker Missile": missiles at one target, cd 20 | yes | Keep. |
| Riptide | "Nova Charge": one overcharged shot, cd 25 | yes | Keep. |
| | "Seeker Missile Strike": missiles over 150 m, cd 90 | yes | Keep. |
| Marker Drone | sent out by the Ethereal for 45 s, uncovers fog and hidden units | yes | Keep. |
| Earth Caste Overseer | - | - | Leave: a campaign unit of the donor, no building makes it in a skirmish. |

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Tau Commander | "Command and Control": one unit gets +3 armour, +3 armour penetration, +30 % attack rate for 30 s, three charges | yes | Keep. |
| | "Drone Escort": he and his squad deal 25 % more and take 15 % less damage | yes | Keep. The escort is Fire Warriors, not drones (decision 1), so the name needs a look. |
| | "Added Bodyguards": two more of them | yes | Keep; Added Drones with decision 1. |
| | "Command and Control: Extra Charges", "Markerlit Targets", "Battle Records", "Bonding Ritual" | yes | Keep. |
| Ethereal | "Storm of Fire": shock wave around him, stops vehicles for 4 s, cd 80 | no | **Swap, name kept:** Tau within 30 m deal 30 % more damage for 10 s, cd 45 (decision 2). |
| | "Calm of Tides": a switch, he deals 40 % more and takes 30 % more damage | no | **Swap, name kept:** Tau within 30 m take 30 % less damage for 10 s, cd 50 (decision 2). |
| | "Sense of Stone": heals fast when badly hurt | yes | Keep. He still picks one of these three. |
| | "Marker Drone", "Shared Sight", "Blade Mastery", "Flamer Drone", "Repair Drone" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Mechanicus word any more. These are wrong for what they stand on:

| Where | Now | New | Why |
|---|---|---|---|
| Hammerhead, first gun: against infantry, area damage, slow | Railgun | Ion Cannon | decision 3 |
| Hammerhead, second gun: against vehicles, long range | Ion Cannon | Railgun | decision 3 |
| Commander, gun against most targets, fast | Fusion Blaster | Burst Cannon | the two were the wrong way round |
| Commander, gun against armour, slow | Burst Cannon | Fusion Blaster | |
| Crisis Battlesuits, long-range gun against vehicles | Burst Cannon III | Crisis Suit Fusion Blasters | there is no I or II, and the model carries a fusion blaster beside the burst cannon |
| Broadsides, short-range weapon that ignores cover | Plasma Rifles | Smart Missiles | the model has no plasma rifle but missile pods; the two combined names follow |
| Ethereal's guns | Pulse Pistol, Pulse Carbine | Gun Drone, Missile Drone | he carries only his staff; the second is good against heavy armour |
| Kroot | Stealth | Kroot Fieldcraft | the name the pack meant to give, on a key the game does not use |
| Stratagem: less damage taken, enemies near your units are hurt | Markerlight Network | Kauyon | no markerlight in it; the patient trap is the Tau's own word for it |
| Research | Markerlight Range | Drone Sensor Range | it lengthens the network's sight, and Markerlights are now an ability |
| Its texts | Auger Vision | Drone Sensors | the donor's word |
| Research: only more HP and larger squads | Stingwing Neutron Blasters | Stingwing Carapace | no weapon in it |
| Label in a tooltip | Relay Production Costs | Drone Beacon Production Costs | the donor's word |
| Ethereal's description | Adaptable explorator | Spiritual leader | the donor's word |
| Commander's description | Accompanied by Fire Warriors | Accompanied by drones | with decision 1; without it the line goes |
| Shield Generator of the Crisis Battlesuits | no description, only its key | Reduces damage taken | the game has no text for it |

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Photon Grenades, Diving Strike, Trample, Braced Fire, Missile Salvo, Storm of Fire,
  Calm of Tides.
- **Not tried yet:** Markerlights (more damage taken, laid on enemies), Hit and Run (speed and protection on a vehicle), Jet Pack Jump (so far only on
  infantry; the suits count as vehicles). If the jump fails on them, they get the Necron Wraiths' instead, which moves a squad of vehicles in the stock game.
- **Jumping drops a Builder Drone** that has joined the suits, and Target Lock with it. That is how the stock jump works; the text will say so.
- **Target Lock:** by the game's data it switches the suits' long-range gun off while it is on, although its text promises more ranged damage,
  and nothing in that data makes them stand still. The test will show what is so, and the text will say it.
- **Kroot picture and name** hang on an upgrade that belongs to the Space Marines' Infiltrators and Eliminators as well. Changing them for the Tau
  player alone may need a small plugin addition. `tools/icon_check.py` does not see this picture and gets fixed. The
  Imperial Guard has the same upgrade on its twin of that unit.
- **Looks:** the buffs on oneself show no effect of their own, and jumping units glide in their pose. Both as with the Tyranids.
- **Considered, left out:** a jump for the Commander: it would tear him from his squad and his escort. Gun drones released by the Piranha: the pack has
  no drone unit that fights.

## Icons

From `tools/icon_check.py`: 68 open pictures (38 show a unit card in place of the upgrade or research, 1 a card as stratagem, 29 are the
Mechanicus'), and the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" = drawn once for all packs,
coloured per pack.

**Look:** ochre armour plates, dark red panels, off-white trim, dark gunmetal, cyan glow. Stratagem sky: deep blue to orange.

### Upgrades: 37 pictures, own, from 24 sculpts

| Group | Pictures |
|---|---|
| Squads (2) | squad larger I and II: Fire Warrior helmet with one or two marks |
| Points (6) | Listening Post I to III: one post with stage marks; Plasma Generator I to III: one generator with stage marks |
| Turrets (2) | drone turret with burst cannon, with missiles |
| Commander (6) | weapons: plasma rifle, Onager Gauntlet, burst cannon, fusion blaster; bonuses: Extra Charges, Markerlit Targets |
| Ethereal (7) | weapons: honour blade, equalizers; one drone sculpt with four fittings: gun, missile, flamer, repair arm; bonus: Blade Mastery |
| Squad weapons (7) | Fire Warriors: pulse carbine; Pathfinders: rail rifle; Krootox: heavy Kroot gun; Broadsides: smart missiles, missile pods; Crisis: flamer, fusion blaster (the Commander's sculpt) |
| Vehicles (7) | Piranha: burst cannon, fusion blaster (both the Commander's sculpts); Sky Ray: velocity tracker missiles, smart missiles (the Broadsides' sculpt), seeker missile rack; Hammerhead: railgun, ion cannon |

The two other open upgrades, *Field Repair* and *Storm of Fire*, take the sign of their ability.

### Research: 24 pictures, all shared

The Imperial Guard needs the same 24.

| Sign | Here on |
|---|---|
| Drawn already: `price_squad` (with one to three marks) | Builder Drone Detachment I to III |
| `price_building` | Prefabricated Defences |
| `resource` | Efficient Logistics |
| `ranged` | Fire Caste Marksmanship |
| `veteran` | Veteran Auxiliaries |
| `health` | Piranha Refit |
| `guard` | Stingwing Carapace |
| `repair` | Structure Repair Drones, Vehicle Repair Drones (two different menus) |
| **New: `vision`**, an eye over an arc | Drone Sensor Range |
| **New: `cover`**, a gun over a wall | Fortified Positions |
| **New: `attack_all`**, gun and blade crossed | Song of the Fire Caste |
| **New: `ranged_heavy`**, a tank's gun | Vehicle Weapon Calibration |
| **New: `more`**, three figures with one or two marks | the nine researches for larger squads |

`more` alone would show the same picture up to five times in the Kroot Shaping Centre. So its figures take the outline of the unit: Fire Warrior, Kroot,
Vespid, Crisis suit, Krootox. Those five outlines are this pack's own; the Guard brings its own five.

### Stratagems: 5 pictures, own

| Stratagem | Subject |
|---|---|
| Orbital Ion Strike | blue beam coming down |
| Kauyon | ring of drones closing around a light |
| Stealth Field | battlesuit half faded |
| Drone Turret Drop | turret falling, thrusters lit |
| Riptide Deployment | Riptide, landing |

### Abilities: 22 pictures

12 shared signs. 8 have the names and subjects of the Dark Eldar proposal, four are new:

| Sign | Shows | Here on |
|---|---|---|
| `abi_leap` | arc with landing mark | Diving Strike, Jet Pack Jump |
| `abi_charge` | wedge breaking a line | Trample |
| `abi_frenzy` | three quick strokes | Braced Fire, Missile Salvo |
| `abi_dash` | runner with speed lines | Hit and Run |
| `abi_screen` | shield in a haze | Calm of Tides, Shield Generator |
| `abi_weaken` | broken blade in a ring | Photon Grenades |
| `abi_rally` | raised blade with rays | Storm of Fire, Command and Control |
| `abi_repair` | the research sign's tool | Field Repair |
| **`abi_stealth`** (new) | hooded figure, half drawn | Kroot Fieldcraft; fits every unit with stealth |
| **`abi_aim`** (new) | crosshair | Target Lock; fits every bonus to shooting that is switched on |
| **`abi_missile`** (new) | missile, nose up | Seeker Missile, Seeker Missile Strike; fits every single heavy shot |
| **`abi_switch`** (new) | two arrows in a circle | Switch Support System; fits everything that changes between two states |

10 own: Markerlights, Nova Charge, Marker Drone (the drone sculpt), Repair Drone (the upgrade's picture on the sign's disc), and as the
Commander's and the Ethereal's lasting bonuses, in a hexagon: Drone Escort, Added Drones, Battle Records, Bonding Ritual, Shared Sight, Sense of
Stone. Ground for the others: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all nine in the build menu show the pack's own cards already.
- **Nothing of the Mechanicus'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
