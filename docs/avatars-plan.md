# Commander, primarch, avatar: plan (step 1 done, the rest not started)

Written 2026-12-29 from the plugin source, a SpaceMarine data dump, the game's class names and old match logs.
Step 1 has run in the game on the same day ([result](#result-of-step-1)); **nothing else here has.** Marks: **[game]** seen in a match
of ours, **[code]** read in our plugin or its docs, **[data]** seen in the dump or a log,
**[name]** only the class or field name was seen, **[inferred]** concluded from those, **[owner]** the owner's decision.

## The design

Every Chaos pack gets three tiers of leader. All three may be on the field together **[owner]**, one of each at a time.

| Tier | What | How you get it | When it dies |
|---|---|---|---|
| Commander | a mortal lord, early game | as today | lies there until revived, as today |
| Primarch | very expensive late hero | production building, mostly resources | revived like a commander, at a high price |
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
| Buildable primarch | `Hive.OfferHeroes` copies another commander's build option for a hero no building makes [code] | the option is there, but it can only be used for a hero on the slot's list of chosen heroes [game]; the lobby puts one there |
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

- **Players cannot do it yet.** The second name on the list is put there by the test only. For a release the packs need a mark for the
  primarch, and the plugin has to add him in `Lobby.SetupBattle`. If he stays selectable in the lobby as well, the case "primarch chosen
  there" needs a rule.
- The computer player: `HeroAgent` keeps one hero, and what it picks from a list of two was not tried (step 5).
- The build menu, both cards in the unit bar and reviving on the field were not looked at: the pack was not on the player's own slot.
- What the second purchase cost was not read back.
- The Lord fell too, three seconds before Mortarion. So buying a fallen primarch again was only seen with both heroes down, not while
  the commander still stands.
- For step 6: Mortarion was hard to bring down. With his health set to 0.2 % every second he stood for 25 s, and for 10 s more under kill
  orders. In an earlier run he was back at 10,595 of 17,500 forty seconds after one such push. The cause was not looked for.

## Art rules

- Avatars and sacrificial buildings are original designs: own name, silhouette, colours and emblem. No existing character, kit,
  miniature or other game's model is copied, not even with new geometry. Path and rigs: `art/leaders/README.md`.
- The models now in the commander and primarch tiers stay as they are, with their credits.

## Not in this plan

Other factions' leaders, campaign use, multiplayer sync of the meter (check with the multiplayer branch before step 4 is merged).
