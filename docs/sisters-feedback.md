# Sisters feedback of 2027-01-01: jumps, signs, heavy bolters, sizes, passengers, the boarding click

Player feedback (task #108), for 0.9.0. Each claim was checked in the game before anything was changed; the last column says what was done.

**Waiting for the owner's yes:** the vehicle sizes (4, on branch `sobfb-sizes` of dow4-sisters) and the passenger figures (5, in the plugin, switched off).

| # | Said | Held? | Now |
|---|---|---|---|
| 1 | Seraphim slide instead of jumping | yes, every pack with jump troops | the model rises with the jump and plays its own clips |
| 2 | wrong signs over squads | yes, the base faction's sign | `"icon"` in `units.json` |
| 3 | heavy bolter Retributors do not fire right | they fired, as snipers | heavy bolter look, sound and four drawn shots for each real one |
| 4 | vehicles too small | yes | 30 % larger, drawn only; waits for his yes |
| 5 | show who is inside | possible | one figure for each place, under the bar; off until his yes |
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
| Chaos, World Eaters, Death Guard, Emperor's Children | `raptor`, `raptor_champion` | `fly_launch/climb/descend/land`; the champion borrows the assault marine's |
| Eldar | `swooping_hawk`, `hawk_exarch` | `jump_setup/goup/godown/breakdown` |
| Dark Eldar | `scourge` | `jump_start/climb/descend/land` |
| Daemons | `fury` | `fly` |
| Thousand Sons, Inquisition, Custodes, Votann | Screamer, Disc Herald, Interceptors, Venatari, jump Salvagers | none in the source: the height alone |

The local stand-in models (`out/override`: Seraphim and their Superior from Battlesector, the Raptors from Space Marine 2) have no jump clip yet: the height alone.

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

`height` counts the mast. Rhino and Immolator 5.0 -> **6.5**, Exorcist 5.0 -> **6.6**, Incarcerator 5.8 -> **7.6**. The footprint in the simulation is the donor's and did not change.

![before above, now below](img/sisters-sizes.jpg)

## 5. Passengers

The game's bar has a number for the men of a squad (`UnitCountText`), but no bar over a unit draws it. It does draw small pictures for bought upgrades, and the places go into that row:
a filled figure for a squad inside, an outline for a free place. Own carriers of all packs; an enemy's passengers are not shown. On: `[General] TransportSeats=true`.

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

Not seen in the game: the other packs' jumps (same code, same donors; their clips are in the model files), the altar's click with a mouse, the signs of packs other than the Sisters.
