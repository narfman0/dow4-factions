# Small faults: the donor's look, the hints, "The Playable is null", the flash and the jerking buildings in films

Seen while testing saved games ([saved-games.md](saved-games.md)), none caused by loading. The first three were the plugin's, repaired after 0.6.0 and in
0.7.0. The fourth and the fifth, after 0.7.0, were our film camera's.

![before and after](img/small-faults.jpg)

## 1. A pack's building shows the base faction's

Three causes, found with `[Test] DonorWatch`, which now looks at the end of a frame and names the parts it sees:

| What the player saw | Cause | Now |
|---|---|---|
| A generator lost or destroyed out of view stood there as the Space Marines' when he looked back, up to 2.3 s | It belongs to nobody any more, so the plugin let go of it; the game shows the object once more | It keeps the pack's model until its object is gone (`Overlay.IsParked`, `PackOf`) |
| Every destroyed building fell as an Ork, Space Marine or Mechanicus one, 5 to 8 s | The collapse is an object of its own (`bdg_..._destruction`) and also belongs to nobody. The old watcher did not count these | The pack's model sinks into the ground over the time of the collapse; dust, fire and debris are the game's (`Overlay.Sink`) |
| Gretchins stood on listening posts, banners and barracks of the Ork packs when one was finished, up to 0.5 s | The game puts the same figures on the finished building. Letting go of the site switched them on again after they had been hidden for the new object | Hidden again in the same moment (`Overlay.HideAgain`) |

The third is the listening post of the report. The cause suspected first, parts that the game switches on between two looks, was not it.

Donor shown on buildings, OrkTest with computer players at speed 5 (so real seconds are shorter than a player's); old = the same plugin with
`KeepLost=false`:

| Match | Old | New |
|---|---|---|
| dke tau eld tyr csm emc | 8 times, 41 frames (`sf-old1`) | 0 (`sf-new1`, before the last two repairs) |
| wea dae dke tyr vot gua | 8 times, 27 frames (`sf-old2`) | **0**, 517 returns into view, 7 of them lost buildings (`sf-new8`) |
| csm, buildings destroyed by order, normal speed | 3 times, 1919 frames, longest 7.7 s (`sf-raze-csm-old`) | **0** (`sf-raze-csm-new`) |
| dae, the same | 3 times, 1276 frames, longest 6.6 s (`sf-raze-dae-old`) | **0** (`sf-raze-dae-new2`) |

**Not repaired, units:** in some matches a handful of figures still show the donor for 1 to 3 frames at speed 5. A soldier who died out of view when the
player looks back; the glow of a power weapon or plasma pistol that the game attaches later (Banshee Exarch, Rough Riders, Enginseer), up to
0.5 s until the next look.

## 2. "Build a Hall of Blood" although one stands

The game's hints ask for buildings, build options, upgrades, research and commanders by id. A pack's player owns `bdg_dke_production1_s1`, the hint
counted `bdg_ork_production1_s1`. `plugin/Hints.cs` now makes a copy of every hint of the base faction with the pack's own ids and gives the
game its conditions when the battle's hints are set up (only the player's own slot has any). A click on a hint uses the copy too: it selects the pack's building.

- Hints that never came now come: research, the next building, upgrades. Seen: Dark Eldar, Daemons, World Eaters, Chaos and Tau.
- A hint about something the pack does not have never comes: for the Tau the two about the Tech-Priest.
- The texts of all hints were read for all 15 packs (from the tables, not on the screen). Two had none, because the game has none: a fallen primarch and a fallen
  Tech-Priest showed the bare key. They now read "Commander Incapacitated" like the others (seen with Angron).

- The game's own, left alone: "Upgrade Available" also counts buildings of the same id that other players put up (its condition never looks at the
  owner, read in the code). It shows only when two players have the same faction; seen in `sf-final`, six Chaos players.

## 3. "sync moves: The Playable is null"

`SyncMoves.ReadClip` asked for the time of the donor's animation before its first one was loaded. It now looks first, leaves the figure as it is and reads
again in the next frame. Counted in ten matches: 14 figures out of about 1800 paired moves, 1 or 2 frames each, in which the figure
stays in its own clip. Not something a player notices. The error did not come again in any run. "Half a second" was the log: it stopped after ten lines.
Now each kind of fault is said three times, so one cannot swallow the others, and the status line counts waits and faults.

## Runs

`sf-final`: one match on the plugin code as pushed (`d1b07378`), 0 donor times. `sf-new8` and the `sf-raze` runs named "new": `53f53685`, the same repairs before the last
rebase, which brought colour changes only. `sf-det6` (`53f53685`): a match recorded with a player's orders and played again is the same over 3841 ticks, notifications included.
Not tested: online battles.

## 4. A red stock barracks flashes in films when a pack building collapses (#99)

![the frame of the swap](img/collapse-flash.jpg)

