# Emperor's Children: abilities and icons

> **Changed on 2027-01-01** (owner: "i dont like that", then "yes" to the proposal): Flawless Blades with jump packs stay Flawless Blades. They keep figure, voice, health, damage and Perfect Stroke, get a jump pack on their back and the jump beside it; the upgrade is called Jump Packs, the leader Blade Champion. Raptors are no longer in this pack. Where a line below says that they become Raptors, this takes its place: [jump packs](../jump-packs.md).

Pack `emc`, Space Marine rules. Proposed, approved, **built and tested 2026-12-30**; the bought weapons' models went in last. The section
"Result" says what was built and what the matches showed; everything below it is the proposal as approved.
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Everything is worked out from the
pack's tables, its models and the game's data (Patch 2), no match was run for it. What all five Chaos packs share is settled in the
[Chaos Space Marines proposal](csm.md); it is listed here, but explained there. Other shared names come from the [World Eaters](wea.md),
[Death Guard](dgu.md), [Thousand Sons](tso.md), [Dark Eldar](dke.md) and [Daemons](dae.md) proposals.

## Result

**Built as approved, except where it says so here, and tested in five matches without a repair.** The models with bought weapons
(decision 3) came last: The owner said yes to all of them on 2026-12-30 ([picture sheet](models.md), numbers 25 to 31), and they are in the pack since `61e49fb`; none was refused.

| | |
|---|---|
| Abilities | all 10 new, 3 swapped and 2 changed ones are in, with own names and texts, and each was seen working; Noise Marines and Lord Kakophonist have lost their Stealth |
| Computer player | used every one of them by itself; the commanders' equipment was bought for it by order |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the matches showed (`--census`); 98 pictures, 20 of them sculpted for this pack. 91 of the 98 were shown in the runs |
| Names | the table "Names left over" is in; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem; `tools/selftest.py`: 321 of 321 |
| Prices | Daemonettes and Fiends 10 % up, as approved |
| Simulator | run again on the finished pack: +3 % (±1) against all four stock factions, before +5 %; stock Space Marines +4 %. It leaves out Quicksilver and Stupefying Musk, and every ability on a button |

