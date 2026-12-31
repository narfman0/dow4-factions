# Three small faults: the donor's look, the hints, "The Playable is null"

Seen while testing saved games ([saved-games.md](saved-games.md)), none caused by loading. All three were the plugin's. Repaired on `main` after
0.6.0, no release yet.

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

## Test switches

`[Test] KeepLost=false` and `OwnHints=false` bring the old behaviour back. Orders for `PlayerOrders`: `hints x` (what stands, what is shown),
`hintclick rec_...`. With `DonorWatch=true` pictures come by themselves: `donor_*`, `back_*`, `collapse_*`; each new hint is `hint_*`.