Seen in both films of the Death Guard avatar when the Rotting Belfry falls. **The flash was the film camera's, no player saw it.** In each frame the game first swaps the standing
building for the collapsing one, then the plugin hides the stock look, then the screen is drawn. The films' cameras (orders `film` and `screen`) took their picture between the first step
and the second. They now take it after the second. The two avatar films were not made again.

Filmed with every frame of the game (`[Test] FilmRate=0`), and the game's own screen saved in the very frame of the swap; the same orders on the old order of steps and on the new one:

| Building | Film before | Film now | Player's screen in that frame |
|---|---|---|---|
| Rotting Belfry (Death Guard, Space Marine rules) | stock barracks, 1 frame | belfry (`flash-dgu-new`) | belfry, before and now |
| Barracks (Chaos, Space Marine rules) | stock barracks, 1 frame | Chaos barracks (`flash-csm-new`) | Chaos barracks, before and now |
| The same again, order `screen` | no building at all, 1 frame | Chaos barracks | Chaos barracks |
| Barracks (Daemons, Ork rules) | no stock building; see below | no stock building (`flash-dae-new`, `flash-dae2-new`) | no stock building |
| Two banners (Daemons, Ork rules) | not filmed | no stock banner (`flash-dae3-new`) | no stock banner, only the fireball |

- So ordinary buildings on Space Marine rules flashed in films too. The Daemon barracks and headquarters (Ork rules) did not: the
  game switches the meshes of that collapse on only later in the frame (1 of 46 still off by then).
- `DonorWatch` now counts avatar towers after they are destroyed, as it already did with other buildings, and writes a line for every collapse: the game's frame, whether any stock part
  is drawn, and which film picture is of that frame. 0 stock looks in all runs.
