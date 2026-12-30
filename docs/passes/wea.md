# World Eaters: abilities and icons

**Approved 2026-12-30 ("yes" to every recommendation), built and tested in matches the same day**, not in a release. It needs a shared plugin
newer than 0.4.7. Pack `wea`, Space Marine rules. What came out of it, and what differs from the plan: [Result](#result). Below that stands the
proposal as approved. Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). What all five Chaos
packs share is settled in the [Chaos Space Marines' page](csm.md); it is listed here, but explained there. Other shared names come from the
[Dark Eldar](dke.md), [Daemons](dae.md), [Tau](tau.md) and [Guard](gua.md) pages.

## Result

**As approved, except where it says so here.** One thing waits for the owner: the bought weapons on Red Butchers and Dreadnought and the Khorne hull
(decision 5) are built, were seen in a match on a trial copy, and are not in the pack.

| | |
|---|---|
| Abilities | all 11 new, 6 swapped and 2 changed ones are in, with own names and texts, and each was seen in a match; Jakhals and Autocannon Havocs have lost their Stealth, *Shrouding Rites* is off the research menu |
| Computer player | uses every one of them |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the matches showed (`--census`); 96 pictures, 13 of them sculpted for this pack |
| Names | the table "Names left over" is in; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem; `tools/selftest.py`: 321 of 321 |
| Prices | up as approved: Jakhals 7 %, Berzerkers 8 %, Blood Slaughterer 7 %, Possessed 10 % |
| Simulator | 0 % (±1) against all four stock factions, before +7 %. It leaves out Warp-Knit Flesh and Run Them Down |

**Different from the plan, or found in the test:**

- **The simulator says 0 %, the proposal expected +3 %.** The prices take 4 points, the lost Stealth 3. With the old prices the finished pack stands at
  +4 %, where the stock Space Marines are. The prices stay as approved until real matches say otherwise; if the pack turns out weak, they go back first.
- **Angron's *Daemonic Roar* takes 50 % off the damage taken, not 80 %.** Found in the review: the game adds up all shares of damage taken, and with
  the new Smoke Launchers (35 %) a tank near him came to 115 %, so x0.00. Now it comes to x0.15. What else takes a share off in this pack: the Apostle's
  Litany of Endurance 40 % (he has to buy it), Lord's Retinue 10 % for the squad the Lord has joined, his Collar of Brass 10 % for himself, being hidden 30 %
  (Skull Hunter and his squad), retreating 30 % (every unit). Any two of these leave something, Roar and Litany x0.10. **Three at once can still come to
  x0.00:** Roar and Litany with any third one, or a retreat on top of two of the bigger ones. It lasts as long as the shortest of them, 10 s at most
  with the Litany. The Death Guard's page has the same remainder; with the Roar's old number, Roar and Litany alone were enough. By the decompiled code
  a hit that is not dodged never falls below a floor all the same (10 %, a value from another project's study, not measured by us).
- **Blind Rage has another rule for the computer player** (`"auto": "gorkanaut_selfDmgBuff"`): with the stock one two squads of Red Butchers never used
  it in a whole match, with this one they did six times. Nothing changes for the player.
- **Boiling Blood counts once** however many Princes shout, as the other packs' marking abilities do.
- **Warp-Knit Flesh** has the repair of the Chaos Space Marines' pass (`"fallen"`) from the start.
- **Legionaries have six places in the panel**, as in the Chaos Space Marines' pack, where the sixth was tried with mouse and key.
- **96 pictures instead of 101:** some things share one.

**Seen in the game** (runs in `out/runs/`, film and pictures in `out/passes/wea/` on `ai`; no plugin fault and no `SimulationException` in any of them):

- `weapass-film` (plugin `333c36f6`, the code of `3919bac`): 20 scenes, each ability once, the 17 active ones by a player's order; all 17 started. Lord, Prince and
  Apostle reach the place they are sent to (26 to 32 m) and walk on afterwards, none stays stuck. Claim the Skull works on the Prince's body and heals him; he was
  nearly at full health, so the full 800 were not measured. Film: `film1/film.mp4`.
- `weapass-panels` (same plugin): every unit and commander with its buttons, 14 wargear menus, the abilities' tooltips. With the swap bought, *Reaping Blow* takes the
  place of *Claim the Skull*. Possessed hurt to 28 % rise from 739 to 1381 health within about 10 s; 500 of that is the ability by its table,
  the rest probably the ordinary healing. Blind Rage: a move order 3 s after it was ignored. On one 15 s after it the squad started
  at once, so it takes orders again, but it stopped after 6 m among the parked vehicles, probably at the Land Raider, and the log says "not carried out". Boiling Blood: enemies take 1.2 times the damage.
  Heldrake Strike and Warp Storm by order.
- `weapass-ai` (same plugin, on the trial copy with the four models): the computer player, won. It was given the units and the commanders' equipment; the use was its own: Howling Rush 3 times,
  Smoke Launchers, Claw Rush, Boiling Blood and Reaping Blow 2 each, Fire Frenzy 2, Blood Price, Blood Rage, Headlong Charge, Descent of Wrath, Claim the Skull, Dark Zeal and Dark Sermon at least once.
- `weapass-last`: plugin `f30ebf24` (`f40fc8b` here) and the pack as pushed (`4c95851`) but for one number: Warp-Knit Flesh stood at 2.4 instead of 3.125 a tick, which healed too little and went back
  to the value of the runs before. The computer player, won: Braced Fire 11 times, Blind Rage 6, Fire Frenzy 6, Suppressing Fire 5,
  Howling Rush 5, Blood Price 3, Smoke Launchers on the Vindicator 3. The panels of nine buildings with their research. Dark Favour and Butchers Unleashed by order.
- `weapass-roar` (plugin `af942f7f`, the code of `c26d933`; the pack as pushed, with the Roar's new number): the computer player, 264 s of game time, stopped by the clock, no winner.
  Angron, Predator, Vindicator and four squads against Orks; Roar 3 times, Smoke Launchers 3 and 4 times, partly by order. No "damage taken" line of slot 1 below x0.50: Roar x0.50, Smoke
  Launchers x0.65. The two never lay on the same tank at the same moment, so x0.15 was not seen; that shares add up was: Legionaries with Roar and
  Blood Price (15 % more) stood at x0.65. The Litany was not bought in this match.
- 84 of the 96 pictures were shown in these runs. Not seen: the generator's three stages, the listening post's first and third, Curse of Chaos, Warp Sight, Lord's Retinue,
  Apostle's Congregation, Champion's Warband, Hatred of Sorcery, and the Havoc Launcher that no unit has.

**Not proven:** that a squad walks a whole way by order after Blind Rage; the Daemons' Bloodthirster, who has the same ability, did on open ground. Roar and Smoke
Launchers at once on one tank (x0.15 by the sum). The stratagems Curse of Chaos and Warp Sight were not tried in this pack (the slot takes two at a time). How much Run Them Down and Red Angel's Rage add was
not measured, only that both are on. The matches against an easy opponent say nothing about the balance. Nobody has listened to the Autocannon Havocs' new voice.

**A matter of taste:** Suppressing Fire and Boiling Blood light up the whole place in red for about a second. That is the look of the stock ability they come from.

## Summary

- **The idea behind it:** Khorne hates sorcery, hiding and running away. This pack had all three, taken from the donor.
- **New (11):** Jakhals *Howling Rush*, Legionaries *Blood Price*, Berzerkers *Blood Rage*, Autocannon Havocs *Suppressing Fire*, Havocs *Braced
  Fire*, Red Butchers *Blind Rage*, Dreadnought *Fire Frenzy*, Predator and Vindicator *Smoke Launchers*, Possessed *Warp-Knit Flesh* (passive),
  Bloodcrushers *Run Them Down* (passive), Angron *Red Angel's Rage* (passive).
- **Swapped (6):** Daemon Prince *Claim the Skull*, *Reaping Blow*, *Descent of Wrath* and *Boiling Blood* for his four spells; Lord of Khorne
  *Headlong Charge*; Blood Slaughterer *Claw Rush*.
- **Changed (2):** the Blood Apostle's *Dark Zeal* and *Dark Sermon*, so that the computer player uses them.
- **Kept:** Raptors, Land Raider, Skull Hunter, all other commander abilities; some get a better name.
- **The player loses:** Stealth on Jakhals and Autocannon Havocs, the Daemon Prince's long-range spell and his shield dome, the Lord's escape, the
  Blood Slaughterer's grenades.
- **Icons:** 101 pictures, only 13 of them drawn for this pack. The rest is shared or taken over from the Chaos Space Marines and Daemons in
  this pack's colours. No Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | The Daemon Prince of Khorne is a sorcerer: Doombolt, Warp Shield, Chains of Torment. Make him a winged butcher instead? | **Yes.** It is the worst misfit in the pack. He loses his only strong attack at range (900 damage at 50 m), so tanks become the job of Havocs, Vindicator and Land Raider. |
| 2 | Jakhals and Autocannon Havocs are invisible from a distance. Take that away and give them something of their own? | **Yes.** One squad howls, the other fires a rotary cannon. Same plugin addition as the Chaos Space Marines' decision 1; without it they keep Stealth and get the new abilities all the same. The research *Shrouding Rites* then helps only the Skull Hunter and his squad, so it leaves the menu, with the Dark Eldar's decision 3. |
| 3 | The Lord of Khorne can teleport home when he is hurt. Let him charge the enemy instead? | **Yes.** The Daemons' Bloodthirster loses his escape for the same reason. |
| 4 | Red Butchers go berserk for 30 s, and for the first 12 s they take no orders. The other Chaos Terminators get a teleport there (*Warp Step*). | **Blind Rage**, as the Bloodthirster has it. It suits them best, but you give up control for a while. If you do not want that: Warp Step. |
| 5 | Show the bought weapon on Red Butchers (autocannon, heavy flamer) and Dreadnought (plasma cannon)? | **Yes**, together with the Chaos Space Marines' decision 3: same source models. The Dreadnought's source also has a hull made for Khorne, which we do not use yet; I would take it in the same step. You get pictures first. The Lord's source has only axe and pistol, so there the names change instead. |
| 6 | The pack is too strong: +7 % in the simulator (stock Space Marines +4 %), +14 % (±8) in real fights. Raise prices? | **Yes:** Jakhals 7 % up, Berzerkers 8 %, Blood Slaughterer 7 %, Possessed 10 %. That brings the simulator to +3 %. Then the abilities, then one more run. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. Burners cannot be built: that is the Chaos Space
Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks. **CSM** = the same name and numbers as in the Chaos
Space Marines proposal.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Jakhals | "Shroud of Shadow": unseen from a distance | no | **Removed** (decision 2). |
| | nothing else to use | - | **New: Howling Rush.** 8 s of +40 % speed and +15 % damage, cd 40. |
| | bought, one of two: "Jakhals Comms Array" (+8 % Blood Tithe) or "Blood Stimms" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Praise the Blood God. |
| World Eaters Legionaries | "Frag Grenades"; "Champion: Overcharged Plasma" with one of the champion's weapons | yes | Keep. |
| | nothing of their own | - | **New: Blood Price.** 8 s of +30 % damage and +2 armour penetration, but they take 15 % more damage. cd 40. The CSM's Dark Bargain; World Eaters strike no bargains, they bleed. |
| Khorne Berzerkers | only the champion's plasma shot | - | **New: Blood Rage** (CSM). 8 s of +25 % damage and +25 % speed, cd 40. Those who become Raptors swap it for the jump. |
| Raptors | "Jump Pack Assault", 50 m, cd 25 | yes | Keep. |
| Possessed | nothing | - | **New, passive: Warp-Knit Flesh** (CSM). Badly hurt, the squad heals up to 500 health within 10 s, at most every 100 s. |
| Autocannon Havocs | "Shroud of Shadow" | no | **Removed** (decision 2). |
| | nothing else | - | **New: Suppressing Fire.** Enemies within 45 m: -30 % speed, -15 % damage for 8 s, cd 45. As the Guard's Heavy Weapons Team. |
| Havocs | nothing | - | **New: Braced Fire** (CSM). 10 s of +35 % attack rate and +3 armour penetration, but 60 % slower. cd 40. |
| Red Butchers | nothing | - | **New: Blind Rage.** +50 % damage for 30 s, but for the first 12 s they fight on their own and take no orders. cd 60 (decision 4). |
| Bloodcrushers | nothing | - | **New, passive: Run Them Down** (CSM). +50 % damage to retreating enemies. |
| Khorne Dreadnought | "Frag Launcher", or "Plasma Destroyer Overcharge" with the plasma cannon | yes | Keep. |
| | nothing else | - | **New: Fire Frenzy** (CSM). 8 s of +50 % attack rate, but it takes 20 % more damage. cd 45. |
| Blood Slaughterer | "Frag Launcher" | no | **Swap: Claw Rush.** Charge up to 35 m, knocks enemies down, cd 35. As the CSM's Defiler, which has the same rules. |
| Chaos Predator, Chaos Vindicator | nothing | - | **New: Smoke Launchers** (CSM). 8 s of -35 % damage taken, cd 45. |
| Chaos Land Raider | "Frag Launcher", "Plasma Destroyer Overcharge" | yes | Keep. |
| Burners | cannot be built | - | Leave. |

Possessed and Bloodcrushers have no upgrade slots, so their passive abilities have no button. The units' descriptions will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Angron | "Daemonic Roar": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. **Since the test -50 % damage taken**, see [Result](#result). |
| | "Daemonic Charge": 52 m, three charges | yes | Keep. |
| | nothing passive | - | **New, passive: Red Angel's Rage.** World Eaters within 25 m deal 20 % more damage. The approved name; the bonus it belonged to works only in a campaign mission. |
| Lord of Khorne | "Dark Glory": +75 % damage within 30 m for 10 s | the effect fits, the name does not | Keep, renamed Call to Slaughter (CSM). |
| | "Warp Withdrawal": teleports to the reserve, cd 180, bought for 150 requisition, 25 power | no | **Swap: Headlong Charge.** Charge up to 35 m, hits and knocks down who is there, cd 40 (decision 3). |
| | "Lord's Retinue", "Retinue: Hardened", "Skin of Brass", "Stench of Slaughter", "Collar of Brass", "Berserk Fury", "Fire Overwatch" | yes | Keep. |
| Daemon Prince of Khorne | "Doombolt": 900 damage to one target, 50 m, cd 25 | no | **Swap: Claim the Skull.** Kills one member of a living squad within 6 m and heals him by up to 800; a commander loses 100 health instead, anything not alive 400. cd 45. |
| | "Doombolt: Warp Lightning", bought, takes the place of the first | no | **Swap: Reaping Blow.** Area damage 100 around him, knocks enemies down, cd 25. |
| | "Warp Shield": he stands still under a dome that stops shots | no | **Swap: Descent of Wrath.** Dives onto the enemy, 40 m, area damage 45 on landing, cd 35. As the Bloodthirster. |
| | "Chains of Torment": area damage 120 at 50 m, cd 50 | no | **Swap: Boiling Blood.** Enemies within 30 m take 20 % more damage for 10 s, cd 50. |
| | "Warptime": +50 % attack rate, abilities ready 30 % sooner | the effect fits, the name does not | Keep, renamed Endless Slaughter. |
| | "Sorcerer's Coven": he and his squad resist psychic attacks and status effects | the effect fits very well, the name does not | Keep, renamed Hatred of Sorcery. |
| | "Coven: Warp Fury": +2 armour, +3 armour penetration, +100 % attack rate for him and his squad | the effect fits, the name does not | Keep, renamed Blood-Mad Escort. |
| Blood Apostle | "Dark Zeal": charge, 50 m, cd 30 | yes | **Changed:** the computer player may use it; in the stock game it never does. He keeps it where the CSM's Icon Bearer calls Cultists. |
| | "Dark Sermon": +40 % damage within 30 m for 10 s | yes | **Changed:** the computer player uses it in melee too, not only in a firefight. |
| | "Litany of Despair": 40 % less damage taken within 30 m for 10 s | the effect fits, the name does not | Keep, renamed Litany of Endurance (CSM). |
| | "The Red Creed", "Bearer's Congregation", "Litany of Slaughter", "Litany of Wrath", "Litany of Defiance", "Bloodied Fervour", "Aura of Dread" | yes | Keep. The second is renamed Apostle's Congregation: he is no Icon Bearer. |
| Skull Hunter | "Shroud of Shadow", "Warband: Shrouded": he and his squad are unseen from a distance | half | Keep: he stalks his prey, and the donor's whole set hangs on it. |
| | "Blight Charge": a hidden mine | the effect fits, the name is Nurgle's | Keep, renamed Skull Mine. |
| | "Dark Omen": sees farther and uncovers hidden enemies | the effect fits, the name does not | Keep, renamed Scent of Blood. |
| | "Killing Shot", "Killing Shot: Honed", "Champion's Warband", "Mark for Death", "Skull Tally" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. Taken over from the CSM without a line of their
own: Bound Daemon, Raptor Jump Packs, Champion's Bolt Pistol, Warpfire Pistol, Cursed Chainsword, Hexfire Guns, Plasma Cannon: Overcharge, Missile
Launcher, and the corrected text of the Lord's damage bonus (here Berserk Fury).

| Where | Now | New | Why |
|---|---|---|---|
| Autocannon Havocs' upgrade, against vehicles | Blastmasters | Armour-Piercing Shells | a Noise Marine weapon; the model carries an autocannon |
| Their leader | Noise Champion: Sonic Carbine | Champion: Rapid-Fire Autocannon | the same |
| Their role and description | Sniper Infantry, Invisible at a distance | Fire Support Infantry, Slows and weakens enemies | with decision 2 |
| Their voice | Noise Marines' | the Havocs' | from the table `voices.json`, not listened to |
| Jakhals' description | Invisible at a distance | Rush into battle | with decision 2 |
| Lord of Khorne's weapons | Daemon Blade; Daemon Maul; Reaper Autocannon | Brass Axe; Executioner's Axe; Rapid-Fire Bolt Pistol | he carries axe and bolt pistol |
| Daemon Prince's weapon | Force Staff | Daemon Axe | that is what he carries |
| His description | Powerful psyker, Effective at range | Winged slaughterer, Excels in melee | with decision 1 |
| Blood Slaughterer's weapons | Twin Heavy Flamer; Reaper Autocannon | Infernal Breath; Hellfire Lance | it is a daemon engine; the second name is the Daemons' |
| Its role (both weapons) | ... Walker | ... Daemon Engine | as in the Daemons proposal |
| Bloodcrushers' role | Melee Infantry | Daemon Cavalry | they ride |
| Research, Bloodcrushers' melee damage | Biker Chainblades | Brazen Hooves | no bikes here |
| Research, Red Butchers sooner | Terminator Muster | Butcher Muster | |
| Stratagem, reinforcements | Red Butchers Reinforcements | Butchers Unleashed | clumsy |
| Blood Apostle, text of Dark Sermon | "Increases ranged damage" | "Increases damage" | by the game's data it counts for every weapon |

"Raptor Champion" and "Skull Champion" are right in this pack: they lead Raptors and Berzerkers.

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Howling Rush, Blood Rage, Suppressing Fire, Braced Fire, Claw Rush, Red Angel's Rage.
- **Not tried yet:** Blind Rage on a squad, Claim the Skull and Reaping Blow on the Prince, Descent of Wrath with one jumper, Headlong Charge on the
  Lord, Boiling Blood (more damage taken, laid on enemies), and what the CSM proposal lists.
- **Blind Rage** switches the squad to melee, and by the data it stays so afterwards until the player switches back. The test will show it, and the
  text will say it.
- **Charge and dive tear the commander from the squad he has joined.** That is how the stock abilities work; the texts will say so.
- **Warp-Knit Flesh** may heal only one member of a squad. Then the amount changes, as in the CSM proposal.
- **Too many bonuses at once:** Angron, Lord, Apostle and a squad's own rage can come together. The simulator does not count abilities somebody has
  to use. If a match shows it runs away, Red Angel's Rage goes down first.
- **The prices** of decision 6 were tried in the simulator with today's pack, without the new abilities.
- **Decision 5 on your machine:** your better Dreadnought from Space Marine 2 has neither the other gun nor the Khorne hull. The pack's own model would
  stand beside it.
- **Looks:** the buffs on oneself show no effect of their own, and the Prince glides in his pose when he dives.
- **Considered, left out:** Skull Hunter as a melee fighter (his donor is a sniper through and through, nearly every upgrade would have to go);
  calling Bloodletters or Flesh Hounds (this pack has no such squad); Wards of Blood on the Blood Slaughterer, as in the Daemons pack (there it only
  shoots, here it fights hand to hand).

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "CSM" = the Chaos Space Marines' sculpt in this pack's
colours, "shared" = drawn once for all packs.

**Look:** dark red armour, brass trim, bone, black iron, and a blood-red glow. Stratagem sky: black to crimson with brass-orange fire.

### Upgrades: 49 pictures, 9 own

| Group | CSM or Daemons | Own |
|---|---|---|
| Points (6), buildings (3), tanks (4), champions of squads (2), Legionaries (3), Havocs (1) | CSM, all 19 | - |
| Red Butchers (2), Dreadnought (2) | CSM | - |
| Autocannon Havocs (2) | leader: the CSM's autocannon | armour-piercing shells |
| Blood Slaughterer (2) | Daemons: burning maw, hellfire lance | - |
| Lord of Khorne (6) | the CSM's bolt pistol | brass axe, executioner's axe; bonuses: Skin of Brass, Collar of Brass, Berserk Fury |
| Daemon Prince (1) | - | daemon axe |
| Blood Apostle (6) | CSM: chainsword, five bonuses | - |
| Skull Hunter (9) | CSM: three bolt pistols, four bonuses | Skull Tally, Scent of Blood |

The fiftieth open upgrade, *Shroud of Shadow*, takes the sign `abi_stealth`.

### Research: 19 pictures from 16 signs, all shared

The same 19 as all ten Space Marine packs, listed in the [CSM proposal](csm.md). Only two names differ on them: Brazen Hooves (`melee`) and Butcher
Muster (`speed_squad`). With decision 2 `stealth` (*Shrouding Rites*) falls away.

### Stratagems: 6 pictures, 1 own

Heldrake Strike, Warp Storm, Dark Favour, Curse of Chaos and Warp Sight are the CSM's. Own: Butchers Unleashed, a Red Butcher's helmet.

### Abilities: 27 pictures, 3 own

18 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Shroud of Shadow |
| `abi_regrow` | figure rising out of a broken one | Blood Stimms |
| `abi_income` | the research sign's drop | Praise the Blood God |
| `abi_grenade` | grenade | Frag Grenades, Frag Launcher |
| `abi_shot` | muzzle flash | all overcharged shots, Killing Shot |
| `abi_missile` | missile, nose up | Havoc Launcher (in the tables, no unit has it now) |
| `abi_dash` | runner with speed lines | Howling Rush |
| `abi_frenzy` | three quick strokes | Blood Rage, Braced Fire, Fire Frenzy |
| `abi_leap` | arc with landing mark | Jump Pack Assault, Raptor Jump Packs, Descent of Wrath |
| `abi_charge` | wedge breaking a line | Claw Rush, Headlong Charge, Dark Zeal, Daemonic Charge |
| `abi_screen` | shield in a haze | Smoke Launchers, Litany of Endurance |
| `abi_weaken` | broken blade in a ring | Suppressing Fire, Stench of Slaughter |
| `abi_rally` | raised blade with rays | Daemonic Roar, Call to Slaughter, Dark Sermon |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Skull Mine |
| `abi_devour` | jaws around a drop | Claim the Skull |
| `abi_sweep` | blade in a circle | Reaping Blow |
| `abi_corrode` | cracked, dripping shield | Boiling Blood |

- **5 from the CSM:** the bleeding hand (Blood Price), Lord's Retinue, Retinue: Hardened, The Red Creed (their Icon of the Dark Gods), Apostle's
  Congregation. Red Angel's Rage takes the picture of The Red Creed if the panel shows it.
- **1 from the Daemons:** Blind Rage.
- **3 own**, in a hexagon as lasting bonuses: Hatred of Sorcery, Blood-Mad Escort, Endless Slaughter.

Ground for the signs: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
