# DoW-study review

What we took from [DoW-study](https://github.com/NewbornAI/DoW-study) (MIT, by NewbornAI), where it went, and how sure
we are of it. Reviewed 2026-12-25 against the same game build (Patch 2, Steam build 27447005).

DoW-study is notes from reading the game's code: combat math, skirmish AI, economy, pathfinding, performance. Its README
says most findings were not tested in the game and that AI tools wrote much of it. Every claim below was checked
against our own Cpp2IL dump or a game run, or it is marked as their claim. Their memory addresses are not copied; they
change with every patch.

Status words: **game** = seen in one of our runs; **dump** = checked in our Cpp2IL dump or the game's data; **theirs**
= their claim only.

## Where things went

| Topic | Reference |
|---|---|
| Combat math, override keys, faction mechanics, AI facts | [game-mechanics.md](game-mechanics.md) |
| Unit stat keys in `units.json` | README "Unit numbers"; [requests.md](requests.md) |
| Map economy, Dominion setting, tick timing | dow4-modding skill (guide `scenario-data`, `engine-facts`); dow4-custom-maps `CHANGELOG.md` (unreleased) |
| Tyranid direction (Synapse, Biomass inputs, reclamation pool) | dow4-tyranids `notes/roadmap.md`, `notes/faction-gaps.md` |
| Method addresses, launch flags | dow4-modding skill (guide `tooling-pitfalls`) |

## Taken

### Maps and economy (dow4-custom-maps)

- **`buff_6p_collection` is on the Labyrinth source only** and cuts income (requisition -50 %, power -67 % per slot).
  Our notes said "all 6-player maps"; corrected. Status: dump.
- **Income tax** is per slot, in brackets on resource-point income per minute (requisition free to 300, then
  -10 % / -33 % / -66 % above 500 / 800; power free to 90, then -10 / -30 / -50 %). Only slots with `PayResourceTaxes`
  pay (all shipped skirmish slots). Rule of thumb in `tools/propose.py`: 1.5-2.5 requisition points per player, about
  2 near each new base; our shipped maps are inside the vanilla range. Status: dump; percentages theirs (agrees with the
  community wiki).
- **`DominionMaxIncomeModifier`** is the Necron scarab coverage at which Dominion income stops rising, divided by team
  size. Recipes now scale it for larger teams (`"dominionMaxIncomeModifier": "scale"`, all eight shipped maps). Status:
  dump; the effect on Necron income is not measured in a game.
- **Tick timing** in AutoPlay (`"tickStats": true`, `tools/ticks.py`). Measured: Labyrinth 8P median 8 ms, p95
  9.5 ms; OrkTest to the end of a match median 9.9 ms, p95 13.9 ms, against a 62.5 ms budget. Status: game.

### Skirmish AI

- **Space Marine AI sitting on two squads** is Medium behaviour. On VeryHard the same slot expanded, upgraded and made
  7 units in 7 min (dow4-mods `diag/run43`); removing the Labyrinth income cut on Medium did not help it (`run38`).
  Their explanation (SM phase targets and power income) did not hold. Status: game.
- **AI-vs-AI matches that finish:** one team VeryHard, the other VeryEasy (lobby `difficulty` per slot,
  `untilFinished`); OrkTest ended after 9.6 min of play. Status: game.
- **Own build orders** for packs: copy the donor's AI phase data per AI player with ids remapped, as ModKit
  `AiProfiles.cs` does. Not built. Status: dump.
- **AI build spots on added bases** come from base-template plots' legal-structure entries (ModKit
  `AiPlotOptions.cs`). Status: dump.

### Unit stats (plugin)

- **Combat keys** `armor`, `invuln`, `ap`, `melee`, `tag`, `concealed`, `aoc` and AI **rating** scaling: the values
  reach the live simulation (showcase `out/runs/b3`, Census read-back matched every value). Whether units then take the
  expected damage is not measured. Status: game. In main.
- **`damage` on blast and per-second damage**: scales (Invictor blast 750 -> 1125 in `b3`). Status: game. In main.
- **Projectile damage and unit `cost` / `time`**: fixed on branch `engine` (`acb2e05`, `1b46ff6`), **not merged and
  not run in the game**. The weapon's link to its projectile is the object field `WeaponSharedData.Projectile`
  (`AdaptiveProjectile`, `AttachedCombiWeaponSharedData`); the id strings are only written into the simulation data by
  `Register()`, so the b3 log read them too early. Unit price and build time live in the build options
  (`UnitBuildOptionSimulationData._buildCost` / `_buildTime`, reserve and restoration options). The test to run before
  merging is in `requests.md`, batch 4 on branch `engine`.
- **Splash damage has no falloff**, so doubling a squad and halving its health makes it weaker against blast weapons.
  Added to the pack stat rules. Status: theirs (method found in dump).

### Tooling

- Their `il2cpp-dump` gives every method's address and builds on the BepInEx pack's already-patched `LibCpp2IL.dll`;
  it names about a quarter of the calls our ISIL leaves unnamed. Not added to our tools; how to build it is in the
  skill. Ghidra not installed.

## Not taken

- **Retreat fix** (their `mod-designs/retreat.md`): an untested prototype that changes the simulation, keeps state
  outside saves and replays, and does not touch our hooks.
- **Better skirmish AI** (their `mod-designs/ai.md`): ideas only, and better AI play is not our goal.
- **Performance mod**: it patches `GameConfiguration.get_MainGameConfig`, a constantly called getter, the pattern that
  crashed the game for us before.
- **Launch flags**: the game reads them only when the `CommandLineArguments` feature flag is on, probably never in the
  shipped game.

## Found on the way

- **Lobby starts crash with the Tyranid plugin installed.** Vanilla Labyrinth 6P from the lobby died while loading with
  `DoW4Tyranids` installed (dow4-mods `diag/run42`, `run45`) and started fine without it (`run44`). Lobby starts of
  OrkTest with the plugin worked (`run38`, `run43`). Our earlier lobby runs (`run32`-`run35`, 12-17) predate both
  Patch 2 and the plugin's install. Direct starts are not affected (`run39`). Cause not looked into. Recorded in
  dow4-tyranids `notes/roadmap.md`.

## Open

- Merge branch `engine` batch 4 after its showcase test.
- The Tyranid plugin's own `Units.cs` has the same gaps (projectile damage, AI rating, price and build time).
- Tyranid lobby-start crash.
- Effect of the Dominion setting on Necron income on 8-player maps.
