# Inquisition: abilities and icons

**Approved 2026-12-30 ("Yes" to every recommendation), built and tested in four matches the same day**, not in a release. It needs a shared plugin
newer than 0.4.7. Pack `inq`, Space Marine rules. What came out of it, and what differs from the plan: [Result](#result). Below that stands the
proposal as approved. Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Shared things have the names of the
[Chaos Space Marines](csm.md) (same donor), [Sisters](sob.md), [Guard](gua.md), [Eldar](eld.md) and [Thousand Sons](tso.md) proposals.

## Result

**As approved, except where it says so here. The matches showed no fault in the pack, so its tables are the ones that were built.** The models of decision 5
and the names marked "5" came last: The owner said yes to all of them on 2026-12-30 ([picture sheet](models.md), numbers 32 to 40), and they are in the pack since `6b86d76`; none was refused.

| | |
|---|---|
| Abilities | all 11 new, 2 swapped and 3 changed ones are in, with own names and texts, and each was seen in a match; *Strafing Runs* is off the research menu |
| Computer player | used every one that has to be used |
| Supreme Grand Master | on sale at the headquarters for 1200 requisition and 150 power (the owner's later price), not in the lobby, not for the computer player; bought and on the field in a match |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the four matches showed (`--census`); 92 pictures, 60 of them sculpted for this pack; 84 of the 92 were shown in the matches |
| Names | the table "Names left over" is in, since the models also the lines marked "5"; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: only the three drop pod buildings without a model, as before; `tools/selftest.py`: all passed |
| Prices | down as approved: Grey Knight Squad 8 %, Dreadknight 9 %, Terminators 8 %, Purgation Squad 8 % |
| Simulator | run again on the finished pack: +3 % (±1) against all four stock factions, before -1.5 %; stock Space Marines +3 to +4 %. Early +5 %, late +1 %, as the proposal expected |

![Wargear of the Grand Master, Librarian, Brother-Captain and Inquisitor Lord; Grey Knight Squad, Assassins, headquarters with the Supreme Grand Master, research](https://raw.githubusercontent.com/narfman0/dow4-inquisition/main/docs/panels.jpg)

**Different from the plan:**

- **The Supreme Grand Master can be bought from the start.** "Only after the third production building is upgraded", his population and his upkeep come for
  all greatest heroes together (#49).
- **All Sisters' sculpts named below are drawn here** (listening post, generator, larger building, heavy flamers, bolt pistols, plasma pistol): that pass
  was not far enough to take them from. They are in `tools/icons/subjects_inq.py` and carry no sign of the Inquisition.
- **93 pictures instead of 102:** some things share one.
- **The Grey Knight Squad has six places in the panel** with Psybolt Volley, as the Chaos Space Marines' Legionaries, where the sixth was tried with mouse and key.
- **Decision 5:** eight new models and the Grand Master with his banner. The source holds the banner level in his left hand, like a lance; it was
  turned upright, made smaller and hung on his back.
- **The Supreme Grand Master's black parts:** looked at. Hammer and shield are dark steel with their detail there, not a failed conversion, so nothing was changed. The Purifiers'
  iron halo is the same case.

**Seen in the game** (runs in `out/runs/`, film and pictures in `out/passes/inq/` on `ai`; plugin `dbe9648d`, `e22d317` of `main`, in all four; no plugin fault and no
`SimulationException` in any of them):

- `inqpass-ai` (the pack as pushed): the computer player, won after 50 s of fighting. It was given one or two of each unit and the commanders' equipment by order; the use was its own:
  Smoke Launchers on both tanks, Hot-shot Volley, Psybolt Volley, Perfect Stroke, Steady Aim, Personal Teleporter, Teleport Strike, Psychic Shockwave, Crushing Stride,
  Righteous Charge and Rites of Battle once each. Its Land Speeders shot.
- `inqpass-panels` (the pack as pushed): every unit and commander with its buttons, the ability tooltips, the wargear menus, research and buildings. Smoke Launchers 0.65 times the damage taken;
  the Purgation Squad walks 1.7 m/s instead of 5.9 with Braced Fire; the Interceptors are 38 m away within a second, the Terminators 21 m, and the Librarian who had joined them stays
  behind. Assassins are hidden (40 m, 15 m up close; 0.7 times the damage taken), lose that while they strike and get it back; they cannot be switched to shooting, and only their leader's
  bought weapon fires. Stormraven Strike and Orbital Bombardment by order.
- `inqpass-film` (trial copy with the new models): 15 scenes, the active abilities by a player's order; all started. Film: `film1/film.mp4`. Then the new models in a fight.
- `inqpass-final` (trial copy; Inquisition on slot 1 by order and on slot 3 by the computer player): the Supreme Grand Master on the menu with 1200 / 150 and 45 s, bought, on the field. The
  computer player used Braced Fire, the one ability missing before. The Dreadknight charges 34 m and walks off by order afterwards. Land Speeders stop about 22 m from the Orks and shoot. Terminators
  from Titan and Word of the Emperor by order.
- **Several Purifier Squads count once, measured in `inqpass-final`:** the same blow of 300 on three Ork walkers with 5 armour. Without Purifiers 60 % of it gets through, beside one squad 76 %, beside three
  squads 76 % as well: 2 armour less, never more. The game lists one entry per member and blow, but counts one.

**Not proven:**

- Rites of Purity and Psychic Scrying were not used (the slot takes two stratagems at a time). Eight pictures were not on screen: Psychic Scrying, the listening
  post's third stage, four squad bonuses (Brother-Captain's Squad, Grand Master's Guard, Inquisitor's Retinue, Sanctuary), Purifying Fire, which has no button, and the Skyfire Missile Pod, which no unit has.
- How much the bonuses to damage and armour penetration add: only that they are on.
- Whether Assassins are too strong as ambushers. A match against an easy opponent says nothing about balance.
- The computer player uses Steady Aim only with an enemy within 52 m, but Marksmen shoot from farther away. The Eldar's rule for the same squad (`allied_target_buff`) would cure that; it was found
  after this pack's matches and is not put in.

**A matter of taste:** Psychic Shockwave is a bright green flash, the look of the Necron ability it comes from, as with the Thousand Sons. Units that come near the Supreme Grand Master light up in yellow for a
moment and keep a yellow ring; other packs' greatest heroes do the same. Purifying Fire shows nothing, so nothing Necron either. The buffs on oneself show nothing on the unit.

## Summary

- **The idea behind it:** two armies in one. The Inquisitor's people work unseen, the Grey Knights teleport in and burn what is unclean.
- **New (11):** Storm Troopers *Hot-shot Volley*, Grey Knight Squad *Psybolt Volley*, Death Cult Assassins *Perfect Stroke* and *Covert Operatives*
  (passive), Purifiers *Purifying Fire* (passive), Marksmen *Steady Aim*, Purgation Squad *Braced Fire*, Terminators *Teleport Strike*, Dreadnought
  *Psychic Shockwave*, Razorback and Predator *Smoke Launchers*, Supreme Grand Master *Aegis of Titan* (passive).
- **Swapped (2):** Interceptors really teleport, Dreadknight *Crushing Stride*.
- **Changed (3):** Land Speeders shoot instead of ramming; the computer player uses the Brother-Captain's charge, and his *Rites of Battle* in melee too.
- **Kept:** Land Raider, everything of Inquisitor Lord, Librarian and Grand Master; some get a better name.
- **The player loses:** the Interceptors' knock-down on landing, the Dreadknight's grenades.
- **Found on the way:** the Supreme Grand Master is finished, but nobody can field him (decision 4).
- **Icons:** 102 pictures. 37 upgrades and 6 stratagems drawn for this pack, 14 upgrades from Sisters and Chaos, 18 shared ones for research, 27 for
  abilities (16 shared signs). No Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Land Speeders fly into the enemy and fight hand to hand, like the donor's bikes, but the model has no blow to show: it just hovers there. Make them keep their distance and shoot? | **Yes.** It is the worst misfit in the pack. Their guns get 1.6 times the damage to make up for it. The research *Strafing Runs*, which only helps in melee, leaves the menu. Needs the Death Guard's plugin addition (their decision 1), the other way round, and the Dark Eldar's (their decision 3). Without them all stays; you can already switch a squad to shooting yourself. |
| 2 | Death Cult Assassins walk up in plain sight and fire bolt pistols nobody sees. Hide them until they strike, and silence the pistols? | **Yes.** Storm Troopers and Marksmen stay hidden as well. Same plugin additions as for the Eldar's Scorpions (decision 1) and the Sisters' Repentia (decision 1). Without them the Assassins only get *Perfect Stroke*. |
| 3 | Interceptors carry teleporters on their backs, but leap through the air like jump troops. Let them vanish and appear? | **Yes.** The Tyranids' Burrow works that way and was seen in a match. They no longer knock enemies down where they land. |
| 4 | The Supreme Grand Master has model, card, abilities and name, but he is on no list, neither in the lobby nor at the headquarters. Put him on sale? | **Yes, like the Chaos primarchs:** not in the lobby, bought at the headquarters beside your commander, at Mortarion's price (700 requisition, 60 power). An entry in the pack, the plugin can do it. The computer player does not get him. The Eldar (Phoenix Lord) and the Sisters (Archangel) have the same gap; I would close it there too. |
| 5 | Show the weapon that is really used? | **Yes.** A conversion, no new art; the source models have the parts, most with firing clips: the Dreadknight's incinerator (today he shows the gatling gun for both), the Dreadnought's plasma cannon, daemon hammers for the Justicars, a Grey Knight with psycannon, the Inquisitor's plasma pistol, the small turret's missiles, and the banner on the Grand Master's back, whose war cry is called Brotherhood Banner. You get pictures first. Without it the names marked "5" below stay as they are. |
| 6 | The pack is too weak: -1 % in the simulator (stock Space Marines +4 %), -7 % (±6) in real fights. Lower prices? | **Yes:** Grey Knight Squad 500 to 460 requisition, Dreadknight 752 to 682 (power 64 to 58), Terminators 660 to 605 (48 to 44), Purgation Squad 540 to 495 (24 to 22). With decisions 1 and 2 the simulator then says +3 %, without them +2 %. Purifiers keep their price: they get *Purifying Fire*. It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. The **Incinerator Squad** has model, numbers and name, but no
building makes it: that is the Chaos Space Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Inquisitorial Storm Troopers | "Shrouding": unseen from a distance | the effect fits, the name does not: that is a Grey Knight's art | Keep, renamed Covert Operatives. |
| | bought, one of two: "Inquisitorial Storm Troopers Comms Array" (+8 % Sanction) or "Field Medicae" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Reports to the Ordo. |
| | nothing else | - | **New: Hot-shot Volley.** 8 s of +20 % damage and +4 armour penetration, cd 40. |
| Grey Knight Squad | "Psyk-out Grenades"; "Overcharged Plasma" with one of the Justicar's weapons | yes | Keep. The second is renamed Searing Shot. |
| | nothing of their own | - | **New: Psybolt Volley.** 8 s of +20 % damage and +4 armour penetration, cd 40. The numbers of the Thousand Sons' Warpfire Bolts, their old enemies. |
| Death Cult Assassins | only the leader's "Overcharged Plasma" | - | **New: Perfect Stroke.** 8 s of +25 % damage and +4 armour penetration, cd 40. Name and numbers of the Dark Eldar's Incubi. Those traded for Interceptors swap it for the teleporter. |
| | seen from afar | no | **New, passive: Covert Operatives.** Unseen from a distance until they attack (decision 2). |
| Interceptor Squad | "Personal Teleporter": a leap, 50 m, cd 25 | the name fits, the effect does not | **Swap, name kept:** gone, and there again within 50 m, cd 25 (decision 3). |
| Purifier Squad | nothing | - | **New, passive: Purifying Fire.** Every 5 s enemies within 15 m take a little damage and lose 2 armour for 5 s. Several squads count once. As the Daemons' Creeping Rot. |
| Acolyte Marksmen | "Shrouding" | as above | Keep, renamed Covert Operatives. |
| | nothing else | - | **New: Steady Aim.** 8 s of +30 % damage and +3 armour penetration, cd 40. |
| Purgation Squad | nothing | - | **New: Braced Fire.** 10 s of +35 % attack rate and +3 armour penetration, but 60 % slower. cd 40. As the Chaos Havocs. |
| Grey Knight Terminators | nothing | - | **New: Teleport Strike.** Gone, and there again within 45 m, cd 60. The numbers of the Chaos Terminators' Warp Step. |
| Land Speeder Tempests | fight hand to hand | no | **Changed:** they shoot (decision 1). |
| Grey Knight Dreadnought | "Frag Launchers", or "Plasma Overcharge" with the plasma cannon | yes | Keep. |
| | nothing else | - | **New: Psychic Shockwave.** Area damage 56 within 15 m, vehicles stopped 4 s, cd 45. The numbers of the Thousand Sons' Warp Discharge: every Grey Knight is a psyker, the one in the sarcophagus too. |
| Dreadknight | "Frag Launchers" | no: it has none | **Swap: Crushing Stride.** Charge up to 35 m, knocks enemies down, cd 35. Name and numbers of the Eldar's Wraithlord. |
| Razorback, Predator | nothing | - | **New: Smoke Launchers.** 8 s of -35 % damage taken, cd 45. As the Chaos tanks. |
| Land Raider | "Frag Launchers", "Plasma Overcharge" | yes | Keep. |
| Incinerator Squad | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Purging Heat: [flamer-squads.md](flamer-squads.md). |

Purifiers have no upgrade slots, so Purifying Fire has no button. The unit's description will name it.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Supreme Grand Master | "Prognostication": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. |
| | "Titan's Charge": 52 m, three charges | yes | Keep. |
| | nothing passive | - | **New, passive: Aegis of Titan.** The pack's units within 25 m deal 10 % more and take 10 % less damage. The numbers of Abaddon's Warmaster's Will. |
| Grand Master | "Brotherhood Banner": +75 % melee damage within 30 m for 10 s | yes, once he carries one | Keep, and show the banner (decision 5). |
| | "Emergency Teleport Reserve", "Terror of the Unclean", "Grand Master's Guard", "Guard: Warded", "Sanctified Fury", "Rites of Warding", "Rites of Wrath", "Fire Overwatch" | yes | Keep. |
| Inquisitor Lord | "Shrouding" | the effect fits, the name does not | Keep, renamed Covert Operatives. |
| | "Combi-plasma: Overcharge" | the effect fits, the name does not: he carries a pistol | Keep, renamed Plasma Pistol: Overcharge. |
| | "Executioner Shot", "Improved Executioner Shot", "Psyk-out Charge", "Auspex Scan", "Inquisitor's Retinue", "Retinue: Covert", "Master Strategist", "Marked as Heretic" | yes | Keep. |
| Grey Knight Librarian | "Purging Flame", "Purging Flame: Warp Lightning", "Holocaust", "Psychic Ward", "Quicksilver", "Sanctuary", "Sanctuary: Hammerhand" | yes | Keep. |
| Brother-Captain | "Righteous Charge": 50 m, cd 30, bought | yes | **Changed:** the computer player may use it; in the stock game it never does. As the World Eaters. |
| | "Rites of Battle": +40 % damage within 30 m for 10 s, bought | yes | **Changed:** the computer player uses it in melee too, not only in a firefight. As the World Eaters. |
| | "Brotherhood Unbroken", "Brother-Captain's Squad", "Hammerhand", "Unyielding Resolve", "Swift Charge", "Wrath of the Wounded", "Refuse to Fall", "Aura of Sanctity" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. "5" = only with decision 5.

| Where | Now | New | Why |
|---|---|---|---|
| Leader of the Assassins, both weapons | Cult Leader: Hammer and Plasma Pistol; Cult Leader: Power Blade and Hand Flamer | Cult Leader: Digital Laser; Cult Leader: Digital Flamer | she carries two swords and no gun. Digital weapons are worn as rings, so nothing is missing from the picture |
| Upgrade that turns Assassins into Interceptors | Nemesis Falchions | Call the Interceptors | that is what it does; "Can equip Jump Packs" becomes "Can be traded for Interceptors" |
| Justicars of Grey Knights and Interceptors, against armour | Justicar: Daemon Hammer and Plasma Pistol | Justicar: Daemon Hammer and Psybolts | 5; he has a storm bolter on his wrist |
| Grey Knight Squad, one member's upgrade against vehicles | Auxiliary Grenade Launcher | Psycannon | 5; he carries no grenade launcher |
| Librarian's weapon | Nemesis Warding Stave | Librarian's Force Sword | that is what he carries |
| Grand Master, weapon against vehicles | Nemesis Daemon Hammer | Nemesis Greatsword | his model has two swords and no hammer; with decision 5 the second blade is shown |
| Grand Master's gun | Psycannon | Psybolt Storm Bolter | that is what he has on his arm |
| Inquisitor's guns | Master-crafted Bolter; Combi-plasma | Master-crafted Bolt Pistol; Inquisitorial Plasma Pistol | the second with 5; same rule as the approved Inquisitorial Bolt Pistol |
| Small turret's upgrade | Twin Lascannon Mount | Missile Launcher | 5; its source model has missiles |
| Librarian, tooltip of the bought lightning | Purging Flame | Purging Flame: Warp Lightning | the name its upgrade has |
| Grand Master, text of Rites of Wrath | "Reduces all damage taken" | "Increases damage dealt" | a mistake of the stock game |
| Brother-Captain, text of Rites of Battle | "Increases ranged damage" | "Increases damage" | by the game's data it counts for every weapon |
| Interceptors, role and description | Jump Infantry, Can jump over obstacles | Teleport Infantry, Can teleport | with decision 3 |
| Land Speeders' role | Melee Infantry | Fast Skimmers | with decision 1 |
| Research, more HP for Storm Troopers, Marksmen, Dreadknight | Carapace Armour I | Reinforced Wargear | a Dreadknight wears no carapace, and there is no II |
| Research with a I but no II | Consecrated Armaments I, Swift Capture I | Consecrated Armaments, Swift Capture | |
| Research, tanks start with experience | Machine Shrine Veterancy | Veteran Crews | clumsy |
| Stratagem, reinforcements | Grey Knight Terminators Reinforcements | Terminators from Titan | clumsy |

**Power of the Machine Spirit**, the vehicles' button for fast repair, stays here: these are Imperial tanks, Grey Knights are Space Marines. It goes on
the pack's `keep` list, because the check will look at this title from now on (CSM proposal). "Justicar" is right on Grey Knights and Interceptors.

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Hot-shot Volley, Psybolt Volley, Perfect Stroke, Steady Aim, Braced Fire, Personal
  Teleporter, Teleport Strike, Psychic Shockwave, Crushing Stride, Aegis of Titan.
- **Not tried yet:** Stealth given to a squad that has none, silent pistols, squads that start as shooters, Smoke Launchers, Purifying Fire (so far only
  on the Necrons' Skorpekh Lord; its effect may look Necron, then it goes without one).
- **Decision 1:** nobody knows yet how the computer player copes with Land Speeders that shoot. The test will show it.
- **Decision 2:** the simulator counts who is hidden, not what a surprise attack is worth. If the Assassins turn out too strong, their price goes up.
- **Decision 4:** parts of his model came out black in an earlier check; that gets looked at first.
- **The numbers of decision 6** were tried in the simulator with the changes of decisions 1 and 2, without the abilities somebody has to use, without
  Purifying Fire and without commanders. The pack then stands at +5 % early and +1 % late.
- **When Terminators teleport, a commander who has joined them stays behind.** That is how the stock ability works; the text will say so.
- **The Brother-Captain** moves like a bike and only Land Speeders can join him, because his donor rides one; our model walks. Not changed here.
- **The Land Raider's** first gun is called Heavy Plasma Cannon and shoots plasma, but the model shows only heavy bolters and lascannons. Its source has no
  plasma cannon either. Not changed here.
- **Looks:** the buffs on oneself show no effect of their own. Teleporting units are simply gone and there again, without a flash, unless a fitting stock
  effect turns up. Smoke Launchers do show smoke now: [abilities-plan.md](../abilities-plan.md#smoke-30-december).
- **Considered, left out:** a teleport for the Dreadknight (two squads have it already); Storm Troopers called by the Inquisitor (his abilities all fit
  him); Stealth taken off the Storm Troopers (the pack is weak enough); a sweep for the Purifiers (no place for a button).

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "Sisters", "CSM" = their sculpt in this pack's colours,
"shared" = drawn once for all packs.

**Look:** bright silver steel, gold trim, dark red, parchment with seals, and a cold blue-white glow. Stratagem sky: midnight blue to silver-white.

### Upgrades: 51 pictures, 37 own from 24 sculpts

| Group | Sisters or CSM | Own |
|---|---|---|
| Points (6) | Sisters: listening post I to III, generator I to III | - |
| Buildings (3) | Sisters: expanded building, heavy flamers; CSM: missile launcher, with a purity seal in place of the star | - |
| Tanks (4) | - | assault cannon, twin lascannon (Predator and Land Raider), plasma cannon |
| Dreadnought (2) | - | the tanks' assault cannon and plasma cannon |
| Dreadknight (2) | Sisters: heavy flamers | gatling psilencer |
| Terminators (2), Purgation Squad (1) | Sisters: heavy flamers | psycannon (one sculpt) |
| Grey Knight Squad (3) | - | storm bolter, rapid and marksman (one sculpt); the psycannon |
| Justicars (2) | - | daemon hammer with wrist gun; force sword with flame |
| Leader of the Assassins (2) | - | ring with a beam, ring with a flame (one sculpt) |
| Marksmen (2) | - | long-las and carbine (one sculpt) |
| Grand Master (6) | - | force sword, greatsword (the Justicar's sculpt), storm bolter; bonuses: Sanctified Fury, Rites of Warding, Rites of Wrath |
| Librarian (1) | - | force sword (the same sculpt) |
| Brother-Captain (6) | - | daemon hammer (the Justicar's); bonuses: Swift Charge, Hammerhand, Refuse to Fall, Wrath of the Wounded, Aura of Sanctity |
| Inquisitor Lord (9) | Sisters: bolt pistol, plain and with seal, plasma pistol | bonuses: Inquisitor's Retinue, Retinue: Covert, Improved Executioner Shot, Master Strategist, Marked as Heretic, Auspex Scan |

The fiftieth open upgrade, *Covert Operatives*, takes the sign `abi_stealth`. The two rings are extra: in the stock game the Assassins' leader shares
her pictures with the Justicars.

### Research: 18 pictures from 15 signs, all shared

The same as all ten Space Marine packs, explained in the [CSM proposal](csm.md), without `melee` (*Strafing Runs*), which falls away with decision 1.

| Sign | Research | Sign | Research |
|---|---|---|---|
| `armour` | Strike Force Armour | `attack_all` | Consecrated Armaments |
| `armour_heavy` | Warding Fields | `stealth` | Improved Concealment |
| `health` | Reinforced Wargear, Reinforced Bulwarks | `contempt` | Burning Hatred |
| `health_heavy` | Walker Fortitude | `reserve` | Expanded Reserves |
| `guard` | Warded Plate | `gate` | Expanded Teleportarium |
| `speed_squad` | Rapid Muster, Swift Terminator Muster | `reserve_speed` | Lightning Deployment |
| `capture` | Swift Capture | `xp` | Trials of the Champions |
| `veteran` | Rites of Veterancy, Veteran Crews | | |

### Stratagems: 6 pictures, own

| Stratagem | Subject |
|---|---|
| Stormraven Strike | Stormraven, nose down, missiles away |
| Orbital Bombardment | lance of light from a ship in the clouds |
| Rites of Purity | purity seal, wax glowing |
| Word of the Emperor | open book with rays |
| Psychic Scrying | eye over a tarot card |
| Terminators from Titan | Grey Knight Terminator helmet in a ring of lightning |

### Abilities: 27 pictures

16 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Covert Operatives |
| `abi_regrow` | figure rising out of a broken one | Field Medicae |
| `abi_income` | the research sign's drop | Reports to the Ordo |
| `abi_grenade` | grenade | Psyk-out Grenades, Frag Launchers |
| `abi_shot` | muzzle flash | all overcharged shots, Searing Shot, Executioner Shot |
| `abi_missile` | missile, nose up | Skyfire Missile Pod (in the tables, no unit has it now) |
| `abi_strike` | blade through a plate | Hot-shot Volley, Psybolt Volley, Perfect Stroke |
| `abi_frenzy` | three quick strokes | Braced Fire |
| `abi_blink` | figure, faded and solid | Personal Teleporter, Call the Interceptors, Teleport Strike, Emergency Teleport Reserve |
| `abi_charge` | wedge breaking a line | Crushing Stride, Righteous Charge, Titan's Charge |
| `abi_screen` | shield in a haze | Smoke Launchers, Unyielding Resolve, Psychic Ward |
| `abi_weaken` | broken blade in a ring | Terror of the Unclean |
| `abi_corrode` | cracked, dripping shield | Purifying Fire, if the panel shows it |
| `abi_rally` | raised blade with rays | Prognostication, Brotherhood Banner, Rites of Battle |
| `abi_aim` | crosshair | Steady Aim, Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Psyk-out Charge |

- **1 from the Guard:** Psychic Shockwave (their Psychic Storm, the same effect).
- **10 own:** Purging Flame (a burning gauntlet), Purging Flame: Warp Lightning, Holocaust (a ring of white fire), and in a hexagon as lasting bonuses:
  Quicksilver, Sanctuary, Sanctuary: Hammerhand, Grand Master's Guard, Guard: Warded, Brotherhood Unbroken, Brother-Captain's Squad. Aegis of Titan takes
  the picture of Brotherhood Unbroken if the panel shows it.

Ground for the signs: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
