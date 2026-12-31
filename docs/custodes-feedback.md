# Custodes after a player's report on 0.5.0

Task #65. The report is user feedback, checked point by point. Marks: **[game]** seen in a match, **[data]** read in the game's data, **[offline]** measured on
the models.

**Where it stands (2026-12-31):** all five steps are on `main` and tested in the game; they go out with 0.7.0.

![Custodian Guard, Sagittarum and Telemon beside stock Intercessors and a Redemptor; Guard and Allarus firing; the Achillus striking](img/custodes-feedback.jpg)

## What of the report held

| The player wrote | Checked |
|---|---|
| Custodes no taller than a Space Marine | **Yes** [offline]: Guard's head joint at 2.14 m, Intercessor's 2.18 m |
| The Telemon is small, a short walk cycle, scurrying | **Yes** [offline, game]: 5.9 m tall beside a Redemptor's 6.8 m, its clip played twice as fast as it was made, 3.9 steps a second |
| Short walk cycle on other units too | **Yes** for the Sentinels (4.6 steps a second) and Vigilators (4.4), **no** for Guard, Wardens, Venatari, Allarus (2.0 to 3.1) |
| Sentinels bash with the sword and slice with the shield | **Yes, in paired moves**: they held the sword in the left hand, the game's Bladeguard in the right, and the plugin turns our limbs like his |
| Contemptor swings at different speeds, sometimes through molasses | **Yes** [game, run `cus65-old`]: a donor action of 4.0 s was filled with one clip of 1.7 s, at 0.6 times its speed at the slowest |
| A swing's effect without a swing, like a power fist | **Yes** [game, run `cus65-achold`]: the flash and trail of the Redemptor's fist, at his left forearm, which nobody sees; our spear is elsewhere at that moment |
| Gunfire never aligned | **Yes for infantry** [game, `[Test] MuzzleCheck`]: shots started 0.5 to 1.9 m from our barrels. Vehicles were repaired before ([muzzles.md](muzzles.md)) |
| Sagittarum: crumpled armour, broken arms, collapsed helmet | **Yes** [offline]: shoulder pad crushed open, helmet crumpled, pad and forearm torn up to 0.30 m while running |
| The Teleportarium should teleport | **Yes** [data]: it was the Thunderhawk Relay under another name; squads came back by gunship |

## Step 1: sizes and walk

Height is the whole model, plume and wings included. The walk speeds in `mapping.json` grew with it, so feet and ground still fit; only the Sagittarum's went
down (7.7 to 7.0): the old value was too high for its clip, the new one is what the planted foot measures. The simulation is untouched: same footprint, ranges and speeds.

| Model | Height before | now | Steps a second before | now |
|---|---|---|---|---|
| Custodian Guard (spears, Pyrithite) | 3.07 | 3.59 | 3.1 | 2.6 |
| Guard's leader (Pyrithite) / Vexilla | 3.08 / 3.16 | 3.60 / 3.70 | 3.1 | 2.6 |
| Sentinel Blades / leader | 3.02 / 2.87 | 3.53 / 3.36 | **4.6** | 2.6 |
| Wardens / leader | 3.09 / 3.08 | 3.62 / 3.60 | 3.1 | 2.6 |
| Sagittarum / leader | 2.44 | 3.06 / 2.85 | 2.4 | 2.6 |
| Venatari and leader | 3.22 | 3.77 | 3.1 | 2.6 |
| Shield-Captain | 3.29 | 3.85 | 2.8 | 2.4 |
| Trajann | 3.86 | 4.25 | 2.4 | 2.1 |
| Allarus, leader, Pyrithite | 3.81 | 4.19 | 2.2 | 2.0 |
| Allarus Captain, both weapons | 3.82 | 4.20 | 2.0 | 1.9 |
| Achillus | 4.59 | 5.51 | 2.9 | 2.4 |
| Telemon, both weapons | 6.01 | 7.81 | **3.9** | 2.3 |
| Praetors | 3.24 | 3.79 | bike | |
| Shield-Captain on Dawneagle | 3.83 | 4.48 | bike | |
| Vigilators | 2.28 | 2.28 | **4.4** | 2.4 |
| Knight-Centura | 2.56 | 2.56 | 3.5 | 1.9 |

