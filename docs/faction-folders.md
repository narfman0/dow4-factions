# Each faction in a folder of its own (task #106, for 0.8.0)

Up to 0.7.0 every faction zip wrote the same `BepInEx/plugins/DoW4Factions/DoW4Factions.dll`, so an older zip unpacked last took the plugin of all factions back to
its version. Now every zip has a folder of its own, `BepInEx/plugins/DoW4Eldar/` for example, with a copy of the plugin and `packs/eld/`. No two zips share a file.
BepInEx runs the copy with the highest version only, and that one loads the packs of all folders. On `main` since 2027-01-01, for players from 0.8.0 on.

## Rules

- Which folders count, and what happens when a pack is there twice: `plugin/PackFolders.cs`, tried without the game by `tools/pack_folders_check.sh` (16 cases). Twice: the
  higher version in `needs-plugin.txt`, then the one beside the running plugin, then the first folder by name. The log names the one left out. Nothing is deleted.
- The packs are loaded in the order of their ids, whatever the folders are called, so two players with different folders get the same order.
- Everything the plugin writes, and the test files it reads, is in `BepInEx/plugins/DoW4Factions/`, whichever copy runs (`debug/factions.log`, `online/`).
- A player's own models, pictures, sounds and HUD parts (`override` folders) in `DoW4Factions/packs/<id>/` stay in use when the pack itself now lies in a faction folder without
  such files. That also keeps the separate Angron zip of the World Eaters working. Not for the Tyranids: their whole art is such a folder.
- Unchanged: the plugin alone, and the Nexus set (`package_pack.py --split`), which has no plugin in it. Those packs stay in `DoW4Factions/packs/`, because a plugin up
  to 0.7.0 looks nowhere else and could not even say that it is too old. `package_pack.py --all` and the zip for a test evening hold one folder too.
- `main` keeps the last release's number until the release, so a faction folder that lies around can run in place of a build under test. `boxmatch.sh`, `determinism.sh`,
  `online_lobby.sh` and `release_test.sh` clear the sandbox of them, `testrun.sh` refuses beside them, `playtest.sh` puts them aside and brings them back with `undo.sh`.

## Tested with the zips themselves, 2027-01-01

The zips are made by `tools/package_pack.py` from the plugin of commit `20c94ce` and the packs' `main`, with throwaway version numbers: 0.7.9 (DLL `20e3ee38`) and 0.7.8 (`9decf3d2`).
The 0.7.0 zips are the published ones (DLL `72be1f9e`). Every run starts without any faction plugin; what was unpacked in which order is in the run's `zips.txt`.

| Case | Run | What the logs say |
|---|---|---|
| Two versions of the DLL, newer folder last by name | `sz-step1-zzz` | `Skipping [DoW4 Factions 0.7.0] because a newer version exists (DoW4 Factions 0.7.9)`, `Loading [DoW4 Factions 0.7.9]` |
| The same, newer folder first by name | `sz-step1-aaa` | the same two lines |
| One faction zip alone (Eldar 0.7.9) | `sz-alone` | `running from DoW4Eldar`, `packs: 1`, `faction list: 5 entries` (picture: Eldar below the four stock ones), `battle slot 1: ... PACK eld`; 15 minutes of game time played without a fault, the match was not decided by then |
| Three versions: Sisters 0.7.0, Tau 0.7.8, Dark Eldar 0.7.9, in this order | `sz-order1` | 0.7.0 and 0.7.8 skipped, `running from DoW4DarkEldar`, `packs: 3`, slots 1 to 3 `PACK dke`, `tau`, `sob`; all three built and fought, match won |
| The same zips in the opposite order | `sz-order2` | the same lines, match won |
| All 16 zips of 0.7.0 and the Angron zip, then all 15 new ones over them | `sz-over070` | 15 times `found twice: DoW4.../packs/... (0.7.9) is used, DoW4Factions/packs/... (0.7.0) is left out`, `packs: 15`, `faction list: 19 entries` (4 stock + 15), `wea: override angron: DoW4Factions\packs\wea\models\override\angron.tyrm`; six packs in a match, won |
| A save made with the 0.7.0 zips (Death Guard, two squads in a Rhino), new zips over 0.7.0 | `sz-load070` | `saved game: slot 1 plays Death Guard, by its commander unit_dgu_lord`; the Rhino let both squads out, played on |
| The old layout (our test scripts, the play version) | `sz-oldlayout` | `running from DoW4Factions`, Eldar on slot 3, match won (DLL `da13405a`, the commit itself with its number 0.7.0) |

**With the zips of 0.8.0 themselves** (DLL `d63d6dd7`, 2027-01-01): Death Guard alone (`rel080-alone`) and Tyranids alone (`rel080-norn`) on a BepInEx without any faction; six factions each in `rel080-m1`, `m2`, `m3`; all 16
zips of 0.7.0 with one new zip over them (`rel080-mix`: 0.7.0 skipped, `packs: 15`, `dgu` found twice, the new one used) and with all 15 new ones (`rel080-up`: 15 times found twice, `packs: 15`), where a save of 0.6.0, one of
0.7.0 and two of 0.8.0 were loaded and played on.

Not tested: Windows; a mod manager that puts the folders elsewhere; a hand on the mouse; online. `playtest.sh`'s
`install.sh` and `undo.sh`, `testrun.sh` and `host_restore.sh` were tried on made-up folders only, not on the owner's PC.
