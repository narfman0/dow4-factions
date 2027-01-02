# Genestealer Cults: the computer player

Genestealer Cults: a rising. Acolytes first, Purestrains and Metamorphs out of hiding, then hammers, trucks and walkers.

Ork rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-genestealer-cults/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | as the Ork computer player | 2 Acolyte Hybrids, 1 Neophyte Hybrids; 3 Acolyte Hybrids |
| early | as the Ork computer player | 2 Acolyte Hybrids, 1 Neophyte Hybrids; 3 Acolyte Hybrids; 2 Neophyte Hybrids |
| early mid game | as the Ork computer player | 2 Purestrain Genestealers; 2 Hybrid Metamorphs; 2 Aberrants; 2 Acolyte Hybrids, 1 Neophyte Hybrids; 2 Atalan Jackals |
| mid game | as the Ork computer player | 2 Aberrants; 2 Purestrain Genestealers; 2 Hybrid Metamorphs; 2 Atalan Jackals; 2 Neophyte Mining Lasers, 1 Neophyte Hybrids; 2 Achilles Ridgerunners; 2 Acolyte Hybrids, 1 Neophyte Hybrids; 1 Clamavus, 1 Neophyte Hybrids; 2 Neophyte Hybrids; 2 Charge Carriers |
| from the late mid game | as the Ork computer player | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **uprising**: 2 Purestrain Genestealers; 2 Aberrants; 2 Hybrid Metamorphs; 1 Mining Sentinel, 1 Acolyte Hybrids
  - squad upgrades first: Unseen Approach, More Aberrants, More Purestrains, More Metamorphs
  - research first: Killing Instinct, Favoured Workers, Reinforced Worksuits, Double Shifts
  - stratagems, the first ones first: Hijacked Ore Barge, Day of Ascension, Martyrs' Rush
- **motorpool**: 1 Mining Sentinel, 1 Acolyte Hybrids; 2 Achilles Ridgerunners; 1 Goliath Truck, 1 Neophyte Hybrids; 1 Goliath Rockgrinder; 2 Aberrants
  - squad upgrades first: Unseen Approach, More Ridgerunners, Mining Lasers, Loader Claws
  - research first: Killing Instinct, Industrial Plating, Favoured Workers, Travelling Mechanics
  - stratagems, the first ones first: Day of Ascension, Hijacked Ore Barge, Martyrs' Rush
- **deepmine**: 2 Aberrants; 2 Neophyte Mining Lasers, 1 Neophyte Hybrids; 1 Mining Sentinel, 1 Acolyte Hybrids; 1 Goliath Truck, 1 Neophyte Hybrids; 2 Purestrain Genestealers
  - squad upgrades first: Unseen Approach, More Aberrants, More Lasers, Mining Lasers
  - research first: Favoured Workers, Killing Instinct, Double Shifts, Smuggled Ammunition
  - stratagems, the first ones first: Hijacked Ore Barge, Martyrs' Rush, Day of Ascension

## Before: with the donor's build order

1 computer players, 25 minutes of play.

Made: Acolyte Hybrids 27, Charge Carriers 12, Neophyte Hybrids 10, Purestrain Genestealers 5, Achilles Ridgerunners 4, Neophyte Mining Lasers 3, Mining Sentinel 3, Atalan Jackals 2, Patriarch 2, Goliath Truck 1, Hybrid Metamorphs 1, Aberrants 1, Biophagus 1.

Never: Goliath Rockgrinder, Clamavus.

## In matches with its own build order

6 computer players, 127 minutes of play, most of them with earlier versions of the table.

Made: Charge Carriers 84, Acolyte Hybrids 71, Neophyte Hybrids 42, Hybrid Metamorphs 20, Achilles Ridgerunners 15, Aberrants 14, Goliath Truck 10, Atalan Jackals 9, Purestrain Genestealers 7, Patriarch 5, Biophagus 5, Mining Sentinel 5, Neophyte Mining Lasers 5, Goliath Rockgrinder 1.

Never: Charge Carriers, Clamavus.

Abilities of its own it used: Battle Serum 11, Fresh Converts 442, From Below 151. Not seen: Mass Hypnosis.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **53 %** ±1 | 45 | 41 | 56 | 56 | 66 | 64 | 58 | 65 | 24 |
| medium | before | **41 %** ±1 | 43 | 40 | 42 | 36 | 45 | 53 | 43 | 58 | 11 |
| hard | its own | **49 %** ±1 | 44 | 38 | 42 | 57 | 63 | 56 | 61 | 63 | 15 |
| hard | before | **38 %** ±1 | 46 | 35 | 29 | 40 | 42 | 46 | 47 | 55 | 6 |
| insane | its own | **53 %** ±1 | 47 | 42 | 51 | 63 | 59 | 56 | 64 | 65 | 26 |
| insane | before | **39 %** ±1 | 44 | 32 | 36 | 38 | 44 | 43 | 49 | 52 | 12 |
