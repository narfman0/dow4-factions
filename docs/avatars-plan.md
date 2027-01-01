# Commander, primarch, avatar: plan (steps 1 to 7 done; the Death Guard, the Thousand Sons, the Chaos Space Marines, the Emperor's Children and the World Eaters have their avatar)

**Steps 4 to 8 are for 0.8.0; avatars were taken out of 0.7.0 (the owner, 2026-12-31, 16:15).** The Death Guard's avatar is back on `main` of dow4-death-guard since the
evening of that day, with the body from the Tripo model and his fog. The primarchs' price, condition and purchase by computer players are for 0.6.0
and done: [result](#result-the-primarchs-price-condition-and-computer-players).

Written 2026-12-29 from the plugin source, a SpaceMarine data dump, the game's class names and old match logs.
Steps 1 to 3 have run in the game on the same day ([step 1](#result-of-step-1), [step 1b](#result-of-step-1b-the-primarch-in-every-match),
[steps 2 and 3](#result-of-steps-2-and-3-the-avatar-as-a-purchase)), steps 4 to 6 on 2026-12-31 ([the building](#result-of-step-4-the-building),
[computer player and numbers](#result-of-steps-5-and-6-the-computer-player-and-the-numbers)); **nothing else here has.** Marks: **[game]** seen in a match
of ours, **[code]** read in our plugin or its docs, **[data]** seen in the dump or a log,
**[name]** only the class or field name was seen, **[inferred]** concluded from those, **[owner]** the owner's decision.

## The design

Every Chaos pack gets three tiers of leader. All three may be on the field together **[owner]**, one of each at a time.

| Tier | What | How you get it | When it dies |
|---|---|---|---|
| Commander | a mortal lord, early game | picked in the lobby, bought at the headquarters | lies there until revived, as today |
| Primarch | very expensive late hero | not in the lobby **[owner]**; bought at the headquarters in every match, beside the commander | revived like a commander, at a high price |
| Avatar | an original creature carrying a shard of the god's power, not the god itself | only from a sacrificial building | gone for good; leaves a zone (blight, fire, warp) |

Black Legion has no primarch: Abaddon, a mortal warlord, takes that tier.

Roles: the primarch leads and duels (helps troops near him, kills heroes and elites; can be swarmed or kited). The avatar is a slow
disaster (breaks armies and buildings; weak to focused anti-armour fire).

## The sacrificial building

- Top tier, expensive, one at a time. The enemy sees it.
- The player sends his own squads in. Each fills a meter by its worth; the squad is lost.
- Meter full: the avatar comes out and the building is used up.
- Destroyed before that: everything given so far is lost.

| Pack | Building | Sacrifice |
|---|---|---|
| Death Guard | rotting bell-tower over a plague pit | squads drown in the pit, each one tolls the bell |
| World Eaters | skull-furnace arena | squads fight to the death; enemy kills nearby count too |
| Emperor's Children | mirrored theatre | squads perform until they burn out |
| Thousand Sons | ring of floating obelisks | sorcerers are bound into the stones |
| Black Legion | four-sided altar | one squad for each god |

First version: the same rule for every pack (squads in, meter up). The differences in the last column come later.

## Balance: cost, not a lockout

- **Population:** both giants take a large share of the cap; with both out there is room for a small escort only.
- **Different prices:** primarch = resources, avatar = squads. Both means paying twice.
- **Upkeep:** both lower income while alive.
- **Buffs do not add up:** where both help the army, the stronger one counts.
- Later, perhaps: a small bonus when the two fight near each other. Not before the plain numbers hold.

## Decided by the owner, 2026-12-30

He took the recommendation for every question. Numbers marked \* may move by up to a quarter in the test fights.

**The building (step 4)**

- If a pack cannot have an extra building, an upgrade of the fully upgraded Daemon Pit takes its part, at the same price, used up with the avatar.
- Any infantry squad of one's own, by right click, gone for good once inside. No commanders, primarchs, vehicles or bikes. Free squads count.
- The meter is full at 1500\*: a squad's price, 1 power as 5 requisition, less for men already lost, nothing for bought upgrades.
- 800 requisition, 120 power, 60 s, after the Daemon Pit is upgraded. One tower at a time, none while the avatar lives.
- A full meter starts a bell of 30 s that everybody hears; the tower's fall in that time still stops the avatar.
- All players get a message and a mark on the map from the start of construction.
- Progress: a bar over the tower and a number in its panel; fallback the number alone. Fallback for the right click: a button for the nearest squad.

**Primarch and avatar in numbers (steps 5 and 6)**

- Primarch, Abaddon, Supreme Grand Master, Phoenix Lord, Archangel: 1200 requisition\*, 150 power\*, after the third production building is upgraded.
  Bringing him back costs the same. 20 population\*, 90 requisition a minute\*. Even with a mixed army of his price.
- Avatar: 40 population\*, 150 requisition and 6 power a minute\*. Beats a mixed army of his price, loses to the same price in anti-tank troops;
  the fights gave "about even" with anti-tank troops, which the owner accepted on 2026-12-31.
- The Death Guard's avatar: Creeping Rot (always on: a little damage and -2 armour within 15 m), Death Knell (within 40 m 30 % slower and 20 % less damage
  for 10 s, every 60 s), blows that hit groups and hurt buildings more; no charge, teleport or retreat; a blighted patch of 20 m for 30 s when he falls,
  which hurts everybody.
- Computer players: primarch from Medium up, as a task of its own after the five Chaos passes; avatar on Hard and above.
- Test fights in the real game are allowed for this, without a window on `ai`.

**Looks (steps 7 and 8)**

- Drafts now, finished models after the balance. Every avatar 12 m high, no words, only sounds of our own.
- Death Guard avatar: a tall, stooped, hollow giant, the ribcage a cracked bronze bell in chains with green light inside, no face but a hood of moss
  and roots; strikes with the clapper of his bell. Tower: leaning, rotten timber and green bronze over a flooded pit that glows more with each sacrifice.

| Pack | Building | Avatar |
|---|---|---|
| Death Guard | Rotting Belfry | The Last Toll |
| World Eaters | Furnace Arena | The Unquenched, a walking furnace, a barred gate in its chest, blades for forearms |
| Thousand Sons | Ring of Obelisks | The Unblinking, an empty floating robe in a ring of stone splinters, hands of light |
| Emperor's Children | Mirrored Theatre | The Final Encore, a long serpent body, porcelain masks, wings of broken mirrors |
| Black Legion | Altar of the Four | The Fourfold, a crowned giant with four faces, one side for each god |

Order after the Death Guard: World Eaters, Thousand Sons, Emperor's Children, Black Legion.

### Drafts for the choice, 2026-12-31

![Three drafts each for avatar and tower, close and from the game's camera height beside Mortarion and the Daemon Pit](img/avatars-drafts.jpg)

**The owner chose C, The Drowned Bell, and 1, The Crooked Finger (2026-12-31).** Scripts: [`art/avatars/`](../art/avatars/README.md).

- Rough shapes only: too many triangles for the game (200,000 to 240,000), no skeleton, no movements, in no pack, never in a match. The pictures are Blender's, not the game's;
  the lower rows look down at 45 degrees, close to the game's camera but not measured from it.
- The towers are drawn 15 m high. Nobody has decided that number; the headquarters has 16.5, the Daemon Pit 12.
- The water stands above the ground inside a stone rim, because a building cannot dig into the map [inferred].

### Drafts for the other four packs, 2026-12-31

Three avatars and three buildings each, to choose from. **The owner has not chosen yet.** Not for 0.7.0. Scripts: [`art/avatars/`](../art/avatars/README.md).

| Pack | Avatars | Suggested | Buildings | Suggested |
|---|---|---|---|---|
| [World Eaters](img/avatars-drafts-we.jpg) | A The Stoker, B The Walking Gate, C The Crucible | C | 1 The Ring of Chimneys, 2 The Iron Maw, 3 The Closed Fist | 2 |
| [Thousand Sons](img/avatars-drafts-ts.jpg) | A The Hollow Pilgrim, B The Risen Sun, C The Open Eye | C | 1 The Nine, 2 The Broken Needle, 3 The Winding Stair | 1 |
| [Emperor's Children](img/avatars-drafts-ec.jpg) | A The Soprano, B The Trio, C The Last Bow | C | 1 The Shell, 2 The Hall of Mirrors, 3 The Grand Proscenium | 2 |
| [Black Legion](img/avatars-drafts-bl.jpg) | A The Pillar King, B The Hollow Crown, C The Quartered Lord | B | 1 The Four Stairs, 2 The Crossing, 3 The Four Horns | 1 |

- These names are only labels for choosing. The names of avatars and buildings stay as decided above.
- Judged from the game's camera, from the front and from behind. The camera is measured now, from `out/runs/av7-both2`: 105 m away, 78 m across the picture, about 45 degrees down.
- Every avatar is 12 m high. The buildings are 9 to 17 m high and 14 to 20 m wide; those heights are proposals. The Daemon Pit is 19 by 20 m, so they should fit its places [inferred].
- Widths of the avatars: 11 to 18 m. The narrowest passages are 14 m. The path does not care, but arms, ring or wings can stand in a wall there. Of the suggested ones the Thousand Sons'
  ring (15.5 m) and the Emperor's Children's fan (14.5 m) are over it.
- **Not proven:** the pictures are Blender's, not the game's. Rough shapes without skeleton, clips or textures, in no pack, in no match. Mirrors show little but the sky in the game [inferred
  from the belfry's water], so the drafts have pearly glass instead of a true mirror.

## What the game and plugin offer

| Need | Found | State |
|---|---|---|
| Buildable primarch | `Hive.OfferHeroes` copies another commander's build option for a hero no building makes [code] | the option is there, but it can only be used for a hero on the slot's list of chosen heroes [game]; the lobby puts one there, `Lobby.SetupBattle` adds the primarch for a person's slot (step 1b) |
| One at a time | the option's `IsHeroUnspawned` condition, rewritten to the pack's own id [data]; behind it `LimitedUnitSystem`, limit 1 per listed hero [game] | works for commander and primarch side by side; it fails for a unit that is no listed hero |
| Limit for the avatar | the condition `IsLimitedUnitSpawnable`: enters any unit in the same `LimitedUnitSystem` [code] | works: `"limit": 1` in `units.json` [game] |
| Population per unit | an entry in the unit's system data, `PopulationCostSimulationData`, with `OVERRIDE_KEY_PopulationCost` [data]; the stock commanders and the Lion have none | works: `"population"` in `units.json` [game] |
| Upkeep per unit | requisition and power per minute on the unit [data] | works: `"upkeep"` in `units.json` [game]; without it `cost` scales the requisition upkeep as before |
| Squads into a building | `ReserveSystem.AddUnit` takes a squad off the field, `OrderMoveTo` walks it to an entity | works for a vehicle [game]; `PutIn`, `LetOut` and `Reach` in `plugin/Transports.cs` take a building too ([transports-plan.md](transports-plan.md)) |
| Lose the squad, bring the avatar | `DestroyThisUnit`, `AbstractSpawnUnitScriptingActionConfig` [name] | not needed: the squad is removed by `RemoveUnitAction`, the avatar is a production of the building (step 4) |
| An extra building | a second copy of a donor building and its construction option under an id of its own | works: `"altars"` in `units.json` [game] |
| AI | `HeroAgent` keeps one `_heroToSpawn` [code] | plugin work for the second hero and the building |

## Open questions, in the order they can stop the plan

1. ~~Can a slot field a second hero beside the commander chosen in the lobby?~~ Yes, once he is on the slot's hero list too (step 1).
2. ~~Can a pack offer a building its donor does not have (build menu, plot, AI build spot)?~~ Yes, in the build menu and on the building
   places ([step 4](#result-of-step-4-the-building)). A computer player does too (step 5).
3. ~~Does `IsHeroUnspawned` count a hero who is down but not revived as spawned?~~ No. He can be bought again, and that revives him (step 1).
4. ~~Does the avatar as a non-hero unit get a card, voice and death clip as it should?~~ Card yes, voice yes. The death clip did not
   play in step 2 ([details](#question-4-card-and-voice-yes-death-clip-no)); fixed since for every vehicle ([vehicle-deaths.md](vehicle-deaths.md)).
5. ~~How are the meter and the "send squads in" order shown?~~ A bar over the building, a number in its panel, a right click on it (step 4).

## Steps (Death Guard first)

1. **Two heroes. Done 2026-12-29, [result](#result-of-step-1).** Commander and primarch out together in one match. Answers 1 and 3. *Done when: both seen fighting in one picture, and in the log.*
   **1b. The primarch in every match. Done 2026-12-29, [result](#result-of-step-1b-the-primarch-in-every-match).** Off the lobby's
   commander list, bought beside the commander; at first by persons only.
   **1c. Price, condition, computer players. Done 2026-12-30, [result](#result-the-primarchs-price-condition-and-computer-players).**
2. **Avatar as a plain purchase. Done 2026-12-29, [result](#result-of-steps-2-and-3-the-avatar-as-a-purchase).** Expensive non-hero unit from an existing building, placeholder body, limit of one. Answers 4.
3. **Population and upkeep** as keys in `units.json`. **Done 2026-12-29, same result.** *Done when: read back in the battle, not only in the stats line.*
4. **The building**, placeholder look. **Done 2026-12-31, [result](#result-of-step-4-the-building).** Sacrifice, meter, spawn, loss when destroyed. Answers 2 and 5.
5. **AI.** The primarch is done (1c). **The avatar: done 2026-12-31, [result](#result-of-steps-5-and-6-the-computer-player-and-the-numbers).** It sends squads in; the fallback, a building that fills with time, is not needed.
6. **Numbers.** Primarch, avatar and both, each against armies of equal cost; no leader wins alone against equal cost in anti-armour units. **Done 2026-12-31, same result; the last part holds only narrowly.**
7. **Art**, only once the rules hold: bell-tower and avatar, before/after pictures, owner's approval, then the pack. **Models finished 2026-12-31,
   [result](#result-of-step-7-the-models), approved by the owner the same day and on sale in the Death Guard pack.**
8. The other four packs. **Done 2027-01-01, all four on `main`:** Thousand Sons, Chaos Space Marines, Emperor's Children, World Eaters, each with a result of its own below.

## Result of step 1

Death Guard, 2026-12-29, sandbox on `ai`: the Lord of Contagion (where the lobby's choice stands on the hero list) and Mortarion, both
bought from the headquarters, fight Orks side by side.

![Mortarion and the Lord of Contagion striking at Orks in one match](img/avatars-two-heroes.jpg)

| Run | Build | What for |
|---|---|---|
| `av3-dgu` | commit `5596b2e` (DLL sha256 `d5dedf7e`) | the picture (`two_20.png`), the fight, the fall, the second purchase |
| `av1-dgu-one` | an earlier build of the same test (DLL `779f405f`) | comparison: only the commander on the hero list |

**Question 1: yes, with one change.** The game registers a slot's heroes from `BattleSetup.Slot.ChosenHeroIdentifiers`, a list, and allows
one of each. The lobby writes one name into it. A hero who is not on it has a build option whose `IsHeroUnspawned` always fails, so today
nobody can buy Mortarion after choosing another commander.

| Hero list | Mortarion's option | Outcome |
|---|---|---|
| commander only (as today) | `not registered as a hero of the slot`, `IsHeroUnspawned` FAILS | cannot be bought |
| commander and Mortarion | `limit 1`, condition ok | bought together with the commander, both on the field after 95 s |

From `av3-dgu`, at the moment of the picture (shortened): `two_20.png ... BOTH FIGHTING: lord unit #1337 ... order AttackMelee ...
SG_HI_HI STRIKE ... | mortarion unit #1368 ... order AttackMelee ... SE_1vs1_CS09_KDb_TOCS15_oppA_var03_B STRIKE ...`. 20 of the 24
pictures have both in a strike of the game's Combat Director.

**Question 3: a fallen hero counts as unspawned.** Down: `on the field 0, downed True`, condition ok again. Buying him while he lay there
brought him back after the full 45 s of build time as the same unit (#1368) with full health, and the body was gone. So the
primarch's price at the headquarters is also his price for coming back; a different one needs work.

How it was done: `plugin/TwoHeroes.cs` (`[Test] TwoHeroes`, off by default), `tools/two_heroes.sh dgu lord mortarion <out dir>`. Staged in it:
both names are written onto the hero list by the test (nobody picked the Lord in the lobby),
3,000 requisition and 500 power as a gift, the slot's computer player does not plan, the enemies are spawned, and Mortarion's health was
pushed down and a kill order given to make him fall.

Not proven, or open:

- ~~Players cannot do it yet.~~ They can since step 1b.
- The computer player: `HeroAgent` keeps one hero, and what it picks from a list of two was not tried (step 5).
- Reviving on the field was not looked at. The build menu, the cards, the price of the second purchase and buying him again while the
  commander stands: see step 1b.
- For step 6: Mortarion was hard to bring down. With his health set to 0.2 % every second he stood for 25 s, and for 10 s more under kill
  orders. In an earlier run he was back at 10,595 of 17,500 forty seconds after one such push. The cause was not looked for.

## Result of step 1b: the primarch in every match

**[owner]** Primarchs are off the lobby's commander list. You pick another commander and can buy the primarch in every match.
On `main` since 2026-12-29, in no release yet (the last one is 0.4.7).

![The lobby's list without Mortarion; the headquarters selling both; both on the field; Mortarion down and on sale again](img/avatars-primarch-bought.jpg)

**How it works**

- `pack.json`: `"primarch": true` on Mortarion, Angron, Fulgrim, Magnus and Abaddon. No other pack has the mark; the Custodes' and
  Votann's hero on the Lion's rules stays a normal commander.
- Lobby: a marked hero is not offered. The default is the first hero without the mark. A primarch still chosen when the row is filled
  is replaced by that default.
- `Lobby.SetupBattle` takes a marked hero out of every pack slot's hero list, puts the default commander in if nothing is left, and
  adds the primarch after the commander on slots a person plays.
- **Computer players get a normal commander and no primarch** (since 2026-12-30 they do from Medium up, next section). Before, one with a legion had its primarch.
- Who is a person comes from the battle's operator list, not from the slot: `Slot.AIType` says `Skirmish` for the player's own slot
  too [game]. Online the game makes that list from the server's list of players before `Game.SetupBattle` [code] and builds the battle
  from it, so every client gets the same. No online match has been played.
- Scripted missions keep the heroes they name; one that names none gets the default commander.

**In the match** (Death Guard, prices as in the pack): the headquarters shows the squad, the chosen commander and the primarch. Commanders you did not pick are not shown.

| Purchase, read from the slot's money | Requisition | Power |
|---|---|---|
| Lord of Contagion | 445 (450 less the income of that moment) | 50 |
| Mortarion | 700 | 60 |
| Mortarion again, fallen, with the Lord standing at 3000 of 3000 | 700 | 60 |

He came back after the full 45 s as the same unit with full health. So coming back costs what he costs, as step 1 expected.
A hero's build button is gone while he is in production or alive, so both buttons and both living heroes never show together;
both buttons beside both cards are in `order_6_both_down.png`, where both have fallen.

**If the headquarters is selected when he falls, his button does not appear** until you select something else and then the headquarters
again (`av1b-dgu/factions/order_4_fallen.png`). The game fills that menu on a selection, a purchase or a finished unit, and nothing in
it reacts to a hero's fall [code]; a stock commander should behave the same, not tried.

| Run (`out/runs/`) | Shows |
|---|---|
| `av1b-dgu2` | the whole way above, on the player's slot; the lobby by clicks |
| `av1b-dgu` | the same, with the headquarters selected all the time as he falls |
| `av1b-dgu-ai` | whole match, computer players only, Death Guard on slots 1 and 3: won, `heroes [unit_dgu_lord]` on both, each bought him, 0 plugin faults |
| `av1b-csm`, `av1b-wea`, `av1b-emc`, `av1b-tso` | battle start: slot 1 (person) `heroes [unit_csm_lord,unit_csm_abaddon]` and so on, slot 3 (computer) `heroes [unit_csm_lord]`; pictures of the headquarters' menu |

All with plugin DLL sha256 `8b843a6e`, built from commit `424c2fc`; on `main` that is `c25d72f`, rebased over changes to test scripts only, with the same `plugin/` files. To repeat: `tools/primarch_test.sh player|start|ai ...`.
Staged: 3,000 requisition and 500 power as a gift, orders by script through the calls the buttons make, and Mortarion's fall (health
pushed down, kill order).

Not proven, or open:

- Clicking the buttons with a mouse, and a person playing a match with him: nobody has.
- Removing a leftover primarch in `SetupBattle` itself: in the runs the lobby had replaced him before.
- Any online match; a recorded battle with a primarch played again.
- The 7,897 lines `ManableStructureSystem: We have a unit that does not exist anymore!` in `av1b-dgu-ai` were not from this change: squads of
  nine on seven places behind low walls. Fixed 2026-12-30, [garrisons.md](garrisons.md).
- ~~Whether 700 requisition and 60 power is the right price.~~ It is 1200 and 150 now, next section.

## Result: the primarchs' price, condition and computer players

2026-12-30, in no release yet (the last one is 0.5.0). For Mortarion, Angron, Magnus, Fulgrim and Abaddon, and for the Eldar's Phoenix Lord, the
Sisters' Archangel and the Inquisition's Supreme Grand Master.

![Mortarion's button grey with an empty base; still grey with a Daemon Pit that is not upgraded; lit after the upgrade; on sale again after his fall](img/primarch-condition.jpg)

**The rule**

- 1200 requisition and 150 power, 45 s, the same again after a fall. 20 population, and his upkeep is 90 requisition a minute. No number moved in the test fights.
- Only with the **upgraded** third production building (`bdg_<pack>_production3_s2`: Daemon Pit, Vaul Portal, Holy Reliquary, Hall of Champions). Until then
  the button is there but grey, and its text says "Requires an upgraded Daemon Pit". While he is in the army it is greyed out too, without a reason: the
  game has no text for that.
- In the packs it is one line of `offers` in `units.json`: `"price": [1200, 150], "time": 45, "needs": "bdg_spm_production3_s2"`. `needs` is the game's own
  condition `HasStructure` on the build option (`Hive.Need`), so clicks, orders and the computer player's planning all obey it.
- Friends cannot raise him where he fell, as they can a commander (10 s within 10 m): the donor's data say `RevivingAllowed` false [data], and a squad and the commander standing in his
  ring for 40 s left him down [game, `prim-p5`, `order_4b_beside.png`]. So he always costs his price again.

**Computer players** (`plugin/Primarch.cs`): from Medium up he is on the slot's hero list; Easy and Very Easy never get him.

- The game's `HeroAgent` keeps one hero, the first on the list, and does nothing while he lives [code]. When it has no use for its turn, the plugin has it plan the
  primarch with the same checks. After a fall the game's own cooldown between two heroes counts for him too.
- That alone was not enough. The game buys the option worth most, and an option is worth less the longer the slot has to save for it, half at 40 s [code].
  A hero of this price always lost to the next squad, which spent the money (`prim-g1`: allowed, never bought).
- So the slot **saves**: with an army of at least the size its phase asks for, and him within three minutes' income, he comes before everything else, for four minutes
  at most, then a pause of two. When the army shrinks below that size, squads come first again.

| Run (`out/runs/`) | Level of slot 1 / slot 3 | Seen |
|---|---|---|
| `prim-a6` Chaos, no gifts | Very Hard / Very Hard | slot 1 saves from tick 12612, buys Abaddon at 15492 (16 min of battle), he charges and fights; slot 3 saves, loses squads, puts squads first. Match lost |
| `prim-g2` Death Guard | Medium / Easy | Medium buys Mortarion; Easy: "is not for this slot" |
| `prim-g4` World Eaters | Hard / Very Easy | Hard buys Angron: 7 charges, 5 battle cries; Very Easy not |
| `prim-g5` Emperor's Children | Medium / Easy | Medium buys Fulgrim: 3 charges, 3 battle cries; Easy not |
| `prim-g7` Thousand Sons, the build of the replay | Medium / Easy | Medium saves for Magnus from tick 10566, buys him at 11106, he charges; Easy not |

The `g` runs give both slots 400 requisition and 60 power every 30 s, so that the upgrade comes before the match is over. In three more matches without gifts (`prim-a3`,
`prim-a4`, `prim-a5`: Very Hard on slot 1, Easy on slot 3, 34,000 to 40,000 ticks) no slot with the pack ever upgraded the building, so none could buy him: slot 1 stayed in the game's
phase 3 most of the time, short of income. **Whether a person meets a computer player's primarch depends on how well that computer player does.**

**Test fights** (arena mode, real game, `tools/primarch_fights.py`, 160 fights with all eight, 2026-12-30). The other side is a random mixed army; its money is his price
(1 power = 5 requisition, stock factions with the exchange rate of `dow4-balance`) times 0.5 to 2. Half with the sides changed. The table says at how much money the fight is even.

| Fight | Fights | Even at | 95 % range | Won with 0.8 to 1.25 x his price against him |
|---|---|---|---|---|
| He alone against a mixed army | 96 | **0.97 x his price** | 0.88-1.08 | 23 of 48 |
| He with an army of his faction against the same army plus a mixed one | 64 | 1.71 x his price | 1.42-2.66 | 22 of 24 |

- Alone he is even with a mixed army of his price, which was the goal; so no number was changed and there was no second batch. By hero 0.83 (Supreme Grand Master) to 1.17 (Fulgrim),
  12 fights each, too few to tell them apart.
- **Beside an army he is worth clearly more than he costs.** His aura and battle cry help the squads, and he takes the fire. His upkeep and his 20 population are not in these
  numbers, nor the building he needs. Raising the price by the quarter that is allowed would make him too weak alone; left as it is.
- He used his charge and battle cry whenever they were ready, as a careful person would; the squads only used what the game uses by itself. Half of the fights ran
  into the limit of 150 s and were judged by the health left.
- An earlier batch (`prim-f1`) does not count: arena slots had no pack, so his aura, battle cry and charge were missing. Fixed in `Whitelists.cs` for the arena.

**The replay from recorded commands matches** (`tools/determinism.sh`, step H, `prim-det3`, on `ai`): a match with a person's slot (Death Guard) and five Very Hard computer players
was recorded and played again in a fresh game. In it the World Eaters' computer player saved for Angron and bought him by tick 6776, and the person's
slot ordered Mortarion at tick 7268, by the same command the button sends (on the field at tick 8444). All 9,400 ticks of the replay are equal in every system (588 s of play), the
8 commands and both heroes' arrival too. The recording is 10,001 ticks long; the replay ends 601 ticks earlier because `ai` ran out of memory and the game's process was
killed, not because of a difference. Not in it: a move order for Mortarion, which came before he was on the field and was given up. The money for both slots was a gift, given at the same ticks in both runs.
At tick 8068 the condition no longer held (the building had been set down beside an enemy base and was lost, as in `prim-m1`), and he arrived all the same: an order that is paid goes on.

**Builds.** The pushed plugin code ran in `prim-m2` (commit `5e11724`, DLL sha256 `3f64ad0f`, Death Guard with the models and muzzles of 2026-12-30): a person's slot with the button grey, still grey
with a Daemon Pit that is not upgraded, lit after the upgrade, 1200 and 150 paid, a game saved and loaded with him on the field, his fall, 1200 and 150 paid again; the Medium computer player in slot 3
(gifts of 900 and 130 every 30 s) saved for him from tick 4311 and had bought him by 4801. No plugin fault. `prim-m1`, the run before it, set the pit down beside an enemy base:
it was gone before the purchase, the button stayed grey and the order was not paid.
The runs above are from before the merge: `prim-p5` (Death Guard, a person: grey button, both purchases), `prim-g7`, `prim-g6` (Sisters, won before
Medium had the money) and the replay on `62287603`; `prim-p3` (the same for the Eldar) and `prim-a6` on `b6a62f7d`, with an empty line in the tooltip while
he lives. Fights on `9084d745`. `prim-p1`, `prim-p2` on `54f719af`, `prim-g2` on `c0274a44`, `prim-g4` on `d0fc512e`, `prim-g5` on `4f927c0e`: earlier states of the computer player's saving,
the same button. To repeat: `tools/primarch_test.sh player|ai|gifts ...`.
Staged: money as a gift, the building set down by script (its upgrade is bought), orders by script through the calls the buttons make, his fall.

Not proven, or open:

- Clicking with a mouse, a person's whole match with him, an online match.
- The headquarters' menu is filled on a selection, a purchase or a finished unit [code]: still selected when the upgrade is ready or he falls, the button may stay grey until something
  else was selected. Not tried.
- A computer player buying him a second time after a fall: allowed, not seen.
- The tooltip's text was read in the game for the Death Guard and the Eldar; the other packs' building names come from the same code and their own tables.

## Result of steps 2 and 3: the avatar as a purchase

*(State of 2026-12-29, with a placeholder. Since step 7 he comes out of the belfry only.)* The plugin code and the new keys are on `main`; the Death Guard pack is unchanged. `tools/avatar_pack.py` makes a
test copy of the pack that sells a placeholder at the headquarters: the Plague Hulk's model at 9 m instead of 5 m, on the rules of the
Redemptor Dreadnought. His numbers (1500 requisition, 300 power, 60 s, population 40, upkeep 150 and 6 a minute) only serve the test.

![Headquarters before the purchase, while he is built, his panel, headquarters while he lives; he walks, fights, and stands idle after his death (two pictures)](img/avatars-placeholder.jpg)

**Three new keys in `units.json`**, for any unit of any pack (README, "Unit numbers"): `population`, `upkeep` and `limit`. The plugin and
`tools/pack_check.py` refuse bad values.

**The limit** is the game's own condition `IsLimitedUnitSpawnable`; the Necron headquarters uses it. It puts the unit into
`LimitedUnitSystem`, which counts what is on the field and what is in production. `HasUnitAmountCondition` could count too; it was not needed.

Run `av2-c`, read from the running battle:

| Moment | On the field / in production | Can be bought | Population used | Requisition a minute: upkeep, net | Power a minute: upkeep, net |
|---|---|---|---|---|---|
| before | 0 / 0 | yes | 7 of 200 | 18, +292 | 0, +15 |
| in production | 0 / 1 | **no** | **47** | 18, +292 | 0, +15 |
| on the field | 1 / 0 | **no** | 47 | **168, +142** | **6, +9** |
| after his death | 0 / 0 | yes | 7 | 18, +292 | 0, +15 |
| bought again | 0 / 1 | no | 47 | 18, +292 | 0, +15 |

- Population is taken with the order, upkeep only once he stands on the field. The game's top bar shows the same: `+142 (167)`, `+8 (6)`.
- Further orders were not paid for: 6 ticks after the purchase, once in each of 100 ticks around the moment he came out, and while he
  lived. After his death two orders in one tick gave one avatar and one payment.
- His button is grey while he is built or lives. After his death it is back (the headquarters was selected anew for that picture).
- The keys work on other units too: the plain squad takes 7 by a `stats` rule, and Mortarion, who had no population entry, takes 20 with
  an upkeep of 90 (47 to 67 used, 168 to 258 upkeep).

### Question 4: card and voice yes, death clip no

- **Card:** the tall card in the headquarters and the queue, the cut-out and his name in the unit panel, the card in the squad bar.
- **Voice:** spawn, move, enemy seen and under fire, from the Nurgle herald's lines `voices.json` gives him.
- **Death clip: none.** He stood in his idle clip for about 6 s after his death, then the donor's wreck blew up and he was gone. The model
  has a `die` clip, but our plugin plays it only once the dead unit's entity is gone [code], and here the entity was still there: at his
  death the log shows a new overlay on the same entity, in its idle state. Probably the Redemptor Dreadnought keeps its object for its own
  wreck animation [inferred], and being no hero has nothing to do with it. Not every vehicle does this: the Tyranids' Ravener, on the Ork
  Squighog, plays its death clip (`abi-11-player`). Other walkers and tanks were not checked; no log under `out/runs/` names a dying one, so
  they may have the same fault. **Fixed 2026-12-30** for every vehicle of all
  three donors, not by changing the avatar: [vehicle-deaths.md](vehicle-deaths.md). All of them had the fault, the Ravener too. The films there
  show the Redemptor with the Chaos dreadnought and the Eldar wraithlord; the avatar himself was not filmed again.

| Run (`out/runs/`) | Build | What for |
|---|---|---|
| `av2-c` | commit `a8047d5`, DLL sha256 `a4b087b4`, on `ai` | everything above |
| `av2-b` | DLL `dc9b6cf4`, the same change before it was merged with the abilities work, on `mars` | the same script: same numbers at the same ticks |
| `av2-a` | first build | first try, no close pictures |

To repeat: `tools/avatar_test.sh <death guard repo> <out dir>`. Staged: 7,000 requisition and 1,500 power as a gift, orders by script through
the calls the buttons make, the Orks he fights, and his death (health pushed down, not enemy fire).

Not proven, or open:

- Clicking the button with a mouse, a person playing with him, an online match, a saved and loaded battle.
- The population cap turning him down: 200 was never full.
- The tooltip should say "Build limit: 1" [code]; nobody has hovered over the button.
- The limit counts unit ids. A unit whose upgrade turns it into another unit would get round it, so the placeholder has no upgrades to buy.
- Computer players: they never buy units added through `offers`; the avatar they get from the tower (step 5).

## Result of step 4: the building

**The whole way works in the game: squads go in, the meter fills, the avatar comes out, and a tower that falls first takes everything with
it.** *(State of step 4, with placeholder looks; the pack has it since step 7.)* `tools/avatar_pack.py --belfry` makes the test copy of the Death Guard pack: the
Rotting Belfry with the look of the pack's fortress tower at 20 m, the avatar with the Plague Hulk's.

![Build menu, message, panel, meter, card, the enemy's view, the avatar, a tower falling, after loading](img/avatars-belfry.jpg)

**Question 2: yes, a pack can offer a building its donor does not have.** The Daemon Pit's donor is copied a second time, with its
construction option, under an id of its own (`bdg_dgu_belfry_s1`, `con_dgu_belfry_s1`). It is an entry of its own in the build menu, goes on
the same building places and is dropped by the same transport. It sells, researches and upgrades nothing. The fallback (an upgrade of the
Daemon Pit) is not needed.

**Question 5: the meter is the avatar's own production.** `plugin/Altars.cs` starts it with the first squad and holds it where it is until
the next one. So the game itself saves it, draws its bar over the tower and in the panel, brings the avatar out, counts him, and drops him
when the tower falls. The last 30 s run by themselves: that is the bell.

| Rule (decided 2026-12-30) | Seen in the game |
|---|---|
| 800 requisition, 120 power, 60 s, after the upgraded Daemon Pit | grey entry with the reason in red; 960 ticks from site to finished |
| One at a time, none while the avatar lives | grey entry; an order that comes through all the same is taken back 4 ticks later at most, and the money is what it was before (table below) |
| Any infantry squad, by right click, gone for good | by the order and by the right click's own code; one order is enough, also close to the tower (below). Bloat-drones stay outside |
| A commander stays outside | Lord of Contagion attached to Plague Marines: they go in, he stands beside the tower |
| Full at 1500, less for men lost | Poxwalkers 262, Plague Marines 460, with or without a commander (2 of 5 alive: 184), Blightlords 750 (4 of 5: 600) |
| Bar over the tower, number in the panel | `Rotting Belfry: 262 of 1500`, the bar, and `17%` on his card in the squad bar |
| Bell of 30 s, the fall still stops him | tower destroyed 420 ticks into the bell: no avatar, nothing left in production |
| Message, mark on the map, visible to all from the start of construction | seen from slot 1 with a tower of slot 2 in the fog: message, mark, the tower itself, its panel |
| Saving with the meter part full | 975 of 1500 before; the same after loading in the same session and after a fresh start of the game; then filled, and he came |

- **What a squad is worth:** the highest price at which a building of the pack sells it. The upgraded barracks sell Poxwalkers for 225
  instead of 262, and the game does not remember what was paid.
- **The build menu is only a menu.** The game does not check a building's conditions again when the order arrives, so the plugin does it.
  Two orders in one tick cannot give two towers either.
- **A refused order costs nothing and earns nothing.** The game itself pays back half of what was paid when a building site is removed
  (`ConstructionSiteRemovedRefundPercentage`, 0.5) [code, game]; the plugin adds the other half. Until 2026-12-31 it added the whole price, and
  every refused tower earned the player 400 requisition and 60 power.
- **One right click is enough.** The game ends the order where the squad's path ends, 4.2 to 4.5 m from the tower's outline where that was seen,
  and then gives the squad the order of its stance (Defensive), which is none of the player's [code, game]. The plugin took a squad in from 5 m on,
  looked every quarter of a second, and took "Defensive" for another order. So a squad whose walk ended between two looks stayed outside (Blightlords
  in `alt-det3`), and so did one that already stood where its path ends: its order was over in the tick it was given (`alt7-all`). Now the plugin
  notes the order itself, looks every tick, and takes in a squad that has arrived. One that gets another order on the way stays outside.
- **The queue's cancel button does nothing here.** It would throw away everything given.
- The bell is a sound of our own, made by the plugin, through the game's mixer: once for each squad, every 3 s while it tolls.
- Computer players: step 5, below.

| Run (`out/runs/`) | Plugin (DLL sha256) | Shows |
|---|---|---|
| `alt9-all` | `b3a746ce`, the plugin with the three repairs | everything in the table above but the next lines, and the money below |
| `alt10-all` | `88a02aad`, the same merged with `main` (commit `f189871`) | the same match once more, same result |
| `alt-det6` | `b3a746ce` | a recorded battle and its replay |
| `alt8-near` | `c037b047`, the same with more log lines | eleven squads set down 3 to 11 m from the tower on three sides, one order each, all taken in |
| `alt6-all` | `3419b8fd` | the same match before the three repairs |
| `alt3-bell` | `7517767e` | the tower falls while the bell tolls |
| `alt3-enemy` | `7517767e` | what the enemy sees |
| `alt3-save`, `alt4-load4` | `7517767e`, `92534c23` | saved and loaded in one session; the same save after a fresh start |
| `alt-det4`, `alt-det3` | `3419b8fd`, `40f2c985` | recorded battles and their replays, before the repairs |

The money at a refused order, from `alt9-all` (requisition / power; income goes on in the 20 ticks between):

| Refused because | Before the order | After it |
|---|---|---|
| the Daemon Pit is not upgraded | 9438.9 / 1502.0 | 9443.8 / 1502.3 |
| there is one already (two orders in one tick, one is carried out for 800 / 120) | 18568.6 / 2991.5 | 17773.4 / 2871.8 |
| the avatar lives | 18466.8 / 2916.7 | 18467.6 / 2916.9 |

Between `7517767e` and `3419b8fd` only what a squad is worth (now the highest price) and the text on the avatar's card changed here; the rest came from other
work on `main`. The pictures are from `alt4-all` (`92534c23`), `alt3-enemy` and `alt4-load4`. No run had a plugin fault. The three
repairs after `3419b8fd` (money, commander, one right click) do not touch the bell, saving or what the enemy sees; those runs were not repeated.

**A recorded battle with a sacrifice replays the same** (`tools/determinism.sh`, step H, a person's slot and five computer players, all
systems compared every tick): `alt-det6`, 4401 of 4401 ticks, with the three repairs: a tower that falls at 460 of 1500, a second one,
two squads, a cancel order, bell, avatar, a refused third tower. It has the seed and the orders of `alt-det3`, the battle in which the
Blightlords stayed outside from tick 2440 on; now they are in at tick 2437. Before the repairs `alt-det4`, 3201 of 3201 ticks, and `alt-det3`,
4401 of 4401 ticks. An earlier recording (`alt-det2`) parted at tick 2704: there the test
order `fell` had written the avatar's health directly, which is no command and so not in the recording. His death is therefore not covered.

To repeat: `tools/altar_test.sh <death guard repo> <out dir>`, with `WHAT=all`, `near`, `bell`, `save`, `load` or `enemy`. Staged: money as a
gift, squads set down beside the tower, orders by script through the calls the buttons make, the fall by a destroy command.

Not proven, or open:

- A real mouse over the tower: the right click ran through the game's own handler, but with the tower under the cursor set by the test. The
  cursor's picture was not seen.
- Nobody has listened to the bell; the log only says that it played.
- An online match. The marks, lights and squads are worked out in the simulation, so each client should get the same.
- A tower with no way to within 12 m of its outline: a squad that has got as near as it can from farther away is not taken in, and the log says so.
- Fire from an enemy army on the tower, and squads that are shot at on their way in.
- ~~The tower keeps the donor's wreck when it falls.~~ Repaired in step 7.

## Result of step 7: the models

**Approved by the owner on 2026-12-31, looks and sounds ("Yes to all"). Not in 0.7.0: see the top of this page.**

![Draft beside finished model beside the match, for avatar and tower, and the tower's states](img/avatar-last-toll.jpg)

| | The Last Toll | Rotting Belfry |
|---|---|---|
| Height in the game | 12 m | 15 m |
| Triangles | 41,724 | 24,526 |
| Bones | 34, one for each link of his chain | 28, every storey, bell and prop has one |
| Shows | stand (2), walk, two blows, Death Knell, death | goes up piece by piece, water rises with the meter, bells ring, breaks over the pit |

Recipes, clips and sounds: [`art/leaders/`](../art/leaders/README.md). Card, cut-out and the picture in the unit panel come from the finished models.

New in the plugin, off for every model that does not ask for it in `mapping.json` (`plugin/Stages.cs`):

- `"stages"`: the building's model follows the construction, the meter and the bell; it does not grow out of the ground, and it falls by a clip of its own.
- `"cast"`: a clip for an ability. `"quiet"`: the donor's wreck does not blow up under a creature's body.

**Seen in the game** (Death Guard test copy, high stratum map; the test builds had the commits of steps 5 and 6 in them):

- The whole way in one match: built in 60 s, squads go in, the water rises with each, the bell, he comes out of the collapsing tower, walks, strikes, Death Knell, falls.
- Destroyed: no part of the Space Marine building shows. Until now it did, because a lost altar was not recognised as the pack's own building.
- The donor's red lamps, its fuel explosions and the exploding Dreadnought under his body are gone. Dust and splinters stay.
- His own sounds are picked for his shouts (log).

**Not proven:**

- The clouds over the blighted ground are still pale, not green.
- The ringing itself is still the plugin's bell from step 4.
- While his body or a falling tower is still hot (up to 6 s), explosions of other weapons within 18 m of it are not drawn either.
- What the enemy sees of the stages.
- ~~His wargear row shows the donor's gatling gun.~~ Taken off with steps 5 and 6 (`av6-build2`).

Builds: films and pictures come from `out/runs/avart-film3`, before steps 5 and 6 were on `main`. The whole way ran once more with them, `out/runs/avart-main-all` (DLL `25de20e0`);
The pack as it is on `main`: `out/runs/av7-both2` (DLL `c73625c2`; on `main` as `71f316b` with the same plugin source); `av7-both1` (DLL `97678294`) is the same match before the last repair;
a normal Tyranid match before that merge, `avart-main-tyr` (DLL `9cf44d6f`), had no plugin fault.

Films: `tools/avatar_film.sh`, then `tools/stage_film.py`.

### In the pack

![The player's belfry and avatar, he in a passage 16 m wide; a belfry destroyed half built](img/avatar-in-pack.jpg)

The tables that `tools/avatar_pack.py` used to put into a test copy are in the pack now (`units.json`, `names.json`, `icons.json`), with the numbers of steps 5 and 6 unchanged; the tool only copies
the pack, for the test scripts. Death Knell has a picture of the pack's own in place of the Space Marines', and the texts are short enough for the unit panel.

One match with the pack as it is (`av7-both2`, `WHAT=both tools/altar_test.sh`), a person on slot 1 and a Very Hard computer player on slot 3, both Death Guard:

| | Seen |
|---|---|
| Person | belfry ordered and built (960 ticks), four squads in, one of them by the click itself (750, 262, 460, 750), the bell, **The Last Toll at tick 3832**, 40 population and 150 requisition more upkeep |
| Computer player | orders its own belfry at tick 644, gives five squads, **its avatar comes at tick 6580** |
| Narrow passages | he walks through the two narrowest of this map, 16 m and 15 m wide, at his full 4.4 m a second, without a stop. For the path he is a circle of 3.2 m radius, the donor's; no way through that a Dreadnought has is closed to him |
| Other maps | reckoned from the blocked ground of all 31 skirmish battlefields in the dump, not played: no passage narrower than 14 m, but for a dead end of 4 m on Frost Complex. He is 13 m wide with arms and clapper, so they can brush a wall |
| A belfry destroyed half built | the site goes down in its dust and is gone in about 5 s, no avatar in production, a new one can be ordered at once. Half the price came back (400 and 60), the game's own rule for a site that is removed; whether it also holds when enemy fire destroys the site was not tried |

Found on the way and repaired (`Stages.cs`): the half-built tower stood in the donor's fire balls for five seconds before it sank (`av7-both1`).
Staged: money for both, the upgraded Daemon Pit of both set down by the test, squads set down beside the belfry, orders by script, the site's fall by a destroy command; the 15 m passage was walked by a second avatar set down there.
No plugin fault, no simulation fault.
In that match the Death Guard's Chaos Temple was drawn turned by 180 degrees: a `yaw` meant for the belfry only had landed on it too. Found in review and taken out in dow4-death-guard `418967c`; no match since, the entry is again what it was before.

**Art that is not in git and must NOT be in the 0.7.0 zip** (was in `dow4-death-guard/out/`, now in the archive named at the top; made by `tools/avatar_art.py ../dow4-death-guard last_toll rotting_belfry`; the zip takes the whole folders):
`models/avatar.tyrm`, `models/belfry.tyrm`, `cards/avatar.png`, `cards/belfry.png`, `cards/cut/avatar.png`, `cards/cut/belfry.png`, `audio/speech/last_toll/` (32 files) with their entries in `audio/index.json`. There are no `.paint` files: he and the belfry keep their own colours in every scheme.

## Result: The Last Toll's body, from a Tripo model

**For 0.8.0. The owner took the body on 2026-12-31 ("he is good") and asked for green plague fog around him at all times: [below](#his-plague-fog).** Name, sounds, abilities and numbers stay. The Rotting Belfry he
turned down ("the sacrifice building is bad"): [it has a new model](#result-the-rotting-belfry-from-a-tripo-model).
A body from a print kit was finished first and not taken (the owner, 2026-12-31: Tripo for all five); it is on the branches `guo-avatar`.

| | First body | This body |
|---|---|---|
| Triangles | 41,724 | 46,906 (from 1,073,156) |
| Bones | 34 | 39 |
| Shows | stand (2), walk, two blows, Death Knell, death | the same and a third blow, with the left claw |
| Width | 13 m standing | 11.2 m walking, 11.6 m standing, at most 13.2 m in a blow and in Death Knell |
| Army colours | none, his own in every scheme | skin, pads and straps follow the scheme (`avatar.paint`) |

![Tripo model beside finished model beside the match, passage, army colours, fall, unit panel](img/avatar-last-toll-tripo.jpg)

Made with our own tools, no Tripo credits. The bell in the belly and the one on the chain were cut free and swing by themselves, with their clappers. Chain and bell crowns are new.

**Seen in the game** (plugin `9131b73b`, without a window, no plugin fault in any of the three runs):

- `tripo-whole2` (`WHAT=whole tools/avatar_film.sh`): the whole way out of the belfry, from the building site to the collapse; he walks, fights, tolls the Death Knell. World Eaters, Black Legion and
  Thousand Sons colours apply (log: `paint: dgu/avatar in World Eaters: 4096 px`).
- `tripo-blows1` (`WHAT=blows`): all three blows, and the fall.
- `tripo-pass3` (`WHAT=passage`): he walks through the passages of 16 m and 15 m on Labyrinth of Steel and arrives.

**Open:**

- The red stock building that flashed in the films when the belfry collapses was the film camera's timing, not the match; repaired apart from this (#99, `58433c4`).
- No passage of 14 m was walked; the widest clip has 0.8 m to spare there.
- Three of the pack's 10 colour schemes were seen in the game, eight in Blender.
- One run (`tripo-pass2`) never left the lobby on `mars`; the same run again was fine.

**For the other four avatars** (tools and traps: [`art/leaders/README.md`](../art/leaders/README.md), "An avatar from a Tripo model"):

- `onepiece.py`, `weights.py`'s way through the flesh, `anim.py` (chains, bells, clappers, floor, widths) and `avatar_film.sh` are ready. New per model: where to cut, joints, clips, which places take the army's colours.
- The model's own pictures are good enough to keep. They come out too dark and too even from 105 m: lighten skin, and push one strong colour (here the raw wound).
- Look at what is grown together before planning clips. What shall swing has to be cut free; thin links are made new.
- Army colours need large places. Skin alone takes too little of them: pads and straps got a coat.

### His plague fog

**Green plague fog is around him from the moment he comes out until he falls** (the owner, 2026-12-31: "he should emanate green fog pestilence at all times"). It lies low around his feet, stays behind him when he
walks, and some of it sinks out of his belly from under the bell. It is a picture only: no damage, no rule. It follows `OwnEffects` and `MostEffects`, is first in line when there are too many effects, and is
not shown at the lowest effects quality, like every effect of the packs.

![Standing, walking and fighting, from the game's camera and close; after his death the fog thins out and the blight comes up](img/avatar-last-toll-fog.jpg)

- **Made with** `pack/effects.json`, key `aura` ([effects plan](effects-plan.md)): one of the game's smokes at six places, in `#86e040`. An avatar of another pack needs only a line of its own there.
- **Why the old blight was pale:** smoke and steam are drawn in grey, and our colouring left greys alone on purpose (black smoke shall stay black). `greys=1` colours them too. The blight where he falls is now green as
  well (key `fall`).
- **When he falls** the fog thins out in about four seconds. At first it was gone in one picture: the game's own stop takes an effect off at once, so an aura only stops making new particles.
- The orange flash of the donor Dreadnought's explosion, 6 s after his death, lit the whole screen: its lights are off now. A few black scraps of that wreck still flew for half a second: [repaired with #107](#the-leftovers-of-all-five-107).

**Killed in the middle of a paired blow** (he stayed on his feet in `tripo-whole2`): it cannot last in a normal match. The game holds a death back until the paired blow is over; he strikes on with no health left and
then falls. In `fog3` and `fog4` he was brought to 2 to 6 % of his health in the middle of fights with Bladeguard, Assault Intercessors, Terminators and a Dreadnought,
and the enemy did the rest: 27 deaths, and by the log he fell every time, at most 109 ticks (6.8 s) after the last of his health. He stood because the test's own order `fell` gave him a touch of health again each second, which began the wait anew; repaired in `PlayerOrders.cs`.
One thing was wrong in the match too: the blight came where and when he lost his health, up to those seconds before he fell. It now comes where and when he falls (`plugin/Giants.cs`).

The same is on film in `fog-film-whole`: the test killed him in the middle of a blow, he struck on for 133 ticks and fell.

**Seen in the game** (no plugin fault in any run):

| Run | Plugin | What it shows |
|---|---|---|
| `fog-film-fog2` | `acff2bbc` | he stands, walks, fights and falls, each from the game's camera and from close by; the blight; no flash of the wreck |
| `fog-film-whole` | `c1b2533e` | the whole way out of the belfry: the fog starts in the moment he is there; walk, Death Knell, fight, fall, three army colours |
| `fog-cost` | `acff2bbc` | frame times, below |
| `fog-det6` | `c1b2533e` | replay, below |
| `fog-pushed` | `d90e9ee2`, commit `bab864f` as on `main` | he stands, walks, fights and falls once more, after the merge with the effects of the other packs |

**Frame times** (`fog-cost`, on `ai`, 1080p medium, the same saved battle of 12 squads, 16 Ork units and him, windows of 20 s with and without the fog): of six pairs two were disturbed by another program. The other four:
with the fog -2.5, -2.6, +0.8 and +0.9 ms, on average **0.8 ms less**. So the fog costs less than the battle itself varies, and stays inside the limit of 1 ms.

**The replay is the same** (`fog-det6`, `tools/determinism.sh` step H, all systems compared every tick): 2401 of 2401 ticks. Recorded with the fog, played again with `OwnEffects = false`; enemy fire kills him at
tick 573 and the blight comes at 576 in both.

**Between the two builds** an aura was also made to burn off the screen. In the first whole film (`fog-film-whole1`) the film camera saw him without fog while the player's camera looked elsewhere, and a player who jumps to him
would have waited two seconds for it. The six clouds are now always there, last in line when there are too many effects.

**Open:**

- ~~The old belfry stands in until the new one is made.~~ [The new one](#result-the-rotting-belfry-from-a-tripo-model).
- ~~Close up, a few black scraps and a glowing stick of the donor's wreck fly from his body, 6 s after his death. His Death Knell marks its victims with the game's red flames.~~ Both [repaired with #107](#the-leftovers-of-all-five-107).
- Three runs on `mars` hung while the battle loaded (`Could not open file ns:` in the `Player.log` of the one that was kept, never in the good runs). Cause not known; the same runs went through afterwards, two of them on `ai`.

## Result: the Rotting Belfry from a Tripo model

**For 0.8.0, on `main` of dow4-factions and dow4-death-guard since 2027-01-01. The owner took it after the film ("Yes to all"), the puff of steam included.** He had turned the old one down on 2026-12-31 and chosen model B, the plague
cauldron under a giant bell. Name, price, rules, meter, panel and sounds are the old ones. Made with our own tools, no Tripo credits.

![Old model, Tripo model, finished model; the four states from the player's camera; building, avatar, fall; army colours, panel, card](img/avatar-belfry-tripo.jpg)

| | Old belfry | This one |
|---|---|---|
| Size in the game | 18.3 x 16.0 m, 15 m high | 16.2 x 16.8 m, 13 m high |
| Triangles, joints, clips | 24,526, 28, 5 | 37,041 (from 1,165,636), 42, 5 |
| Army colours | none | bells, rim of the vat, collars, banners; gold or steel on clasp, pipes and the bell's rims |

- **Goes up** out of the ground wedge by wedge, then ribs, clasp, chains, bells, slime and the two fires on the stairs.
- **Fills:** empty it is a puddle on a dark floor; the slime rises to the rim, and from a quarter on one pipe after another begins to run. A little green vapour hangs where it runs (`effects.json`, `"filled"`).
- **Full:** the great bell swings towards the stairs and back with its clapper, the small ones ring, the slime boils, the fires flare.
- **Falls:** the clasp breaks, the bell drops into the vat and throws up slime, the ribs come down, the vat bursts and runs out. The same when he comes out.
- The stairs turn to the player's camera (`"front": "camera-round"`). The plugin is the one on `main`, nothing in it was changed for this.

**Seen in the game** (`belfry-tripo3`, `WHAT=altar BHEAD=140 BPITCH=30 RING="worldeaters thousandsons" tools/avatar_film.sh`, plugin `13b908a5`, commit `83bee7e`, no window, no plugin fault): built in 60 s; squads in, meter 750, 1210, 1472,
1500; the bell for 30 s; The Last Toll comes; a second one destroyed; World Eaters and Thousand Sons colours. `tools/film_frames.py` finds no picture that flashes up for one frame. Two runs before it
(`belfry-tripo1`, `belfry-tripo2`) showed the two faults that are repaired: the spill drawn for one frame when the site became the building, and an empty vat that looked half full.

**After the yes, a match on the code that went to `main`** (`belfry-main2`, `WHAT=model tools/altar_test.sh`, plugin `0505afe1`, commit `47299c8`, no window, no plugin fault; the same match before the last merge, `belfry-main1`, went the same way), a person and a Very Hard computer player, both Death Guard:

![A site half built, falling and gone; filled to two thirds, after loading, the bell; the computer player's as a site, filling, after loading](img/avatar-belfry-match.jpg)

| | What happened |
|---|---|
| A site destroyed half built | vat and stairs sink into the dust, the stumps of the ribs are last to go; after about 5 s the place is empty, no avatar in production, a new one can be ordered |
| Computer player | orders its own at tick 644, it stands at 1604, four squads fill it (460, 722, 984, 1500), its avatar comes at 3540 |
| Saved and loaded at 1012 of 1500 | both belfries stand as before with their slime at the old height; two more squads, the bell, The Last Toll comes |

Staged: money, the upgraded Daemon Pit of both and the squads set down by the test, orders by script, the site's fall by a destroy command, the game's own quick save and load in the running match.

**Open:**

- Not seen with this model: a save loaded from the main menu after a fresh start (the old one did, `alt4-load4`), and seven of the pack's ten army colours in the game.

**The white puff of steam in the film is gone**: it was the Space Marine building's own, and since `f3d8ff7` ([found with the Altar of the Four](#result-the-fourfold-and-the-altar-of-the-four-chaos-space-marines-from-tripo-models))
altars keep none of that building's everyday effects. In `belfry-main2` it is in none of the pictures, in `belfry-main1` it still was. The vat's dust cloud in the fall is the game's and stays.

## Result: The Unblinking and the Ring of Obelisks (Thousand Sons), from the Tripo models

**For 0.8.0, on `main` of dow4-factions and dow4-thousand-sons since 2027-01-01. The owner took both after the film ("Yes!"), the red flash of the Gaze included.** Made with our own tools, no Tripo credits.

![Tripo model, finished model, match](img/avatar-unblinking.jpg)

| | The Unblinking | Ring of Obelisks |
|---|---|---|
| Triangles, joints, clips | 46,438, 45, 8 | 30,873, 46, 5 |
| Size in the game | 12 m high, 11.4 to 13.1 m wide in all clips (stand, walk, three blows, ability, death) | 14 m high |
| New against the Tripo model | staff, crystal and two rings of splinters cut free; they turn | two of the nine stones are copies; the lights under and between the stones |
| Army colours | robe, wings, gold | blue stone, gold |

- **The ring fills:** one stone after another lights up and rises off its socket. Full: nine lines of light meet round the crystal and the stones turn. It goes up in pieces (platform, crystal, then the stones come
  down one by one) and falls in pieces (the crystal bursts, the stones break through the middle).
- **His own:** Unblinking Gaze (the button) and Warp Glare (always on), with the numbers of the Death Guard's avatar; blue and violet warp mist, warpfire where he falls, 32 computed sounds.
- **New in the plugin:** the meter's clip may make joints larger, not only move them, and what it lifted sinks back when the building falls. `"front": "camera-round"` turns a round building exactly to the
  player's camera. `tools/avatar_film.sh` shows the building in other army colours with `RING=`.
- **Size only where the meter's clip changes it:** at first it wrote the size of every joint it moved, which would have stopped the mirrors of the Emperor's Children's theatre, which flash by their size. In the ring it
  moves 9 joints and resizes 9.

| Run | Plugin (DLL sha256) | What it shows |
|---|---|---|
| `avts-pass1` | `00ec087e` | he walks through the passages of 16 m and 15 m on Labyrinth of Steel |
| `avts-whole2` | `00ec087e` | the whole way; his fall in full |
| `avts-whole3` | `ee1d6997`, commit `149f204` | the whole way again with the ring facing the camera; meter 750, 1230, 1492, 1500, bell, he comes; log lines of the army colours: ring in two, he in three other schemes |
| `avts-main1` | `300ac73f`, commit `1f4fbd5` | `main` with this work, a person's slot and a Very Hard computer player with a ring each in one match, below |
| `avts-main2` | `28b46407`, commit `9b832ca` | together with The Last Toll's fog from `main`: he stands, walks, fights, uses the Gaze, falls, with his mist; World Eaters and Black Legion in the log, Thousand Sons beside them |
| `avts-main3` | `a8a97f42`, commit `49adf64`, pack `cf8d7d0` | the same with both as they went to `main`; the pack had got effects of its own for its other units in between (#82) |
| `avts-main4` | `06cec95a`, commit `16c496f`, pack `cf8d7d0` | the whole way once more after the repair of the meter's clip (above): half, full, bell, he comes, he falls, a second ring destroyed; the same pictures as in `avts-whole3` |

No run had a plugin fault.

**The computer player uses him** (`avts-main1`; the upgraded Daemon Pit was set down for it and it got 1200 requisition and 200 power seven times): it saved, ordered the ring at tick 644, gave five squads (262, 480, 262, 480, 480),
the bell tolled at 3758, he came at 4240 and struck for the first time at 5907. In the same match the person's slot lost a half built ring, built another, filled it with an order and a right click, and
walked its own avatar from the ring to the passage of 16 m and through it, a second one through that of 15 m. All of it by script.


**Open:**

- ~~The Gaze flashes red on him and on the enemies it hits.~~ Blue now, [repaired with #107](#the-leftovers-of-all-five-107).
- No passage of 14 m was walked; the widest clip has 0.9 m to spare there.
- A computer player that earns the ring without gifts was not seen with this pack, nor whether it rings the Gaze itself. A person's mouse and an online match were not tried.
- Killed in the middle of a paired kill he first ends it, then falls.
- `avts-whole1` never got past loading the map on `mars`, nor did the World Eaters' run of the same second; the same run again was fine.
- The film the owner saw is from `avts-whole3` and `avts-whole2`. After it one line of `effects.json` was taken out; it coloured the Scarab Occult Lord's burst, not this avatar.

## Result: The Fourfold and the Altar of the Four (Chaos Space Marines), from Tripo models

**For 0.8.0, on `main` of dow4-factions and dow4-chaos since 2027-01-01. The owner took both after the film ("Yes to all").** Rules and numbers are The Last Toll's and the Rotting Belfry's.

| | The Fourfold | Altar of the Four |
|---|---|---|
| Triangles | 47,469 (from 921,991) | 40,579 (from 1,116,834 and the new parts) |
| Bones | 35 | 48, every piece and stream has its own |
| Shows | stand (2), walk, three blows, Curse of the Four, death | goes up in 24 pieces; a stream lights up with every quarter of the meter, red, blue, green, violet; the fire grows while the bell tolls; falls in pieces |
| Width | 12.3 m standing, 11.4 m walking, at most 13.3 m in a blow; 16.6 m where he falls | 14 m |
| Army colours | his plates and their gold edges | banners and gold |
| Always about him | a wisp of vapour in each god's colour, under the limb that is his | vapour at the foot of each stream that runs |
| Abilities | Ruinous Presence (always), Curse of the Four (button): Creeping Rot and Death Knell under other names | |

Made with our own tools, no Tripo credits. New in the plugin: `"front": "corner"` in `mapping.json`. The altar shows all four streams at once from one corner, and that corner turns to the player's camera, as near as
quarter turns allow: where the camera looks straight along a building place's edge one side faces it, and the streams beside it are seen on the stairs left and right.

**The white steam beside the altar is gone.** It was the Space Marine building's own: two places near its roof (`VFX/Steam_07` and `_08`, "[Idle] Steam Subtle" in its effect list) are handed to one
shared steam graph when the building appears, so hiding or moving them afterwards did nothing (the two tries at the Rotting Belfry). Now the building's everyday effects (idle, production, research) are taken off the
list before one of them starts (`plugin/DonorEffects.cs`, `FilterBuilding`), only for buildings shown in stages, so for the
other packs' altars too (seen with this one only). Damage stays. This also ends four error lines in the game's log for each altar, about braziers it could not find.

![Tripo models beside the finished ones beside the match; the altar filling, from the player's camera](img/avatar-fourfold-altar.jpg)

**Seen in the game** (without a window; no plugin fault in any run that reached the battle):

| Run | Plugin | Seen |
|---|---|---|
| `csm-whole3` (`WHAT=whole`) | `14ee9892` | ordered and built, four squads in (750, 1150, 1412, 1500), the bell, The Fourfold at tick 2752; walks, Curse of the Four (`ability log`), fights, falls, beside Abaddon; Word Bearers, Alpha Legion, Iron Warriors (`paint: csm/avatar in Word Bearers: 4096 px`) |
| `csm-altar1` (`WHAT=altar`) | `14ee9892` | the building from its front and from the player's camera: built, each stream, full, destroyed |
| `csm-pass1` (`WHAT=passage`) | `14ee9892` | he walks through the passages of 16 m and 15 m on Labyrinth of Steel and arrives |
| `csm-blows2` (`WHAT=blows`) | `3f35a57b` | his blows from close by, then he leaves the fight and falls; no single bright frame any more (`tools/film_frames.py`: largest jump 1.9, before 183) |
| `csm-main1` (`altar_test.sh` `WHAT=both`) | `044939bf` | `main` with this work, a person's slot and a Very Hard computer player with an altar each in one match, below |
| `csm-main2` (`WHAT=altar`) | `044939bf` | the altar again from the same places as in `csm-altar1`: the white steam is gone, all else looks the same ([before and now](img/altar-steam.jpg)); meter 750, 1150, 1412, 1500, bell, he comes; a second one destroyed |

`044939bf` was built from `09a7db2`; what went to `main` after it (`05c0d31`) changed texts only. `3f35a57b` is `14ee9892` with four finished plugin commits of the sister branches (vapour that thins out when he falls, the light of the donor's wreck off, `"camera-round"`).

**The computer player uses it** (`csm-main1`; the upgraded Daemon Pit was set down for it, and it got requisition and power as gifts): it saved, ordered the altar at tick 644, gave five squads (262, 262, 550, 146 for a
squad with losses, 320), the bell tolled at 6238 and The Fourfold came at 6720. The run ended soon after, so its Fourfold was not seen fighting. In the same match the person's slot lost a half built altar, built another,
filled it with orders and a right click (750, 1012, 1412, 1500), and walked its Fourfold from the altar to the passage of 16 m and through it, a second one through that of 15 m. All of it by script.

**Changed after the first film** (`csm-whole1`): the altar had turned a flat side to the camera, with two streams half hidden; his plates took so little of the army's colours that three schemes looked alike; the
spoiled ground was too bright.

**Open:**

- A computer player that earns the altar without gifts was not seen with this pack, nor its Fourfold in a fight.
- His sounds are made and packed, but nobody has listened to them yet; the film has no sound.
- A person's mouse, a saved game and an online match were not tried with this pack.
- No passage of 14 m was walked; the widest blow has 0.7 m to spare there.
- Three of nine colour schemes were seen in the game.
- His skirts dip up to 0.6 units (3.5 m) under the floor as he lies dead; nothing of it shows.
- Two runs on `mars` were lost to the machine: a fault of the graphics driver while the map loaded (`Xid 69`), and a lobby that never started, together with another session's game at the same second.

## Result: The Final Encore and the Mirrored Theatre (Emperor's Children)

**For 0.8.0, on `main` of dow4-factions and dow4-emperors-children since 2027-01-01. The owner took both after the film ("Yes to all").** Rules and numbers are those of The Last Toll and the Rotting Belfry.

| | The Final Encore | Mirrored Theatre |
|---|---|---|
| Triangles, bones | 49,320, 43 | 41,995, 37 |
| Shows | stand (2), walk, three blows (swords, claws, a pirouette with a thrust), Deafening Finale, death | goes up in pieces, its six mirrors light up one by one, they flash while the bell tolls, falls in pieces |
| Size | 12 m high; 10.7 m wide walking, at most 13.4 m in a blow, 14.7 m in death | 13 m high, 14 m footprint; its front turns to the player's camera |
| Army colours | claws, cloth, gold | curtains, stage, gold |
| Abilities | Cutting Reflections (always on), Deafening Finale | |

![Tripo models beside finished models beside the match](img/avatar-final-encore.jpg)

Made with our own tools, no Tripo credits. His fan leaned back in the model and was a thin line from the game's camera; he carries it 15 degrees further forward. The light in the mirrors and on the stage is new.

**Seen in the game** (without a window, no plugin fault in any run):

| Run | Plugin | What it shows |
|---|---|---|
| `ec-whole2` (`WHAT=whole tools/avatar_film.sh`) | `52c335e8`, branch | the whole way from the building site to the collapse, walk, fight, Deafening Finale, fall, beside Fulgrim. Building and avatar in Black Legion and Thousand Sons colours |
| `ec-both1` (`WHAT=both tools/altar_test.sh`) | `52c335e8` | the pack as players get it. A theatre destroyed half built, one built and filled (order and right click), his panel, his way through the passages of 16 m and 15 m. A Very Hard computer player built, filled and used its own theatre and fought with him |
| `ec-blows1` (`WHAT=blows`) | `52c335e8` | blows and fall; six more army colours apply (log: `paint: emc/avatar in Word Bearers: 4096 px`) |
| `ec-main1` (`WHAT=all`) | `ca49e01e` | `main` with this work and the pack's own shots and glows (#82): site, squads in, the mirrors light up, they still flash while the bell tolls (log: `its fill clip moves 13 joints and resizes 0`), he comes, walks, fights, Deafening Finale, falls, a second theatre destroyed |
| `ec-main2` (`WHAT=fall`) | `6019870c`, the plugin's code as on `main` | after the merge with the Chaos Space Marines' avatar: the damaged theatre burns on its wall, then falls; the white steam of the donor building is gone here too |

The film the owner saw is from `ec-whole2` and `ec-blows1`. **Changed after it:** the pack got effects of its own in the meantime (#82), and their fire on damaged buildings hung in the air over the open stage
(`ec-main1`); the theatre has a line of its own in `effects.json` now, with the fire on its wall.

**The same for the other four, for 0.8.0** (`rel080-fire3`, `rel080-alone`, all at 30 % of their health, from three sides and from the game's camera): on the Death Guard's Rotting Belfry and the Thousand Sons' Ring of Obelisks
the fire hung in the air too; both have a line of their own now. The Altar of the Four and the Furnace Arena keep the packs' general places: there the flames touch the model. A flame rises about 2 m, so a place has to lie
on the model over that height, not only at its foot.

![Fire on the damaged Rotting Belfry and Ring of Obelisks, before and in 0.8.0](img/altar-fire.jpg)

**Open:** no passage of 14 m was walked (the widest blow has 0.6 m to spare there). Only Very Hard was tried, not Hard. The theatre's collapse disappears in the donor's dust after about a second. The sounds were measured
(as loud as the pack's other voices), nobody has listened to them. The fan hides most of him from straight behind. The round violet patches on the ground after his death are mist now, [repaired with #107](#the-leftovers-of-all-five-107).

## Result: The Unquenched and the Furnace Arena (World Eaters), from Tripo models

**For 0.8.0, on `main` of dow4-factions and dow4-world-eaters since 2027-01-01. The owner took avatar, building and the fire on his back after the film ("Yes to all").** Rules and numbers are those of The Last Toll and the
Rotting Belfry. Art: `art/leaders/unquenched`, `art/leaders/furnace_arena`. Made with our own tools, no Tripo credits beyond the two models that were there.

![Tripo model beside finished model beside the match; the fire grows with the meter; roar, army colours, beside Angron, the falls](img/avatar-unquenched.jpg)

| | The Unquenched | Furnace Arena |
|---|---|---|
| Triangles, joints | 48,470, 32 | 43,151, 21 |
| Shows | stand (2), walk, three blows, Furnace Roar, death | goes up in pieces, the fire in maw and ring grows with the meter, falls in pieces |
| Size | 12 m high; at most 13.9 m wide at any moment of standing, walking, blows and roar, 15.4 m in death | 16 m high; its front turns to the player's camera |
| Army colours | skin and bronze | banners and bronze |
| Always about him | the furnace burns out of his back, black smoke over it | its chimneys smoke |
| Abilities | Furnace Heat (always on), Furnace Roar | |

**Seen in the game** (without a window, no plugin fault in any run):

| Run | Plugin | What it shows |
|---|---|---|
| `we-whole3` (`WHAT=whole BHEAD=115 RING=... tools/avatar_film.sh`) | `e7d8c56f`, branch | the arena goes up, three squads go in, the fire grows, he comes, walks, roars, fights, falls; a second arena is destroyed; he beside Angron |
| `we-both1` (`WHAT=both tools/altar_test.sh`) | `e7d8c56f` | built and filled by a person; a Very Hard computer player with money and the upgraded Daemon Pit as a gift builds its own, sends four squads in and gets him. He walks through the passages of 16 m and 15 m |
| `we-fire2` (`WHAT=fog`) | `0270ae00` | the fire on his back from the game's camera, in the blows, gone when he falls |
| `we-cost1` | `a16f59e6` | frame times, below |
| `we-main1` | `fea3c3b9` | after the merge with `main`: arena filled while the camera looks elsewhere, he comes, fights, falls twice; he and the arena in all ten army colours (log: `paint: wea/avatar in Night Lords`, `paint: wea/belfry in Night Lords`) |
| `we-main4` | `3fe80a55`, the plugin's code as on `main` | the whole way once more on the code for `main`, every frame of the player's own screen at two of his deaths and at the fall of an arena |

The film the owner saw is from the first and the third. **Changed after it:**

- **The fires throw no light on the ground any more.** The full arena took **3.0 ms** a frame with it and takes **0.44 ms** without; his own two fires 0.6 and 0.1 ms. The limit is 1 ms on average and 2 ms in the busiest
  seconds. From the game's camera the pictures are the same but for a faint red on the stones around the maw. Measured over quiet ground with the fires off and on in turn, 1080p medium, on `ai`, windows of 6 s
  that differ by less than 0.1 ms (`we-cost1`). **His own numbers are weaker:** while he stood there another program disturbed most windows, and they rest on one or two quiet windows each: one without fire (11.65 ms), one with the full fire (12.22 ms),
  two with the fire without light (11.72 and 11.79 ms). In a battle of 12 squads and 16 Ork units the same windows differ by
  2 ms with or without him, so there it does not show.
- **A full-screen flash 6 s after an avatar's death is gone, for all five packs.** The donor Dreadnought's wreck blows up then, unseen since #90. But the game starts that explosion after the plugin's turn in the frame, so
  the player saw it for exactly one frame, orange over the whole screen. The films could not show it, because their cameras draw in the plugin's turn. Now the plugin looks for it right before the picture is drawn
  (`Stages.Late`); before in `we-main2`, after in `we-main4`, every frame of the player's screen compared. The same for the explosion of a falling altar.
- The steam of the donor building beside the arena is gone (#94's repair).

**The odd picture at his death** (film at 120.5 s: the falling pose, the standing one again, then he falls) is the film camera's, not the game's: on the player's own screen he falls without a jump, in both deaths of
`we-main2` frame by frame. Nothing to repair in his clips, which are smooth there.

**Off the screen** (`"filled"`): a building the camera does not look at is not drawn at all, nor is its fire. When the camera comes to it for the first time, the arena stands there **empty for about 0.4 s**: a dark maw and a dull ring, the lava stream flickers, then lava and
flames jump to the 95 % that fit the meter (`we-main1`, meter at 1430 of 1500; its film picture by picture at 32.3 to 33.0 s, and its log: model loaded 08:01:31.301, meter known 08:01:31.686). The cause, read from the code and not
tested: the plugin asks for an altar's meter only once it is drawn for the first time (`Stages.Follow`), and the answer comes from the simulation a few ticks later.

**New in the plugin and the tools, for every altar:** `"joint"` for an effect that a joint of the model carries; `"front": "camera-round"`, `"filled"` and the tools that take their ids from the pack went to `main` with #92.

**Open:**

- ~~A part-filled altar is empty for about 0.4 s when the player sees it for the first time.~~ [repaired with #107](#the-leftovers-of-all-five-107).
- No passage of 14 m was walked. Over a whole swing two of the blows sweep 14.8 and 14.9 m.
- At the game's lowest effects setting the flames are missing, as all effects of ours are; the lava in the maw and the ring still rises.
- Hard was not run, only Very Hard. His numbers were not fought again with this body.
- The sounds are computed and were checked as pictures of their spectrum, not by ear.

## The leftovers of all five (#107)

**On `main` of dow4-factions and the five packs since 2027-01-01, for 0.9.0.** Looks only; all five avatars.

![Before and after](img/avatar-leftovers.jpg)

| What was wrong | Cause | Now |
|---|---|---|
| His ability (Death Knell, Unblinking Gaze, Curse of the Four, Deafening Finale, Furnace Roar) hung **red** flames on him and his victims, his lasting one thin red arrows | the abilities are made from two of the game's, and the sign is an entry in the effect list of the *victim's* model, the same for everybody's abilities | the pack's colour: `"marks"` in `pack/effects.json`, `plugin/Marks.cs` |
| The ground he spoils was **round puffs** beside his soft fog | the game's steam, a small thick cloud at each of 19 places | the smoke of his fog at 15 places; it gathers and thins out instead of being there and gone in one picture |
| **Black scraps** of the stock Dreadnought flew off 6 s after his death | splinters and dust were left alone, for the sake of falling buildings | nothing of the stock wreck is drawn for a creature (`Stages.Late`) |
| At his death the falling pose stood there **for one picture**, then he stood again and fell | the film camera's, not the game's: a camera that draws by itself can get the skin of the frame before. On the player's own screen it never was, frame by frame | the films get one skin per model (`Overlay.OneSkin`, only while a film runs) |
| A part-filled altar stood **empty for 0.4 s** when it first came into view | its meter was asked for only once it was drawn; and a new model was drawn once as it was built, before its first pose | asked for from the moment it stands, also in a loaded battle (`Stages.Seek`), and posed before the first picture |
| White steam of the stock building beside an altar | two entries in the stock building's effect list | gone since `f3d8ff7`; the picture in the Death Guard README is new |

**Whose sign it is:** the message that hangs the sign names the victim, not who did it. So the plugin remembers where such an ability was used and counts the signs near it for its time (45 m and 11 s; for the lasting one
30 m and 7 s) as his. Two of these abilities beside each other: the nearer one counts. In a fight with a stock Terminator Captain who uses the game's own version within those 45 m, his victims get the avatar's colour too
for those seconds; not tried. He himself wears the sign by his model, whoever caused it.

**His bright flash** half a second after the ability is the game's second beat of the same sign. It was there in red (film of the first body, 80 s) and is there in the pack's colour, at about a third of that strength (`light=0.35`).

**What the fog costs.** The first version, as thick as his own, took 5 ms of the graphics card on `mars` and 17 ms on `ai`: every layer of smoke is drawn over the last. It now has about a tenth of the layers.
Measured over quiet ground with all of it on the screen, 1080p medium, windows of 5 to 9 s with and without it in turn: on average **1.1 ms on `ai`** (0.6 to 1.8, `left-cost5`), the old puffs 0.3 ms; a little thicker,
on `mars`, 0.6 ms (`left-cost3`). It lies there for 30 s after an avatar's death, so the limit for the busiest seconds counts, 2 ms.

**Seen in the game:**

| Run | Plugin | What it shows |
|---|---|---|
| `left-csm8` | `51e900b5`, the plugin code of `67a387b` | The Fourfold, every point on the code as pushed: signs, death on the player's screen and in the film, fog, 6 s after it, the altar's first pictures out of view and after two loaded games |
| `left-csm7` | `91e7a40b` | found: a man 24 m away kept a red arrow (the radius was 20 m) |
| `left-dgu5` | `6ab3c95f` | The Last Toll: the same points, and no steam beside the Rotting Belfry |
| `left-tso5`, `left-wea5` | `6ab3c95f` | Gaze and Roar on him and his victims, fog a quarter thicker than now |
| `left-emc6`, `left-csm6`, `left-cost5` | `d0ca0d99` | fog as it is now; its price |
| `left-dgu1`, `left-cost2`, `left-cost3` | trials | the other kinds of fog that were tried |

No plugin fault in any of them. Films: `~/.cache/dow4-build/leftovers/films/` on `ai`. `left-csm5` on `mars` never got past loading the map, as some runs there before; the same order again was fine.

**The replay is the same** (`left-det2`, step H of `tools/determinism.sh`, plugin `9a66876d`): 2401 of 2401 ticks, every system compared. Recorded with the effects, played again with `OwnEffects = false`; he uses the Death Knell at tick 520 and
falls at tick 576 in both. The build pushed
was not recorded again: after that run only drawing code changed (whose sign it is), the packs' colours, and what came in from `main`.

The film script: `WHAT=signs tools/avatar_film.sh`.

**Open:** the signs of the primarchs' and leaders' abilities made from the same two (Corroding Fog, Wall of Noise, Shattering Chord, the Invictor's Fragstorm) are still red: a line each in `marks` would do it. Not tried online.

## Result of steps 5 and 6: the computer player and the numbers

**A computer player builds the tower, gives it squads and fights with the avatar; and primarch, avatar and both have fought armies of their price.** The code is on
`main`, and since step 7 the Death Guard pack uses it. The runs below had a test copy with the placeholder's look.

![Death Knell and Creeping Rot in the panel, the Knell on an enemy squad, a fight, his fall and the blight; the computer player's avatar at the enemy's last headquarters](img/avatars-rules.jpg)

### What he does

| Rule | How | Seen (`av5-rules5`) |
|---|---|---|
| Creeping Rot, always on: 15 m, a little damage every 5 s, -2 armour | a Necron ability of the game, as a copy | `Armor -2` on an enemy squad (`av5-rules2`) |
| Death Knell, button: 40 m, 10 s, every 60 s, 30 % slower, 20 % less damage | a Space Marine ability, as a copy | an enemy squad's speed 5.5, then 3.85. The damage part is in the data; not measured |
| Blows on whole groups, more on buildings | new key `sweep` | first blow at tick 370; the last of four squads within reach gone by tick 688. Buildings: measured by himself in `av6-build2`, see below |
| No charge, teleport, retreat, no guns | the weapons are off, the retreat button is gone, and so is the donor's gun in the WARGEAR row (`"drop"` with `"loadout"`, new) | `members` line, `goes without the button abi_com_retreat`; the row holds only Creeping Rot and Death Knell (`av6-build2`) |
| Blight where he falls: 20 m, 30 s, everybody | new key `fall` | his own Plague Marines 1819, 1704, 1627 health |

`sweep` and `fall` (README, "Unit numbers"; `plugin/Giants.cs`) are the game's own areas of effect, set off by the plugin on the simulation thread. The clouds are pale: a matter for step 7.

### His blows on buildings

`sweep` deals 600 to a fighter and now 1.25 times that to a building; it was 0.4 until the review of 2026-12-31, less than to a fighter, against what the owner had approved. The donor's own
blow counts 0.75 on buildings. Both together, before armour: 821 every 1.5 s on a building, 695 on an ordinary fighter [data].

Measured in `av6-build2`, health once a second, he alone with no other unit near; at the same time troops worth 2764 (two squads of Poxwalkers, two of Plague Cleavers, a Land Raider) on a second headquarters:

| Target | Health | He alone | Troops worth 0.95 x his price |
|---|---|---|---|
| Production building (Space Marine, not upgraded) | 1500 | 3 s | |
| Headquarters (Space Marine) | 15,000 | **39 s** | 127 s |

- A headquarters is armoured: of each 750 it takes 510 to 535.
- With x0.4 the headquarters would last about 99 s, with x1.05, the least that still is "more than on a fighter", about 46 s [reckoned from this run].
- He is not out of the game's range: Helbrutes of his price, striking, would need about 38 s [reckoned from their data, not played]. If 39 s feels too short, `buildings` is the number to change; it does not touch
  the fights against troops.
- An earlier run of the same day (`av6-build1`) gave the same 39 s.

### The computer player (`plugin/AltarAi.cs`), from Hard up

- It wants a tower once the Daemon Pit is upgraded, no tower and no avatar is there, the army is as large as the phase asks for, and it is not saving for the primarch.
  Then it saves, as for the primarch: five minutes at most, then a pause of two.
- It sends in only what the army has beyond the phase's least size, two squads at a time, the nearest first, none that is fighting.
- **What stopped it for five runs:** it saved and never built. The game picks the next building only among those its phase lists (`NarrowDownOptions`) [code], and no phase
  lists a tower. While it saves, the plugin now lets all options through.

| Run (`out/runs/`) | Staged | Seen |
|---|---|---|
| `av5-ai11` | slot 1 Very Hard, slot 3 Medium; an upgraded Daemon Pit set down at 19 s; 600 requisition and 100 power every 30 s for slot 1 | tower ordered at tick 964, four squads given (262, 262, 460, 605), bell at 3072, **avatar at 3556**. He rings the Knell in his first fight at 7465 and stands at the last enemy headquarters when it falls: match won. Medium: no tower |
| `av5-ai13` | slot 1 Very Hard, slot 3 Medium; only money: 400 requisition and 60 power every 30 s for slot 1 | it upgrades the pit by itself, saves for Mortarion first (in production at tick 7746; charge and battle cry used), orders the tower at 8644, gives five squads between fights, **avatar at 15252, both giants alive**. Match won before the avatar met anybody |
| `av5-ai12` | the same with 900 and 130, weaker enemies | won after three minutes, before the pit was upgraded: no giant |

That computer players field a **primarch** at other levels and in other packs was shown in [step 1c](#result-the-primarchs-price-condition-and-computer-players) (`prim-a6`, `prim-g2`, `prim-g4`, `prim-g5`, `prim-g7`).

### The numbers

Worth of the avatar: 2900 (tower 800 + 5 x 120, squads 1500). Of Mortarion: 1950. "Even at" = how much money, as a multiple of his price, a stock army needs to draw level.

| Numbers | Fight | Fights | Even at, real | 95 % range | Won, enemy at 0.8 to 1.25 x | Even at, simulated |
|---|---|---|---|---|---|---|
| **now** (`av5-arena3`) | avatar, mixed army | 24 | **1.23** | 1.03-2.38 | 11 of 14 | 1.11 |
| | avatar, anti-armour army | 24 | **0.91** | 0.77-1.04 | 7 of 13 | 0.96 |
| | both, mixed | 20 | 1.66 | 1.30-5.32 | 12 of 13 | |
| | both, anti-armour | 16 | 1.53 | 1.15-3.17 | 7 of 8 | |
| | Mortarion, anti-armour | 16 | 1.06 | 0.83-2.41 | 5 of 8 | |
| a little less health, stronger blows (`av5-arena4`) | avatar, mixed | 32 | 1.03 | 0.82-1.33 | 10 of 18 | 1.11 |
| | avatar, anti-armour | 32 | 1.11 | 0.83-4.86 | 10 of 17 | 0.92 |
| | both, mixed / anti-armour | 27 / 22 | 1.87 / 1.80 | | 17 of 18 / 12 of 13 | |
| | Mortarion, anti-armour | 22 | 1.02 | 0.83-1.84 | 7 of 11 | |

Mortarion alone against a mixed army: 0.97 (step 1c, 96 fights). Both batches ran with buildings x0.6 in his `sweep`, today it is x1.25; no building stood in any of these fights, so the results hold.

- **He beats a mixed army of his price. Against anti-armour troops he is about even, a little behind, not a clear loser.** The goal was a clear loss; **the owner accepted "about even with
  anti-tank troops" on 2026-12-31**, so his health and his blows on troops stay as they are. The two batches disagree about which side of 1 he is on; the
  simulator puts him just below in both. Against Space Marines he clearly loses (0.51), against Necrons he wins (1.23): their anti-armour units are poor at it.
- **Primarch and avatar together are worth about one and a half times their price.** Mortarion's aura helps him, and the enemy's fire is split. Upkeep (240 requisition and 6 power a
  minute), 60 of 200 population and the tower's risk are not in these fights.
- Nothing the owner set was moved: 1500 in the meter, 800 and 120 for the tower, 40 population, the upkeep, the primarch's price.
- His own numbers, chosen here: 27,950 health, 0.8 x the donor's speed, 0.4 x its blows; `sweep` 600 in 9 m every 1.5 s, buildings x1.25, heavy infantry, vehicles, monsters and heroes x0.05.
  That share is what lets anti-armour troops, who are heavy themselves, stand up to him.
- Half of the fights ran into the limit of 150 s and were judged by the health left.
- **Four batches were fought, two more than agreed** (`av5-arena1` to `4`; one and one repeat were allowed). The first ran before the blows on groups worked and does not count; the
  second showed them far too strong against heavy troops (anti-armour even at 1.49).
- The simulator knows an avatar now (dow4-balance `tools/avatar_calc.py`): on the exact armies of the last two batches it names the same winner in 79 to 88 % of 112 fights. It does not know
  his button, the blight or the primarch.
- **To make anti-armour a clear answer to him**, the simulator suggests 32,500 health, blows x0.35, `sweep` 1200 in 10 m, heavy x0.02: 1.08 against mixed, 0.87 against anti-armour armies.
  Not fought in the game and not adopted: the owner wants no further batch (2026-12-31).

### Builds

| Plugin (DLL sha256) | Runs |
|---|---|
| `55b9147b`, commit `c92c814` (on `main` as `fa53b13`, the same plugin source): `main` with the finished models of step 7, the blows on buildings, the row without the gun | `av6-build2` |
| `2b3ff0d3`: the same before that merge | `av6-build1` |
| `1850fd05`, commit `2b96ed3`: everything here, merged with `main` | `av5-det2` |
| `0ab15932`, commit `dc392a4`: the same before that merge | `av5-rules5`, `av5-ai11`, `av5-ai12`, `av5-ai13`, `av5-det1` |
| earlier states of the same day, the same rules in the fights but for the numbers named above | `av5-arena3`, `av5-arena4`, `av5-rules2`, `av5-rules3` |

No run had a plugin fault. The last code commit, `fa53b13`, was played before its rebase onto a documents-only commit (`av6-build2`).

**Recorded battles replay the same** (`tools/determinism.sh`, step H, all systems compared every tick). `av5-det1`, 7001 of 7001 ticks: a Very Hard computer player builds the tower,
gives four squads and gets the avatar at tick 6456 (upgraded pit and money given at the same ticks in both runs). `av5-det2`, 4001 of 4001 ticks: a person's avatar strikes from tick
453, rings the Knell, falls to enemy fire at 3614 and leaves the blight; avatar and enemies set down by the test. In `av5-det1` the script's order for the person's slot, a squad, was not carried out.

To repeat: `tools/avatar_rules.sh rules|buildings|ai <death guard repo> <out dir>`; `tools/primarch_fights.py plan --avatar`, then `tools/arena.sh`, then `primarch_fights.py report`.

Not proven, or open:

- A person playing with or against him, a mouse on his button, an online match.
- Enemy fire on the tower, and squads shot at on their way in: nobody attacked it in these matches.
- A computer player with both giants and no gift of money. As with the primarch, it depends on how well it does.
- A computer player's second avatar after the first one's death: allowed two minutes later, not seen.
- Death Knell's 20 % less damage in a fight.
- The other four avatars get their own rules with their own tasks.

## Art rules

- **Changed by the owner, 2026-12-31:** the bodies of the five avatars come from Tripo models made from our own written descriptions; `docs/pack-credits.md` says so. Only the finished, baked model goes out.
- Names, buildings and sounds stay original designs. Path and rigs: `art/leaders/README.md`.
- The models now in the commander and primarch tiers stay as they are, with their credits.

## Not in this plan

Other factions' leaders, campaign use. Multiplayer: the meter is part of the simulation, a recorded battle replays the same (step 4); no online match.