- `tools/film_frames.py <run> <out dir>` puts the raw pictures around every collapse on a sheet and finds pictures that flash for a frame: 20.5 and 16.4 for the two stock barracks before,
  at most 4.2 for the same two buildings now (debris and the bells' slime). A Daemon explosion can give as much by itself (20.9 for the
  first banner's fireball), so those pictures were looked at by eye.
- `screen` still films in a battle without a pack (`flash-nopack-new`).
- The banners are the two the Daemons start with (#394 and #396; the buildings named in the log's `raze` lines are the ones filmed). The first one's fireball covers the whole
  banner in the frame of the swap; the second one's is still small there, and the ground round it is empty: no stock banner, and no Daemon banner either, see the next point.
- Seen in the same films: a Daemon barracks, headquarters or banner was not drawn at all for about 0.2 s when it blew up, on the player's screen too. Repaired since (#101), next part.

Builds: before = `efbdc47` with the new log lines only (`799c7c9d`); now = `94fa3670`, and `c2bc86dc` (`604d74b`, after the rebase) for `flash-dae2-new` (barracks only: the banner
in that film is not the one destroyed), for the banners (`flash-dae3-new`), for a second belfry film (`flash-dgu-new-final`) and for the replay: a match recorded with a player's orders and played again is the same over 3841 ticks (`flash-det`). Pushed with the same plugin code. Film strips:
`~/.cache/dow4-build/flash/` on `ai`.

### A building on Ork rules is gone for 0.2 s as it blows up (#101)

![player's screen, before and now](img/collapse-gap.jpg)

- **Cause:** the collapse is a new object. The game switches the meshes of an Ork or Mechanicus collapse on only later in the same frame, so the plugin's first look found them all off,
  took the building for out of sight and looked again 0.2 s later.
- **Repair** (`Overlay.TakeOver`): a collapse goes on with what the player saw of the standing building. Was that one shown, ours is shown from the first frame on, and the
  first look for "out of sight" comes 0.2 s later. Was it not shown, nothing changes.

Same build, same orders, every frame filmed, once with the old behaviour (`[Test] KeepFalling=false`). "Gone" is counted in the game's frames of the first half second, from the log: a fireball hides too much to
judge it by pictures alone.

| Building | Before: gone | Now: gone |
|---|---|---|
| Daemon banner, film camera / player's screen | 6 of 19 / 9 of 22 frames | 0 of 20 / 0 of 22 |
| Daemon barracks, film camera / player's screen | 2 of 12 / 8 of 21 | 0 of 20 / 0 of 21 |
| Daemon headquarters (blew up with a barracks 29 m away) | 2 of 8 | 0 of 8 |
| Daemon barracks destroyed while the camera was elsewhere | 10 of 27 | 0 of 27 |
| Tyranid barracks, film camera / player's screen | not filmed | 0 of 18 / 0 of 20 |
| Dark Eldar barracks and headquarters | not filmed | 0 of 14 |
| Tau barracks (Mechanicus rules), film camera / player's screen | not filmed | 0 of 21 / 0 of 22 |
| Chaos barracks (Space Marine rules), film camera / player's screen | never had it (#99) | 0 of 28 / 0 of 34 |

- The stock look showed in 0 frames in all runs.
- **Fog stays as it was:** an enemy banner that a squad had seen, destroyed after the fog had closed over it, does not show: the game makes no collapse for it there, and the player's screen, filmed through the
  explosion, shows only fog. Gone when a squad comes back to look (`vanish-fog-new`, `fog.jpg`). The same for an enemy banner never seen.
- A match recorded with a player's orders, in which both starting banners are destroyed, and played again is the same over 3841 ticks (`vanish-det`). Both fell outside the
  camera's view there, so no collapse was drawn in it; the repair only decides what is drawn and gives the battle nothing.
- The Tyranid building that is drawn as a Trygon dies by its own animation, on another path: left alone. Not filmed: Imperial Guard (same rules and code as Tau).
- `DonorWatch=true` writes a line "falls:" for every collapse: drawn or not, frame by frame.

Build: `ac742642` (commit `9896822`) for the runs `vanish-dae-new2`, `-old2`, `-new3`, `-old3`, `-dke-new2`, `-tau-new2`, `-csm-new2`, `-fog-new` and the replay; the Tyranids (`vanish-tyr2-new`) on `ebf072e1`,
the plugin code as pushed (the rebase brought no plugin changes). Films and sheets: `~/.cache/dow4-build/vanish/` on `ai`.

## 5. A building jerks round in films (#77)

![film before, player's screen, film now](img/building-jerk.jpg)

The owner saw it in the film of the Votann hall: the whole building turns on the spot, mostly for one picture, and back. **That was the film camera's again. The player's own screen
does not show it, in 0.7.0 either.**

- **Nothing turns the building.** The game's object and our model on it had one angle and one place in every frame (order `turns`, every frame for 6 s and more, also while a squad was made).
- **Cause:** the graphics card draws a skinned model relative to one of its joints, its root, and the plugin took the model's first joint for that. In the Votann hall that is a
  fan on the roof. A camera that draws by itself in the middle of a frame, as ours does, gets the skin of one frame with the joint of another, so the whole building stood turned by what
  the fan had turned in between: 2 degrees in an ordinary frame, 8 after a frame of 73 ms. Frames get long when a unit is made, hence the big jerks then. The game's own picture
  comes at the end of the frame, when both fit.
- **Repair** (`Overlay.Skin`): the root is a joint that never moves, for every model of every pack.

Which buildings: those whose first joint turns or moves. Votann (hall, Hearthhold, forge, `bld_hall`, power node, teleporter, bunker), Daemons (`bld_eye`, `bld_gateway`, `bld_hq`,
`bld_icon`, `bld_lesser_portal`), slightly Eldar (headquarters, generator, power node). The other packs' buildings have a still first joint. The base faction does not matter.

One production building per base faction, while it makes a squad, every frame filmed (`tools/door_test.sh still`, read by `tools/still_check.py`):

| Building | Film as in 0.7.0: jumps | Film now: jumps | Player's screen as in 0.7.0, 30 successive frames |
|---|---|---|---|
| Votann hall (Space Marine rules) | 47 of 384 pictures | 0 of 406 | still (at most 1 pixel) |
| Votann headquarters, set up by the game itself | 8 of 329 | not filmed | still (3 pixels in the first frames, the camera was coming to rest) |
| Daemon barracks (Ork rules) | 9 of 323 | 0 of 287 | still (0 pixels, its pillars) |
| Daemon headquarters, set up by the game itself | 12 of 328 | not filmed | still (0 pixels, its pillars) |
| Tau barracks (Adeptus Mechanicus rules), first joint still | 0 of 565 | 0 of 516 | still (0 pixels) |

- In the usual camera's films everything, ground included, can move by 1 or 2 pixels at a walker's steps: the game shakes its camera.
- The owner's film was made again: 0 jumps in all ten takes (runs `doors-show3`, `doors-showold3`).
- Films of units made before this have the same fault in small: a unit's first joint moves too. Not measured.

Builds: `042d5ae5` for the first run (`doors-still1`) and the owner's film, `7a3d5b66` (commit `c099763`) for the table (`doors-still-vot`, `-tau`), `e96add72` (commit `9d25d30`, as on `main`) for the Daemons (`doors-still-dae3`, they are the player's own there), no plugin fault in any; the plugin code is the same in both. Two
Daemon runs before that do not count: in `doors-still-dae` the building lay in the fog, in `doors-still-dae2` a squad set down to lift the fog shot it to pieces. Pictures: `~/.cache/dow4-build/doors/still/` on `ai`.

## Test switches

`[Test] KeepLost=false`, `KeepFalling=false`, `OwnHints=false` and `StillRoot=false` bring the old behaviour back. Orders for `PlayerOrders`: `hints x` (what stands, what is shown),
`hintclick rec_...`. With `DonorWatch=true` pictures come by themselves: `donor_*`, `back_*`, `collapse_*` (`_0_` = the frame of the swap); each new hint is `hint_*`.
