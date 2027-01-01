# Chaos Space Marines: abilities and icons

> **Changed on 2027-01-01** (owner: "i dont like that", then "yes" to the proposal): Khorne Berzerkers with jump packs stay Khorne Berzerkers. They keep figure, voice, health, damage and Blood Rage, get a jump pack on their back and the jump beside it; the upgrade is called Jump Packs, the leader Skull Champion. Raptors are a squad of their own, bought where the Berzerkers are. Where a line below says that they become Raptors, this takes its place: [jump packs](../jump-packs.md).

**Approved and built 2026-12-30**, not in a release yet; it needs a shared plugin newer than 0.4.7. Pack `csm`, Space Marine rules. What came out of
it, and what differs from the plan: [Result](#result). Below that stands the proposal as approved.
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Everything in the proposal is worked out from the
pack's tables, its models and the game's data (Patch 2). Shared things have the names of the [Dark Eldar](dke.md),
[Daemons](dae.md), [Tau](tau.md) and [Guard](gua.md) proposals. First pack on Space Marine rules: the last section says what the four legions take over.

## Result

**As approved, except where it says so here.** The five models with bought weapons (decision 3) were approved as pictures on the same day and are in the
pack. Left what was seen before, whatever was bought, beside it the new ones.

![Chaos Terminators, Dreadnought and Lord: before and with the bought weapon](csm-guns.jpg)

| | |
|---|---|
| Abilities | all 11 new ones and the swapped one are in, with own names and texts; the Noise Marines have lost their Stealth |
| Computer player | used eleven of the twelve by itself or had them always on. Not seen with it: Warp-Knit Flesh, which needs no decision (no squad of Possessed fell below 30 % in those runs) |
| Bought weapons | seen on the model: Terminators' autocannon and heavy flamer, Dreadnought's plasma cannon, Chaos Lord's maul and autocannon |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`; 97 pictures, 64 of them sculpted for Chaos, 33 shared signs |
| Names | the table "Names left over" is in; `tools/text_check.py` finds no Space Marine word |
| Prices | Possessed 10 % up as approved, nothing else. Simulator, against all four stock factions: +4 % (±1), before +5 %, stock Space Marines +4 % in the same run. It counts no ability on a button, no healing and no called squad |

**Different from the plan, or found on the way:**

- **The Icon Bearer's call is a piece of equipment** he buys at his first veterancy level (*Gather the Faithful*), as the charge was before it.
- **Two of Abaddon's pictures were still the Lion's** in the first match. The icon check did not know that a leader made from a campaign unit brings
  buttons no Space Marine player ever has, and called the right entries a fault. It knows now; the four legions, Custodes and Votann have the
  same two pictures open.
- *Power of the Machine Spirit* on the vehicles' repair button has a name of its own; the text check had let it through (mended by the Tau pass).
- **Warp-Knit Flesh healed 6 health instead of 500** as the stock ability stands: it stops at what the figures still standing can hold, and at 30 % health
  only one of three stands. A new key, `"fallen"`, lifts that limit. Now a squad at 25 % gets 500 health within 10 s; the fallen do not get up again.
- **The keys `amount` and `period`** had never worked: an ability that used one was left out of the match. Mended in the plugin.
- **Sixth place in the unit panel** (left open by [unit-panel.md](../unit-panel.md)): Dark Bargain stands there. Used once by a mouse click and once by its
  key, K; both work (run `csmpass-click2`). It is the fifth button, because the weapon's takes two places; a real sixth button, with Ctrl and a key, does
  not occur in this pack.

**Seen in the game** (runs in `out/runs/`, pictures, film and scripts in `out/passes/csm/`):

- `csmpass-film1`: each new ability once by a player's order, on open ground. All started; the call brought a squad of Cultists. Film `film1/film.mp4`.
- `csmpass-panels1`: every unit and commander with its buttons, the wargear menus, the research of four buildings, the tooltips.
- `csmpass-final1`: Abaddon with his own pictures, Curse of Chaos and Warp Sight, the points.
- `csmpass-final2`: all panels again after the merge with the Daemons, Tau and Guard passes, the last two stratagems.
- `csmpass-heal1`, `heal5`: Warp-Knit Flesh read off the health number: 660 to 666 before, 660 to 1161 now. The run on the pushed state is `csmpass-heal6`, plugin `72ab8f30`.
- `csmpass-ai1`, `ai2`: the computer player. In `ai2` the commanders' equipment was bought for it by order, the use was its own; the Icon Bearers called
  three times, and it won.
- `csmpass-guns1`, `guns2`: the five models with bought weapons, in a trial copy of the pack: bought, firing, Lord and Dreadnought also falling.
- `csmpass-last1`: the last match, everything together on the merged `main` (plugin of `1a14bc3`, checksum `d6a0c1e6`; pack with the five models). The
  computer player had all units, the weapons and equipment were bought by order. It won. All five models were loaded and drawn, and by itself it used Dark
  Bargain, Blood Rage, Wall of Noise, Braced Fire, Warp Step, Fire Frenzy, Claw Rush, the Icon Bearer's call and, on the Predator,
  Smoke Launchers (damage taken x0.65, then x1.00 again; too late for the log's last `ability uses` summary); Run Them Down was on. No close picture of the
  Dreadnought's plasma cannon here: `f3` to `f6_dreadplasma.png` show the ordinary Dreadnought, the plasma one is in `guns1`. `icon_check.py --census`: 0 open.

**Weak spots:** the buffs on oneself (Dark Bargain, Blood Rage, Braced Fire, Fire Frenzy) show no effect on the unit. Wall of Noise is a red
burst: a stock effect, its colour cannot be changed. The better Terminator and Dreadnought a player converts from Space Marine 2 have no models for the
bought guns: there the pack's own figure stands beside them. That Run Them Down adds its 50 % against retreating enemies is read from the game's tables, not
measured. Dread Presence and Wall of Noise were not tried on the same enemies.

### For the other packs on Space Marine rules

Taken from this pass's runs and tables; do it right at once.

**Tables**

- An ability a commander has to buy (*Gather the Faithful*, on the donor's charge) cannot be used before its upgrade: a scene or order has to buy it first
  (`veteran`, then `upgrade`).
- Healing copied from `abi_adm_tchnoarchuniq_selfrepair` stops at what the standing members can hold: use `"fallen": true`, and read the health number in the
  panel. `amount` and `period` work only with a plugin from `46e0343` on.
- A leader made from a campaign unit (the Lion: Abaddon, the primarchs, Trajann, High Kâhl) has two buttons no Space Marine player ever has. Rerun
  `tools/icon_check.py` from today's `main`: an older one calls the right entries a fault.
- A debuff on an area copied from `abi_spm_termcptuniq_offense_debuff` with `"stack": false` has no effect on damage taken, armour and speed (found by the Tau
  pass, which repairs it in the plugin). Look at `AbilityLog`, not only at the button.
- Every pack needs `!pack/icons/*.png` in its `.gitignore`, else its icons never reach the repository.
- A vehicle that buys another weapon gets another id (`unit_csm_dreadnoughtrdm_onsgatling_default` becomes `unit_csm_dreadnoughtrdm_plasmainci`): orders and
  pictures after the purchase have to name the new one. Terminators and Chaos Lord keep theirs.
- `tools/pack_paint.py` writes `pack/schemes.json` anew. It used to drop schemes its colour folder has no file for (here Thousand Sons); since 2026-12-30 it
  keeps them and says so.
- A weapon model that sticks out of the body makes the unit shrink: correct `height` until the scale in the log is that of the ordinary model.

**Computer player**

- These it used as they stand here: buffs on oneself on `abi_ork_gorkanaut_fire_rate_buff`, the jump on `abi_nec_deathmark_teleportjump` with `"auto": "general_charge"`,
  the debuff around the squad with `"auto": "gorkanaut_selfDmgBuff"`, the call on `abi_nec_skorpekhlduniq_spawn_skorpekh`. It does not buy the commanders' equipment
  reliably: buy it by order in the test, the use is its own.

**Matches**

- To play the pack on slot 1: `SLOT=1` and the map `HiveCity_HighStratum_mp_2p_01`. On the usual map slot 1 belongs to the Orks, and foot squads stay out of the picture.
  Give `SpawnPos`, else scenes have no ground.
- Four runs proved nearly everything: every ability once by order (`film.sh`), all panels, menus and research (`panels.py`, `final.sh`), the computer player with bought
  equipment (`ai2.sh`), a last one on the pushed state. The slot shows two stratagems at a time, so four take two runs. Scripts: `out/passes/csm/` on `ai`.
- Test a frozen copy of the pack (`snap.sh`), so that work can go on beside the run.

## Summary

- **New (11):** Chaos Space Marines *Dark Bargain*, Berzerkers *Blood Rage*, Noise Marines *Wall of Noise*, Havocs *Braced Fire*, Terminators
  *Warp Step*, Dreadnought *Fire Frenzy*, Defiler *Claw Rush*, Predator and Vindicator *Smoke Launchers*, Possessed *Warp-Knit Flesh* (passive),
  Bikers *Run Them Down* (passive), Abaddon *Warmaster's Will* (passive).
- **Swapped (1):** the Icon Bearer calls Cultists (*Gather the Faithful*) instead of charging.
- **Kept:** Cultists, Raptors, Land Raider, everything of Chaos Lord, Sorcerer and Aspiring Champion; some get a better name.
- **The idea behind it:** Chaos buys power at a price. Dark Bargain and Fire Frenzy hit harder, but the unit takes more damage meanwhile.
- **The player loses:** the Noise Marines' Stealth and the Icon Bearer's charge.
- **Found on the way:** Plague Marines are finished, but no building makes them (decision 4).
- **Icons:** 101 pictures. 49 upgrades and 6 stratagems drawn for Chaos, 19 for research (16 signs, 6 of them new), 27 for abilities (16 shared
  signs). No Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Noise Marines are invisible from a distance, like the donor's snipers. Take that away and give them a blast of sound that slows and weakens enemies? | **Yes.** They are the loudest troops there are. They lose protection by it. Needs a small plugin addition; without it they keep Stealth and get the sound all the same. |
| 2 | Shall the Icon Bearer call a free squad of Cultists every 120 s, in place of *Dark Zeal*, a charge? | **Yes.** Gathering followers is his work, and the computer player never uses the charge. Same plugin addition as the Dark Eldar's decision 2; without it he keeps the charge. |
| 3 | Terminators, Dreadnought and Chaos Lord look the same whatever gun they buy. Show the bought weapon? | **Yes:** Terminators' autocannon and heavy flamer, the Dreadnought's plasma cannon, the Lord's maul and autocannon. The source models have all five, the guns with firing clips: a conversion, no new art. You get pictures first. |
| 4 | Plague Marines have model, numbers and name, but no building makes them: the Space Marines do not sell that flamer squad in a skirmish either. The same squad is missing in all ten packs on their rules. Put it on sale? | **Yes, as a task of its own for all ten.** The plugin can do it since the Guard. It needs prices and a film per pack, and the computer player would not buy them. Not part of this pass. Done on 2026-12-31: [flamer-squads.md](flamer-squads.md). |
| 5 | Raise prices for the new abilities? | **Possessed 10 % up, by judgement**, for healing that works unasked. Nothing else before the simulator has run: it has the pack at +6 % (stock Space Marines +3 %), real fights at +10 % (±8). If it ends up above +6 %, prices go up until it is back. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Cultists | "Shroud of Shadow": unseen from a distance | yes | Keep. |
| | bought, one of two: "Cultists Comms Array" (+8 % Dark Glory) or "Fresh Converts" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Praise the Dark Gods. |
| Chaos Space Marines | "Frag Grenades"; "Champion: Overcharged Plasma" with one of the champion's weapons | yes | Keep. |
| | nothing of their own | - | **New: Dark Bargain.** 8 s of +30 % damage and +2 armour penetration, but they take 15 % more damage. cd 40. |
| Khorne Berzerkers | only the champion's plasma shot | - | **New: Blood Rage.** 8 s of +25 % damage and +25 % speed, cd 40. Berzerkers who become Raptors swap it for the jump. |
| Raptors | "Jump Pack Assault", 50 m, cd 25 | yes | Keep. |
| Possessed Marines | nothing | - | **New, passive: Warp-Knit Flesh.** Badly hurt, the squad heals up to 500 health within 10 s, at most every 100 s. |
| Noise Marines | "Shroud of Shadow" | no | **Removed** (decision 1). |
| | nothing else | - | **New: Wall of Noise.** Enemies within 45 m: -25 % speed, -20 % damage for 8 s, cd 45. |
| Havocs | nothing | - | **New: Braced Fire.** 10 s of +35 % attack rate and +3 armour penetration, but 60 % slower. cd 40. As the Tau's Broadsides. |
| Chaos Terminators | nothing | - | **New: Warp Step.** Gone, and there again within 45 m, cd 60. |
| Chaos Bikers | nothing | - | **New, passive: Run Them Down.** +50 % damage to retreating enemies. |
| Chaos Dreadnought | "Frag Launcher", or "Plasma Destroyer Overcharge" with the plasma cannon | yes | Keep. |
| | nothing else | - | **New: Fire Frenzy.** 8 s of +50 % attack rate, but it takes 20 % more damage. cd 45. |
| Defiler | "Frag Launcher" | yes | Keep. |
| | nothing else | - | **New: Claw Rush.** Charge up to 35 m, knocks enemies down, cd 35. |
| Chaos Predator, Chaos Vindicator | nothing | - | **New: Smoke Launchers.** 8 s of -35 % damage taken, cd 45. As the Guard's tanks. |
| Chaos Land Raider | "Frag Launcher", "Plasma Destroyer Overcharge" | yes | Keep. |
| Plague Marines | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Unfeeling March: [flamer-squads.md](flamer-squads.md). |

The two passive ones have no button: Possessed and Bikers have no upgrade slots. The unit's description will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Abaddon | "Daemonic Roar": +75 % damage, -80 % damage taken within 30 m for 15 s | the effect fits, the name does not: he is no daemon | Keep, renamed Warmaster's Command. |
| | "Daemonic Charge": 52 m, three charges | the same | Keep, renamed Despoiler's Onslaught. |
| | nothing passive | - | **New, passive: Warmaster's Will.** Chaos units within 25 m deal 10 % more and take 10 % less damage. The name was approved with the donor words, but the bonus it belongs to works only in a campaign mission. |
| Chaos Lord | "Dark Glory": +75 % melee damage within 30 m for 10 s | the effect fits, the name is taken by the pack's resource | Keep, renamed Call to Slaughter. |
| | "Lord's Retinue", "Retinue: Hardened", "Thrive on Slaughter", "Dread Presence", "Fleshmetal Plate", "Hatred of Ages", "Warp Withdrawal", "Fire Overwatch" | yes | Keep. |
| Sorcerer | "Doombolt", "Doombolt: Warp Lightning", "Chains of Torment", "Warp Shield", "Warptime", "Sorcerer's Coven", "Coven: Warp Fury" | yes | Keep. |
| Icon Bearer | "Dark Zeal": charge, 50 m, cd 30 | half | **Swap: Gather the Faithful.** Calls one squad of Cultists, cd 120 (decision 2). |
| | "Litany of Despair": 40 % less damage taken within 30 m for 10 s | the effect fits, the name does not | Keep, renamed Litany of Endurance. |
| | "Icon of the Dark Gods", "Bearer's Congregation", "Dark Sermon", "Litany of Slaughter", "Litany of Wrath", "Litany of Defiance", "Bloodied Fervour", "Aura of Dread" | yes | Keep. |
| Aspiring Champion | "Killing Shot", "Killing Shot: Honed", "Blight Charge", "Dark Omen", "Shroud of Shadow", "Champion's Warband", "Warband: Shrouded", "Mark for Death", "Raid Planner" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on:

| Where | Now | New | Why |
|---|---|---|---|
| All vehicles, the button for fast repair | Power of the Machine Spirit | Bound Daemon | the donor's word. The check skips this title in all ten Space Marine packs; that gets fixed |
| Sorcerer, tooltip of the bought lightning | Doombolt | Doombolt: Warp Lightning | the name its upgrade has |
| Chaos Lord, text of Hatred of Ages | "Reduces all damage taken" | "Increases damage dealt" | a mistake of the stock game: the upgrade does the second |
| Berzerkers, upgrade that makes them Raptors | Raptor Chainswords | Raptor Jump Packs | that is what they get |
| Aspiring Champion's guns | Champion's Bolter; Combi-plasma | Champion's Bolt Pistol; Warpfire Pistol | he carries one pistol; same rule as the approved Cursed Bolt Pistol |
| Icon Bearer's weapon | Accursed Crozius | Cursed Chainsword | that is what he carries |
| Havocs' upgrade | Multi-meltas | Hexfire Guns | the model carries a lascannon, the better one from Space Marine 2 a heavy bolter |
| Noise Marines' leader | Noise Champion: Sonic Carbine | Noise Champion: Sonic Bolt Pistol | that is what he carries |
| Noise Marines, role and description | Sniper Infantry, Invisible at a distance | Sonic Infantry, Slows and weakens enemies | with decision 1 |
| Dreadnought's overcharged shot | Plasma Destroyer Overcharge | Plasma Cannon: Overcharge | its gun is called Plasma Cannon |
| Turret's upgrade | Twin Lascannon | Missile Launcher | the model shows missile tubes |
| Stratagem, reinforcements | Chaos Terminators Reinforcements | Terminators from the Warp | clumsy |

"Raptor Champion" is right in this pack: he leads Raptors.

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Blood Rage, Wall of Noise, Braced Fire, Warp Step, Claw Rush, Warmaster's Will.
- **Not tried yet:** more damage taken as the price of a bonus (Dark Bargain, Fire Frenzy), Smoke Launchers on a tank, Run Them Down on a squad,
  Gather the Faithful, and taking Stealth away.
- **Warp-Knit Flesh** is the healing of the Mechanicus' Dominus, a single figure. On a squad it may heal only one member; then the amount changes.
- **Dread Presence and Wall of Noise** weaken the same enemies. If they add up too far, the second one counts less.
- **Decision 3 on your machine:** your better Terminator and Dreadnought from Space Marine 2 have no such variants. The one with the bought gun would
  be the pack's own model beside them, until the same is done there.
- **The Icon Bearer** moves like a bike and only Bikers can join him, because his donor rides one; our model walks. Not changed here.
- **Champions of the squads** keep sword and pistol, whatever weapon was bought. The same conversion could cover their plasma pistol later.
- **Looks:** the buffs on oneself show no effect of their own, except the Smoke Launchers: [abilities-plan.md](../abilities-plan.md#smoke-30-december). Cultists called by the Icon
  Bearer simply appear.
- **Considered, left out:** calling daemons (the pack has no daemon squad), Stealth for the Raptors, a second ability for the Land Raider.

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for Chaos, "shared" = drawn once for all packs, coloured per pack.

**Look:** black armour, old gold trim, dark red, bone, and an ember-orange glow. Stratagem sky: black to blood red with orange fire.

### Upgrades: 49 pictures, own, from 35 sculpts

"All five" = the legions have the same thing under the same name, so they take the sculpt in their colours.

| Group | Pictures | All five? |
|---|---|---|
| Points (6) | Listening Post I to III: one spiked post with stage marks; Plasma Generator I to III: one generator with stage marks | yes |
| Buildings (3) | expanded building (one picture on all three that train units), Missile Launcher, Hellfire Flamers | yes |
| Tanks (4) | autocannon turret, demolisher cannon; Land Raider: plasma destroyer, twin lascannon | yes |
| Champions of squads (2) | power maul with plasma pistol, power sword with hand flamer | yes |
| Chaos Space Marines (3) | rapid-fire bolter, marksman bolter, grenade launcher | yes |
| Havocs (1) | lascannon with a burning rune | the legions that have Havocs |
| Terminators (2), Dreadnought (2), Defiler (2) | one autocannon for all three; heavy flamer, single and twin; plasma cannon | yes |
| Noise Marines (2) | blastmaster; sonic bolt pistol | Emperor's Children only |
| Chaos Lord (6) | weapons: daemon blade, daemon maul, autocannon (the same sculpt); bonuses: Thrive on Slaughter, Fleshmetal Plate, Hatred of Ages | weapons |
| Sorcerer (1) | staff | yes |
| Icon Bearer (6) | weapon: chainsword; bonuses: Litany of Slaughter, Litany of Wrath, Litany of Defiance, Bloodied Fervour, Aura of Dread | bonuses |
| Aspiring Champion (9) | weapons: bolt pistol, cursed and warpfire (one sculpt); bonuses: Champion's Warband, Warband: Shrouded, Killing Shot: Honed, Raid Planner, Mark for Death, Dark Omen | bonuses, but for Raid Planner |

The fiftieth open upgrade, *Shroud of Shadow*, takes the sign `abi_stealth`.

### Research: 19 pictures from 16 signs, all shared

All ten Space Marine packs need the same 19.

| Sign | Here on |
|---|---|
| Drawn already: `armour` | Scavenged Armour |
| `armour_heavy` | Daemonic Wards |
| `health` | Hardened Raiders, Reinforced Bulwarks (two different menus) |
| `guard` | Warp-Hardened Armour |
| `melee` | Biker Chainblades |
| `speed_squad` | Temple Muster, Terminator Muster (two menus) |
| `capture` | Swift Conquest |
| `xp` | Long War Veterans |
| `veteran` | Blooded Warband, Blooded Engines (two menus) |
| `attack_all` (new with the Tau) | Daemonforged Weapons |
| **New: `stealth`**, the subject of `abi_stealth` on the worn plate | Shrouding Rites |
| **New: `health_heavy`**, a heart in a cogwheel | Dreadnought Hide |
| **New: `contempt`**, a breastplate in flames | Burning Hatred |
| **New: `reserve`**, figures waiting behind a line | Reserve Capacity |
| **New: `gate`**, figures in a gateway | Warp Gate Capacity |
| **New: `reserve_speed`**, an arrow coming down on a mark | Lightning Deployment |

### Stratagems: 6 pictures, own, for all five

| Stratagem | Subject |
|---|---|
| Heldrake Strike | Heldrake diving, jaws open |
| Warp Storm | beam out of a torn sky |
| Dark Favour | crowned skull in a ray of light |
| Curse of Chaos | cracked eight-pointed star |
| Warp Sight | burning eye |
| Terminators from the Warp | horned Terminator helmet; the legions with their own Terminators change the head |

### Abilities: 27 pictures

16 shared signs. 14 have the names and subjects of the other proposals, two are new:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Shroud of Shadow |
| `abi_regrow` | figure rising out of a broken one | Fresh Converts |
| `abi_grenade` | grenade | Frag Grenades, Frag Launcher |
| `abi_shot` | muzzle flash | all overcharged shots, Killing Shot |
| `abi_missile` | missile, nose up | Havoc Launcher (in the tables, no unit has it now) |
| `abi_frenzy` | three quick strokes | Blood Rage, Braced Fire, Fire Frenzy |
| `abi_leap` | arc with landing mark | Jump Pack Assault, Raptor Jump Packs |
| `abi_blink` | figure, faded and solid | Warp Step, Warp Withdrawal |
| `abi_charge` | wedge breaking a line | Claw Rush, Despoiler's Onslaught |
| `abi_screen` | shield in a haze | Smoke Launchers, Warp Shield, Litany of Endurance |
| `abi_weaken` | broken blade in a ring | Wall of Noise, Dread Presence |
| `abi_rally` | raised blade with rays | Warmaster's Command, Call to Slaughter, Dark Sermon |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_summon` | figure stepping out of a gate | Gather the Faithful |
| **`abi_income`** (new) | the research sign's drop | Praise the Dark Gods; fits every ability that brings more of the resource |
| **`abi_mine`** (new) | spiked mine, half buried | Blight Charge; fits every planted charge |

11 own: Dark Bargain (a bleeding hand), Doombolt, Doombolt: Warp Lightning, Chains of Torment, and in a hexagon as lasting bonuses: Lord's Retinue,
Retinue: Hardened, Warptime, Sorcerer's Coven, Coven: Warp Fury, Icon of the Dark Gods, Bearer's Congregation. Warmaster's Will takes the picture of Icon of
the Dark Gods if the panel shows it. Ground for the others: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.

## For the four legions

World Eaters, Death Guard, Thousand Sons and Emperor's Children use the same tables today, name for name. Their own proposals say only what differs.

- **The same in all five:** Smoke Launchers on Predator and Vindicator, Bound Daemon, the corrected texts of Doombolt and Hatred of Ages, Call to Slaughter,
  Litany of Endurance, Raptor Jump Packs where there are Raptors, all icons marked "all five" and all signs.
- **Expected to stay:** Dark Bargain on the main squad, Fire Frenzy on the Dreadnought, Warp Step on the Terminators. A legion may put its own in the place.
- **Theirs to decide:** everything on squads that are something else there (Burners, Plaguebearers, Screamers, Fiends, Blight Drones and so on), Stealth on the
  other heavy squads, the Icon Bearer's place, the leader's passive under its approved name (Red Angel's Rage, Death Lord's Endurance, Crimson King's
  Design, Phoenician's Perfection), and the leaders' "Raptor Champion", "Skull Champion" and "Noise Champion".
- "Daemonic Roar" and "Daemonic Charge" are right for the four: their leaders are daemons.
