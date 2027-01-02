# Chaos Daemons: the computer player

Chaos Daemons: a flood in melee. Bloodletters and Flesh Hounds, Pink Horrors behind them.

Ork rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-daemons/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | as the Ork computer player | 2 Bloodletters, 1 Pink Horrors; 3 Bloodletters |
| early | as the Ork computer player | 2 Bloodletters, 1 Pink Horrors; 3 Bloodletters; 2 Pink Horrors |
| early mid game | as the Ork computer player | 2 Flesh Hounds; 3 Bloodletters; 2 Bloodletters, 1 Pink Horrors; 2 Blue Horrors, 1 Bloodletters |
| mid game | as the Ork computer player | 2 Flesh Hounds; 1 Plaguebearers, 1 Bloodletters; 2 Fiends; 2 Furies; 2 Blue Horrors, 1 Bloodletters; 3 Bloodletters; 1 Herald of Tzeentch, 1 Pink Horrors; 2 Blight Drones; 2 Bloodletters, 1 Pink Horrors; 2 Brimstone Horrors |
| from the late mid game | as the Ork computer player | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **khorne**: 1 Blood Slaughterer, 1 Bloodletters; 2 Flesh Hounds; 1 Alpha Flesh Hound, 1 Flesh Hounds; 2 Furies; 3 Bloodletters
  - squad upgrades first: Great Skull Shot, Hellfire Lance, Daemonette Champion, Greater Summoning
  - research first: Gift of Khorne, Slaughterer Plating, Brass Skin, Gift of Nurgle
  - stratagems, the first ones first: Gaze of Terror, Daemonic Meteor, Brimstone Tide
- **engines**: 1 Soul Grinder, 1 Bloodletters; 2 Blight Drones; 2 Blue Horrors, 1 Bloodletters
  - squad upgrades first: Warp Blaster, Iron Claws, Bile Mortar, Flame Torrent
  - research first: Gift of Khorne, Hell-Forged Armour I, Gift of Nurgle, Fiercer Flames
  - stratagems, the first ones first: Gaze of Terror, Brimstone Tide, Daemonic Meteor
- **legion**: 1 Plaguebearers, 1 Bloodletters; 2 Fiends; 2 Flesh Hounds; 1 Soul Grinder, 1 Bloodletters; 2 Bloodletters, 1 Pink Horrors
  - squad upgrades first: Greater Summoning, Grand Summoning, Daemonette Champion, Warp Blaster
  - research first: Gift of Khorne, Pit Tithe, Champions' Tithe, Gift of Nurgle
  - stratagems, the first ones first: Gaze of Terror, Daemonic Meteor, Brimstone Tide

## Before: with the donor's build order

16 computer players, 138 minutes of play.

Made: Bloodletters 83, Pink Horrors 33, Fiends 25, Bloodthirster 11, Flesh Hounds 10, Herald on Juggernaut 8, Screamer 8, Blue Horrors 6, Plaguebearers 6, Herald of Slaanesh 5, Herald of Tzeentch 5, Lord of Change 4, Brimstone Horrors 4, Furies 3, Soul Grinder 3, Blight Drones 3, Blood Slaughterer 3, Soul Grinder 1, Lost Soul 1, Brass Scorpion 1, Alpha Flesh Hound 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Corroding Fog 5, Creeping Rot 17, Fires of Spite 2, Grind Souls 6, Hunger for Skulls 12, Pounce 16, Splitting Flesh 27, Veil of Fate 3, Wards of Blood 3. That is all of them.

## In matches with its own build order

7 computer players, 137 minutes of play, most of them with earlier versions of the table.

Made: Bloodletters 183, Pink Horrors 62, Flesh Hounds 41, Brimstone Horrors 36, Soul Grinder 25, Fiends 20, Bloodthirster 16, Blood Slaughterer 15, Brimstone Horrors 12, Furies 12, Blight Drones 11, Screamer 10, Blue Horrors 8, Plaguebearers 7, Lost Soul 5, Herald of Tzeentch 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Corroding Fog 50, Creeping Rot 86, Fires of Spite 35, Grind Souls 32, Hunger for Skulls 79, Pounce 133, Splitting Flesh 465, Wards of Blood 29. Not seen: Veil of Fate.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **58 %** ±1 | 74 | 60 | 57 | 47 | 51 | 64 | 71 | 75 | 21 |
| medium | before | **59 %** ±1 | 75 | 59 | 58 | 53 | 51 | 66 | 71 | 78 | 21 |
| hard | its own | **52 %** ±1 | 68 | 55 | 46 | 43 | 46 | 64 | 66 | 70 | 8 |
| hard | before | **52 %** ±1 | 69 | 54 | 45 | 45 | 46 | 63 | 66 | 71 | 7 |
| insane | its own | **49 %** ±1 | 60 | 44 | 35 | 48 | 56 | 48 | 66 | 59 | 20 |
| insane | before | **47 %** ±1 | 60 | 48 | 37 | 40 | 52 | 48 | 66 | 56 | 19 |
