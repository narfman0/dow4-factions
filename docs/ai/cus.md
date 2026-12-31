# Adeptus Custodes: the computer player

Custodes: very few, very strong squads. Prosecutors take the points, Custodian Guard and Wardens fight.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-custodes/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 3 | 1 Prosecutors; 1 Custodian Guard; 1 Vigilators |
| early | 2 to 4 | 1 Custodian Guard; 1 Vigilators; 1 Custodian Guard (Pyrithite Spears); 1 Prosecutors |
| early mid game | 3 to 5 | 1 Custodian Guard; 1 Vigilators; 1 Custodian Guard (Sentinel Blades); 1 Custodian Guard (Pyrithite Spears) |
| mid game | 4 to 6 | 1 Custodian Guard (Sentinel Blades); 1 Allarus Custodians; 1 Telemon Heavy Dreadnought; 1 Custodian Guard; 1 Custodian Wardens; 1 Vertus Praetors; 1 Vigilators; 1 Sagittarum Guard; 1 Custodian Guard (Pyrithite Spears) |
| from the late mid game | 5 to 7 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **allarus**: 1 Allarus Custodians; 1 Custodian Guard (Sentinel Blades)
- **caladius**: 1 Pallas Grav-Attack; 1 Custodian Guard; 1 Coronus Grav-Carrier
- **shield**: 1 Custodian Guard (Sentinel Blades); 1 Contemptor-Achillus Dreadnought; 1 Custodian Guard

It upgrades its third production building, then the first production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 2, 3, 3, 3, 3, 3.

## Before: with the donor's build order

29 computer players, 364 minutes of play.

Made: Vigilators 61, Prosecutors 57, Custodian Guard 45, Contemptor-Achillus Dreadnought 26, Trajann Valoris 22, Custodian Wardens 21, Custodian Guard (Sentinel Blades) 18, Shield-Captain 9, Telemon Heavy Dreadnought 7, Knight-Centura 7, Allarus Custodians 6, Sagittarum Guard 5, Vertus Praetors 5, Shield-Captain on Dawneagle Jetbike 4, Allarus Shield-Captain 4, Pallas Grav-Attack 2, Caladius Grav-Tank 2, Coronus Grav-Carrier 2, Venatari Custodians 1.

Never: Custodian Guard (Pyrithite Spears).

Abilities of its own it used: Adrastus Salvo 2, Flare Shield 2, Hit and Run 2, Moment Shackle 4, Null Grenades 6, Praesidium Shields 2, Run Them Down 2, Silent Advance 2, Teleport Strike 1, Warden's Oath 2. Not seen: Purging Heat.

## In matches with its own build order

4 computer players, 88 minutes of play.

Made: Contemptor-Achillus Dreadnought 30, Custodian Guard (Sentinel Blades) 21, Custodian Guard 21, Prosecutors 19, Allarus Custodians 13, Pallas Grav-Attack 11, Vigilators 10, Custodian Guard (Pyrithite Spears) 10, Sagittarum Guard 5, Trajann Valoris 4, Custodian Wardens 4, Coronus Grav-Carrier 4, Vertus Praetors 3, Telemon Heavy Dreadnought 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Adrastus Salvo 17, Hit and Run 26, Moment Shackle 31, Null Grenades 96, Praesidium Shields 21, Purging Heat 13, Run Them Down 3, Silent Advance 19, Teleport Strike 25, Warden's Oath 7. Not seen: Flare Shield.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **48 %** ±1 | 56 | 53 | 30 | 60 | 41 | 49 | 51 | 64 | 29 |
| medium | before | **37 %** ±1 | 54 | 42 | 30 | 27 | 31 | 41 | 34 | 58 | 14 |
| hard | its own | **47 %** ±1 | 62 | 38 | 49 | 50 | 36 | 50 | 62 | 63 | 14 |
| hard | before | **33 %** ±1 | 31 | 49 | 25 | 28 | 34 | 36 | 33 | 55 | 9 |
| insane | its own | **55 %** ±1 | 62 | 79 | 57 | 40 | 38 | 58 | 68 | 56 | 39 |
| insane | before | **42 %** ±1 | 43 | 40 | 44 | 40 | 42 | 41 | 52 | 51 | 23 |