- The jetbikes grew by 1.17 like the men who ride them.
- The Telemon has a new walk: strides of 3.25 m instead of 1.91, hips that turn with the leg (`art/dreads/telemon_clips.py`).
- Sentinels took the leg movement of the Guard's run, Vigilators and Knight-Centura that of the Prosecutors; trunk and weapon move as before
  (`art/figure.py legs`).
- The guns' ends were set again with `tools/muzzles.py`.

## Step 2: hands and blows

- **Hands:** Sentinels, Vigilators, their leaders and the Knight-Centura are mirrored whole (`art/figure.py mirror`): weapon in the right hand. Their cards show it too. That is
  right for the Sentinels and the Knight-Centura, whose donors strike with the right. For the Vigilators it was a mistake: we believed that every donor does, theirs (Assault
  Intercessors) strikes with the **left**, and in paired moves they held the sword still and swung the empty arm. **Repaired in task #75**, before any release showed it: the models stay as they are and
  the plugin mirrors those moves (`"rightHanded": true`). `tools/blade_check.py custodes` says for each figure whether hand and donor fit.
- **The same fault in other packs, not repaired here:** 99 of 341 figures with strikes of their own, nearly all from the old game's models, carry the longer weapon in the
  left hand (Sisters' Superiors and Canoness, World Eaters' Berzerkers, Thousand Sons' Terminators and Magnus, Votann Theyns ...). In paired moves their pistol
  hand does the cutting. Turning so many models is wrong; **done** in task #72: the paired
  move is mirrored for a left-handed model where the donor strikes with the right, 18 models. Not every donor does: assault intercessors, jump packs and
  terminators strike with the left, so Berzerkers, Banshees and most of that list were right already. Measured: [sync-kills.md](sync-kills.md) "Left-handed models" and
  "Right-handed models".
- **Blows (`plugin/CodiMoves.cs`, `Overlay.cs`):** the game's data says when a donor's blow lands (what throws bystanders about, what makes others flinch). A long action is now
  shown as that many blows of our own clips, each at 1.0 to 1.6 times its speed and landing when the donor's does; between them the figure stands. Where the data
  names no hit, whole clips fill the action, at 0.85 to 2.2 times their speed (seen: 0.96 to 2.14). `[Test] Blows=false` is the old way.
- Reckoned with the logged lengths and hits of 14 walker actions for the walkers of nine other packs (Dreadnoughts, Defiler, Wraithlord, Dreadknight, Penitent
  Engine and more): no blow slower than its clip was made, none faster than 1.6 times.

## Step 3: Sagittarum

- Rebuilt from the kit with finer melting and shoulder pads on bones of their own (`art/README.md` of dow4-custodes). Helmet, pads and arms are whole in the run,
  seen close in `cus65-beside3`.
- In the strike the long gun hung from a bent wrist and went up to 0.6 m into the ground. The fist now sits on the cuff and the gun stays above the ground
  (`art/figure.py seat`, `wrist`). Cards and README pictures are new.
- The soldier's box is 3.06 high, the leader's 2.85: the same scale, their helmets differ.
- **Warden and Guard**, looked at in run and strike: the Warden's long edges are the robe that swings with the legs, the Guard's spear and forearm are whole. Nothing changed.

## Step 4: gunfire of infantry, effects of blows

- **Shots** of all Custodes infantry start at the end of their own barrels (`tools/muzzles.py`, now for infantry too): 0.00 m off in `cus65-fire2`, 1431 shots of
  Guard, Vexilla, Sagittarum, Allarus, Prosecutors and their leaders.
- **Effects of a blow** (`plugin/CodiMoves.cs`): flash and trail of the donor's fist go to the end of our own weapon, and are shown only around a blow of ours. Of
  two hits close together the stronger one is now ours to strike: in the data of the Redemptor 14 of 34 fist impacts had no blow of ours within 0.15 s, now none.
  This holds for every walker that shows blows of its own, seen on the Achillus and the Chaos Dreadnought. `[Test] StrikeEffects=false` is the old way.

## Step 5: Teleportarium

- `units.json` `"teleporters"` (`plugin/Teleporter.cs`): squads walk in as before and come back by teleport, with the actions a Terminator captain uses. Order, time (about
  19 s), price and capacity are the Thunderhawk Relay's; no reserve place is used, so it works with a full reserve too. The panel's text needed no change.
- **Commanders cannot go in**, alone or with a squad: an attached Shield-Captain stays outside while the squad goes. That is the game's rule for the relay (no Space
  Marine commander has the data for entering), not changed here.
