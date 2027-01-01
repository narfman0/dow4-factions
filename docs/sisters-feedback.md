# Sisters feedback of 2027-01-01: jumps, signs, heavy bolters, sizes, passengers, the boarding click

Player feedback (task #108), for 0.9.0. Each claim was checked in the game before anything was changed; the last column says what was done.

**The owner's yes (2027-01-01):** the jump as filmed, the passenger figures for all packs, the larger vehicles. The vehicle sizes (4) came with the size pass (#121): [tank-sizes.md](tank-sizes.md).

| # | Said | Held? | Now |
|---|---|---|---|
| 1 | Seraphim slide instead of jumping | yes, every pack with jump troops | the model rises with the jump and plays its own clips |
| 2 | wrong signs over squads | yes, the base faction's sign | `"icon"` in `units.json` |
| 3 | heavy bolter Retributors do not fire right | they fired, as snipers | heavy bolter look, sound and four drawn shots for each real one |
| 4 | vehicles too small | yes | as large as the Chaos tanks now (Rhino 11.0 m long instead of 6.5), drawn only: [tank-sizes.md](tank-sizes.md) |
| 5 | show who is inside | possible | one figure for each place, under the bar, on for all packs |
| 6 | boarding needs a second click | yes, with a real mouse | the order is given when the button comes up |

Test: `tools/jump_click_test.sh <pack repo> <out dir>` (`WHAT=jump` for any pack with jump troops). Code: `plugin/Jumps.cs`, `Seats.cs`, `Transports.cs`, `Shots.cs`, `Units.cs`.

## 1. Jump

The game moves the squad's objects over the ground and leaves the height to the donor's clip: its hips rise to 14-16 m and come down in two seconds. Our model hangs on the
object and not on the hips. `Jumps.cs` reads the donor's `root_JNT` (one of the few joints that stay an object of their own in the game; `root_JNT_GRP` is not there at run time)
and adds its height. Glows and damage effects of `effects.json` that hang on the model go along (`Extras.Lift`).

`"jump"` in `mapping.json` and in the `mapping` block of `sources.json`: four clips (off the ground, up, down, landing) or one for all of it. Without it the model keeps its pose.

| Pack | Models | Clips |
|---|---|---|
| Sisters | `seraphim`, `seraphim_superior`, `seraphim_superior_chainsword` | `fly_launch/ascend/descend/land` |
| Chaos Space Marines | `raptor`, `raptor_champion`, `berzerker_jump` | `fly_launch/climb/descend/land`; the champion borrows the assault marine's |
| World Eaters, Death Guard, Emperor's Children | `berzerker_jump`, `plague_cleaver_jump`, `flawless_blade_jump` and their leaders: since #123 these squads keep their own figures with a pack on the back and are no Raptors ([jump-packs.md](jump-packs.md)) | the same |
| Eldar | `swooping_hawk`, `hawk_exarch` | `jump_setup/goup/godown/breakdown` |
| Dark Eldar | `scourge` | `jump_start/climb/descend/land` |
| Daemons | `fury` | `fly` |
| Thousand Sons, Inquisition, Custodes, Votann | Screamer, Disc Herald, Interceptors, Venatari, jump Salvagers | none in the source: the height alone |

The local stand-in models (`out/override`: Seraphim and their Superior from Battlesector, the Raptors from Space Marine 2) have no jump clip yet: the height alone.

### A jump that breaks off in a fight: the game's own behaviour

Seen while testing the jump packs (#123), looked into on 2027-01-01 (#125): with enemies close by, some of a squad are on the ground again before their jump is over.
**The game's own Assault Intercessors do the same. Nothing was changed.**

![above the game's own Assault Intercessors, five, four, three, two in the air; below Raptors, five, three, one, one](img/jump-broken-off.jpg)

The simulation knows no height: a jumper is a man who crosses the ground quickly. When something in the fight pushes him (the game's knock-back, as for everybody else), he leaves the
ability, his animator gets a `reaction_B/F_40_00` clip in place of `SA_jumppack_*`, and from one frame to the next he stands on the ground below, staggering, from up to 12.8 m. The code asks only whether the
model ignores knock-back at all (`AbstractAbilitySubSystem.PrepareForces`, `UnitSystem.CanModelEnterReaction`), not whether he is jumping. Who pushes was not traced.

Same map, same orders; jumpers broken off, of all that jumped:

| Scene | The game's own | Chaos Raptors |
|---|---|---|
| nobody near | 0 of 10 | 0 of 10 |
| out of a melee, 30 m away | 0 of 10 | 0 of 10 |
| out of a melee, onto the nearest enemy | 0 of 10 | 0 of 10 |
| onto squads that come running, about 20 m | 8 of 25 | 5 of 25 |
| the same, 10 m | 4 of 15 | 4 of 15 |
| over a melee of another own squad | 6 of 12 | 3 of 12 |

- Every one of these 30 had a `reaction` clip in the game's own animator at that moment, in the packs as in the stock game; earliest 0.10 s after the start,
  up to three of a squad of five in the stock game and four of the Raptors. All others landed after 1.8 to 2.1 s. The counts are small: they show that both do it, not which does it more often.
- Berzerkers with jump packs, on the rebased build: 7 of 30 broken off in the last two scenes, each with a `reaction` clip; six from over 9 m up, one 0.05 s after the start.
- So being in a melee does not spoil the jump by itself; flying over or into a moving crowd does.
- Not run: Ork Stormboyz and the packs over them (the same ability class in the code).
- Read in the log, not changed: while the game's man staggers (1.5 to 2.5 s), our model goes from its jump to its run or stand clip; the plugin has nothing for a knock-back outside of paired moves.

No replay comparison: nothing changed in what is simulated or drawn, only a log switch came in, off by default. (`jm-det` holds the recording; its replay was taken out of the line for the 0.9.0 runs.)

Test: `tools/jump_melee_test.sh <pack repo> <out dir>`, with `STOCK=1` for the game's own; then `tools/jump_read.py <out dir>`. `[Test] JumpWatch=true` logs every jump, stock ones too, with the clips.

## 2. Signs

`"icon"` on a unit rule: one sign, or `{"the donor's": "ours"}` when the rule covers several loadouts. Names: `SignNames` in `plugin/Units.cs`; `pack_check.py` knows them.

| Pack | Squad | Was | Now |
|---|---|---|---|
| Sisters | Retributors | Sniper | HeavyRanged |
| Sisters | the Terminators' slot | HeavyRanged | HeavyMelee |
| Sisters | Saint | Psychic | HeavyMelee |
| Chaos, World Eaters, Emperor's Children, Custodes | the Eliminators' slot | Sniper | HeavyRanged |
| Eldar | the Eliminators' slot | Sniper | Rocket |
| Custodes | Knight-Centura | Psychic | LightMelee |
| Death Guard | the Infiltrators' slot | LightRanged | LightMelee |
| Inquisition, Votann | the Outriders' slot | LightMelee | LightRanged |

## 3. Heavy bolters

`"burst": [shots, seconds between them]` on a line of `"shots"` in `effects.json`: so many are drawn for each real one. What hits, and when, stays the game's: no number changed.
The Retributors' donor rifle fires one shot every three seconds; four are drawn, 0.16 s apart. Their Superior holds a bolt pistol in her right hand, and her shots now look like one.

## 4. Sizes

`height` counts the mast. Rhino and Immolator 5.0 -> **8.45**, Exorcist 5.0 -> **8.6**, Incarcerator 5.8 -> **9.9**, with the size pass over all packs ([tank-sizes.md](tank-sizes.md)).
The footprint in the simulation is the donor's and did not change. The picture shows the first step of this task (6.5, 6.5, 6.6, 7.6), which never went to `main` alone.

![before above, first step below](img/sisters-sizes.jpg)

## 5. Passengers

The game's bar has a number for the men of a squad (`UnitCountText`), but no bar over a unit draws it. It does draw small pictures for bought upgrades, and the places go into that row:
a filled figure for a squad inside, an outline for a free place. Own carriers of all packs; an enemy's passengers are not shown. On by default; `[General] TransportSeats=false` takes them away.

![one of two, both, and the message](img/sisters-seats.jpg)

## 6. The click

The game asks its mouse mode twice, when the button goes down and when it comes up, and gives its own order at the second. Ours was given at the first, so the game's walk to the same
spot followed four ticks later and replaced it. Only a squad close enough to get in at once made it. The ten scripted boardings of the first investigation skipped the button and could not show this.
Now ours is given when the button comes up. The same condition was wrong for altars and is changed there too (read in the code, not tried with a mouse).

| One click with the mouse itself | As in 0.8.0 (`OldClick=true`) | Now |
|---|---|---|
| squad alone, 20 m away | stops beside the hull | boards |
| squad and Rhino both selected | no order | boards, the Rhino is left out of its own order |
| Rhino full | order, then it stops beside it, no message | "No room in this transport" on the screen |

Every right click on an own carrier that is no order to board is in the log with its reason.

## Test switches

`[Test] OldClick=true` and `JumpHeight=false` bring the old behaviour back. Order verb `mouse <units> <carrier> [both]`: pointer, button down, button up.

## Runs of 2027-01-01

| Run | Build | Shows |
|---|---|---|
| `sobfb-old1`, `sobfb-new1` | `b40f4539` | the click as in 0.8.0 (0 boardings) and now (2 of 2) |
| `sobfb-new2` | `745737b5` | Sisters: everything above; 15 jumps, 15 volleys with 45 more shots drawn |
| `sobfb-jsob`, `sobfb-jdke` | `9ad7d565` | Seraphim (12.0 m), Scourges (14.9 m), feet at 0.00 m after every jump, the glow rises with them |
| `sobfb-det` | `9ad7d565` | recorded, then replayed with jump height and passenger figures off: same, 3841 ticks. It holds two jumps and the carrier left out of its own order, no boarding |
| `sobfb-jemc` | `e186f946` | the second report: Flawless Blades buy jump packs, then jump, 15 of 15 |
| `jm-stock1`, `jm-stock3`, `jm-csm1`, `jm-csm3` | `88286a6b` | jumps in a fight: 82 of the game's own, 82 of the Raptors |
| `jm-csm4` | `c66189af` | the same with the Berzerkers, on the commit before the last rebase |
| `sobfb-seats` | `b6c00427` | the figures with the default settings on an Ork-rules pack (Dark Eldar, `WHAT=seats`): outline, filled, outline, filled; two boardings with one mouse click each, together with the hull that holds still (#120) |
| `sobfb-seats2` | `5d1a9854` | the same with the Emperor's Children (Rhino, one of two places taken), merged with the jump packs of #123: two boardings with one click each; five of five jump 12.0 m high, feet at 0.00 m |

Not seen in the game: the other packs' jumps (same code, same donors; their clips are in the model files), the altar's click with a mouse, the signs of packs other than the Sisters.
