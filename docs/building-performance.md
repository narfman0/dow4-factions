# What the buildings cost: triangles, LODs, everything else

Asked for by the owner on 2026-12-31: where do the buildings come from, can they have far fewer triangles, can they have LODs. Measured on 2027-01-01 with the
Eldar, the pack with the most building triangles. Nothing in any pack was changed.

## Answer

1. **Where from:** eleven packs have our own Blender remakes of 26 December, Votann own designs, the Imperial Guard old converted models, the Tyranids Retribution's
   ([table](#where-they-come-from)).
2. **Far fewer triangles: possible, but it gains next to nothing.** Half the triangles cannot be told from today's models, not even close up. That saves **about 0.2 ms of a
   20.7 ms frame with one base on the screen**, less than can be measured well, and 0.75 ms of 24.6 ms with 123 buildings on one screen, which no match
   shows. Away from the screen buildings cost nothing at all. The game's own Space Marine buildings cost about the same: with eight bases 1.2 ms less than ours at 4K, no clear difference at 1080p (they need twice as many draw calls).
3. **LODs: possible, both ways work, no use for buildings.** The usual camera stands about 105 m away, so a level has to be good enough for the usual view to save anything, and then
   it can simply be the model. Gain: the same 0.8 ms in the extreme scene.

**Recommendation: leave the building models as they are, no LODs for buildings.** The roll-out of construction, work and doors need not wait for leaner models. Keep the
limit of 45,000 for new ones.

![The usual game camera](img/building-perf-view.jpg)

## Numbers

One match, the same standing buildings over the same ground, drawn another way every 7 seconds; every window is compared with the two "as now" windows right before and behind it.
Player's machine without a window (RTX 5070 Ti), **3840x2160, high: there the graphics card is the limit, so what a way saves shows in the frame time.** Three windows a way,
middle one given; the "as now" windows among themselves differ by 0.3 ms at most in the large scene (run `bperf-k1`). The small scene had a slow spell of some minutes
(40 ms a frame instead of 20), its numbers are good to about 0.5 ms. Rows that name `bperf-k2` or `-k3`: another test shared the graphics card and threw whole windows off; only windows
within 0.6 ms of the calmest count there (one to three a way), checked on the mesh change, which gave -0.80 alone and -0.75 that way.

- **One base:** 20 buildings, 19 on the screen, 20.7 ms a frame.
- **Eight bases:** 139 buildings pushed into one place, 123 on the screen, 24.6 ms a frame.

![The two scenes](img/building-perf-scenes.jpg)

| Way | One base, ms a frame | Eight bases, ms a frame | Triangles drawn, eight bases (all passes) |
|---|---|---|---|
| as now | 0 | 0 | 23.7 M |
| our buildings not drawn | -0.43 | -1.72 | 3.9 M |
| **half the triangles** | **-0.24** | **-0.75** | 13.8 M |
| a quarter | -0.28 | -1.16 | 9.5 M |
| the old low-poly models (their pictures are smaller too) | -0.63 | -2.57 | 5.5 M |
| the game's own Space Marine buildings | -0.75 | -1.23 | 21.5 M |
| no shadows of buildings | -0.07 | -0.28 | 18.1 M |
| shadow from a tenth of the triangles | -0.07 | -0.24 | 18.5 M |
| no skinning and bounds off the screen (`updateWhenOffscreen` off) | +0.13 | +0.03 | 24.4 M |
| plain renderer instead of a skinned one, all models frozen: the most it could save | -0.33 | -0.93 | 20.2 M |
| plain renderer for the 9 of 17 models with one joint (`bperf-k3`) | not measured | -0.47 | 21.1 M |
| the hidden donor's renderers and animators switched off altogether (`bperf-k2`) | not measured | 0.00 | 23.7 M |
| a quarter, baked anew (below; `bperf-k2`, `-k3`) | not measured | -0.9 | 10.0 M |
| LODs by `LODGroup`: half from 60 m, a quarter from 130 m (`bperf-k3`, one calm window) | not measured | -0.80 | 13.3 M |
| LODs by changing the mesh: half from 60 m, a quarter from 130 m | -0.53 | -0.80 | 12.6 M |
| the lamps of the hidden donor building off (**changes the look**) | -0.4 to -1.1 | -2.30 | 23.7 M |

- **1920x1080, medium** (`bperf-m1`, three rounds, the same machine): here the processor is the limit, and no way changed the frame time by more than the match's own swing of 1 ms. The
  graphics card's share: eight bases 11.0 ms, without our buildings -1.8, half -0.8, a quarter -1.1, no shadows -0.3; one base 8.9 ms, all ways within 0.6 ms.
- **Camera elsewhere, eight bases standing:** 0.0 ms on the graphics card (-0.07 to +0.07) and nothing that shows in the frame time, whatever is done with them: the game switches buildings
  off that nobody sees, and our models hang on them. So there is nothing to gain off the screen, in a late match with eight players either.
- **An older card** (RX 5700 XT, 1920x1080 medium, `bperf-a1`, two rounds, other work on the machine at the same time): one base 12.4 ms on the card, our buildings 0.5 ms of it; eight bases
  19 ms, a quarter of the triangles -1.8 ms, half -0.7 (one window). Too restless for more than "the same order of size".
- **Processor:** the plugin needs 0.15 ms a frame for one base's poses and 0.7 ms for all eight (turning parts, guns); triangles do not matter for that.
- **The lamps are the dearest thing about our buildings.** 48 lamps of the game's building go on shining under 20 of ours (none of them casts shadows). They are part of the look: the red glow in the
  portals is theirs. The game's own buildings have the same ones. Not touched; worth a thought if frame time is ever short.
- Roughly 0.4 ms for every million triangles the standing models have: 0.02 ms for a whole headquarters.

Counted by the game's own counters (`FrameTimingManager`, `ProfilerRecorder`). The pictures of one pack's buildings take about 240 MB of graphics memory (14 MB a model); calculated from the
files, and what too little graphics memory would do was not measured.

## Far fewer triangles: how, and what it looks like

Three ways, tried on the Eldar's 17 buildings (the two recipe ways on 16 of them, one has no recipe file of its name):

| Way | Result |
|---|---|
| `tools/thin_tyrm.py`: the finished mesh thinned, points and pictures stay | 2 seconds for the whole pack. **Half: no difference, also close up.** A quarter: outline right, but round plates turn into boxes, and the headquarters gets dark facets at the usual camera already. Below a quarter it does not go, the seams of the texture layout are in the way |
| the same recipe with fewer sides and no small chamfers (`tools/remake/lean.py`, `LEAN`, `CHAMFER`) | only 15 to 30 % fewer, whatever the setting: most triangles are in shapes the recipes build point by point |
| thinned to a quarter inside the recipe, all pictures baked anew from the full model (`lean.py`, `BAKE=0.25`) | **a quarter that holds up close**: small edges slightly rough. 1 to 4 minutes a model on `srv`. The army colour files would have to be made again |

![Close up in the game](img/building-perf-close.jpg)
![Close up, drawn in Blender](img/building-perf-detail.jpg)

Download: a leaner mesh makes a 7.9 MB headquarters about 0.5 MB smaller at half the triangles; the rest are pictures.

## LODs

Tried on all Eldar buildings with three levels (now, half from 60 m, a quarter from 130 m): `plugin/Lod.cs`, `Lod.Group` and `Lod.Swap`.

| | `LODGroup` (`Lod.Group`) | changing the mesh (`Lod.Swap`) |
|---|---|---|
| Works with the game's camera | yes, the engine picks by size on the screen | yes, by distance, looked at every frame by the plugin |
| Army colours, selection, going up, guns, collapse, out of view and back | as now ([same places, same moments](img/building-perf-ways.jpg)) | as now |
| Fog of war | hidden with the rest of the model (all levels hang on the same object); not filmed with an enemy's building | the same |
| Cost of its own | a renderer more for every level. Two traps, both repaired in `Lod.cs`: with `updateWhenOffscreen` on, the levels not shown are skinned all the same and the gain is gone (-0.09 ms in `bperf-k2`); a level not shown counts as "not seen", so the plugin posed the model only every fourth frame (`Instance.Seen`) | nothing to speak of |
| Gain | -0.80 ms with eight bases (one calm window; 23.11 ms against 23.91) | -0.75 to -0.83 ms (two runs) |
| Download | 5.4 MB for half and 3.4 MB for a quarter, for the Eldar's 17 buildings, without pictures | the same |
| Memory | about 2 MB for half and 1.3 MB for a quarter of a headquarters, calculated | the same |

The game's building bodies have no LODs either. `Lod.cs` only serves the test orders of this measurement. **For a real model, unit or building, use `Levels.cs`** (`"levels"` in `mapping.json`,
`[General] CloseUpModels`, made for a trial Hormagaunt at the same time): one renderer whose mesh changes by the size on the screen, zoom included, with slack against flicker, and levels may have pictures of their own.
The files of `thin_tyrm.py` have the same kind of name (`<model>~half.tyrm`), but need `FULL=1` there, because `Levels.cs` expects pictures in every level.

## Small repairs of the plugin that were on the list

None is worth doing for its time: `updateWhenOffscreen` off saves nothing (nothing vanished at the edges of the screen either), a plain renderer for models with one joint
saves 0.47 ms with 123 buildings on the screen, 0.1 ms with one base by that measure, a thin mesh for the shadow saves 0.24 ms at best. The hidden
donor building costs nothing measurable either. They stay as test words, off.

## Custodes headquarters

82,866 triangles: five statues of about 7,600 each round a building that is at the limit by itself. Over our own limit it costs about **0.02 ms**. Thinning alone breaks it
(windows, faces). Thinned and baked anew (`tools/thin_rebake.py`, half a minute) it has 43,482 and looks the same in the game, at the usual camera and close up (`bperf-c2`); only in large Blender pictures some skulls
and a door are smudged. **Recommendation: leave it.** The leaner one is kept in `~/.cache/dow4-build/building-perf/custodes-hq/`, in no pack.

![Custodes headquarters in the game](img/building-perf-custodes-game.jpg)
![Custodes headquarters, drawn in Blender](img/building-perf-custodes.jpg)

## Where they come from

Counted on 2027-01-01 from the files the packs use:

| Pack | Buildings | Models | Median | Largest | Sum | Pictures |
|---|---|---|---|---|---|---|
| Eldar | our remakes | 17 | 32,328 | 44,548 | 515,928 | 238 MB |
| Dark Eldar | our remakes | 17 | 24,256 | 44,574 | 476,176 | 238 MB |
| Tau | our remakes | 17 | 25,704 | 44,804 | 473,386 | 238 MB |
| Chaos Space Marines and the four legions, each | our remakes, one set, and a sacrificial building of its own each (Tripo) | 16 | 30,869 to 35,720 | 44,691 | 478,000 to 491,000 | 224 to 266 MB |
| Sisters of Battle | our remakes | 13 | 27,568 | 44,868 | 379,000 | 182 MB |
| Custodes | the Inquisition's remakes recoloured, own headquarters | 11 | 27,618 | 82,866 | 338,382 | 168 MB |
| Daemons | our remakes (the cover is the old model) | 12 | 28,508 | 44,620 | 334,312 | 168 MB |
| Inquisition | our remakes (the missile turret is the old model) | 12 | 27,618 | 44,771 | 302,827 | 168 MB |
| Votann | own designs | 13 | 14,610 | 43,868 | 249,130 | 182 MB |
| Imperial Guard | old converted models | 18 | 2,752 | 5,641 | 55,414 | 294 MB |
| Tyranids | Retribution's, converted on the player's machine; the remakes the task still counted (462,488) are gone | 15 | 1,734 | 5,651 | 32,037 | 32 MB |

## Measure again

    tools/thin_tyrm.py <pack>/out/models half=0.5,quarter=0.25,shadow=0.1s        # the variants, beside the models; never in a release
    PICTURE="3840x2160 high" NOWS=1 WINDOW=4 SHOTS=0 WAYS='half:variant=half;...' tools/building_cost.sh <pack> <run folder> 3 one,eight
    tools/building_cost.py read <run folder>
    tools/building_look.sh <pack> <run folder>                                     # edges, site, gun, collapse, selection, army colours

The words are in `plugin/BuildPerf.cs`. Use 4K and high: at 1080p the processor is the limit and the frame time says nothing. A "now" window between every two ways (`NOWS=1`) takes the
match's own swing out.

**Not proven:** another card than these two, or the older one with this precision; a real late match with eight players (the eight bases stand in an otherwise quiet one); less graphics memory
than the buildings' pictures need; LODs over an enemy's building in fog.

Runs: `bperf-t1`, `bperf-m1`, `bperf-a1` (plugin `be08a4f0...`), `bperf-k1`, `bperf-l1`, `bperf-c1` (`0f66b24e...`), `bperf-l2`, `bperf-k2` (`a173886f...`), `bperf-k3` (`ee693a72...`),
`bperf-c2` (`01b9f667...`, commit `214dbaf`: the plugin as it went to `main`). In `bperf-c2` the pictures `2-lodswap` show a garbled headquarters: the baked mesh has a layout of its own and was
given to `Lod.Swap`, which keeps the old pictures. A mistake of the test, not of the model; game build 27447005.