![Wargear of Kakophonist, Herald and Dreadnought; research; Lord Exultant, Legionaries, Noise Marines](https://raw.githubusercontent.com/narfman0/dow4-emperors-children/main/docs/panels.jpg)

**Different from the plan, or found in the test:**

- **Near Fulgrim the shares of damage taken add up to the game's minimum; nothing changed.** His *Daemonic Roar* takes 80 % off for 15 s, the stock number; the new
  *Smoke Launchers* take 35 % off, hidden Cultists and any retreating unit 30 %, *Dazzling Steps* 40 %. With the Roar each of them comes to more than 100 %: the log
  then says `x0.00` (a Predator for 1.3 s in `emcpass-last`, two squads of Cultists five times in `merge2-emc`). That is the bonuses' share only. The game still lets
  10 % of every hit through (measured in the Thousand Sons' run `tsopass-least`, single blows), so nobody is invulnerable, and the Roar keeps its approved
  number. It was at 50 % on `main` for a few minutes (`0f44db4`) and was set back.
- **Stupefying Musk needed a change in the shared plugin.** The ability it is made from deals its damage in a step of its own, which a table could not take
  out. `"without"` in `units.json` now reaches the steps too. The proposal feared a Necron look; it has none, red marks over the weakened enemies are all there is to see.
- **Fatal Embrace reaches 12 m instead of 6,** with the computer player's setting for ranged abilities from the start: the Daemons' Soul Grinder needed both.
- **Legionaries have six places in the panel**, as in the Chaos Space Marines' pack, where the sixth was tried with mouse and key.
- **98 pictures instead of 104:** some things share one.

**Seen in the game** (runs in `out/runs/`, scripts, film and pictures in `out/passes/emc/` on `ai`; no plugin fault in any of them):

| Run | Pack | What |
|---|---|---|
| `emcpass-film` | `6d661d2` | All 16 scenes on open ground by a player's order, the three passive ones too; each ordered ability started once. Film: `film1/film.mp4` |
| `emcpass-panels` | `6d661d2` | Every unit and commander with buttons and tooltips, 12 wargear menus, research, buildings, two stratagems |
| `emcpass-models` | trial copy | The bought weapons on their models; two more stratagems, power node. The fight it was also meant for did not happen: an order in the test script waited for a squad that had changed its name |
| `emcpass-last` | trial copy | Computer player, won. Warp Step 5 times, which it had not used before, Fire Frenzy, Rapture, Headlong Dance and Perfect Duel twice each |
| `merge2-emc` | `6d661d2` | Computer player, won, played by the merge before this test: Stupefying Musk 8 times, Headlong Dance 3, Smoke Launchers 3, Quickening Rhythm and Perfect Duel 2, all others but Warp Step at least once |
| `emcpass-roar` | `0f44db4` | Computer player, won. The Roar at -50 % for a trial: tank in smoke x0.15, hidden Cultists x0.20, all others near him x0.50, so the shares add up. The number is not in the pack |

The first four ran on plugin `ebb91cfb` (built from `e869832` of `main`), `merge2-emc` on `2f94815f` and `emcpass-roar` on `05dad7dc` (built from `c26d933`; the same code for this pack). The pack on `main`, `a936a2f`, has the tables of `6d661d2`; only its README differs. The trial copy is the pack
with the models that wait; its abilities, names, prices and icons are the same.

Measured in these runs, damage taken: **Shattering Chord** 1.15 times on all three Ork squads near, for 8 s; **Rapture** 1.15 times on the Legionaries themselves;
**Fire Frenzy** 1.2 times on the Dreadnought; **Smoke Launchers** 0.65 times on Predator and Vindicator. **Warp Step** set the Terminators down 28 m on,
**Headlong Dance** took the Herald 34 m. Six buttons fit in the Legionaries' panel.

**Not proven:** the strength of Quicksilver, of the Musk's slowing and weakening, of Wall of Noise, Phoenician's Perfection and Rising Cacophony, and how much
Fatal Embrace heals (the log says that they run and with which numbers, nobody measured the effect); a Herald who is torn from her squad by Headlong Dance (she was
alone in the film); the new voices of Fiends and Seducer by ear. Not shown on screen: the pictures of the four commanders' squads
(*Lord's Retinue*, *Sorcerer's Coven*, *Dancing Troupe*, *Kakophonist's Choir*), of the listening post's first and third stage and of the Havoc Launcher, which no unit has.
Nobody clicked a button with a mouse.

**Weak spots:** Wall of Noise and Shattering Chord are a bright red burst on every enemy in reach, for a second nearly the whole screen when a squad stands in the
middle of them. It is the stock effect and its colour cannot be changed. The buffs on oneself show nothing on the unit.

**The matches again:** `film.sh`, `panels.py`, `models.sh`, `last.sh`, `roar.sh` in `out/passes/emc/`.

## Summary

- **The idea behind it:** two things make this legion, perfect swordsmen and unbearable noise. Today neither can be felt.
- **New (10):** Legionaries *Rapture*, Flawless Blades *Perfect Stroke*, Noise Marines *Wall of Noise*, Blastmasters *Shattering Chord*, Chaos
  Terminators *Warp Step*, Sonic Dreadnought *Fire Frenzy*, Predator and Vindicator *Smoke Launchers*, Daemonettes *Quicksilver* (passive), Fiends
  *Stupefying Musk* (passive), Fulgrim *Phoenician's Perfection* (passive).
- **Swapped (3):** Lord Exultant *Perfect Duel*, Lord Kakophonist *Rising Cacophony*, Seducer *Fatal Embrace*.
- **Changed (2):** the computer player uses the Herald's charge, and her damage bonus in melee too.
- **Kept:** Cultists, Raptors, Land Raider, everything of the Sorcerer, all other commander abilities; many of the Herald's and the Kakophonist's get
  a better name.
- **The player loses:** Stealth on Noise Marines and Lord Kakophonist, the Lord Exultant's escape, the Seducer's grenades.
- **Icons:** 104 pictures, 20 of them drawn for this pack. The rest is shared or taken over from the other Chaos packs in this pack's colours. No
  Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Noise Marines and Lord Kakophonist, the loudest men in the army, are invisible from a distance. Take that away? The squad gets a wall of sound, he a song that makes the army shoot faster. | **Yes.** Both lose protection by it. Same plugin addition as the Chaos Space Marines' decision 1. Without it both stay invisible; the new abilities come all the same. |
| 2 | The Lord Exultant "seeks the perfect duel", but can buy a teleport home. Let him buy a duelling blow instead? | **Yes.** The World Eaters' Lord loses his escape in the same way. |
| 3 | The Sonic Dreadnought carries an ordinary autocannon. Its source model has a sonic blaster and a blastmaster. Use them, and show the other bought weapons too? | **Yes,** together with the Chaos Space Marines' decision 3. A conversion, no new art: sonic blaster and blastmaster on the Dreadnought, autocannon and heavy flamer on the Terminators, a plasma pistol on Lord and Kakophonist. Only a table entry: Noise Marines who buy Blastmasters then carry them. You get pictures first. |
| 4 | Raise prices for the two new passive abilities? | **Daemonettes and Fiends 10 % up, by judgement.** The simulator has the pack at +5 % (stock Space Marines +3 %), real fights at +4 % (±8). With both raises it says +4 %, still without the new abilities. It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. Tormentors have model, numbers and name, but no building
makes them: that is the Chaos Space Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks. **CSM** = the same name and numbers as in the Chaos
Space Marines proposal.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Cultists | "Shroud of Shadow": unseen from a distance | yes | Keep. |
| | bought, one of two: "Cultists Comms Array" (+8 % Excess) or "Combat Elixirs" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Praise the Dark Prince. |
| Emperor's Children Legionaries | "Frag Grenades"; "Champion: Overcharged Plasma" with one of the champion's weapons | yes | Keep. |
| | nothing of their own | - | **New: Rapture.** 8 s of +30 % damage and +2 armour penetration, but they take 15 % more damage. cd 40. The CSM's Dark Bargain; here the pain is no price, they enjoy it. |
| Flawless Blades | only the champion's plasma shot | - | **New: Perfect Stroke.** 8 s of +25 % damage and +4 armour penetration, cd 40. Name and numbers of the Dark Eldar's Incubi. Those who become Raptors swap it for the jump. |
| Raptors | "Jump Pack Assault", 50 m, cd 25 | yes | Keep. |
| Daemonettes | nothing | - | **New, passive: Quicksilver.** They take 20 % less melee damage: too quick to hit. |
| Noise Marines | "Shroud of Shadow" | no | **Removed** (decision 1). |
| | nothing else | - | **New: Wall of Noise** (CSM). Enemies within 45 m: -25 % speed, -20 % damage for 8 s, cd 45. |
| Blastmasters | nothing | - | **New: Shattering Chord.** A note that cracks armour: enemies within 45 m take 15 % more damage and lose 1 armour for 8 s, cd 50. Several count once. The Daemons' Corroding Fog, in the place of the CSM's Braced Fire. |
| Chaos Terminators | nothing | - | **New: Warp Step** (CSM). Gone, and there again within 45 m, cd 60. |
| Fiends of Slaanesh | nothing | - | **New, passive: Stupefying Musk.** Enemies within 15 m: -20 % speed, -15 % damage. Several count once. In the Daemons pack the Fiends have it with a button and stronger; these have no place for a button. |
| Sonic Dreadnought | "Frag Launcher", or "Plasma Destroyer Overcharge" with the plasma cannon | yes | Keep. |
| | nothing else | - | **New: Fire Frenzy** (CSM). 8 s of +50 % attack rate, but it takes 20 % more damage. cd 45. |
| Seducer | "Frag Launcher" | no | **Swap: Fatal Embrace.** Kills one member of a living squad within 6 m and heals itself by up to 800; 400 damage to anything not alive. cd 50. As the Daemons' Soul Grinder, in the place of the CSM's Claw Rush. |
| Chaos Predator, Chaos Vindicator | nothing | - | **New: Smoke Launchers** (CSM). 8 s of -35 % damage taken, cd 45. |
| Chaos Land Raider | "Frag Launcher", "Plasma Destroyer Overcharge" | yes | Keep. |
| Tormentors | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Rapture: [flamer-squads.md](flamer-squads.md). |

Daemonettes and Fiends have no upgrade slots, so their passive abilities have no button. The units' descriptions will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Fulgrim | "Daemonic Roar": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. |
| | "Daemonic Charge": 52 m, three charges | yes | Keep. |
| | nothing passive | - | **New, passive: Phoenician's Perfection.** Emperor's Children within 25 m deal 10 % more damage and are 15 % faster. The approved name; the bonus it belonged to works only in a campaign mission. |
| Lord Exultant | "Dark Glory": +75 % melee damage within 30 m for 10 s | the effect fits, the name does not | Keep, renamed Call to Slaughter (CSM). |
| | "Warp Withdrawal": teleports to the reserve, cd 180, bought | no | **Swap: Perfect Duel.** One blow of 300 damage at an enemy within 8 m, and whoever stands around is thrown back. cd 35, for the same price (decision 2). |
| | "Lord's Retinue", "Retinue: Hardened", "Pain Is Pleasure", "Perfect Parry", "Flawless Strikes", "Maddening Allure", "Fire Overwatch" | yes | Keep. |
| Sorcerer of Slaanesh | "Doombolt", "Doombolt: Warp Lightning", "Chains of Torment", "Warp Shield", "Warptime", "Sorcerer's Coven", "Coven: Warp Fury" | yes | Keep. |
| Herald of Slaanesh | "Dark Zeal": charge, 50 m, cd 30, bought | yes: she is the fast one of the four | **Changed:** the computer player may use it; in the stock game it never does. As the World Eaters. Renamed Headlong Dance. She keeps it where the CSM's Icon Bearer calls Cultists. |
| | "Dark Sermon": +40 % damage within 30 m for 10 s, bought | the effect fits, the name does not | **Changed:** the computer player uses it in melee too. As the World Eaters. Renamed Quickening Rhythm. |
| | "Litany of Despair", "Litany of Slaughter", "Litany of Wrath", "Litany of Defiance", "Bloodied Fervour", "Bearer's Congregation" | the effects fit, the names do not: a dancing daemon reads no litanies and bears no icon | Keep, renamed Dazzling Steps, Flashing Blades, Opening Step, Last Dance, Final Flourish, Dancing Troupe. |
| | "Dance of Excess", "Aura of Dread" | yes | Keep. |
| Lord Kakophonist | "Shroud of Shadow" | no | **Removed** (decision 1). |
| | "Warband: Shrouded": his squad is unseen from a distance, bought | no | **Swap: Rising Cacophony.** Emperor's Children within 30 m attack 25 % faster for 10 s, cd 50, for the same price (decision 1). |
| | "Killing Shot", "Killing Shot: Honed" | the effect fits, the name does not: he kills with his voice | Keep, renamed Killing Note, Killing Note: Sustained. |
| | "Blight Charge": a hidden mine | the effect fits, the name is Nurgle's | Keep, renamed Resonance Mine. |
| | "Dark Omen": sees farther and uncovers hidden enemies | the effect fits, the name does not | Keep, renamed Perfect Pitch: he hears them. |
| | "Champion's Warband": his squad deals more ranged damage | the effect fits, the name does not: he is no champion | Keep, renamed Kakophonist's Choir. |
| | "Grand Crescendo", "Mark for Death" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. Taken over from the CSM without a line of their
own: Bound Daemon, Raptor Jump Packs, Missile Launcher, Terminators from the Warp, Noise Champion: Sonic Bolt Pistol, the Noise Marines' role and
description, and the corrected texts of Warp Lightning and the Lord's damage bonus (here Flawless Strikes); from the World Eaters the corrected text
of Dark Sermon.

| Where | Now | New | Why |
|---|---|---|---|
| Leader of the Flawless Blades | Skull Champion: ... | Blade Champion: ... | skulls are Khorne's |
| Blastmasters' upgrade | Multi-meltas | Amplified Blastmasters | the model carries a blastmaster |
| Dreadnought's weapons | Reaper Autocannon; Plasma Cannon | Sonic Blaster; Blastmaster | with decision 3; the first ignores cover, as sound does |
| Its overcharged shot | Plasma Destroyer Overcharge | Blastmaster: Overcharge | with decision 3; without it Plasma Cannon: Overcharge (CSM) |
| Seducer's weapons | Twin Heavy Flamer; Reaper Autocannon | Wailing Sonic Cannons; Piercing Sonic Cannons | both its arms are sonic weapons |
| Its role (both weapons) | ... Walker | ... Daemon Engine | as in the Daemons proposal |
| Lord Exultant's weapons | Daemon Maul; Reaper Autocannon | Duelling Blade; Heavy Plasma Pistol | he carries sword and pistol. Daemon Blade, the first one, is right |
| Herald's weapon | Accursed Crozius | Dancer's Glaive | that is what she carries |
| Kakophonist's weapons | Champion's Bolter; Combi-plasma | Doom Siren; Plasma Pistol | he wears the siren, and his attack already plays its movement; the second with decision 3 |
| Text that goes with it | Combi-plasma: Overcharge | Plasma Pistol: Overcharge | as the Death Guard |
| His description | High-damage marksman, Invisible at a distance | Kills with his voice, Drives his army on | with decision 1 |
| Fiends' role | Melee Infantry | Daemon Beasts | |
| Voices of Fiends and Seducer | bikers'; Dreadnought's | Daemonettes' | from the table `voices.json`, not listened to |
| Research, Fiends' melee damage | Biker Chainblades | Sharpened Claws | no bikes here |

"Raptor Champion" and "Noise Champion" are right in this pack: they lead Raptors and Noise Marines.

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Perfect Stroke, Wall of Noise, Warp Step, Rising Cacophony, Phoenician's Perfection.
- **Not tried yet:** Rapture, Fire Frenzy, Smoke Launchers and Shattering Chord (as the other proposals say), Quicksilver, Stupefying Musk as a
  passive, Fatal Embrace (so far only on the squigosaur commander and his copies), Perfect Duel (so far only on the Necrons' Skorpekh Lord).
- **Stupefying Musk** is made from the ability behind the Daemons' and Death Guard's Creeping Rot, without its damage. Its effect may look Necron;
  then it goes without one.
- **Fatal Embrace and the computer player:** the stock setting waits until the unit is held in melee. If that never happens to the Seducer, it gets
  the setting for ranged abilities, as the Soul Grinder.
- **Two weakening songs at once:** Wall of Noise, Shattering Chord, Maddening Allure and the Musk can meet on the same enemy. The simulator does not
  count abilities somebody has to use. If a match shows it runs away, the Wall goes down first.
- **Headlong Dance tears the Herald from the squad she has joined.** That is how the stock ability works; the text will say so. Only Fiends can join
  her, because her donor rides a bike. Here that fits.
- **Decision 3:** a test picture shows both sonic weapons sitting right on the Dreadnought's arm. They have no firing clip of their own and take the
  autocannon's. The shots stay the stock game's: bullets and plasma, no waves of sound.
- **On your machine:** your better Dreadnought from Space Marine 2 has no sonic weapon. The pack's own model would stand beside it, or in its place;
  you choose with the pictures.
- **Noise Marines with Blastmasters** then look like the squad called Blastmasters. The unit card still tells them apart.
- **Shrouding Rites**, the research for units with Stealth, helps only the Cultists after decision 1. It stays, with its text.
- **Looks:** the buffs on oneself show no effect of their own, except the Smoke Launchers: [abilities-plan.md](../abilities-plan.md#smoke-30-december).
- **The computer player** does not buy Fulgrim, so the test has to put him on the field.
- **Considered, left out:** Daemonettes called by the Herald (a good squad for free is too much); sonic weapons on the Terminators (their source has
  them, but autocannon and flamer have firing clips of their own); Combat Drugs on the Legionaries (that is the Wyches').

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "CSM" = the Chaos Space Marines' sculpt in this pack's
colours, "shared" = drawn once for all packs.

**Look:** purple armour, pink panels, pale gold trim, chrome, and a hot pink glow. Stratagem sky: black to violet with pink fire.

### Upgrades: 48 pictures, 16 own from 13 sculpts

| Group | CSM or Death Guard | Own |
|---|---|---|
| Points (6), buildings (3), tanks (4), champions of squads (2), Legionaries (3) | CSM, all 18 | - |
| Noise Marines (2) | CSM: blastmaster, sonic bolt pistol | - |
| Blastmasters (1) | - | the CSM's blastmaster with rings of sound |
| Terminators (2) | CSM: autocannon, heavy flamer | - |
| Sonic Dreadnought (2) | CSM: blastmaster | sonic blaster |
| Seducer (2) | - | two sonic blasters, with a wide and a narrow wave (the Dreadnought's sculpt) |
| Lord Exultant (6) | CSM: daemon blade; Death Guard: plasma pistol | duelling blade; bonuses: Pain Is Pleasure, Perfect Parry, Flawless Strikes |
| Sorcerer (1) | CSM: staff | - |
| Herald (6) | CSM: Aura of Dread | glaive; bonuses: Flashing Blades, Opening Step, Last Dance, Final Flourish |
| Lord Kakophonist (8) | CSM: sonic bolt pistol, Champion's Warband, Killing Shot: Honed, Mark for Death; Death Guard: plasma pistol | siren mask; bonuses: Grand Crescendo, Perfect Pitch |

The other two open upgrades take the picture of their ability: *Shroud of Shadow* the sign `abi_stealth`, *Rising Cacophony* its own.

### Research: 19 pictures from 16 signs, all shared

The same 19 as all ten Space Marine packs, listed in the [CSM proposal](csm.md). Only three names differ: Burning Desire (`contempt`), Numbed Nerves
(`health`), Sharpened Claws (`melee`).

### Stratagems: 6 pictures, 1 own

Heldrake Strike, Warp Storm, Dark Favour, Curse of Chaos and Warp Sight are the CSM's. Own: Terminators from the Warp, a Terminator helmet with a
siren for a mouth.

### Abilities: 31 pictures, 3 own

18 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Shroud of Shadow |
| `abi_regrow` | figure rising out of a broken one | Combat Elixirs |
| `abi_income` | the research sign's drop | Praise the Dark Prince |
| `abi_grenade` | grenade | Frag Grenades, Frag Launcher |
| `abi_shot` | muzzle flash | all overcharged shots, Killing Note |
| `abi_missile` | missile, nose up | Havoc Launcher (in the tables, no unit has it now) |
| `abi_strike` | blade through a plate | Perfect Stroke |
| `abi_frenzy` | three quick strokes | Fire Frenzy |
| `abi_leap` | arc with landing mark | Jump Pack Assault, Raptor Jump Packs |
| `abi_blink` | figure, faded and solid | Warp Step |
| `abi_charge` | wedge breaking a line | Headlong Dance, Daemonic Charge |
| `abi_screen` | shield in a haze | Smoke Launchers, Warp Shield, Dazzling Steps |
| `abi_weaken` | broken blade in a ring | Wall of Noise, Maddening Allure |
| `abi_corrode` | cracked, dripping shield | Shattering Chord |
| `abi_devour` | jaws around a drop | Fatal Embrace |
| `abi_rally` | raised blade with rays | Daemonic Roar, Call to Slaughter, Quickening Rhythm |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Resonance Mine |

- **10 from the CSM:** the bleeding hand (Rapture), Doombolt, Doombolt: Warp Lightning, Chains of Torment, Lord's Retinue, Retinue: Hardened,
  Warptime, Sorcerer's Coven, Coven: Warp Fury, Dancing Troupe (their Bearer's Congregation).
- **3 own:** Rising Cacophony (a screaming mouth in rings of sound), Perfect Duel (two crossed blades, one of them broken), Dance of Excess (a figure
  turning in ribbons). Phoenician's Perfection takes the picture of Dance of Excess if the panel shows it.

Ground for the signs: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
