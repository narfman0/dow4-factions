# Commander, primarch, avatar: plan (steps 1 and 1b done, the rest not started)

Written 2026-12-29 from the plugin source, a SpaceMarine data dump, the game's class names and old match logs.
Steps 1 and 1b have run in the game on the same day ([step 1](#result-of-step-1), [step 1b](#result-of-step-1b-the-primarch-in-every-match)); **nothing else here has.** Marks: **[game]** seen in a match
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

## What the game and plugin offer

| Need | Found | State |
|---|---|---|
| Buildable primarch | `Hive.OfferHeroes` copies another commander's build option for a hero no building makes [code] | the option is there, but it can only be used for a hero on the slot's list of chosen heroes [game]; the lobby puts one there, `Lobby.SetupBattle` adds the primarch for a person's slot (step 1b) |
| One at a time | the option's `IsHeroUnspawned` condition, rewritten to the pack's own id [data]; behind it `LimitedUnitSystem`, limit 1 per listed hero [game] | works for commander and primarch side by side; avatar is no hero and needs its own limit |
| Limit for the avatar | `HasStructureCondition`, `UnitLimitConditionStates`, `GetUnitCountForBattleSlotWithIdentifier` [name] | to be read |
| Population per unit | `OVERRIDE_KEY_PopulationCost` on a unit [data], `PopulationCostSimulationData` [name]; the plugin does not set it yet [code] | small addition to `units.json` |
| Upkeep per unit | the plugin scales requisition upkeep with `cost` [code] | works; a key of its own would be better |
| Squads into a building | `ReserveSystem.AddUnit` takes a squad off the field, `OrderMoveTo` walks it to an entity (docs/transports-plan.md) [code] | best candidate; share the work with transports |
| Lose the squad, bring the avatar | `DestroyThisUnit`, `AbstractSpawnUnitScriptingActionConfig` [name] | to be tried |
| An extra building | the plugin makes twins of the donor's buildings and construction options only [code] | **biggest unknown** |
| AI | `HeroAgent` keeps one `_heroToSpawn` [code] | plugin work for the second hero and the building |

## Open questions, in the order they can stop the plan

1. ~~Can a slot field a second hero beside the commander chosen in the lobby?~~ Yes, once he is on the slot's hero list too (step 1).
2. Can a pack offer a building its donor does not have (build menu, plot, AI build spot)? Fallback: a seldom used donor building, or an
   upgrade of an existing one, takes the part.
3. ~~Does `IsHeroUnspawned` count a hero who is down but not revived as spawned?~~ No. He can be bought again, and that revives him (step 1).
4. Does the avatar as a non-hero unit get a card, voice and death clip as it should?
5. How are the meter and the "send squads in" order shown? Fallback: a button on the building that takes the nearest squad.

## Steps (Death Guard first)

1. **Two heroes. Done 2026-12-29, [result](#result-of-step-1).** Commander and primarch out together in one match. Answers 1 and 3. *Done when: both seen fighting in one picture, and in the log.*
   **1b. The primarch in every match. Done 2026-12-29, [result](#result-of-step-1b-the-primarch-in-every-match).** Off the lobby's
   commander list, bought beside the commander; persons only, computer players get him with step 5.
2. **Avatar as a plain purchase.** Expensive non-hero unit from an existing building, placeholder body, limit of one. Answers 4.
3. **Population and upkeep** as keys in `units.json`. *Done when: read back in the battle, not only in the stats line.*
4. **The building**, placeholder look. Answers 2. Then sacrifice, meter, spawn, loss when destroyed. Answers 5.
5. **AI.** Primarch first, avatar when it can spare the squads. If it cannot manage sacrifices, its building fills with time instead.
6. **Numbers.** Primarch, avatar and both, each against armies of equal cost; no leader wins alone against equal cost in anti-armour units.
7. **Art**, only once the rules hold: bell-tower and avatar, before/after pictures, owner's approval, then the pack.
8. The other four packs, one at a time.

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
- **Computer players get a normal commander and no primarch** until step 5 (task "Avatars 4"). Before, one with a legion had its primarch.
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
- `av1b-dgu-ai` has 7,897 lines `ManableStructureSystem: We have a unit that does not exist anymore!`. Not from this change: the release
  matches of 0.4.2 and 0.4.7 on the same map (Labyrinth of Steel) have over 2,200 each. Beside them the game complains that a garrison
  with 7 places holds 8 or 9: probably our large squads in a garrison. Not looked into.
- Whether 700 requisition and 60 power is the right price for a hero everybody can now add to his commander: step 6.

## Art rules

- Avatars and sacrificial buildings are original designs: own name, silhouette, colours and emblem. No existing character, kit,
  miniature or other game's model is copied, not even with new geometry. Path and rigs: `art/leaders/README.md`.
- The models now in the commander and primarch tiers stay as they are, with their credits.

## Not in this plan

Other factions' leaders, campaign use, multiplayer sync of the meter (check with the multiplayer branch before step 4 is merged).
