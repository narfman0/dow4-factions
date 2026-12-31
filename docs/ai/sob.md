# Sisters of Battle: the computer player

Sisters of Battle: a steady advance with fire. Battle Sisters, Flamer Sisters, Repentia.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-sisters/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 3 | 1 Dominion Squad; 1 Battle Sister Squad, 1 Flamer Sisters; 1 Battle Sister Squad |
| early | 2 to 3 | 1 Battle Sister Squad; 1 Dominion Squad; 1 Battle Sister Squad, 1 Flamer Sisters; 1 Sisters Repentia |
| early mid game | 3 to 5 | 1 Battle Sister Squad, 1 Flamer Sisters; 1 Sisters Repentia; 1 Flamer Sisters; 2 Melta Retributors; 1 Battle Sister Squad; 1 Dominion Squad |
| mid game | 5 to 8 | 2 Celestian Squad; 2 Melta Retributors; 1 Heavy Bolter Retributors; 1 Vanguard Penitent Engine; 1 Legatines; 1 Battle Sister Squad, 1 Flamer Sisters; 1 Arco-flagellants; 1 Sisters Repentia |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **fire**: 1 Immolator, 1 Flamer Sisters; 1 Incarcerator; 1 Flamer Sisters
- **penance**: 1 Penitent Engine; 1 Arco-flagellants; 2 Celestian Squad; 1 Sisters Repentia; 1 Vanguard Penitent Engine
- **order**: 2 Celestian Squad; 1 Legatines; 2 Melta Retributors; 1 Battle Sister Squad

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 3, 4, 5, 5, 5, 5, 5.

## Before: with the donor's build order

25 computer players, 245 minutes of play.

Made: Battle Sister Squad 46, Sisters Repentia 32, Melta Retributors 28, Dominion Squad 25, Canoness 22, Penitent Engine 22, Celestian Squad 21, Legatines 18, Living Saint 8, Arco-flagellants 7, Immolator 6, Confessor 6, Palatine 6, Incarcerator 5, Heavy Bolter Retributors 5, Archangel 4, Vanguard Penitent Engine 4, Exorcist 2, Seraphim Squad 2.

Never: Flamer Sisters.

Abilities of its own it used: Angelic Presence 4, Angel's Fury 8, Final Penance 9, Hunt the Heretic 5, Missile Salvo 1, Penitent Rush 13, Purging Heat 11, Sacred Guardians 12, Smoke Launchers 1, Steadfast Faith 6, Suppressing Fire 1. That is all of them.

## In matches with its own build order

5 computer players, 93 minutes of play.

Made: Flamer Sisters 29, Penitent Engine 17, Dominion Squad 15, Celestian Squad 14, Battle Sister Squad 12, Canoness 12, Melta Retributors 10, Immolator 10, Sisters Repentia 9, Arco-flagellants 6, Vanguard Penitent Engine 6, Archangel 5, Legatines 5, Heavy Bolter Retributors 5, Incarcerator 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Angelic Presence 5, Angel's Fury 6, Final Penance 12, Hunt the Heretic 6, Penitent Rush 31, Purging Heat 81, Sacred Guardians 14, Smoke Launchers 37, Steadfast Faith 32, Suppressing Fire 7. Not seen: Missile Salvo.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **53 %** ±1 | 76 | 64 | 42 | 42 | 39 | 59 | 58 | 68 | 25 |
| medium | before | **48 %** ±1 | 49 | 57 | 54 | 44 | 37 | 55 | 50 | 65 | 23 |
| hard | its own | **47 %** ±1 | 69 | 42 | 52 | 40 | 34 | 58 | 58 | 65 | 8 |
| hard | before | **45 %** ±1 | 34 | 69 | 50 | 40 | 32 | 48 | 52 | 65 | 16 |
| insane | its own | **52 %** ±1 | 76 | 63 | 55 | 38 | 28 | 54 | 70 | 57 | 27 |
| insane | before | **47 %** ±1 | 41 | 56 | 45 | 46 | 44 | 48 | 58 | 56 | 25 |
