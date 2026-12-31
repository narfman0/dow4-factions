# Custodes after a player's report on 0.5.0

Task #65. The report is user feedback, checked point by point. Marks: **[game]** seen in a match, **[data]** read in the game's data, **[offline]** measured on
the models.

**Where it stands (2026-12-31):** steps 1 and 2 (sizes, walk, hands, walker blows) are on `main`, tested, in no release yet. Steps 3 to 5 (Sagittarum, gunfire of
infantry and stray melee effects, Teleportarium) are built and stay on the branch `cus65-steps-3-5` in both repositories until 0.6.0 is out.

## What of the report held

| The player wrote | Checked |
|---|---|
| Custodes no taller than a Space Marine | **Yes** [offline]: Guard's head joint at 2.14 m, Intercessor's 2.18 m |
| The Telemon is small, a short walk cycle, scurrying | **Yes** [offline, game]: 5.9 m tall beside a Redemptor's 6.8 m, its clip played twice as fast as it was made, 3.9 steps a second |
| Short walk cycle on other units too | **Yes** for the Sentinels (4.6 steps a second) and Vigilators (4.4), **no** for Guard, Wardens, Venatari, Allarus (2.0 to 3.1) |
| Sentinels bash with the sword and slice with the shield | **Yes, in paired moves**: they held the sword in the left hand, the game's Bladeguard in the right, and the plugin turns our limbs like his |
| Contemptor swings at different speeds, sometimes through molasses | **Yes** [game, run `cus65-old`]: a donor action of 4.0 s was filled with one clip of 1.7 s, at 0.6 times its speed at the slowest |
| A swing's effect without a swing, like a power fist | **Cause found** [data]: the Redemptor's long action flashes at his left forearm 0.76 s and 1.74 s in, two punches, where ours made one slow swing. Not seen on film |

## Step 1: sizes and walk

Height is the whole model, plume and wings included. The walk speeds in `mapping.json` grew with it, so feet and ground still fit. The simulation is untouched:
same footprint, ranges and speeds.

| Model | Height before | now | Steps a second before | now |
|---|---|---|---|---|
| Custodian Guard (spears, Pyrithite) | 3.07 | 3.59 | 3.1 | 2.6 |
| Guard's leader (Pyrithite) / Vexilla | 3.08 / 3.16 | 3.60 / 3.70 | 3.1 | 2.6 |
| Sentinel Blades / leader | 3.02 / 2.87 | 3.53 / 3.36 | **4.6** | 2.6 |
| Wardens / leader | 3.09 / 3.08 | 3.62 / 3.60 | 3.1 | 2.6 |
| Sagittarum and leader | 2.44 | 2.85 | 2.4 | 2.6 |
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

- **Hands:** Sentinels, Vigilators, their leaders and the Knight-Centura are mirrored whole (`art/figure.py mirror`): weapon in the right hand, as every donor holds
  it. Their cards show it too. `tools/hand_check.py` finds the fault in any pack: it now names three Custodes with two-handed axes and no Sentinel.
- **The same fault in other packs, not repaired here:** 99 of 341 figures with strikes of their own, nearly all from the old game's models, carry the longer weapon in the
  left hand (Sisters' Superiors and Canoness, World Eaters' Berzerkers, Thousand Sons' Terminators and Magnus, Votann Theyns ...). In paired moves their pistol
  hand does the cutting. Turning so many models is wrong; the paired move should be mirrored in `SyncMoves.cs` for them. That needs a task of its own.
- **Blows (`plugin/CodiMoves.cs`, `Overlay.cs`):** the game's data says when a donor's blow lands (what throws bystanders about, what makes others flinch). A long action is now
  shown as that many blows of our own clips, each at 1.0 to 1.6 times its speed and landing when the donor's does; between them the figure stands. Where the data
  names no hit, whole clips fill the action, at 0.85 to 2.2 times their speed (seen: 0.96 to 2.14). `[Test] Blows=false` is the old way.
- Reckoned with the logged lengths and hits of 14 walker actions for the walkers of nine other packs (Dreadnoughts, Defiler, Wraithlord, Dreadknight, Penitent
  Engine and more): no blow slower than its clip was made, none faster than 1.6 times.

## Tested in the game

| Run (`out/runs/`) | What it shows |
|---|---|
| `cus65-old` | before: old sizes and walk, one stretched clip an action |
| `cus65-new` | ten scenes with new sizes: Achillus, Telemon, Sentinels, Vigilators, Sagittarum walk 24 to 26 m in 7.5 s, long strides, swords in the right hand; no plugin fault |
| `cus65-melee` | Achillus and Sentinels against Bladeguard and Skorpekh Destroyers: about 45 actions with blows, the sword cuts and the shield stays on the left arm; actions of 4.9 s are three blows; no plugin fault |
| `cus65-push-csm`, `cus65-push-eld`, `cus65-look-csm`, `cus65-look-eld` | walkers of two other packs, Chaos Dreadnought and Wraithlord, in melee, on the plugin that went to `main` (code of `0e7d623`): separate swings at 1.0 to 1.6 times natural speed, once 2.2 in an action of 0.58 s; no plugin fault. The film is in the `look` runs |
| `cus65-walk-eld`, `cus65-walk-dae` | Wraithlord and Soul Grinder: no plugin fault, but neither came to blows |

Two of the three close scenes of `cus65-melee` are spoilt by an Ork banner before the camera; the Sentinels are seen in the second.
