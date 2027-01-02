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
| [Chaos Space Marines](csm.md) | 12 / 13 of 13 | 12 of 12 | 36 / **53 %** | 41 / **47 %** | 48 / **54 %** |
| [Adeptus Custodes](cus.md) | 12 / 13 of 13 | 10 of 11 | 37 / **49 %** | 33 / **51 %** | 42 / **58 %** |
| [Chaos Daemons](dae.md) | 13 / 13 of 13 | 8 of 9 | 59 / **58 %** | 52 / **52 %** | 47 / **49 %** |
| [Dark Eldar](dke.md) | 12 / 13 of 13 | 7 of 8 | 49 / **49 %** | 40 / **47 %** | 38 / **52 %** |
| [Death Guard](dgu.md) | 12 / 13 of 13 | 8 of 9 | 42 / **57 %** | 47 / **58 %** | 53 / **57 %** |
| [Eldar](eld.md) | 12 / 13 of 13 | 9 of 9 | 37 / **60 %** | 38 / **59 %** | 47 / **59 %** |
| [Emperor's Children](emc.md) | 12 / 13 of 13 | 10 of 10 | 37 / **55 %** | 40 / **51 %** | 46 / **61 %** |
| [Genestealer Cults](gsc.md) (2 January, not in a download yet) | 12 / 12 of 14 | 3 of 4 | 41 / **53 %** | 38 / **49 %** | 39 / **53 %** |
| [Imperial Guard](gua.md) | 14 / 14 of 14 | 15 of 15 | 30 / **52 %** | 39 / **48 %** | 44 / **48 %** |
| [Inquisition](inq.md) | 12 / 13 of 13 | 11 of 11 | 49 / **53 %** | 36 / **43 %** | 45 / **50 %** |
| [Sisters of Battle](sob.md) | 12 / 13 of 13 | 10 of 11 | 48 / **56 %** | 45 / **51 %** | 47 / **55 %** |
| [Tau Empire](tau.md) | 10 / 10 of 10 | 8 of 8 | 31 / **50 %** | 35 / **44 %** | 39 / **41 %** |
| [Thousand Sons](tso.md) | 12 / 13 of 13 | 12 of 12 | 40 / **56 %** | 39 / **42 %** | 49 / **58 %** |
| [Tyranids](tyr.md) | 11 / 12 of 12 | 7 of 7 | 46 / **52 %** | 36 / **45 %** | 48 / **52 %** |
| [Leagues of Votann](vot.md) | 12 / 13 of 13 | 12 of 13 | 41 / **58 %** | 39 / **56 %** | 49 / **54 %** |
| [World Eaters](wea.md) | 12 / 13 of 13 | 11 of 11 | 30 / **59 %** | 37 / **46 %** | 44 / **57 %** |

The goal was 40 to 60 % at the same level, and no worse than before. On average over the five minutes measured (3, 6, 10, 15, 20) the fifteen win 41 to 61 %,
with an error of about 3 from which armies were drawn; Emperor's Children are one point above on insane, Tau at the lower edge there, Daemons one point below
their old order on medium. For comparison, the game's own factions against each other on hard: Space Marines 39 %, Orks 40 %, Mechanicus 29 %, Necrons 92 %.

What the average hides:

- **Single minutes are further apart**: 93 of the 225 figures (faction, level, minute) lie outside 40 to 60 %, the lowest is 15, the highest 84. The strong time is minutes 3 to 10.
- **Late on insane ten factions do worse than with the old order**, minutes 15 and 20 together: Thousand Sons 40 (before 51), Sisters 36 (46), Inquisition 30 (39),
  Guard 57 (64), World Eaters 35 (41), Death Guard 46 (52), Tau 44 (49), Chaos Space Marines 38 (42), Eldar 40 (44), Votann 42 (46). Tuning the late armies brought most of
  them 1 to 4 points, more squads late brought nothing that stands out from chance. On medium and hard no faction is more than 3 points behind.
- **Mechanicus rules (Guard, Tau) are flattered**: in a match without gifts on hard their armies were worth 81 and 80 at minute 10 where the simulator has 110 and 101 (two
  slots each). By minute 20 Tau have caught up (178 against 172), Guard not (131 against 181). Their real share is lower than the table says, by how much is not measured.

## What is proven, and how

- **Built and used in matches** (31 matches of 31 December without a window, `out/runs/ai46-*`; 0 plugin faults, except in the first two matches with the new stratagem code (w4, w5: 10 caught errors each), which was then repaired): every faction buys every squad of its lists. The unit counts on the
  faction pages add up all of them, and most were played with earlier versions of the tables. The Tyranids count only the matches with their new roster (`ai46-w12`: two of them, all 11 kinds bought; `norn08-ai`, with gifts: the Norn Emissary, who is in no download yet, bought once). With the tables as they are now Chaos Space Marines, Thousand Sons, Inquisition and
  Custodes have had at most one or two matches, in which about a third of their kinds of squad was not bought. In 23 matches everybody was given money (500 to 900
  requisition every half minute), because a match without gifts ends before a faction has bought 13 kinds of squad. The primarchs, Supreme Grand Master, Phoenix Lord
  and Archangel were bought too, the Archangel and the Supreme Grand Master also without gifts.
- **Guard and Tau lost their headquarters in most of the matches with gifts** (Guard 8 of 8, Tau 7 of 9 slots). Two causes:
  - *A building held up everything else.* Mechanicus rules build with a builder, so a building is only a request until he stands at the site. The game's buying code
    lets the most urgent wish act, and that was the building, every round, for minutes, with thousands in the bank: a builder who has no safe way, or none
    left alive, is enough. The Guard once bought nothing for 3 minutes and never left the second phase. Now, after 15 seconds of waiting for a building that could be paid, every second
    round goes to the others (`plugin/AiPatience.cs`). The game's own Mechanicus have the same flaw and keep it. Same match, old and new: Tau had 8 squads at minute 11 and 1 at minute 12 before, 39 at both now; the Guard fell in both.
  - *Gifts help Mechanicus rules least.* A computer player buys one thing a round, five to ten a minute, however rich it is. Their squads are cheap and take
    several purchases each, and the phases also ask for noosphere, which builders have to put up. At minute 7 the game's own Mechanicus have an army worth 62 to 75 in
    such matches, Guard and Tau 60 to 95, everybody else 95 to 210. The phases of the two now ask for less noosphere (`noosphere` in their tables).
  - *Now*: they stand longer, and they still fall. In eleven matches with gifts after the repair (10 to 20 minutes, the tables changed between them) six of thirteen
    Guard slots and six of thirteen Tau slots lost their headquarters, at minute 10 to 20 (before: minute 8 to 24); of the other packs in the same matches none of
    twenty-two. In the last six, with the tables as they are, two of seven each. Without gifts, on hard: of six Guard slots one lost it within 20 minutes (at 18), of two Tau slots none; from minute 7 on all
    had a bigger army than the Space Marine computer player in the same match, except one Guard slot (worth 41 against 55 at minute 7, and behind again at minute 18, just before it fell).
- **What the drawn army decides**: its squad upgrades, the order of its research and the order of its stratagems (`wargear`, `research`, `stratagems` below), worked out
  from its lists by `tools/ai_late.py`. Seen in the log: research starts in the new order, and the stratagems are used and carried out: smoke over squads that fight
  side by side, a veterancy bonus for the toughest squad, a bomb squig on squads that stand close, the Orks' banner in a big fight. Before, a computer player used
  one bombardment or drop and nothing else. Whether these choices win more matches is not measured, the simulator knows neither research nor stratagems.
  On the two easy levels stratagems stay as in the game. *The choice is small*: Space Marine rules bring two stratagems, Mechanicus and Ork rules three. The others belong to
  commanders of the game's own factions, and no commander of a pack brings one. Not used: the Mechanicus' third (Guard: Baneblade Deployment), it places a building.
- **Abilities**: the numbers above. Six are missing there (*Flare Shield*, *Veil of Fate*, *Warp Step* of the Death Guard, *Dulled Nerves*, *Missile Salvo* of the
  Sisters, *Field Repair*); the same computer players used each of them in earlier matches, some only once. They sit on units that are rarely bought or come from
  an upgrade. The computer player uses abilities by itself from medium up, as in the stock game. The Guard's Scout Sentinel and its *Target Spotted* are both seen with the new order.
- Seven firing abilities of long range squads (*Steady Aim* and its like) waited for an enemy within 52 m. They now have the setting that cured this for the Dark Reapers
  (`"auto": "allied_target_buff"`). Seen in the logs, earlier matches against these: *Braced Fire* of the Tau 5 and 81 uses, *Storm Assault* of the Guard 7 and 102,
  *Adrastus Salvo* 5 and 17, *Steady Aim* 12 and 4 (three such squads bought each time). More squads and longer matches are part of that.
- **A recorded battle plays back the same**: two battles with the new choices in them. Dark Eldar, Tau and Chaos, 9,601 ticks (10 minutes) with 6 stratagems, 10 sorted research lists and 2 waits for
  a building in both launches (`ai46-det4`), and 5,761 ticks with 1, 7 and 1 on build f0b9b111 (`ai46-det5`).
- **Easier levels stay easier**: against the hard level's stock armies every faction wins less the easier its level is, 2 to 16 % on very easy, 40 to 56 % on hard, 48 to 67 % on insane.
- **Opening sizes** are the owner's: up to 4, 5, then 7 squads for the nine others on Space Marine rules, Custodes 3, 4, 5. (Eldar, Sisters and World Eaters had fewer at first.)
- **Strength is from the simulator only**, not from matches. How well its economy fits the logs is in the
  [dow4-balance README](https://github.com/narfman0/dow4-balance#computer-players-build-orders).

**What the simulator cannot judge:** the map, points gained or lost because a build order is braver, retreats, turrets, commanders, abilities on order, squad
upgrades, research, stratagems, builders who wait or die. Votann, Tau and Death Guard build more turrets than others; that costs them army here and brings them nothing.

**Not solved:**

- On "insane" some computer players end up with hardly any income on Scarred Land while they hold the most points: one Chaos slot and one stock Mechanicus slot
  in two matches. It happens to a stock faction too, so it is not the build order. The cause is not known.
- A computer player that has lost its headquarters and its builders asks for an upgrade of a requisition point it cannot have, round after round. Harmless, it is beaten by then.
- Transports: computer players load squads and let them out since 2027-01-01, for packs without an `ai.json` too
  ([result](../transports-plan.md#result-of-step-5-the-computer-player)). The simulator does not know what carrying is worth.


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
| `noosphere` | Mechanicus rules only: seven numbers, the noosphere level it needs before the phase fits |
| `wargear`, `research`, `stratagems` | per late army a list of ids (the donor's), the most important first: squad upgrades it buys before others (from `lateFrom` on), the order of research in every building (from the start), and stratagems: one further down is used only when enough is left for those above it that are ready. Written by `tools/ai_late.py <pack repository>`, to be run again after changing the lists; it needs dow4-balance beside this repository |
| `commander` | the phase from which it buys its commander |
| `attack` | the phase from which it attacks bases |
| `defend` | how much it cares for its base, its points and its front line: three numbers |

A mistake in the file (unknown key, list that does not exist, wrong number of phases) is named in `factions.log`, and the faction plays the donor's build order. An id the
pack does not have is named there too and left out.

## Seeing what it does

- `[Test] AiWatchStock=true` with `Census` writes `ai buy:` for every purchase and `ai state:` twice a minute (money, income, upkeep, army) for every computer player.
- `tools/ai_log.py <run>` sums a match up, `--never` tells what a faction never bought or used, `--json` is for the simulator and for `tools/ai_pages.py`.
- `[Test] AiPlans=false` = the donor's build order for all, `AiDonorSlots=2,5` = for these slots only (old and new in one match), `AiLate=1` = this late army,
  `AiPatience=0` = wait for a building for ever, as the game does, `AiLateChoices=false` = research and stratagems as the game chooses them.
- `ai waits:` in the log = a building that could be paid is being waited for, with where the builders are; `ai research:` (with `Census`) and `ai stratagem:` = what was chosen and why.
