# Eldar: abilities and icons

**Approved 2026-12-30 ("Yes" to every recommendation), built and tested in matches the same day**, not in a release. It needs a shared plugin
newer than 0.4.7. Pack `eld`, Space Marine rules. What came out of it, and what differs from the plan: [Result](#result). Below that stands
the proposal as approved. Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Shared things
have the names of the [Chaos Space Marines](csm.md) (same donor), [Dark Eldar](dke.md), [Tau](tau.md), [World Eaters](wea.md) and
[Thousand Sons](tso.md) pages.

## Result

**As approved, except where it says so here.** The models of decisions 3 and 4 (Exarchs, winged Autarch with three weapons,
Wraithlord, Warlock) came last: The owner said yes to all of them on 2026-12-30 ([picture sheet](models.md), numbers 16 to 24), and they are in the pack since `262a12b`; none was refused.

| | |
|---|---|
| Abilities | all 10 new, 6 swapped and the changed one are in, with own names and texts, and each was seen in a match; Striking Scorpions are hidden from a distance (40 m, 15 m up close), Dark Reapers no longer |
| Computer player | used every one that has to be used; *Hollow Armour* and *Missile Salvo* only in a fifth match, *Missile Salvo* with another rule (see below) |
| Phoenix Lord | on sale at the headquarters for 1200 requisition and 150 power, not in the lobby (Inquisition decision 4, price from #49); bought and on the field in two matches |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the four matches showed (`--census`); 91 pictures, 58 of them from 54 sculpts of this pack; 84 of the 91 were shown in the matches |
| Names | the table "Names left over" is in, since the models also the rows marked "4"; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem; `tools/selftest.py`: all passed |
| Prices | unchanged, as approved |
| Simulator | run again on the finished pack: +3 % (±1) against all four stock factions, the same as the stock Space Marines; +5 % before the pass. It leaves out Run Them Down and the Phoenix Lord |

![Wargear of the Avatar, Autarch, Farseer, Warlock, Guardian Defenders and Wraithguard; the Phoenix Lord; research](https://raw.githubusercontent.com/narfman0/dow4-eldar/main/docs/panels.jpg)

**Different from the plan, or changed after the test:**

- **The Phoenix Lord can be bought from the start.** "Only after the third production building is upgraded", his population and his upkeep come for all
  greatest heroes together (#49).
- **Missile Salvo has another rule for the computer player** (`"auto": "allied_target_buff"`): it uses it whenever the Dark Reapers fight, however far the enemy is. The stock
  rule wants an enemy within 52 m, and Dark Reapers shoot from up to 90 m [read in the game's data and code]; in `eldpass-ai` they never used it. Nothing changes for the player.
- **Hollow Armour keeps the stock rule.** It works: with more to fight the computer player used it 7 times (`eldpass-ai2`). Why not in `eldpass-ai` is not certain. The Wraithguard are the
  slowest squad and that fight was short; besides, after each such bonus the computer player makes its other squads within 60 m wait up to 20 s with theirs [read in the code].
- **Skyleap hits for 15 times the stormboys' damage**, because a commander jumps alone, as with the Daemons' Bloodthirster.
- **Burning Aura counts once** on an enemy, however many Avatars stand near, and leaves out the Necrons' status effect. So does Living Legend count once.
- **Path of Command's second half**, the uncovering of hidden enemies, cannot be taken off the upgrade; its radius is 0.1 m now, so it finds nobody.
- **Guardian Defenders have six places in the panel**, as the Chaos Legionaries, where the sixth was tried with mouse and key.
- **93 pictures instead of 98:** some things share one.
- The Banshees' line "Can become Swooping Hawks" ran under their portrait; it says "Can become Hawks" now.

**Seen in the game** (runs in `out/runs/`, film and pictures in `out/passes/eld/` on `ai`; no plugin fault and no `SimulationException` in any of them):

- `eldpass-film` (plugin `322db381`, the code of `e869832`; trial copy with the new models): 19 scenes, every ability once, the active ones by a player's order; all started.
  Crushing Stride 28 m, Skyleap 33 m, Khaine's Onslaught about 20 m, each to the place ordered. Orks under Banshee Howl walk 4 m/s instead of 6. Burning Aura
  strikes about every 5 s and shows nothing Necron. After the film all nine new models in a fight. Film: `film1/film.mp4`.
- `eldpass-panels` (same plugin): every unit and commander with its buttons, the ability tooltips, research and buildings. Nightwing Strike and Eldritch Storm by order.
- `eldpass-ai` (same plugin): the computer player, won after 91 s of fighting. It was given one or two of each unit and the commanders' equipment by order; the use was its own:
  Destructor 5 times, Burning Aura 4, Hit and Run 3, Holo-fields 3 (Falcon and Fire Prism), Fleet of Foot 2, Crushing Stride 2, Banshee Howl, Guide, Skyleap, Khaine's
  Onslaught, Embolden and Serpent Shield once each. Banshee Howl came 6 times in `merge3-sob`.
- `eldpass-final` (plugin `3175473c`, `3f514b5` of `main`; pack `7e5a24b`, which is the pushed one but for the rule of Missile Salvo): the numbers.
  War Walker 13.1 m/s instead of 9.4 with Hit and Run, and 0.75 times the damage taken; Guardians 8.9 instead of 6.0 with Fleet of Foot; Hollow Armour, Holo-fields and
  Serpent Shield 0.65 times (the first and last in `eldpass-panels`); Burning Aura takes 2 armour from an Ork walker; the Wraithlord walks off by order after his charge. Eight wargear menus.
  Doom and Path of the Warrior by order.
- `eldpass-ai2` (plugin `67960027`, `e22d317` of `main`; pack as pushed): the computer player with four squads each of Dark Reapers and Wraithguard against waves of Orks brought by order.
  In about 3 minutes of game time it used Missile Salvo 12 times or more and Hollow Armour 7 times or more (0.65 times the damage taken on all four squads). At the first salvo the nearest Orks
  were about 80 m away. The script ends this match, so it has no winner.

**Not proven:**

- The last scene of `eldpass-final` was meant to show the computer player with these two abilities and tested nothing: slot 2 got the stock Space Marine squads, which do not have them.
- The leap or charge of a commander who has joined a squad. The game's data has the step that takes him out of it first, as the stock abilities do. The test gave the
  order to the Autarch, and while he is joined the game takes orders only through the squad, so nothing happened.
- How much Guide, Living Legend, Embolden, Missile Salvo and Run Them Down add, and the 15 % less damage of Banshee Howl: only that they are on.
- Farsight and Wraithguard from the Webway were not used in this pack (the slot takes two stratagems at a time). Their pictures, the third stage of the Listening Shrine and four squad
  bonuses (Autarch's Command, Warlock's Escort, Seer's Guidance, Khaine's Presence) were not on screen.
- Whether Scorpions are too strong as ambushers. A match against an easy opponent says nothing about balance.

War Shout (80 % less damage taken) and Holo-fields (35 %) on one tank add up to more than all of it; the game always lets 10 % of a blow through (measured by the Thousand Sons'
pass), so the tank can still be hurt.

**A matter of taste:** Banshee Howl lights up every enemy in bright red for about two seconds, the look of the stock ability it comes from. The buffs on
oneself show nothing on the unit.

## Summary

- **The idea behind it:** Eldar live by speed, foresight and not being hit. Today most squads have nothing to use, and the wrong one is invisible.
- **New (10):** Guardian Defenders and Fire Dragons *Fleet of Foot*, Howling Banshees *Banshee Howl*, Dark Reapers *Missile Salvo*, Wraithguard
  *Hollow Armour*, Wraithlord *Crushing Stride*, War Walker *Hit and Run*, Falcon and Fire Prism *Holo-fields*, Striking Scorpions *Shadow Cloak*
  (passive), Jetbikes *Run Them Down* (passive), Phoenix Lord *Living Legend* (passive).
- **Swapped (6):** Wave Serpent *Serpent Shield*, Farseer *Guide*, Autarch *Skyleap*, Warlock *Destructor*, Avatar *Khaine's Onslaught* and
  *Burning Aura*.
- **Changed (1):** the computer player uses the Warlock's *Embolden* in melee too.
- **Kept:** Rangers, Swooping Hawks, all other commander abilities; some get a better name.
- **The player loses:** the Dark Reapers' Stealth, the Avatar's escape and his extra toughness, the Warlock's charge, the Farseer's faster casting, the
  Autarch's eye for hidden enemies, the Wave Serpent's grenades.
- **Icons:** 98 pictures. 47 upgrades and 6 stratagems drawn for this pack, 19 shared ones for research, 26 for abilities (16 shared signs). No Space
  Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Dark Reapers, heavy missile troops, are invisible from a distance. Striking Scorpions, the ambushers, are not. Swap that? | **Yes.** It also mends the balance: the simulator has the pack at +5 % (stock Space Marines +3 %), with the swap at +3 %. Needs the Chaos Space Marines' plugin addition (their decision 1), made to work both ways. Without it Reapers stay hidden and Scorpions seen. |
| 2 | The Avatar of Khaine can buy a teleport home when hurt. Let him buy a charge instead? And let his *Burning Aura*, now only +20 % health and less damage taken, really burn those near him? | **Yes, both.** A war god does not flee; the Lord of Khorne loses the same escape. |
| 3 | Give the Autarch wings and a jump, in place of *Path of Command* (sees farther, uncovers hidden enemies)? | **Yes.** His source model has the wings. The pack then has no unit that uncovers hidden enemies from afar, only the stratagem *Farsight*. You get a picture first. |
| 4 | Show what was bought? Today every Exarch looks like his squad, and the Autarch carries a fusion gun whatever he shoots. | **Yes.** A conversion, no new art: Exarchs for Banshees, Hawks and Reapers; reaper launcher, shuriken catapult and fusion gun for the Autarch, each with its own firing clip; the Wraithlord's shuriken cannon; the Warlock's witchblade. You get pictures first. Without it the weapon names marked "4" below stay as they are. |
| 5 | Swooping Hawks fight hand to hand, though they carry lasblasters. Make them shooters? | **Not now.** They would need separate numbers for gun and blade, which the tables cannot give yet. They keep their leap. |
| 6 | Raise prices? | **No,** if decision 1 is yes. If it is no: Howling Banshees 10 % up, which also gives +3 %. Real fights had the pack at +9 % (±8). It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. **Storm Guardians** have model, numbers and name, but no
building makes them: that is the Chaos Space Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Rangers | "Shadow Cloak": unseen from a distance | yes | Keep. |
| | bought, one of two: "Rangers Comms Array" (+8 % Psychic Might) or "Healing Stones" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Guiding Runes. |
| Guardian Defenders | "Plasma Grenades"; "Fusion Overcharge" with one of the leader's weapons | yes | Keep. |
| | nothing of their own | - | **New: Fleet of Foot.** 8 s of +40 % speed, cd 35. |
| Howling Banshees | only the Exarch's "Fusion Overcharge" | - | **New: Banshee Howl.** Enemies within 25 m: -30 % speed, -15 % damage for 8 s, cd 45. Banshees traded for Hawks swap it for the leap. |
| Swooping Hawks | "Skyleap", 50 m, cd 25 | yes | Keep. |
| Striking Scorpions | nothing | - | **New, passive: Shadow Cloak.** Unseen from a distance until they attack (decision 1). |
| Dark Reapers | "Shadow Cloak" | no | **Removed** (decision 1). An Autarch with Veiled Command can still hide the squad he joins. |
| | nothing else | - | **New: Missile Salvo.** 8 s of +35 % attack rate, cd 40. As the Tau's Sky Ray. |
| Fire Dragons | nothing | - | **New: Fleet of Foot**, the same. Their guns reach 45 m at most, so they have to get there. |
| Wraithguard | nothing | - | **New: Hollow Armour.** 8 s of -35 % damage taken, cd 45. As the Thousand Sons' Khopesh Rubricae: nobody inside who could be hurt. |
| Jetbike Squadron | nothing | - | **New, passive: Run Them Down.** +50 % damage to retreating enemies. As the Chaos Bikers. |
| Wraithlord | "Wraithlord Flamers": a salvo of grenades | the effect fits, the name does not | Keep, renamed Missile Launcher, as on the War Walker. |
| | "D-Cannon Overcharge" with the D-cannon | yes | Keep. |
| | nothing else | - | **New: Crushing Stride.** Charge up to 35 m, knocks enemies down, cd 35. The numbers of the Defiler's Claw Rush. |
| War Walker | "Missile Launcher" | yes | Keep. |
| | nothing else | - | **New: Hit and Run.** 6 s of +40 % speed and -25 % damage taken, cd 35. As the Dark Eldar's Hellions. |
| Falcon, Fire Prism | nothing | - | **New: Holo-fields.** 8 s of -35 % damage taken, cd 45. The other packs' Smoke Launchers and Night Veil. |
| Wave Serpent | "Shuriken Cannon": a salvo of grenades | no | **Swap: Serpent Shield.** 8 s of -35 % damage taken, cd 45. |
| | "Starcannon Overcharge" with the starcannons | yes | Keep. |
| Storm Guardians | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Fleet of Foot: [flamer-squads.md](flamer-squads.md). |

Scorpions and Jetbikes have no upgrade slots, so their passive abilities have no button. The units' descriptions will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Phoenix Lord | "War Shout": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. |
| | "Phoenix Charge": 52 m, three charges | yes | Keep. |
| | nothing passive | - | **New, passive: Living Legend.** Eldar within 25 m deal 10 % more damage and move 10 % faster. The donor's bonus of this kind works only in a campaign mission. |
| Farseer | "Guide": he himself attacks 50 % faster, his abilities are ready 30 % sooner, bought | no: he guides nobody | **Swap, name kept:** Eldar within 30 m attack 25 % faster for 10 s, cd 50, for the same price. The numbers of the Lord Kakophonist's Rising Cacophony. |
| | "Mind War", "Eldritch Lightning", "Psychic Storm", "Fortune" (stands still under a dome that stops shots), "Seer's Guidance", "Seer's Guidance: Fury" | yes | Keep. |
| Autarch | "Path of Command": sees farther, uncovers hidden enemies, bought | half | **Swap: Skyleap.** Jump up to 45 m, cd 35, for the same price (decision 3). |
| | "Fusion Shot": one strong shot, 70 m; "Improved Fusion Shot" | the effect fits; the name no longer with decision 4 | Keep, renamed Reaper Shot and Reaper Shot: Honed. |
| | "Shadow Cloak", "Veiled Command", "Autarch's Command", "Plasma Charge", "Master Strategist", "Mark Target", "Fusion Gun: Overcharge" | yes | Keep. |
| Warlock | "Enhance": a charge, 50 m, cd 30, bought | no | **Swap: Destructor.** Psychic fire, area damage 60 at up to 35 m, cd 25, for the same price. The computer player never uses the charge; the fire has a setting it does use. |
| | "Embolden": +40 % damage within 30 m for 10 s | yes | **Changed:** the computer player uses it in melee too, not only in a firefight. As the World Eaters. |
| | "Runes of Battle", "Warlock's Escort", "Empower", "Protect", "Quicken", "Defiant Spirit", "Jinx", "Runes of Life" | yes | Keep. |
| Avatar of Khaine | "Webway Withdrawal": teleports to the reserve, cd 180, bought | no | **Swap: Khaine's Onslaught.** Charge up to 35 m, hits and knocks down who is there, cd 40 (decision 2). The Lord of Khorne's Headlong Charge. |
| | "Burning Aura": +20 % health, -10 % damage taken, bought | no: nothing burns | **Swap, name kept:** every 5 s enemies within 15 m take a little damage and lose 2 armour for 5 s (decision 2). The Daemons' Creeping Rot. |
| | "Wailing Doom", "Khaine's Presence", "Khaine's Presence: Molten Hide", "Iron and Blood", "Khaine's Wrath", "Dread of Khaine", "Fire Overwatch" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. "4" = only with decision 4.

| Where | Now | New | Why |
|---|---|---|---|
| All vehicles, the button for fast repair | Power of the Machine Spirit | Wraithbone Mending | the donor's word; the check skips it, as the CSM proposal says |
| Farseer, tooltip of the bought lightning | Mind War | Eldritch Lightning | the name its upgrade has |
| Farseer's and Avatar's second squad bonus, on the upgrade | Seer's Guidance; Khaine's Presence | Seer's Guidance: Fury; Khaine's Presence: Molten Hide | the approved names reached only the tooltips; now two upgrades of each share one name |
| Avatar, text of Khaine's Wrath | "Reduces all damage taken" | "Increases damage dealt" | a mistake of the stock game |
| Warlock, text of Embolden | "Increases ranged damage" | "Increases damage" | by the game's data it counts for every weapon |
| Upgrade that trades Banshees for Hawks | Hawk Talon Blades | Call the Swooping Hawks | that is what it does; the Banshees' "Can equip Jump Packs" becomes "Can be traded for Swooping Hawks" |
| Falcon's gun, against infantry, fast | Pulse Laser Turret | Scatter Laser | a pulse laser hunts tanks; the model carries both |
| Wraithlord's gun, against infantry, fast | Bright Lance | Shuriken Cannon | 4; a bright lance hunts tanks |
| Autarch's guns: 90 m, against infantry; 60 m, fast; 45 m, against vehicles | Fusion Gun; Long-range Fusion Gun; Fusion Gun: Overcharge | Reaper Launcher; Avenger Catapult; Fusion Gun | 4. The second was approved because the model has only the fusion gun. The third's ability keeps the name Fusion Gun: Overcharge |
| Guardians' long-range gun | Lasblasters | Long-range Catapults | they carry shuriken catapults; lasblasters are the Hawks' |
| Dark Reapers, role and description | Sniper Infantry, Invisible at a distance | Missile Infantry, Fires in salvoes | with decision 1; the Scorpions get the line "Invisible at a distance" |
| Large turret | Brightlance Platform | Heavy Brightlance Platform | the upgraded small turret has the same name |
| Research, more HP for Rangers, Reapers, War Walker | Pathfinder Cloaks I | Pathfinder Wards | no cloak on a War Walker, and there is no II |
| Research with a I but no II | Aspect Mastery I, Swift Claim I | Aspect Mastery, Swift Claim | |
| Research, tanks start with experience | Exarch Training | Veteran Pilots | Exarchs lead squads |
| Research, more experience for units of the Vaul Portal | Bonesinger Mastery | Ancestral Memory | a bonesinger grows wraithbone, he teaches nobody |
| Stratagem, text of Eldritch Storm | "from orbit" | "a storm of psychic lightning" | |
| Stratagem, reinforcements | Wraithguard Reinforcements | Wraithguard from the Webway | clumsy |

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Fleet of Foot, Banshee Howl, Missile Salvo, Crushing Stride, Living Legend, Guide,
  Destructor.
- **Not tried yet:** Stealth given to a squad that has none, Hollow Armour, Holo-fields and Serpent Shield (less damage taken), Hit and Run on a walker,
  Run Them Down on a squad, Skyleap and Khaine's Onslaught on a commander, Burning Aura (so far only on the Necrons' Skorpekh Lord; its effect may
  look Necron, then it goes without one).
- **Decision 1:** the simulator counts who is hidden, not what a surprise attack is worth. If Scorpions turn out too strong in the match, their price goes up.
- **Leap and charge tear a commander from the squad he has joined.** That is how the stock abilities work; the texts will say so.
- **Skyleap with one jumper:** in a squad each jumper brings his own damage, one alone needs the multiplier, as with the Daemons' Bloodthirster.
- **Destructor** is refused to a Warlock held in melee, by the game's rule for spells. By the data he cannot be held.
- **The Warlock** moves like a bike and only Jetbikes can join him, because his donor rides one; our model walks. Not changed here.
- **The Phoenix Lord** is the Banshee Exarch's model. With decision 4 both are on the field, he larger and with an executioner; the Banshees' Exarch then
  gets the pair of mirrorswords for the power blade.
- **Decision 4 on your machine:** your better models from Dawn of War III have no Exarchs and no second weapons. The pack's own would stand beside
  them. That Autarch has wings already.
- **Looks:** the buffs on oneself show no effect of their own, there is no shimmer to see from Holo-fields and Serpent Shield, and leaping units glide in
  their pose. The source has flying clips for Autarch and Hawks' Exarch; using them needs work on the plugin and is not part of this.
- **Considered, left out:** a mark or a pinning shot for the Rangers (hiding is theirs, and the pack is strong enough), a teleport for the Wraithguard as the
  Chaos Terminators have it (that would be Warp Spiders' work), grenades for the Hawks.

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" = drawn once for all packs, coloured per pack.

**Look:** black wraithbone and bone-white plates in long curves, dark red cloth, round gems, a violet glow. Stratagem sky: black to deep violet
with magenta light.

### Upgrades: 47 pictures, own, from 36 sculpts

| Group | Pictures |
|---|---|
| Points (6) | Listening Shrine I to III: one shrine with stage marks; Plasma Output I to III: one crystal between two horns, with stage marks |
| Buildings (3) | greater portal (one picture on all three that train units); bright lance; dragon's breath flamer |
| Tanks (4) | scatter laser, prism cannon, twin starcannons, twin bright lances (the turret's sculpt) |
| War Walker (2), Wraithlord (2) | shuriken cannon (one sculpt), twin bright lances, D-cannon |
| Wraithguard (2) | heavy wraithcannon, D-scythe |
| Fire Dragons (1), Dark Reapers (2) | firepike; starshot missile, the Exarch's shuriken cannon |
| Guardians and Exarchs (5) | avenger catapult, long-range catapult, grenade launcher; executioner with fusion pistol, power blade with flame pistol |
| Farseer (1) | seer staff |
| Warlock (6) | witchblade; five rune stones as bonuses: Empower, Quicken, Defiant Spirit, Jinx, Runes of Life |
| Autarch (8) | weapons: reaper launcher, catapult and fusion gun (the squads' sculpts); bonuses: Autarch's Command, Veiled Command, Reaper Shot: Honed, Master Strategist, Mark Target |
| Avatar (5) | weapons: blade, axe, spear; bonuses: Iron and Blood, Khaine's Wrath |

Three more open upgrades take the sign of their ability: *Shadow Cloak*, the Autarch's *Skyleap*, *Burning Aura*. If you turn down decision 2 or 3,
Burning Aura or Path of Command gets a picture of its own.

### Research: 19 pictures from 16 signs, all shared

The same 19 as all ten Space Marine packs, explained in the [CSM proposal](csm.md). Here on:

| Sign | Research | Sign | Research |
|---|---|---|---|
| `armour` | Aspect Mesh | `veteran` | Paths of War, Veteran Pilots |
| `armour_heavy` | Spirit Stones | `attack_all` | Aspect Mastery |
| `health` | Pathfinder Wards, Reinforced Bulwarks | `stealth` | Cameleoline Cloaks |
| `health_heavy` | Wraithbone Lattice | `contempt` | Warrior Focus |
| `guard` | Aspect Armour | `reserve` | Webway Reserves |
| `melee` | Laser Lances | `gate` | Webway Gate Capacity |
| `speed_squad` | Aspect Portal Attunement, Wraithguard Awakening | `reserve_speed` | Lightning Deployment |
| `capture` | Swift Claim | `xp` | Ancestral Memory |

### Stratagems: 6 pictures, own

| Stratagem | Subject |
|---|---|
| Nightwing Strike | Nightwing diving, wings swept |
| Eldritch Storm | whirl of violet lightning |
| Path of the Warrior | crested Aspect helmet in a ray of light |
| Doom | cracked rune over a falling figure |
| Farsight | eye made of runes |
| Wraithguard from the Webway | smooth Wraithguard head in a glowing arch |

### Abilities: 26 pictures

16 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Shadow Cloak |
| `abi_regrow` | figure rising out of a broken one | Healing Stones |
| `abi_income` | the research sign's drop | Guiding Runes |
| `abi_grenade` | grenade | Plasma Grenades |
| `abi_shot` | muzzle flash | all overcharged shots, Reaper Shot |
| `abi_missile` | missile, nose up | Missile Launcher |
| `abi_dash` | runner with speed lines | Fleet of Foot, Hit and Run |
| `abi_frenzy` | three quick strokes | Missile Salvo |
| `abi_leap` | arc with landing mark | Skyleap, Call the Swooping Hawks |
| `abi_charge` | wedge breaking a line | Crushing Stride, Khaine's Onslaught, Phoenix Charge |
| `abi_screen` | shield in a haze | Hollow Armour, Holo-fields, Serpent Shield, Protect, Fortune |
| `abi_weaken` | broken blade in a ring | Banshee Howl, Dread of Khaine |
| `abi_corrode` | cracked, dripping shield | Burning Aura |
| `abi_rally` | raised blade with rays | War Shout, Wailing Doom, Embolden, Guide |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Plasma Charge |

- **1 from the Guard:** Psychic Storm.
- **9 own:** Mind War (a head split by a ray), Eldritch Lightning, Destructor, and in a hexagon as lasting bonuses: Seer's Guidance, Seer's Guidance:
  Fury, Warlock's Escort, Runes of Battle, Khaine's Presence, Khaine's Presence: Molten Hide. Living Legend takes the picture of Runes of Battle if the
  panel shows it.

Ground for the signs: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
