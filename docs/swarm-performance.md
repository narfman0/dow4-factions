# What a Tyranid swarm costs: triangles, shadows, skinning, poses

Asked for after the move to Retribution's models (#68): how much do 150 to 300 gaunts cost a frame, and do thinner meshes for the distance help? Measured on 2027-01-01.
**Nothing a player sees was changed.** All of it is test orders and tools, off by themselves.

## Answer

1. **Thinner meshes do not help the swarm. Recommendation: no LODs for Tyranid units.** Neither Retribution's own thinner meshes (a quarter fewer triangles) nor a generated far mesh with
   a quarter of the triangles saves anything that can be measured: 0.1 ms or less of 12.8 ms with 150 gaunts standing on the RTX 5070 Ti, nothing outside the spread in the fights. Shadows
   neither. The **processor** is the limit, not the triangles. The meshes look right, so the way is open should that ever change.
2. **The plugin itself makes a short stutter every 3 seconds, in every match, with every pack. This is the thing to repair.** As a safety net it looks through the whole scene for units that
   nobody announced. Finding them takes the engine 43 to 49 ms on the RTX 5070 Ti machine and 75 to 105 ms on the older one, in one frame. Without that look the longest frame of a window was
   36 ms instead of 101 to 110 (older machine). Since `96e0c43` (2026-12-29 15:47) it has found no unit or building in any of 1,169 ordinary test runs; before that it was needed
   ([what it used to catch](#what-the-look-used-to-catch)). **Recommended: stop it a little after a battle has started or been loaded,** but first count the wrecks and the hidden puppets it takes
   care of, which that number leaves out. Not done here, because it touches all packs. `[Test] UnitLook=noscan` plays a whole match without it.
3. **No skinning and no bounds for models nobody sees (`updateWhenOffscreen` off) saves something in fights:** 1.9 ms of 25.5 with 150 gaunts, 6.4 of 45.4 with 300; about half a millisecond
   standing. Worth a second step, with the larger box described under [Checks](#checks). Off for now: only gaunts were checked.
4. What the swarm really costs is drawing that many skinned models at all, and posing them. 150 gaunts take 4 ms more than the game's own Orks in their place when standing, 7 ms in a fight; 300
   take 20 ms more in a fight.

## Numbers

Half Termagants, half Hormagaunts, in squads of 15, the same animals on the same ground, drawn another way every few seconds at normal speed. Every window of 3 to 4 s is compared with the "now"
windows right before and behind it; given are the middle one and, in brackets, the smallest and the largest. 1920x1080, medium, game build 27447005, no window, no frame limit. Milliseconds.
All other columns: [swarm-performance-tables.md](swarm-performance-tables.md).

| Way | 150 standing, RTX 5070 Ti | 150 fighting, RTX 5070 Ti | 300 fighting, RTX 5070 Ti | 300 standing, RX 5700 XT | 300, camera near, RX 5700 XT |
|---|---|---|---|---|---|
| as now: middle / 95 of 100 under | **12.8** / 15.0 | **25.5** / 31.8 | **45.4** / 60.0 | **25.7** / 33.6 | **28.8** / 33.8 |
| Retribution's thinner meshes | +0.1 (+0.1 to +0.1) | -0.8 (-2.1 to +0.1) | -1.8 (-6.2 to +0.7) | -0.6 (-3.2 to +4.1) | -0.3 (-3.2 to +2.7) (2) |
| generated far mesh | -0.1 (-0.3 to +0.1) | -0.2 (-0.5 to +3.1) | -1.6 (-7.4 to +3.8) | -1.4 (-2.6 to -0.1) | +0.3 (-0.4 to +1.0) (2) |
| no shadows of units | -0.1 (-0.1 to 0.0) | +0.2 (-0.7 to +2.2) | +1.6 (-3.4 to +4.4) | -0.6 (-0.6 to -0.5) (2) | -1.0 (-1.2 to -0.2) |
| `updateWhenOffscreen` off, fixed box | -0.6 (-0.7 to +0.1) | **-1.9** (-6.3 to -1.7) | **-6.4** (-9.8 to -4.4) | -3.6 (-4.1 to -3.1) (2) | -3.4 (-3.6 to -0.8) |
| our models not drawn, still posed | -3.3 (-3.7 to -2.9) | -5.4 (-5.9 to -4.8) | -7.5 (-14.0 to -3.6) | -12.0 (-14.1 to -10.5) | -7.8 (-9.3 to -2.3) |
| the game's own Ork look instead | -4.1 (-4.7 to -3.2) | -7.2 (-9.4 to -6.4) | -20.1 (-27.1 to -19.7) | -10.2 (-15.8 to -10.1) | -9.4 (-9.9 to -8.9) (2) |
| our poses, counted by the plugin | 1.9 | 2.8 | 5.4 | 5.5 | 5.0 |
| graphics card, as now | 9.0 | 14.5 | 20.6 | 20.0 | 15.1 |
| run | `swarm-m4` | `swarm-m4` | `swarm-f1` | `swarm-s1` | `swarm-s1` |

Three windows a way; (2) = two.

- **`updateWhenOffscreen` off is not equally good everywhere:** the 300 standing once more, later in the same match: +0.6 (-3.0 to +8.3). In all six windows of the two fights on the
  RTX 5070 Ti it was faster.
- **Camera elsewhere:** 300 gaunts standing out of view cost nothing that can be measured (12.3 ms; not drawn +0.2, not posed -0.1, the game's own look +0.7; RX 5700 XT).
- **Graphics card alone** (150 standing, RTX 5070 Ti): thinner meshes -0.1 ms of 9.0, far mesh -0.1, shadows 0.0, our models altogether -2.1.
- **Triangles:** all passes together draw 4.65 million with 150 gaunts standing, 4.12 with the thinner meshes, 3.19 with the far mesh. The drop is real and still does not show in the time.
- **Without effect** (300 standing, RX 5700 XT): two joints a point instead of four, no motion vectors, the hidden donor's renderers off, the donor looked at less often, joints that do not move
  not set again (`same`, taken out again). Not posing at all: -5.6 (-13.6 to -5.0).
- **Where a fight's time goes** (150 gaunts, RX 5700 XT, `swarm-m3`): neither drawn nor posed -13.1 (two windows), the game's own look -14.6 (one window). So drawing and posing are nearly all of
  our share there. In the fight of 300 about 8 of the 20 ms are not accounted for.

### The look through the scene

| | Longest frame, as now | without the look | the look spread over frames |
|---|---|---|---|
| 300 standing, RX 5700 XT (`swarm-s1`) | 101 ms | **36** (36, 36, 40) | not measured |
| 150 standing, RX 5700 XT (`swarm-m3`) | 110 ms | **36** (32, 36, 62) | 106 |

Middle of three windows without the look. Finding the 842 objects takes 75 to 105 ms there, looking at them 1 to 2 ms, so spreading the second part is no use (`slowscan`, taken out again). On the RTX 5070 Ti machine finding
them takes 43 to 49 ms and the longest frame is 60 ms, against 12.8 in the middle; there it was not measured without the look. The middle frame time hardly changes, so an average hides all this.

#### What the look used to catch

The highest `scan finds` in every `factions.log` under `out/runs` on 2027-01-01, 20:00. The plugin writes "(N out of view)" into its status line since `96e0c43`, which tells the builds apart:

| | Runs | With finds |
|---|---|---|
| plugin before `96e0c43` | 446 | 367, the last one written 2026-12-29 15:57 with an older build (`mp-08`) |
| plugin since `96e0c43` | 1,169 | **0** |
| runs of `bperf` and `swarm`, which make models anew on purpose | 19 | 16 |

- **The fix that ended it is `96e0c43`, "Buildings keep their pack model while out of view".** The game switches a building or vehicle that leaves the view off and on again, and no hook hears of it. Until then
  our model was taken away meanwhile, and only this look put it back, up to 3 s late (1,133 times in `vc1-vot`). Now the model stays on it, and an object handed over while switched off is waited for
  (`Overlay.IsParked`, `Wait`). Whoever stops the look relies on those two; in 639 of the 1,169 runs models were out of view at some moment.
- **The counter leaves something out:** it goes up only when a model of ours is made. A wreck, or a puppet of a model mapped to "none", that the look hands to `MakeBlank` (the donor is hidden, nothing drawn) is not
  counted. For those "found nothing" is not shown; they need a count of their own before the look is stopped.

### How sure

- **Other tests shared both machines.** "Now" alone goes from 24 to 44 ms in the 300 standing scene and from 37 to 62 ms in the large fight: differences under about 3 ms mean nothing there.
  `swarm-m4` is the calmest run: half a millisecond can be told apart standing, about 2 ms in the fight.
- The main thread takes as long as the whole frame in every scene, the graphics card less: the processor is the limit. That is why fewer triangles do not show.
- Counted by the game's own counters (`FrameTimingManager`, `ProfilerRecorder`); our poses by the plugin's clock. Skinning alone has no counter here, it is inside "not drawn".
- Memory in use: 6.7 GB with 150 standing, whatever the mesh. The counter for graphics memory stays at 0 in this build. The thinner meshes are 37 to 119 KB a model on disk.

## The thinner meshes

| Model | Now | Retribution's thinner one (`low`) | Generated (`far`) |
|---|---|---|---|
| Termagant | 2,659 | 2,091 | 743 |
| Hormagaunt | 2,260 | 1,540 | 632 |
| Genestealer | 3,112 | 2,614 | |
| Broodlord | 3,326 | 2,828 | |
| Tyranid Warrior | 3,321 | 2,325 | |
| Ravener, Trygon (the same mesh) | 3,934 | 1,932 | |
| Lictor | 4,771 | 3,360 | |
| Zoanthrope | 2,983 | 1,675 | |
| Biovore | 6,252 | 4,916 | |
| Carnifex | 6,138 | 4,378 | |
| Old One Eye | 7,236 | 5,870 | |
| Hive Tyrant | 6,486 | 3,927 | |
| Norn | 4,036 | 3,010 | |

- `low`: `tools/dow2_native_levels.py` reads each mesh's real coarsest level out of the game's files. A part that has only one stays as it is. The Ripper Swarm, the Spore Mines and the Swarmlord
  have none at all. All 17 unit models: 67,948 triangles, with the thinner ones 49,898.
- They sit on the same joints in the same rest pose with the same picture layout; the tool refuses a mesh that does not. So they have no pictures of their own and take the model's army colours.
- `far`: `tools/thin_tyrm.py` with `far=0.28`, for the two gaunts only.
- The switch is `plugin/Levels.cs`, the one that shows the dense Hormagaunt close up: one renderer whose mesh changes by the size on the screen, with slack against flicker. At the camera of a
  match's start (100 m away) a gaunt is 2.3 to 3.6 % of the screen's height, about 31 pixels at 1080p. The switch itself takes 0.15 ms a frame for 315 models.
- The meshes are converted game files: they are in no pack, no zip and not in git.

## Checks

The films show Retribution's models and are not in git: `~/.cache/dow4-build/swarm81/` (`zoom.mp4`, `fight.mp4`, `close.mp4`, `stills.jpg`). In the fights, close up and in the colour schemes both
halves are the same animals in the same moment, photographed by turns; the zooms are two takes.

| Check | Result |
|---|---|
| Zoom with the game's own camera, 100 m to 8 m | no change of mesh that can be seen, no flicker; 541 changes in that time |
| Standing and fighting at the usual camera | no difference to be seen with either mesh |
| Close up in a fight, closer than they are meant for | same moves, same weapons; the far mesh is blunter at claws and edges |
| Dying | far mesh: same fall, same body. Retribution's mesh: the camera stood in the wrong place, not seen |
| Army colours | Behemoth with the thinner mesh, Kraken with the far one: as the full model |
| Shadows | there in all films, same outline at the usual camera |
| Fog | an enemy's Genestealers in the fog are not drawn, and their model was only loaded when ours came near. Their coming out of the fog is not in a picture |
| Screen's edge, `updateWhenOffscreen` off | nothing missing in three pairs of pictures. But the box made for buildings (`Lod.Box`) is too small for units: 43,137 of 113,124 poses stuck out, by up to 2.1 m (a leaping Hormagaunt). With the model's own length to spare on every side 4 of 64,190, by 12 mm (`SwarmPerf.Roomy`) |
| Replay | **the same.** A match of 120 s (`swarm-det2`, Tyranids, T'au, Eldar; recorded with the levels off) replayed twice in one launch with the levels by size and the fixed box on (`UnitLook=onscreen+level=size`): all 1,921 ticks have the recording's checksums both times. The log shows `low` and `far` loaded and 15 changes of mesh in each replay: one squad of Termagants, as the camera stayed at the base and saw no others |

**Not proven:** a replay with a large swarm in view; the other Tyranid units in a fight with a fixed box; a late match with eight players; other graphics settings; a whole match without the look through the scene.

## Measure again

    tools/dow2_native_levels.py <copy of the pack> <Retribution's folder>          # the "low" meshes; never in the pack that is released
    tools/thin_tyrm.py <copy>/out/override/models far=0.28                         # the "far" ones, then "levels" in the two .json files
    WINDOW=3 SHOTS=0 tools/swarm_cost.sh <copy> <run folder> 3 150normal,fight150normal,scan150normal
    tools/swarm_cost.py read <run folder>
    tools/swarm_look.sh <copy> <run folder>  &&  tools/swarm_look.py <run folder> <film folder>

The words for the order `units` are in `plugin/SwarmPerf.cs`; `[Test] UnitLook=onscreen+level=size` switches them on for a whole match.

Runs (game build 27447005, pack tables of dow4-tyranids `8414e53`, the levels added): `swarm-t1` (RTX 5070 Ti) with plugin `7392062e...`; `-f1` (RTX 5070 Ti) and `-s1` (RX 5700 XT) with `5f7b9815...`; `-m2` (RX 5700 XT) and `-look1`
(RTX 5070 Ti) with `63a00a8b...`; `-m3`, `-look2` (RX 5700 XT) and `-m4` (RTX 5070 Ti) with `f241b9e4...`. The plugin as it went to `main` (`17a267bd...`, commit `64e15aa` before this line was added)
played one match of 1,920 ticks without a fault and its two replays (`swarm-det2`). Logs: `~/.cache/dow4-build/swarm81/`. `-t1` was a trial with one round. In `-s1` the scene
called `150normal` still had all 300 on the field. `-m2` lost its fight and some windows to a fault of the script, repaired since. `-m3` was closed by the memory guard: other work had left 1 GB free
on that machine. Every loading of a saved battle leaves about 90 MB more in use (7.1 GB at the first window, 9.0 after 20 more); whose that is was not looked into.
