# Death Guard: abilities and icons

Proposal of 2026-12-30, approved the same day with every recommendation; built the same day, **not tested in a match yet** (branch `pass/dgu`). Pack `dgu`,
Space Marine rules. The proposal below is unchanged; what came out is in "Result".
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Everything is worked out from the
pack's tables, its models and the game's data (Patch 2), no match was run for it. What all five Chaos packs share is settled in the
[Chaos Space Marines proposal](csm.md); it is listed here, but explained there. Other shared names come from the [World Eaters](wea.md),
[Daemons](dae.md), [Dark Eldar](dke.md), [Tau](tau.md) and [Guard](gua.md) proposals.

## Result

**Built as approved, except where it says so here. No match has been run: everything below is from the tables and the offline checks.** The bought
weapons (decision 4) are not in the pack; they wait for the owner's eye.

| | |
|---|---|
| Abilities | all 9 new ones, the swapped one and the 2 changes are in, with own names and texts; Poxwalkers start in melee with their guns silent |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`; 97 pictures, 15 of them sculpted for this pack |
| Names | the table "Names left over" is in; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem; `tools/selftest.py`: 321 of 321 |
| Prices | Plaguebearers and Blight Drones 10 % up, as approved |
| Simulator | +4 % (±1) against all four stock factions, before +8 %; early +7 % (before +12 %), late +1 % (before +5 %) |

**Different from the plan, or worth knowing:**

- **The simulator needs Poxwalkers in melee to be right.** It knows neither that rule nor silent guns, so both were put in by hand for this figure. If the
  new damage counted for their carbines, the pack would stand at +16 %: should they still shoot in a match, that is the first thing to mend. No ability
  is in the figure.
- **Creeping Rot** has the stock ability's numbers: every 5 s a little damage, and 2 armour less for 5 s.
- **Raise the Dead is a piece of equipment** the Herald buys, as his charge was.
- **Plague Marines have six places in the panel**, as the Chaos Space Marines, where the sixth was tried with mouse and key.
- **97 pictures instead of 102:** some things share one.
- **Decision 4 is built and waits outside the pack:** autocannon and flamer on the Terminators, plasma cannon on the Dreadnought, plasma pistol on the Lord, the
  Plague Hulk's flamer arm, the Plague Marine's grenade launcher. The Blight Drones needed more than a table entry: their model has no clip that shows a
  strike, so they got a short dive of our own.

## Summary

- **The idea behind it:** the Death Guard walk slowly through enemy fire, and whatever comes near them rots.
- **New (9):** Plague Marines and Melta Plague Marines *Unfeeling March*, Plague Cleavers *Filth-Caked Blades*, Blight Launchers *Blight Shell*,
  Blightlord Terminators *Warp Step*, Plague Dreadnought *Fire Frenzy*, Plague Hulk *Corroding Fog*, Predator and Vindicator *Smoke Launchers*,
  Plaguebearers and Blight Drones *Creeping Rot* (passive), Mortarion *Death Lord's Endurance* (passive).
- **Swapped (1):** the Herald of Nurgle calls Poxwalkers (*Raise the Dead*) instead of charging.
- **Changed (2):** Poxwalkers fight with their hands, not with guns they do not have. The computer player uses *Dark Sermon* in melee too.
- **Kept:** Rot Raptors, Land Raider, everything of Lord, Plaguecaster and Plague Champion; some get a better name.
- **The player loses:** the Herald's charge, and the Poxwalkers' shooting.
- **Icons:** 102 pictures, only 15 of them drawn for this pack. The rest is shared or taken over from the Chaos Space Marines in this pack's
  colours. No Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | By the tables Poxwalkers have the donor's carbines, and their model has only claws: they stand up to 50 m off and claw the air while bullets hit the enemy. Make them walk up and fight by hand? | **Yes.** It is the worst misfit in the pack. Needs a small plugin addition (start in melee, guns silent). Without it they stay as they are; you can already switch a squad to melee yourself, but its guns go on firing on the way in. |
| 2 | Shall the Herald call a free squad of Poxwalkers every 120 s, in place of *Dark Zeal*, a charge? | **Yes.** As the Chaos Space Marines' decision 2, with the same plugin addition. Without it he keeps the charge. |
| 3 | Poxwalkers, Blight Launchers and Plague Champion are unseen from a distance. The Chaos Space Marines and World Eaters drop that on their loud units. Keep it here? | **Yes**, renamed Shroud of Flies: a dense swarm hides them. It fits this legion, and nobody loses protection. |
| 4 | Show the weapon that is really fired? | **Yes,** together with the Chaos Space Marines' decision 3. A conversion, no new art: autocannon and flamer on the Terminators, plasma cannon on the Dreadnought, plasma pistol on the Lord, and the Plague Hulk's flamer arm (today its gun arm moves for both weapons). Table entries only: the Plague Marine with the grenade launcher, and strikes of the Blight Drones, which show nothing now. You get pictures first. |
| 5 | The pack is too strong: +7 % in the simulator (stock Space Marines +4 %), +6 % (±9) in real fights. | **Decision 1 mends most of it.** With it Poxwalkers hit harder (0.7 instead of 0.45 of the donor's damage), and Plaguebearers and Blight Drones cost 10 % more for *Creeping Rot*, which works unasked: +3 % in the simulator. Without decision 1: the same 10 %, and Plague Marines and Plague Hulk 8 % up: +2 %. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. Plague Spewers cannot be built: that is the Chaos Space
Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks. **CSM** = the same name and numbers as in the Chaos
Space Marines proposal.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Poxwalkers | "Shroud of Shadow": unseen from a distance | the effect fits, the name does not | Keep, renamed Shroud of Flies (decision 3). |
| | shoot with carbines | no | **Changed:** they fight in melee (decision 1). |
| | bought, one of two: "Poxwalkers Comms Array" (+8 % Contagion) or "The Dead Rise" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Spreading Sickness. |
| Plague Marines | "Frag Grenades"; "Champion: Overcharged Plasma" with one of the champion's weapons | yes | Keep. The first is renamed Blight Grenades. |
| | nothing of their own | - | **New: Unfeeling March.** 10 s of -30 % damage taken, but 30 % slower. cd 45. In the place of the CSM's Dark Bargain: these men do not bargain, they just walk on. |
| Plague Cleavers | only the champion's plasma shot | - | **New: Filth-Caked Blades.** 8 s of +25 % damage and +3 armour penetration, cd 40. Those who become Rot Raptors swap it for the jump. |
| Rot Raptors | "Jump Pack Assault", 50 m, cd 25 | yes | Keep. |
| Plaguebearers | nothing | - | **New, passive: Creeping Rot.** Every 5 s enemies within 15 m take a little damage and lose 2 armour for 5 s. Several squads count once. As in the Daemons pack. |
| Blight Launchers | "Shroud of Shadow" | the effect fits, the name does not | Keep, renamed Shroud of Flies. |
| | nothing else | - | **New: Blight Shell.** One heavy shell at up to 50 m, area damage 50, an armour-piercing one against vehicles. cd 30. |
| Melta Plague Marines | nothing | - | **New: Unfeeling March**, the same. Their guns reach 45 m at most, so they have to get there alive. |
| Blightlord Terminators | nothing | - | **New: Warp Step** (CSM). Gone, and there again within 45 m, cd 60. |
| Blight Drones | nothing | - | **New, passive: Creeping Rot**, the same. The Daemons' Blight Drone has a cloud with a button; this one has no place for a button. |
| Plague Dreadnought | "Frag Launcher", or "Plasma Destroyer Overcharge" with the plasma cannon | yes | Keep. |
| | nothing else | - | **New: Fire Frenzy** (CSM). 8 s of +50 % attack rate, but it takes 20 % more damage. cd 45. |
| Plague Hulk | "Frag Launcher" | yes | Keep. |
| | nothing else | - | **New: Corroding Fog.** Enemies within 50 m take 15 % more damage and lose 1 armour for 8 s, cd 50. Several count once. As the Daemons' Blight Drone, in the place of the CSM's Claw Rush. |
| Chaos Predator, Chaos Vindicator | nothing | - | **New: Smoke Launchers** (CSM). 8 s of -35 % damage taken, cd 45. |
| Chaos Land Raider | "Frag Launcher", "Plasma Destroyer Overcharge" | yes | Keep. |
| Plague Spewers | cannot be built | - | Leave. |

Plaguebearers and Blight Drones have no upgrade slots, so Creeping Rot has no button. The units' descriptions will name it.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Mortarion | "Daemonic Roar": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. |
| | "Daemonic Charge": 52 m, three charges | yes | Keep. |
| | nothing passive | - | **New, passive: Death Lord's Endurance.** Death Guard within 25 m take 20 % less damage. The approved name; the bonus it belonged to works only in a campaign mission. |
| Lord of Contagion | "Dark Glory": +75 % melee damage within 30 m for 10 s | the effect fits, the name does not | Keep, renamed Call to Slaughter (CSM). |
| | "Choking Miasma": enemies within 45 m deal 35 % less damage for 20 s, bought | yes | Keep. |
| | "Lord's Retinue", "Retinue: Hardened", "Thickening Rot", "Bloated Resilience", "Great Reaping", "Warp Withdrawal", "Fire Overwatch" | yes | Keep. |
| Malignant Plaguecaster | "Chains of Torment": area damage 120 at 50 m, cd 50, bought | the effect fits, the name does not | Keep, renamed Plague Wind. |
| | "Doombolt", "Doombolt: Warp Lightning", "Warp Shield", "Warptime", "Sorcerer's Coven", "Coven: Warp Fury" | yes | Keep. |
| Herald of Nurgle | "Dark Zeal": charge, 50 m, cd 30, bought | no: he creeps on a slug's body | **Swap: Raise the Dead.** Calls one squad of Poxwalkers, cd 120 (decision 2). The CSM's Gather the Faithful. |
| | "Dark Sermon": +40 % damage within 30 m for 10 s, bought | yes | **Changed:** the computer player uses it in melee too, not only in a firefight. As the World Eaters. |
| | "Litany of Despair": 40 % less damage taken within 30 m for 10 s, bought | the effect fits, the name does not | Keep, renamed Litany of Endurance (CSM). |
| | "Bearer's Congregation": he and his squad deal more melee damage | the effect fits, the name does not | Keep, renamed Herald's Procession: he bears no icon. |
| | "Nurgle's Blessing", "Litany of Slaughter", "Litany of Wrath", "Litany of Defiance", "Bloodied Fervour", "Aura of Dread" | yes | Keep. |
| Plague Champion | "Shroud of Shadow" | the effect fits, the name does not | Keep, renamed Shroud of Flies. |
| | "Killing Shot", "Killing Shot: Honed", "Blight Charge", "Dark Omen", "Champion's Warband", "Warband: Shrouded", "Mark for Death", "Patient Decay" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. Taken over from the CSM or the World Eaters
without a line of their own: Bound Daemon, Raptor Jump Packs, Plasma Cannon: Overcharge, Missile Launcher, and the corrected texts of Warp Lightning,
Dark Sermon and the Lord's damage bonus (here Great Reaping).

| Where | Now | New | Why |
|---|---|---|---|
| Leader of the Plague Cleavers | Skull Champion: ... | Cleaver Champion: ... | skulls are Khorne's; Plague Champion is the commander |
| Leader of the Blight Launchers | Noise Champion: Sonic Carbine | Champion: Rapid-Fire Bolt Pistol | a Noise Marine weapon; he carries a bolt pistol |
| Blight Launchers' upgrade, against vehicles | Blastmasters | Krak Missiles | the same; the model carries a launcher |
| Their role | Sniper Infantry | Long-Range Infantry | |
| Melta Plague Marines' upgrade | Multi-meltas | Heavy Meltaguns | the model carries a meltagun |
| Lord of Contagion's weapons | Daemon Blade; Daemon Maul; Reaper Autocannon | Great Scythe; Rust-Eater Scythe; Heavy Plasma Pistol | he carries a scythe, and his model has a plasma pistol for the third |
| Herald's weapon | Accursed Crozius | Rusted Plague Sword | that is what he carries |
| Plague Champion's guns | Champion's Bolter; Combi-plasma | Champion's Plasma Pistol; Overcharged Plasma Pistol | he carries a plasma pistol; same rule as the approved Blight Plasma Pistol |
| Texts that go with them | "Combi-plasma: Overcharge"; "Fire a specialised bolt" | Plasma Pistol: Overcharge; "Fire an aimed shot" | |
| Poxwalkers, role and description | Light Infantry; Effective at range, High mobility | Melee Horde; Effective in melee, Large squad | with decision 1; they are slower than the donor in any case |
| Blight Drones' role | Melee Infantry | Daemon Engine | as in the Daemons proposal |
| Research, Blight Drones' melee damage | Biker Chainblades | Sharpened Rotors | no bikes here; their rotors do the cutting |
| Research, Terminators sooner | Terminator Muster | Blightlord Muster | |
| Stratagem, reinforcements | Blightlord Terminators Reinforcements | Blightlords from the Warp | clumsy |

"Raptor Champion" is right in this pack: he leads Rot Raptors.

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Filth-Caked Blades, Warp Step, Death Lord's Endurance.
- **Not tried yet:** Unfeeling March, Corroding Fog, Blight Shell, Raise the Dead, Smoke Launchers, Fire Frenzy, and Poxwalkers in melee.
- **Creeping Rot** is so far only on the Necrons' Skorpekh Lord. Its effect may look Necron; then it goes without one. Whether several squads
  really count once has to be tested.
- **Blight Shell** is the Space Marines' grenade at twice its range. It flies slowly, so walking squads may escape it. If it misses too often, the
  range goes down.
- **Poxwalkers in melee:** the computer player buys and moves them as light shooters, and nobody knows yet how it copes. The test will show it.
- **The Herald** moves like a bike and only Blight Drones can join him, because his donor rides one; our model creeps. Not changed here.
- **Too much protection at once:** Mortarion, Litany of Endurance and Unfeeling March can come together. The simulator does not count abilities
  somebody has to use. If a match shows that nothing dies any more, Death Lord's Endurance goes down first.
- **The numbers of decision 5** were tried in the simulator without the new abilities. The pack stays stronger early (+6 %) than late (0 %).
- **Decision 4 on your machine:** your better Dreadnought from Space Marine 2 has no second gun. The pack's own model would stand beside it. The Chaos
  Space Marines' Defiler has the same fault with its flamer arm; it is mended in the same step.
- **Looks:** the buffs on oneself show no effect of their own, there is no swarm of flies to see and no smoke. Poxwalkers called by the Herald simply
  appear.
- **Considered, left out:** *The Dead Rise* free for every Poxwalker squad (the pack is strong enough); a healing passive for Plague Marines (it would
  work unasked and cost price); calling Plaguebearers instead of Poxwalkers (too much for free).

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "CSM" = the Chaos Space Marines' sculpt in this pack's
colours, "shared" = drawn once for all packs.

**Look:** rotten olive green armour, tarnished brass and bone trim, rust, and a sickly yellow-green glow. Stratagem sky: black to bile green with
yellow light.

### Upgrades: 49 pictures, 13 own from 9 sculpts

| Group | CSM | Own |
|---|---|---|
| Points (6), buildings (3), tanks (4), champions of squads (2), Plague Marines (3) | all 18 | - |
| Blightlord Terminators (2), Plague Dreadnought (2), Plague Hulk (2) | all 6 | - |
| Melta Plague Marines (1) | - | heavy meltagun |
| Blight Launchers (2) | leader: bolt pistol | krak missile |
| Lord of Contagion (6) | - | scythe, plain and rust-eaten (one sculpt); plasma pistol; bonuses: Thickening Rot, Bloated Resilience, Great Reaping |
| Malignant Plaguecaster (1) | staff | - |
| Herald of Nurgle (6) | five bonuses | rusted sword |
| Plague Champion (9) | five bonuses | three plasma pistols (the Lord's sculpt: plain, overheated, dripping); Patient Decay |

The fiftieth open upgrade, *Shroud of Flies*, takes the sign `abi_stealth`.

### Research: 19 pictures from 16 signs, all shared

The same 19 as all ten Space Marine packs, listed in the [CSM proposal](csm.md). Only the names differ: Festering Hatred (`contempt`), Swollen Flesh
(`health`), Sharpened Rotors (`melee`), Blightlord Muster (`speed_squad`).

### Stratagems: 6 pictures, 1 own

Heldrake Strike, Warp Storm, Dark Favour, Curse of Chaos and Warp Sight are the CSM's. Own: Blightlords from the Warp, a one-horned Terminator helmet.

### Abilities: 28 pictures, 1 own

18 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Shroud of Flies |
| `abi_regrow` | figure rising out of a broken one | The Dead Rise |
| `abi_income` | the research sign's drop | Spreading Sickness |
| `abi_grenade` | grenade | Blight Grenades, Blight Shell, Frag Launcher |
| `abi_shot` | muzzle flash | all overcharged shots, Killing Shot |
| `abi_missile` | missile, nose up | Havoc Launcher (in the tables, no unit has it now) |
| `abi_strike` | blade through a plate | Filth-Caked Blades |
| `abi_frenzy` | three quick strokes | Fire Frenzy |
| `abi_leap` | arc with landing mark | Jump Pack Assault, Raptor Jump Packs |
| `abi_blink` | figure, faded and solid | Warp Step, Warp Withdrawal |
| `abi_charge` | wedge breaking a line | Daemonic Charge |
| `abi_screen` | shield in a haze | Unfeeling March, Smoke Launchers, Warp Shield, Litany of Endurance, Death Lord's Endurance |
| `abi_weaken` | broken blade in a ring | Choking Miasma |
| `abi_corrode` | cracked, dripping shield | Corroding Fog, Creeping Rot |
| `abi_rally` | raised blade with rays | Daemonic Roar, Call to Slaughter, Dark Sermon |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_summon` | figure stepping out of a gate | Raise the Dead |
| `abi_mine` | spiked mine, half buried | Blight Charge |

- **9 from the CSM:** Doombolt, Doombolt: Warp Lightning, Lord's Retinue, Retinue: Hardened, Warptime, Sorcerer's Coven, Coven: Warp Fury, Nurgle's
  Blessing (their Icon of the Dark Gods), Herald's Procession (their Bearer's Congregation).
- **1 own:** Plague Wind.

Ground for the signs: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
