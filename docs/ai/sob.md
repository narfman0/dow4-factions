# Sisters of Battle: the computer player

Sisters of Battle: a steady advance with fire. Battle Sisters, Flamer Sisters, Repentia.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-sisters/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 1 Dominion Squad; 1 Battle Sister Squad, 1 Flamer Sisters; 1 Battle Sister Squad |
| early | 3 to 5 | 1 Battle Sister Squad; 1 Dominion Squad; 1 Battle Sister Squad, 1 Flamer Sisters; 1 Sisters Repentia |
| early mid game | 4 to 7 | 1 Battle Sister Squad, 1 Flamer Sisters; 1 Sisters Repentia; 1 Flamer Sisters; 2 Melta Retributors; 1 Battle Sister Squad; 1 Dominion Squad |
| mid game | 5 to 7 | 2 Celestian Squad; 2 Melta Retributors; 1 Heavy Bolter Retributors; 1 Vanguard Penitent Engine; 1 Battle Sister Squad, 1 Flamer Sisters; 1 Arco-flagellants; 1 Sisters Repentia; 1 Legatines |
| from the late mid game | 9 to 11 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **fire**: 1 Immolator, 1 Flamer Sisters; 1 Flamer Sisters; 1 Incarcerator
  - squad upgrades first: Multi-meltas, Blessed Angel Sword, Burning Angel Sword, Mistress: Barbed Whips
  - research first: Blessed Vestments, Icons of Protection, `veterancy_production2_1`, Zealous Advance
  - stratagems, the first ones first: Divine Wrath, Acts of Faith
- **penance**: 1 Penitent Engine; 1 Arco-flagellants; 2 Celestian Squad; 1 Vanguard Penitent Engine; 1 Sisters Repentia
  - squad upgrades first: Mistress: Barbed Whips, Mistress: Searing Whips, Multi-meltas, Blessed Angel Sword
  - research first: Blessed Vestments, Zealous Advance, Sanctified Wargear, `veterancy_production2_1`
  - stratagems, the first ones first: Acts of Faith, Divine Wrath
- **order**: 2 Celestian Squad; 1 Legatines; 2 Melta Retributors; 1 Battle Sister Squad
  - squad upgrades first: Blessed Angel Sword, Burning Angel Sword, Multi-meltas
  - research first: Blessed Vestments, Veteran Sisters, Sanctified Wargear, Zealous Advance
  - stratagems, the first ones first: Acts of Faith, Divine Wrath

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 3, 4, 5, 5, 5, 5, 5.

## Before: with the donor's build order

25 computer players, 245 minutes of play.

Made: Battle Sister Squad 46, Sisters Repentia 32, Melta Retributors 28, Dominion Squad 25, Canoness 22, Penitent Engine 22, Celestian Squad 21, Legatines 18, Living Saint 8, Arco-flagellants 7, Immolator 6, Confessor 6, Palatine 6, Incarcerator 5, Heavy Bolter Retributors 5, Archangel 4, Vanguard Penitent Engine 4, Exorcist 2, Seraphim Squad 2.

Never: Flamer Sisters.

Abilities of its own it used: Angelic Presence 4, Angel's Fury 8, Final Penance 9, Hunt the Heretic 5, Missile Salvo 1, Penitent Rush 13, Purging Heat 11, Sacred Guardians 12, Smoke Launchers 1, Steadfast Faith 6, Suppressing Fire 1. That is all of them.

## In matches with its own build order

7 computer players, 130 minutes of play, most of them with earlier versions of the table.

Made: Flamer Sisters 41, Dominion Squad 24, Penitent Engine 22, Battle Sister Squad 20, Melta Retributors 19, Canoness 18, Celestian Squad 18, Immolator 16, Sisters Repentia 13, Legatines 11, Archangel 7, Arco-flagellants 7, Vanguard Penitent Engine 7, Heavy Bolter Retributors 6, Incarcerator 5.

Never: none, it made every unit of its lists.

Abilities of its own it used: Angelic Presence 7, Angel's Fury 13, Final Penance 20, Hunt the Heretic 7, Penitent Rush 51, Purging Heat 144, Sacred Guardians 18, Smoke Launchers 62, Steadfast Faith 55, Suppressing Fire 8. Not seen: Missile Salvo.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **56 %** ±1 | 75 | 67 | 44 | 51 | 45 | 64 | 62 | 72 | 28 |
| medium | before | **48 %** ±1 | 48 | 56 | 54 | 44 | 37 | 55 | 50 | 65 | 23 |
| hard | its own | **51 %** ±1 | 69 | 47 | 52 | 44 | 43 | 61 | 65 | 69 | 11 |
| hard | before | **45 %** ±1 | 34 | 69 | 50 | 40 | 32 | 48 | 52 | 65 | 16 |
| insane | its own | **55 %** ±1 | 77 | 68 | 60 | 41 | 32 | 60 | 70 | 61 | 30 |
| insane | before | **47 %** ±1 | 41 | 56 | 45 | 46 | 45 | 48 | 58 | 56 | 24 |
