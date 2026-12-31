# Adeptus Custodes: the computer player

Custodes: very few, very strong squads. Prosecutors take the points, Custodian Guard and Wardens fight.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-custodes/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 3 | 1 Prosecutors; 1 Custodian Guard; 1 Vigilators |
| early | 2 to 4 | 1 Custodian Guard; 1 Vigilators; 1 Custodian Guard (Pyrithite Spears); 1 Prosecutors |
| early mid game | 3 to 5 | 1 Custodian Guard; 1 Vigilators; 1 Custodian Guard (Sentinel Blades); 1 Custodian Guard (Pyrithite Spears) |
| mid game | 4 to 6 | 1 Custodian Guard (Sentinel Blades); 1 Allarus Custodians; 1 Vigilators; 1 Telemon Heavy Dreadnought; 1 Custodian Wardens; 1 Custodian Guard; 1 Vertus Praetors; 1 Custodian Guard (Pyrithite Spears); 1 Sagittarum Guard |
| from the late mid game | 5 to 7 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **allarus**: 1 Allarus Custodians; 1 Custodian Guard (Sentinel Blades)
  - squad upgrades first: Balistus Launcher, Pyrithite Spear
  - research first: Warded Plate, Rites of Veterancy, Consecrated Armaments, Swift Capture
  - stratagems, the first ones first: Rites of the Ten Thousand, Orbital Bombardment
- **caladius**: 1 Pallas Grav-Attack; 1 Custodian Guard; 1 Coronus Grav-Carrier
  - squad upgrades first: Balistus Launcher, Pyrithite Spear, Heavy Pyrithite Spears, Vigilator Superior: Tempered Greatblade
  - research first: Warded Plate, Warding Fields, Veteran Crews, Swift Capture
  - stratagems, the first ones first: Orbital Bombardment, Rites of the Ten Thousand
- **shield**: 1 Custodian Guard (Sentinel Blades); 1 Custodian Guard; 1 Contemptor-Achillus Dreadnought
  - squad upgrades first: Balistus Launcher, Pyrithite Spear, Heavy Pyrithite Spears, Vigilator Superior: Tempered Greatblade
  - research first: Warded Plate, Warding Fields, Consecrated Armaments, Swift Capture
  - stratagems, the first ones first: Rites of the Ten Thousand, Orbital Bombardment

It upgrades its third production building, then the first production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 2, 3, 3, 3, 3, 3.

## Before: with the donor's build order

29 computer players, 364 minutes of play.

Made: Vigilators 61, Prosecutors 57, Custodian Guard 45, Contemptor-Achillus Dreadnought 26, Trajann Valoris 22, Custodian Wardens 21, Custodian Guard (Sentinel Blades) 18, Shield-Captain 9, Telemon Heavy Dreadnought 7, Knight-Centura 7, Allarus Custodians 6, Sagittarum Guard 5, Vertus Praetors 5, Shield-Captain on Dawneagle Jetbike 4, Allarus Shield-Captain 4, Pallas Grav-Attack 2, Caladius Grav-Tank 2, Coronus Grav-Carrier 2, Venatari Custodians 1.

Never: Custodian Guard (Pyrithite Spears).

Abilities of its own it used: Adrastus Salvo 2, Flare Shield 2, Hit and Run 2, Moment Shackle 4, Null Grenades 6, Praesidium Shields 2, Run Them Down 2, Silent Advance 2, Teleport Strike 1, Warden's Oath 2. Not seen: Purging Heat.

## In matches with its own build order

6 computer players, 125 minutes of play, most of them with earlier versions of the table.

Made: Contemptor-Achillus Dreadnought 47, Custodian Guard 36, Custodian Guard (Sentinel Blades) 35, Prosecutors 29, Allarus Custodians 25, Pallas Grav-Attack 20, Custodian Guard (Pyrithite Spears) 16, Vigilators 15, Trajann Valoris 6, Coronus Grav-Carrier 6, Sagittarum Guard 5, Vertus Praetors 5, Custodian Wardens 4, Telemon Heavy Dreadnought 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Adrastus Salvo 17, Hit and Run 45, Moment Shackle 46, Null Grenades 130, Praesidium Shields 35, Purging Heat 26, Run Them Down 5, Silent Advance 24, Teleport Strike 43, Warden's Oath 7. Not seen: Flare Shield.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **49 %** ±1 | 56 | 53 | 30 | 63 | 41 | 50 | 52 | 64 | 29 |
| medium | before | **37 %** ±1 | 54 | 42 | 30 | 27 | 31 | 41 | 34 | 58 | 14 |
| hard | its own | **51 %** ±1 | 62 | 36 | 56 | 57 | 43 | 52 | 67 | 64 | 20 |
| hard | before | **33 %** ±1 | 31 | 49 | 25 | 28 | 34 | 36 | 33 | 55 | 9 |
| insane | its own | **58 %** ±1 | 61 | 82 | 63 | 44 | 39 | 60 | 72 | 60 | 40 |
| insane | before | **42 %** ±1 | 43 | 40 | 44 | 40 | 42 | 41 | 52 | 51 | 23 |
