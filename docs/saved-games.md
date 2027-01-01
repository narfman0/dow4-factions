# Saved games with factions in them

Since 2026-12-30 (`plugin/Saves.cs`), for skirmish battles of one player.

## What was wrong

The lobby gives a pack a faction value of its own. `Lobby.SetupBattle` turns it into the base faction before the battle exists, and the game writes that
setup into the save. After loading, every slot therefore counted as a stock one. Seen with `[Test] SavedPacks=false` (run `save-dke-3old`: Dark Eldar for the
player, Tau and Sisters as computer players, so one pack on each base faction):

| | after loading, before the repair | now |
|---|---|---|
| models | the base faction's: a Dark Eldar base stood there as Orks | the pack's |
| HUD | in the base faction's colours | the pack's |
| build menu | all 11 buildings of the pack gone | same list as before the save |
| abilities | gone from every unit | same list as before the save |
| production | the pack's cards ordered base units (`unit_ork_shootaboy`) | pack units |
| computer player | saves its money: Tau 18 buildings at the save, 16 later, 3160 requisition unspent | goes on: Tau 18 to 30 buildings, Sisters 2 to 8 units |
| resource | the base faction's rule | the pack's rule, buildings counted again |
| list of saved games | base faction's emblem, commanders' pictures empty | the pack's emblem and commanders |
| "restart" in the game's menu | not tried on the old state | packs stay |

Names and unit cards were right before too: they go by the id, not by the slot.

## How it works now

- The save does hold the pack's commander (`unit_dke_archon`), and only a pack's slot can have one. `Saves.PackOf` reads the pack from it, for every slot of a
  loaded battle. Nothing is added to the file, so **saves made before the repair load with their factions too**.
- "Restart" uses the setup object of the running battle again; `Saves.Made` remembers it.
- No message comes for buildings that stand already. `Resource.Recount` counts them at the first tick of a loaded battle; otherwise rules that pay per building
  paid nothing for the old ones.
- The list of saved games: `SaveGameViewModel.InitBattleData` (emblem) and the setter of `SelectedSaveGame` (commanders). `AddSaves` is asynchronous, a postfix
  on it sees an empty list.
- A pack that is not installed: the slot stays a stock one and the log says whom it did not know.

## Test

`tools/save_test.sh` (its header says how) and `tools/save_compare.py <run dir>`. Test orders `save`, `keep`, `load`, `restart`, `slots`; `[Test] LoadSave`,
`[Test] SavedPacks`.

| run | what | plugin |
|---|---|---|
| `save-dke-2`, `save-gua-2`, `save-sob-2` | one save per base faction for the player (Ork, Mechanicus, Space Marines), five other packs as computer players; loaded in the same battle, about 5 min of game time played on | `23632257` |
| `save-dke-4` | the same with an upgrade and its ability bought and used after loading, then "restart" | `c86c4c25` |
| `save-load-1` | game started afresh: these three saves and one made at 13:37 by the plugin before the repair, one after the other, then "restart" | `c86c4c25` |
| `save-gua-5` | Imperial Guard, Dark Eldar and Eldar on the commit before its last rebase (no conflict): save, load, play on, "restart" | `05ff20ad` |
| `save-list-4`, `save-list-4old` | the list of saved games with and without the repair | `c10b9115` |

In all of them slot 1 could do exactly the same after loading as before (39 to 56 lines of buildings, units, research and abilities), and no slot owned
anything of its base faction.

## Not proven, not done

- Transports with a squad aboard: seen to work, see `transports-plan.md`, step 2. Transports are held back for 0.7.0.
- **An id that a pack no longer has makes older saves unreadable** ("Save Corrupted", quit game): the game looks up every unit and ability it saved. Found on
  2026-12-31 with the Tyranids, who had dropped `unit_tyr_gargoyle` and `abi_tyr_shrill_cry`. Retire a unit with `"dropUnits"` and keep its entry under `units`, and its
  abilities on it: known, sold nowhere. Saves of 0.6.0 with and without Gargoyles then load and play on (runs `rel070f-loads-a`, `-b`; before: `rel070-load`).
  The same for a unit that a download leaves out: the Norn Emissary, [passes/tyr.md](passes/tyr.md#the-norn-emissary-for-080-task-88).
- A save whose pack is not installed, or whose commander a newer version of the pack no longer has: written, never run.
- Recordings: a replay still needs `[Test] Slots` (`multiplayer.md`). Online battles are left as they were.
- The resource's running sums are not saved: at most a second of income is lost, and the totals in the log start at 0.

Seen on the way, all of it without a load too: a listening post of the Ork packs showed the Orks' model for a moment, and the hint "Build a Hall of
Blood" came although one stood: both repaired, [small-faults.md](small-faults.md). Still so: the game's own list of saved games stays closed when a save of a campaign lies there
that is not installed (`InitCampaignWorldMapData`, with `SavedPacks=false` as well).