- The computer player still builds it (`cus65-ai`, slot 3, 239 s). It never sends squads in: the game's own computer player does not use the relay that way, it wants the
  reserve places.
- **Replay check** (`cus65-det2`, three packs, plugin `d02c1bf3`): the squad goes in and comes back twice; recording and replay are equal in all 2601 ticks. The tool's two lines
  "NOT CARRIED OUT: enter, deploy" are no fault: its order log has no such line for these two orders; the squad's arrival is logged both times.

## Larger models against the unchanged footprint

Looked at in `cus65-fit` and `cus65-fit2`, usual camera:

- **Selection rings:** the feet of Guard, Allarus, Achillus and Telemon stand inside their rings.
- **Crowding:** six squads sent to one point, two Dreadnoughts among them, stand close, shoulder to shoulder, not in each other.
- **Doors:** no door is used; a squad is set down behind the barracks by the gunship.
- **Cover:** Vigilators stand behind a low wall. In a garrison the Sentinels fill the slit: chest and shield show, the helmet is above it.

## Tested in the game

| Run (`out/runs/`) | What it shows |
|---|---|
| `cus65-old` | before: old sizes and walk, one stretched clip an action |
| `cus65-new` | ten scenes with new sizes: Achillus, Telemon, Sentinels, Vigilators, Sagittarum walk 24 to 26 m in 7.5 s, long strides, swords in the right hand; no plugin fault |
| `cus65-melee` | Achillus and Sentinels against Bladeguard and Skorpekh Destroyers: about 45 actions with blows, the sword cuts and the shield stays on the left arm; actions of 4.9 s are three blows; no plugin fault |
| `cus65-push-csm`, `cus65-push-eld`, `cus65-look-csm`, `cus65-look-eld` | walkers of two other packs, Chaos Dreadnought and Wraithlord, in melee, on the plugin that went to `main` (code of `0e7d623`): separate swings at 1.0 to 1.6 times natural speed, once 2.2 in an action of 0.58 s; no plugin fault. The film is in the `look` runs |
| `cus65-walk-eld`, `cus65-walk-dae` | Wraithlord and Soul Grinder: no plugin fault, but neither came to blows |
| `cus65-beside3` | Guard, Sagittarum, Telemon, Sentinels and Vigilators walking beside stock Intercessors and a Redemptor (a copy of the pack in which those two keep the game's look) |
| `cus65-achold` | the old way (`Blows=false StrikeEffects=false`): the fist's flash without a blow |
| `cus65-ach2`, `cus65-ach3` | Achillus in short and long actions (up to 4.9 s), camera free; the flash where the spear lands. Sentinels in melee, sword cutting, in `cus65-ach2` |
| `cus65-csm3` | the same on the Chaos Dreadnought |
| `cus65-fire2` | infantry firing, close, with the measured starts of the shots |
| `cus65-tele3` | Teleportarium by a player's orders, also with a full reserve |
| `cus65-fit`, `cus65-fit2` | rings, crowding, barracks, wall, garrison, a commander at the Teleportarium |
| `cus65-ai` | a whole match, computer players on slots 1 and 3, won |
| `cus65-det2` | the Teleportarium in recording and replay |

`cus65-ach3`, `-csm3`, `-tele3`, `-ai` and `-pics` ran the plugin that went to `main` (`d02c1bf3`), `cus65-beside3`, `-ach2`, `-fire2` and `-fit2` the one before the
merge with Transports 2, `cus65-fit` one build earlier. No plugin fault in any of them.

Until `cus65-ach2` the Achillus' blows were proven by log lines only: two of the three close scenes of `cus65-melee` are spoilt by an Ork banner before the camera; the
Sentinels are seen in the second.
