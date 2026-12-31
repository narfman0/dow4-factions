# The computer player's build orders

Each of the fifteen factions plays its own build order instead of the one of the stock faction it rides on: what it builds and upgrades in
which phase, which squads it buys, how many it wants, and one of three late armies drawn at the start of the match. The game's own four
factions are untouched, and so are prices, income and what the difficulty levels do.

## Overview

One page per faction, with its build order, what its computer player did before and does now, and its strength by minute. "Units" = kinds of squad out of those its lists
name, seen bought in matches. "Abilities" = the faction's own ones, seen used in matches with the new build order. "Wins" = share of fights won in the simulator
against the armies of the game's own four factions at the same level and minute, with the old build order (the donor's) and with its own.

| Faction | Units of its lists it makes: before / now | Own abilities used | Wins, medium: before / now | Wins, hard: before / now | Wins, insane: before / now |
|---|---|---|---|---|---|
| [Chaos Space Marines](csm.md) | 12 / 13 of 13 | 12 of 12 | 36 / **49 %** | 41 / **47 %** | 48 / **54 %** |
| [Adeptus Custodes](cus.md) | 12 / 13 of 13 | 10 of 11 | 37 / **48 %** | 33 / **47 %** | 42 / **55 %** |
| [Chaos Daemons](dae.md) | 13 / 13 of 13 | 8 of 9 | 59 / **58 %** | 52 / **51 %** | 47 / **49 %** |
| [Dark Eldar](dke.md) | 12 / 13 of 13 | 7 of 8 | 49 / **49 %** | 40 / **47 %** | 38 / **52 %** |
| [Death Guard](dgu.md) | 12 / 13 of 13 | 8 of 9 | 42 / **51 %** | 47 / **55 %** | 53 / **54 %** |
| [Eldar](eld.md) | 12 / 13 of 13 | 9 of 9 | 37 / **57 %** | 38 / **54 %** | 47 / **55 %** |
| [Emperor's Children](emc.md) | 12 / 13 of 13 | 10 of 10 | 37 / **56 %** | 40 / **53 %** | 46 / **59 %** |
| [Imperial Guard](gua.md) | 14 / 13 of 14 | 14 of 15 | 30 / **50 %** | 39 / **46 %** | 44 / **48 %** |
| [Inquisition](inq.md) | 12 / 13 of 13 | 11 of 11 | 49 / **55 %** | 36 / **43 %** | 44 / **47 %** |
| [Sisters of Battle](sob.md) | 12 / 13 of 13 | 10 of 11 | 48 / **53 %** | 45 / **47 %** | 47 / **52 %** |
| [Tau Empire](tau.md) | 10 / 10 of 10 | 8 of 8 | 31 / **51 %** | 35 / **40 %** | 39 / **41 %** |
| [Thousand Sons](tso.md) | 12 / 13 of 13 | 12 of 12 | 40 / **53 %** | 39 / **44 %** | 49 / **56 %** |
| [Tyranids](tyr.md) (pre-0.7.0 roster) | 13 / 13 of 13 | 7 of 7 | 48 / **52 %** | 44 / **46 %** | 48 / **52 %** |
| [Leagues of Votann](vot.md) | 12 / 13 of 13 | 12 of 13 | 41 / **57 %** | 39 / **56 %** | 49 / **54 %** |
| [World Eaters](wea.md) | 12 / 13 of 13 | 11 of 11 | 30 / **52 %** | 37 / **42 %** | 44 / **53 %** |

The goal was 40 to 60 % at the same level, and no worse than before. All fifteen are inside, 40 to 59 %, with an error of about 3 from which armies were drawn;
Tau are at the lower edge. Daemons lose one point on medium and hard, which is chance.
For comparison, the game's own factions against each other on hard: Space Marines 39 %, Orks 40 %, Mechanicus 29 %, Necrons 92 %.
Single minutes are further apart (20 to 80 %): the ten on Space Marine rules are strong early and fall behind after minute 15.

## What is proven, and how

- **Built and used in matches** (18 matches of 31 December without a window, six computer players of packs in twelve of them, 0 plugin faults): every faction buys
  every squad of its lists, except the Guard's Scout Sentinel, which only the old build order was seen buying. In most of these matches everybody was given money
  (500 to 900 requisition every half minute), because a match without gifts ends before a faction has bought 13 kinds of squad. The primarchs, Supreme Grand
  Master, Phoenix Lord and Archangel were bought too, the Archangel and the Supreme Grand Master also without gifts.
  The tables were still tuned between these matches; every faction has run at least once with its final one.
- **Abilities**: the numbers above. Seven are missing there (*Flare Shield*, *Veil of Fate*, *Warp Step* of the Death Guard, *Dulled Nerves*, *Target Spotted*, *Missile Salvo* of the
  Sisters, *Field Repair*); the same computer players used each of them in earlier matches, some only once. They sit on units that are rarely bought or come from
  an upgrade. The computer player uses abilities by itself from medium up, as in the stock game.
- Seven firing abilities of long range squads (*Steady Aim* and its like) waited for an enemy within 52 m. They now have the setting that cured this for the Dark Reapers
  (`"auto": "allied_target_buff"`). Seen in the logs, earlier matches against these: *Braced Fire* of the Tau 5 and 81 uses, *Storm Assault* of the Guard 7 and 102,
  *Adrastus Salvo* 5 and 17, *Steady Aim* 12 and 4 (three such squads bought each time). More squads and longer matches are part of that.
- **A recorded battle plays back the same**: Dark Eldar, Tau and Chaos with their build orders, 9,601 ticks (10 minutes), all checksums equal.
- **Easier levels stay easier**: against the hard level's stock armies every faction wins less the easier its level is, 3 to 17 % on very easy, 37 to 56 % on hard, 48 to 64 % on insane.
- **Strength is from the simulator only**, not from matches. How well its economy fits the logs is in the
  [dow4-balance README](https://github.com/narfman0/dow4-balance#computer-players-build-orders).

**What the simulator cannot judge:** the map, points gained or lost because a build order is braver, retreats, turrets, commanders, abilities on order, squad
upgrades. Votann, Tau and Death Guard build more turrets than others; that costs them army here and brings them nothing.

**Not solved:**

- Research and stratagems are still chosen by the game's own rules (it takes what its buildings offer), not by the army that was drawn.
- On "insane" some computer players end up with hardly any income on Scarred Land while they hold the most points: one Chaos slot and one stock Mechanicus slot
  in two matches. It happens to a stock faction too, so it is not the build order. The cause is not known.
- Loading squads into transports is a task of its own.


## What the game gives us

A build order in Dawn of War IV is seven phases (opening, early, early mid, mid, late mid, late, end). A phase says how many squads the
computer player wants at least and at best, which income it aims for, which production buildings, building upgrades and turrets it wants, and
names army lists with a weight each. An army list is a handful of squads ("2 Cultists, 1 Marines"). The computer player draws a list, buys it to the end, draws the
next one. It moves to a later phase when its income and its army fit that one better.

The plugin makes a copy of the donor's seven phases for the pack and writes what `pack/ai.json` names into that copy
([`plugin/AiPlan.cs`](../../plugin/AiPlan.cs); how the copy works: [ai-ids.md](../ai-ids.md)). What the file does not name stays the donor's.

Two things that cost time to find:

- The game's lists of army lists are structs of 16 bytes with a text in them. The interop layer hands them out as boxed copies, so whatever is
  added to such a list is lost and the game sees empty lists. `AiPlan.Make` writes the array itself and reads it back.
- The late army must not come from the computer player's own random numbers, else every later draw shifts. It comes from the battle's seed and the slot number, so
  all machines of an online match and a replay agree.

## `pack/ai.json`

```json
{
  "_comment": "World Eaters: attack all the time, hardly a turret.",
  "lists": {
    "jakhals": {"tier": 0, "units": {"unit_spm_infiltrat_boltcarbine_default": 2}},
    "butchery": {"tier": 0, "units": {"unit_spm_asintercessor_chainswd_default": 1, "unit_spm_infiltrat_boltcarbine_default": [1, 2]}},
    "dreadnought": {"tier": 2, "units": {"unit_spm_dreadnoughtrdm_onsgatling_default": 1}}
  },
  "phases": [{"jakhals": 1}, {"butchery": 1}, {"butchery": 1}, {"butchery": 1}, {"butchery": 1}, {"butchery": 1}, {"butchery": 1}],
  "lateFrom": 4,
  "late": {"engines": {"dreadnought": 1.5}, "riders": {"jakhals": 1}}
}
```

| Key | What it is |
|---|---|
| `lists` | army lists by name: `tier` 0 to 2 (the game never draws the same tier twice in a row if it can help it), `units` = id and how many, or `[how many, order]`: the lowest order number is bought first. Ids are the donor's or the pack's own (`unit_gua_commissar`) |
| `phases` | seven entries: which lists in this phase, with their weight |
| `late`, `lateFrom` | up to three late armies: weights that replace those of the phase, from this phase on (0 = the opening). One is drawn per computer player and match |
| `army`, `strength` | seven pairs: squads (and strength, the game's own figure) it wants at least and at best |
| `income` | seven pairs: requisition and power a minute it needs before the phase fits |
| `build`, `buildingUpgrades` | seven lists of production buildings and of building upgrades; `null` = the donor's |
| `forts` | turrets: the donor's building id, and how many in each of the seven phases |
| `wargear` | more squad upgrades it may buy, with their order |
| `commander` | the phase from which it buys its commander |
| `attack` | the phase from which it attacks bases |
| `defend` | how much it cares for its base, its points and its front line: three numbers |

A mistake in the file (unknown key, list that does not exist, wrong number of phases) is named in `factions.log`, and the faction plays the donor's build order. An id the
pack does not have is named there too and left out.

## Seeing what it does

- `[Test] AiWatchStock=true` with `Census` writes `ai buy:` for every purchase and `ai state:` twice a minute (money, income, upkeep, army) for every computer player.
- `tools/ai_log.py <run>` sums a match up, `--never` tells what a faction never bought or used, `--json` is for the simulator and for `tools/ai_pages.py`.
- `[Test] AiPlans=false` = the donor's build order for all, `AiDonorSlots=2,5` = for these slots only (old and new in one match), `AiLate=1` = this late army.
