# Weapon upgrades that put another model into a squad

Written 2026-12-29. Marks: **[game]** seen in a match, **[data]** read in the game's data, **[code]** read in the game's code.

## The fault

A squad of a pack could not buy some weapon upgrades: the button was greyed out, for players and computer players. Seen on Dark Eldar
Kabalite Warriors, Tyranid Termagants and Hormagaunts, while stock Ork Boyz could buy theirs at the same moment **[game]**.

Such an upgrade takes one model out of the squad and puts another one in (`ReplaceModelInUnitActionConfigData`), or swaps all models of
a kind (`ReplaceModelsInUnitActionConfigData`). It names the model it puts in and, mostly, a list of the models it may take out. The
game compares ids (`IsReplaceable`) and offers the upgrade only when somebody in the squad is on the list
(`AvailableIfAnyEffectCanExecute`) **[data, code]**. Where a pack has numbers of its own for a unit (`units.json` `units` or `stats`), its
squad is made of copies with ids like `md_dke_shootaboy_shoota_default`. The list still said `ork_shootaboy_shoota`.

Reach, from the data: on Ork rules the big shoota and the burna; on Space Marine rules the grenade launcher, both rifle swaps and the leader's
weapons of the Intercessors, the leader's weapons of both Assault Intercessor squads and of the Eliminators. A unit without own
numbers was never affected. The upgrades of the Mechanicus rules have empty lists ("any model").

## What the plugin does now (`plugin/Wargear.cs`)

When a pack is prepared, between the rewrite of the copies and their registration:

- Every list names the pack's own copies: those the squads start with and those other upgrades put in. The game's model stays on it only
  where a squad of the pack really is made of it.
- The model put in is a copy too, `md_<pack>_wg_<name>`, with the health, speed, damage and other numbers of the squad it joins. Before, the
  upgrades with an empty list (Thumpgun, both Kombi weapons of the Meganobz, both heavy weapons of the Terminators, the Mechanicus ones) did
  work, but put in a model with the donor's numbers. **They change with this**: a Dark Eldar Incubus with the Kombi weapon now has 0.9
  times the health and 1.15 times the damage, like the rest of his squad.
- A weapon that an ability names by id is not copied, else the ability finds none. That is the plasma pistol of the Space Marine leaders
  (`..._plasma_overcharge`): it keeps the donor's damage.
- After registration the lists are read back from the simulation. `factions.log`: `wargear dke: after registration 5 model swaps in 5
  upgrades, 0 upgrades look for a game's model where the squad has a copy`. With `Census` the same goes to `debug/wargear_<pack>.tsv`.

`tools/pack_check.py` reads that file (section 8) and lists every upgrade that still looks for a game's model, or puts one in.
`tools/selftest.py` checks the check with a good and a bad file. `[Test] StockWargear=true` leaves the upgrades as they were.

## Test

`tools/wargear_test.sh <pack> <out dir> <unit>:<upgrade>,... ...`: a human slot, each squad is spawned and buys its upgrades by order, then
fights. The order script has a new line `members <unit> [picture]`: each model of the squad in the simulation, what is drawn for it, and
the squad's weapons.

Matches of 2026-12-29/30, folders in `out/runs/` **[game]**:

| Run | Plugin | What was bought by order |
|---|---|---|
| `wg-12-dke` | `96e09539` (the pushed state) | Dark Eldar: big shoota (Kabalite Warriors), burna (Wyches) |
| `wg-11-inq` | `3334896d` | Inquisition: grenade launcher and power weapon (Grey Knights), leader's hammer and plasma pistol (Death Cult), heavy flamer (Terminators) |
| `wg-07-sob` | `1887c57d` | Sisters: rifle swap, grenade launcher and leader's plasma pistol (Battle Sisters), leaders' weapons of Repentia, Seraphim and Retributors; the plasma pistol's overcharge fired |
| `wg-04-tyr` | `76abd7f3` | Tyranids: big shoota (Termagants), burna (Hormagaunts) |
| `wg-06-spm` | `76abd7f3` | stock Space Marines, for comparison: leader's weapon bought; the change to the other one refused |
| `wg-13-sob-ai`, `wg-14-dke-ai` | `3334896d`, `96e09539` | computer players: both won, no plugin fault, both fielded such models by themselves |

The builds, oldest first, by their sources: `76abd7f3` to `1887c57d` is only the rebase onto "Donor words 1" (names, cards, HUD, tooltip tour);
`3334896d` adds the fix for swapped-out models described below; `96e09539` is the rebase onto 0.5.0. The code that makes the lists and the
model copies is the same in all four. The Tyranids were not run again after `76abd7f3`, so not with that fix either.

In every pack run the new member was the pack's copy with the squad's health, drawn as a pack model, and the new weapon was in the squad's list.
`pack_check.py` on the Tyranid and Sisters runs: 0 upgrades naming stock models. Dark Eldar were refused before the change (`syb-a2-dke`).

The pictures of `wg-07-sob` showed a second fault: the model that was taken out fell over dead beside the squad, because the plugin took its
disappearance for a death. `Wargear.OnReplace` marks it now; no body in `wg-11-inq` and `wg-12-dke`.

Not proven: the overcharge of the Assault Intercessors' leader did not fire in `wg-11-inq` (its target had probably been cut down already; not
followed up). The other packs were not run; they use the same code. `StockWargear` was not run.

## Not changed, worth knowing

- **The new model looks like the rest of the squad.** The packs map `ork_shootaboy*` to one model, so the Kabalite with the heavy weapon
  is drawn as a Kabalite with a rifle; the weapon exists in the simulation only. Where a pack maps a model of its own it is
  shown: the Grey Knight Terminator with the heavy flamer (`squad_terminator_stormbolter_default_1.png` of `wg-11-inq`). More such models are art work per pack.
- A leader's weapon cannot be exchanged for the other one once it is installed ("Upgrade was not allowed to start"). Stock Space Marines
  are refused in the same way **[game]** (`wg-06-spm`). Found 2026-12-30: that was the test, not the game. The order script always sent the
  order for an empty place; the game's own button sends `Game.ReplaceUpgrade` for a place that is taken **[code]**. The script does so now,
  and commanders change their weapon with it **[game]** (`abicons-02`). The leaders' weapons were not tried again.
- Upgrades that **add** a model (`upg_ork_boy_nob`, more Deffkoptas, more Squighogs, the Marshal's escort) still add the game's one, with the
  donor's numbers. They always worked, so this was left alone.
