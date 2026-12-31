# A resource of its own for every pack

Game Patch 2 (build 27447005). What the game's code says about how each donor faction earns its faction resource
(read from our Cpp2IL dump: field layouts from `diffable-cs`, method bodies from `isil`, method addresses from the
`il2dump` list), what the plugin does with it (`plugin/Resource.cs`, engine batch 8), and the first tables.
**Nothing here has run in the game yet** except what a line says was proven by the Tyranid plugin's Biomass.
Read with [parity-plan.md](parity-plan.md) section 2 (the design), [native-faction.md](native-faction.md) (why no new
resource type) and [game-mechanics.md](game-mechanics.md) section 3.

## 1. What "the resource" is, per donor

| Donor | Resource type | What the player sees | What it pays for |
|---|---|---|---|
| Ork | `Waaagh` (3) | a meter that spells W-A-A-A-G-H-! (seven letters that fill in turn; shipped steps 5 / 10 / 18 / 28 / 40 / 55 / 70, start 10: DoW-study's numbers, not read by us) | the meter's steps unlock stratagems and abilities; "free at maximum" units |
| SpaceMarine | `CommandPoints` (6) | a counter beside the stratagems (no meter, no steps) | stratagems, paid as the points come in |
| AdeptusMechanicus | `CommandPoints` (6) | the same counter | stratagems |

- **SpaceMarine and AdeptusMechanicus donors:** the resource is command points and nothing else. They are spent on
  stratagems as they come in, so a different income rule changes *how often the pack's player can use a stratagem and
  what kind of play earns it* (holding shrines, losing sisters, killing vehicles), not a meter that fills up. A pack on
  these donors should say so in its README.
- **The AdeptusMechanicus Noosphere is not a resource.** It is not in `ResourceSystem` and the AdeptusMechanicus
  broker never touches it. `NoosphereNetworkSystem` builds networks from buildings: range providers (pylons) connect,
  point providers add points, an accumulator turns the points into a level (`RequiredPointsPerLevel`), and every
  entity inside a network carries a `NoosphereNetworkBuff` of that level (tooltip keys
  `tooltip_noosphere_network_buff_level_{0}_...`). Abilities, upgrades and the skirmish AI's phases ask for a level
  (`condition_has_noosphere_network_level`, `NoosphereNetworkSystem.GetHighestCurrentNoosphereNetworkLevel`). So for a
  Tau-like pack: an income rule can pay command points per pylon owned, but the Noosphere level itself stays what the
  buildings make it; a `resource` block cannot feed or rename it.
- `FactionExtensions.HasResourceType(faction, type)` answers `Waaagh` only for Ork, `Dominion` only for Necron,
  requisition and power for everyone but Necron, and **false for command points for every faction**: the top bar never
  lists command points; the counter is part of the stratagem panel.

## 2. The audit: every way a donor earns its faction resource

All three brokers derive from `AbstractFactionResourceBroker` (one field, `BattleSlotId`); `ResourceSystem` calls
`Plan`, `HandleMessages` and `FinalizeTick` of every slot's broker every simulation tick (16 a second). Rewards come
from one global asset, `ResourceConfiguration.MainResourceConfig` (shared by all slots, never edited by the plugin).
Every grant below is a call of `ResourceSystem.GrantResource(slot, type, reason, amount, ...)`.

### Ork (`OrkResourceBroker`, grants `Waaagh`)

| Method | When | Reward | Reason | Cut per slot |
|---|---|---|---|---|
| `FinalizeTick` | every tick | none: adds this tick's damage dealt by the slot's entities that carry the `WaaaghGenerationMultiplier` stat (damage x multiplier, `CombatSystem.FillBattleSlotEntitiesDamageDealtInto`) to `_totalWaaaghDamage` | - | not needed (grants nothing) |
| `Plan` | every tick | for each entry of `_damageThresholds` (from `WaaaghDamageThresholds`): when the total has grown by `Threshold` since the entry last paid, `WaaaghReward`; a non-recurring entry is then released | `DamageThresholdReached` (10) | prefix returns false |
| `OnEntitySpawned` | a model spawned by reinforcing (`EntityType.Model`, `EntitySpawnedSource.Reinforce`) | `AdditionalWaaaghRewards` entry `ReinforcedModel` | `Reinforcement` (8) | prefix returns false |
| `OnVeterancyLevelGained` | a unit gained a veterancy level | `InfantryVeterancy` / `VehicleVeterancy` | `Veterancy` (11) | prefix returns false |
| `OnBattleSlotChanged` | an entity became the slot's (`NewBattleSlotId` = the broker's slot) and is a power node / requisition point | `PowerNodeConquered` / `RequisitionPointConquered` | `Conquer` (12) | prefix returns false |

- The scenario's Waaagh income setting is applied once, in the broker's constructor: every reward it copies is
  multiplied by `GetWaaaghIncomeModifier()` = `1 + BattleSlot.ScenarioModifiers.AllWaaaghIncomeValue`.
- `OnEntitySpawned` has no slot test in its body (the command point brokers' version has one), and its subscription
  (`MessageSubs(MessageLog)`) does not filter either: as read, every Ork slot is paid for every reinforced model of
  any slot. Not tested in the game.
- This is the list the Tyranid plugin switches off for its slots (it also skips `FinalizeTick`); its Biomass grants
  with reason `Kill` in the `Plan` prefix. That is proven in the game.

### SpaceMarine and AdeptusMechanicus (`SpaceMarineResourceBroker`, `AdeptusMechanicusResourceBroker`, grant `CommandPoints`)

The two classes (and `NecronResourceBroker`) are the same code over different reward arrays
(`SpmCommandPointDamageThresholds` / `SpmAdditionalCommandPointRewards`, `Adm...`, `Nec...`). Every reward source
of `CommandPointRewardSources` but one is a method of the broker:

| Method | When | `CommandPointRewardSources` entry | Reason | Cut per slot |
|---|---|---|---|---|
| `FinalizeTick` | every tick | none: adds the damage dealt by all of the slot's entities to `_totalCommandPointDamage` | - | not needed |
| `Plan` | every tick | damage thresholds, as the Ork broker | `DamageThresholdReached` (10) | prefix returns false |
| `OnEntitySpawned` | a reinforced model of the slot; a produced unit of the slot (`EntityType.Unit`, source `Production`) | `Reinforcing` (3); `UnitProduction` (7) | `Reinforcement` (8); `Production` (0) | prefix returns false |
| `OnResourceTickExecuted` | the slot's resource tick | `HoldingResourceNode` (2) x the number of conquerables the slot holds (`ConquerSystem.ConquerableIdToBattleSlotId`) | `Production` (0) | prefix returns false |
| `OnStructureConstructionFinished` | a building of the slot finished | `BuildingConstruction` (5) | `Construction` (7) | prefix returns false |
| `OnStructureRemoved` | a building destroyed by the slot | `EnemyBuildingDestruction` (8) | `Destruction` (13) | prefix returns false |
| `OnUnitRemoved` | a unit killed by the slot | `KillingEnemyUnit` (9) | `Kill` (14) | prefix returns false |
| `OnUpgradeFinished` | a building upgrade of the slot finished | `UpgradingBuilding` (10) | `Upgrade` (6) | prefix returns false |
| `OnVeterancyLevelGained` | a unit of the slot gained a level | `GainingVeterancy` (4) | `Veterancy` (11) | prefix returns false |
| `OnBattleSlotChanged` | a power node / requisition point became the slot's | `ConqueredPowerNode` (0) / `ConqueredRequisitionNode` (1) | `Conquer` (12) | prefix returns false |
| `OnEntityConverted` (AdeptusMechanicus only) | a building of the slot was converted | `UpgradingBuilding` (10) | `Upgrade` (6) | prefix returns false |

- `BuildingIncome` (6) has no handler in the brokers: such income, if any data uses it, would come through a
  building's resource producer (`ResourceSystem.GrantIncome`).
- "The AdeptusMechanicus broker grants command points per Noosphere node" (DoW-study) is not what the code does:
  `OnResourceTickExecuted` counts conquerables (resource points) and is the same function for all three factions.
- `ResourceSystem.GrantResource` itself multiplies **every** command point grant by the slot's
  `CommandPointsGrantMultiplier` stat (`buff_skirmish` gives +60 % in skirmish: DoW-study's number), and
  `AddResourceInternal` drops command points for a slot whose stratagems are off
  (`StratagemsEnabledForBattleSlot`). Both apply to a pack's own rule as well: nothing to do for the scenario
  modifier, and a pack's numbers are *before* the +60 %.
- **Folded code.** In the shipped binary the SpaceMarine, AdeptusMechanicus and Necron brokers share **one native
  function** for each of `FinalizeTick`, `OnEntitySpawned`, `OnVeterancyLevelGained`, `OnBattleSlotChanged`,
  `OnResourceTickExecuted`, `OnStructureConstructionFinished`, `OnStructureRemoved`, `OnUnitRemoved` and
  `OnUpgradeFinished` (same address in the method list; the linker merged identical code). Only `Plan` (and
  `OnEntityConverted`) has an address of its own per class. A Harmony hook on one class's handler is therefore a hook
  for all three factions' slots, and hooking the "same" method on two classes would put two detours on one function.
  The plugin hooks these on `SpaceMarineResourceBroker` only, once, and decides by slot, never by type; the instance it
  is handed may be any of the three, so it reads nothing but `BattleSlotId`. The Ork broker's methods share no code
  with anything.

### Income that is not in the brokers (stays for every slot, pack or not)

Other callers of `GrantResource` (all callers listed from the ISIL): `GrantResourceActionConfigSimulationData.Execute`
(an action in ability / stratagem / building data that grants a resource, reason `CustomEffect`; the Ork banner's
"increases Waaagh when built" is data of this kind and its twin keeps it), `AddResourceAction` and
`SetResourceAction` (scenario scripting), `ResourceFlagpoleValueProvider`, `ResourceDropzoneDrop` (game modes),
`ResourceSystem.GrantIncome` (resource producers), refunds (`Refund`), cheats. None is specific to a faction's
broker, none is cut: a pack with `donorIncome: false` still gets what its buildings' and abilities' data grant.
`ScenarioModifiersConfig.StratagemFrequencyValue` and `WaaaghIncomeValue` have readers we have not traced.

## 3. The `resource` block of `pack.json`

```json
"resource": {
  "name": "Soul Essence",
  "blurb": "One sentence of the pack's own for the meter's tooltip.",
  "donorIncome": false,
  "income": {
    "kill":  { "model": 0.25, "vehicle": 1.5, "structure": 0.5, "manable": 0.25, "hero": 4.0 },
    "loss":  { "model": 0.0 },
    "time":  { "perMinute": 0.0, "perStructure": { "listeningpost": 0.0 } },
    "damage": { "per1000": 0.0 },
    "capture": 0.0
  }
}
```

Every number is an amount of the donor's resource (Waaagh points; command points before the game's own +60 %).
A pack without the block behaves exactly as before. Donors: Ork, SpaceMarine, AdeptusMechanicus (a Necron-donor
pack's block is ignored with a log line: Dominion is not handled).

| Key | Meaning | Where it comes from |
|---|---|---|
| `name`, `blurb` | the resource's name and one sentence about it (section 4) | - |
| `donorIncome` | `true` (default): the donor's income stays and the rule is added. `false`: for this pack's slots every method of the tables above marked "prefix returns false" is skipped; stock slots of the same faction run the game's code | prefix per method; `FinalizeTick` is left alone (it only adds up) |
| `income.kill.<kind>` | per enemy entity the slot's units kill (`model`, `vehicle`, `structure`, `manable` = garrisonable building, `hero` = a downed hero) | `EntityRemovedMessage` with `RemovalType` `FatalDamage`, `AttackerBattleSlotId` = the slot, victim of another player slot (postfix on `StatisticSystem.OnEntityRemoved`, as Biomass) |
| `income.loss.<kind>` | per entity of the slot that dies to anyone but itself | the same message, `BattleSlotId` = the slot |
| `income.time.perMinute` | per minute of simulation | one `Plan` call = one tick = 1/16 s |
| `income.time.perStructure.<stem>` | per minute for every living building of the slot whose id, after `bdg_<pack>_`, starts with the stem (longest stem wins; `listeningpost` counts all three stages, `listeningpost_s3` only the last). A building counts from the moment it is placed | `EntitySpawnedMessage` (postfix on `StatisticSystem.OnEntitySpawned`), `EntityRemovedMessage`, `BattleSlotChangedMessage` |
| `income.damage.per1000` | per 1000 damage as the donor's own broker counts it: the growth of its `_totalWaaaghDamage` (Ork: only entities with the Waaagh stat, times their multiplier) or `_totalCommandPointDamage` (all of the slot's entities) | read in the `Plan` prefix |
| `income.capture` | per power node or requisition point (a building id containing `powernode` or `requisition`) that becomes the slot's | prefix on the broker's `OnBattleSlotChanged` |

How it is granted: everything is collected on the simulation thread and granted in the donor broker's `Plan` prefix
with `ResourceSystem.GrantResource` (kills, losses and captures once a second, time and damage every fourth second),
one call per source that earned something, with a reason the
donor's own broker uses for that resource (`Kill` for kills, `Conquer` for captures, `Production` for time on
command points, `DamageThresholdReached` for the rest; `Kill` on Waaagh is Biomass's, proven). On an Ork donor every
amount is multiplied by the scenario's Waaagh income setting, read once per slot from the broker's own
`GetWaaaghIncomeModifier()`; on command points the game applies its multiplier itself.

`[Test] Resources = false` turns the whole feature off (no rule, no name, no income hooks); with `Census = true` the
meters are still logged, so a run with and one without can be compared.

## 4. Name and HUD

Texts (answered for the local player on a pack slot whose block has a `name`):

| Key | Donor | Answer |
|---|---|---|
| `tooltip_resource_waaagh_title` / `_content` | Ork | `name` / `blurb` (no blurb: the donor's text with the name in place of "Waaagh!") |
| `tooltip_command_point_counter_title` / `_content` | SpaceMarine, AdeptusMechanicus | the same |
| any other key containing `waaagh` (Ork) or `command_point` (the others), and `rec_<donor word>_...` hints (`rec_ork_build_banner` "Insufficient Waaagh!") | | the donor's text with the name put in |
| every borrowed donor text the pack rewords anyway (unit descriptions "Free at maximum Waaagh!", stratagem tooltips) | | the name: the pairs `WAAAGH!`/`Waaagh!`/`WAAAGH`/`Waaagh` (or `Command Points`/`Command Point`) are added to the pack's `words` unless `names.json` already has that word |

The `_content` key of the Ork meter was read in a Census run (`tooltip_resource_waaagh_content`); the `_title` keys
and the command point pair are from the game's string table (`tooltip_resource_{0}_content`,
`tooltip_command_point_counter_title`), not yet seen asked. With `Census = true` every key containing `waaagh`,
`command_point`, `tooltip_resource_`, `noosphere` or `stratagem` now goes to `lockeys.tsv`, so the next run shows
what the game really asks.

The meter's word:

- **Command point donors:** the counter is a number; there is no word on the HUD to replace. The name shows in the
  tooltip.
- **Ork donor:** the word WAAAGH! is not a text but sprites, so it cannot be written at run time. A pack that wants
  its own word supplies pictures named after the sprites, in `packs/<id>/hud/`. In a pack's files that is
  `out/hud/<id>/`: `tools/testrun.sh` and `tools/boxmatch.sh` install it and `tools/package_pack.py` packs it. Pictures derived from the game's sprites are art and stay out of the public pack repositories
  (`out/` is git-ignored). Seven letter slots
  `W A1 A2 A3 G H Exclamation`, each with `WAAAGH!_LetterFill_<slot>_BG`, `WAAAGH_LetterFill_<slot>` (the fill, tinted
  by the game), `WAAAGH!_LetterFill_<slot>_Overlay` and `WAAAGH!_VFXLetterSprite_<slot>`, plus the whole-word
  `WAAAGH_BG` and `WAAAGH_Overlay`. Each letter fills over its own step of the meter, so a seven-glyph word fits best
  (`tools/make_hud.py` makes one from `"word"` in the pack's `hud` block; the Tyranids' BIOMASS is drawn
  on the player's computer by the local conversion and lies in `hud/override/`). `tools/pack_check.py` section 10 finds an Ork-donor pack
  without a word or without its pictures. Without pictures the meter keeps the donor's word in the pack's colours.
- `Hud.cs` now replaces **any** HUD sprite that has a picture `hud/<sprite name>.png`, with or without a `hud` block
  and whether or not the block's name list covers it (same rect, pivot, 9-slice border and pixels per unit as the
  recolour); `hud/<Image object name>.<sprite name>.png` tells apart one sprite used in several places (the unit bar
  frame is sprite `Background` on object `UnitBar`: `UnitBar.Background.png`; the Tyranid plugin's spelling
  `ORK_UnitBar_Background.png`, donor word + object + sprite, is read too). That is the Tyranid plugin's own-art
  path, open to every pack. Log: `hud <id>: N pictures of its own in hud/`, with Census one line per sprite replaced;
  the status line counts `own pictures`.

## 5. Evidence a run gives

With `Census = true`, once a minute:

```
resource dke slot 1: Soul Essence, meter 15.9/70 (step 3 of 7), +4.2 kills (15), +0 losses (0), +0.4 time, +0 damage, +0.5 capture (1) since the last line, donor income calls skipped 1800; totals: kills ..., all 5.8 in 12 grants over 180 s, skipped 2700; Waaagh slot, donor income off, income modifier 1, damage the donor counted 5200; buildings counted: hq x1; 30 buildings followed, 14 resource points seen
resource stock slot 4 (Ork): Waaagh, meter 16/70 (step 3 of 7), damage the broker counted 9000 (+9000 since the last line), meter at the first look 10, 180 s
```

The second kind is written for every Ork / SpaceMarine / AdeptusMechanicus slot without a rule: it is the control,
and the first real measurement of what a stock slot earns (the numbers in section 6 are estimates until then).
At load: `<id>: resource "<name>" in the <Donor> <type> slot: <rule>; donor income off`, `hooked <Class>.<method>
(resource)` per hook, `resource: rules for ...`; at battle start `resource <id> slot N: <name> (<type> slot of the
<Donor> broker): ...`. Faults: `resource: <where> failed: ...` (at most eight lines; a hook that fails lets the
game's code run). `tools/match_summary.py` turns the lines into a `## Resource` section (totals per source with points
a minute, the meter over time, one stock slot of the same resource beside it); `tools/pack_check.py` section 7
checks the block.

## 6. First tables

Not in any pack yet: the pack repositories were not edited. Every number is a first guess to tune from the census
lines. **The stock income per minute is an estimate, not a measurement**: the reward amounts live in game config we
cannot open, so the targets below rest on DoW-study's numbers and on an assumed "fighting minute" of one slot in the
middle of a match: 10 enemy models, 1/3 vehicle, 1/4 building and 1/10 hero killed, 8 own models lost (and
reinforced), 6000 damage dealt, 1/4 point captured, buildings owned 1 headquarters, 3 production, 1 research centre,
1 redeployment building.

- **Waaagh target: about 3.5 a minute.** The meter runs 10 to 70; the Tyranid plugin's note on the Ork broker is
  "+1 per 500 to 1700 damage early on", which at 6000 damage is 3.5 to 12 a minute; the low end is used, so a pack
  fills the meter in about 17 fighting minutes.
- **Command point target: about 0.5 a minute before the game's +60 %** (0.8 on the counter). AdeptusMechanicus by
  DoW-study's numbers: 6000 damage x 0.06 / 1000 = 0.36, 8 reinforced models x 0.012 = 0.10, 1.5 units killed x
  0.042 = 0.06, sum 0.52, plus sources whose amounts are unknown (held points, production, construction, upgrades,
  veterancy). SpaceMarine: 8 x 0.018 + 1.5 x 0.03 = 0.19 plus damage thresholds of unknown size; taken as the same.

| Pack | In the fighting minute |
|---|---|
| Tyranids (as today) | 10 x 0.15 + 1/3 x 1.5 + 1/4 x 2.0 + 1/10 x 3.0 = **2.8** Waaagh |
| Dark Eldar | 10 x 0.25 + 1/3 x 1.5 + 1/4 x 0.5 + 1/10 x 4.0 = **3.5** Waaagh |
| Chaos Daemons | kills 10 x 0.15 + 1/3 x 1.0 + 1/4 x 1.0 + 1/10 x 2.0 = 2.28; losses 8 x 0.15 = 1.2; **3.5** Waaagh |
| Eldar | 0.10 + hq 0.05 + research centre 0.15 + redeployment 0.10 = 0.40; kills 10 x 0.005 + 1/10 x 0.1 = 0.06; **0.46** command points |
| Sisters of Battle | losses 8 x 0.03 = 0.24; redeployment 0.10 + research centre 0.08 + hq 0.05 = 0.23; **0.47** |
| Inquisition | 1/3 x 0.5 + 1/10 x 1.0 + 1/4 x 0.15 + 10 x 0.01 = 0.40; research centre 0.15; **0.55** |
| Chaos Space Marines | 10 x 0.03 + 1/3 x 0.2 + 1/4 x 0.15 + 1/10 x 0.4 = 0.44; capture 1/4 x 0.4 = 0.10; **0.54** |
| Tau Empire | 0.10 + 4 pylons x 0.06 + hq 0.05 + 3 production x 0.03 = **0.48** |

Those were the first guesses. The numbers in use are in each pack repository's own `pack/pack.json` (`resource`),
the one place they live: scaled after the AI matches of 2026-12-25 so a pack lands where its donor does at ten
minutes (a stock Ork slot shows about 40 of 70 on its meter, a stock SpaceMarine slot holds about 7.5 command
points; the meter shows about 2x what a Waaagh rule grants and 1.6x a command point rule, the skirmish bonus).
`tools/pack_snapshot.py <dest> [<pack repo>...]` writes test copies of the packs with the blocks added, for the
`PACKS=` of a test run. Two things the schema does not have and the first-guess
table of the parity plan asked for: "research finished" (Inquisition; stood in for by a rate per research centre
owned) and "in the network" (Tau; every living pylon counts, connected or not).

## 7. Not determined, not verified

- No game run yet: none of the SpaceMarine / AdeptusMechanicus hooks has been called by the game; the Ork ones are
  the Tyranid plugin's pattern on the same methods, with `FinalizeTick` left running here.
- What a stock slot really earns a minute (the census lines will say), the reward amounts and thresholds of
  `MainResourceConfig`, what stratagems cost.
- Whether resource points announce themselves with an `EntitySpawnedMessage` of type `Structure` or
  `ManableStructure` (captures and `perStructure` depend on it: the census line's `resource points seen` says), and
  whether a building upgrade removes and spawns the entity (the `buildings counted` numbers say).
- The title keys of the two tooltips, and whether the command point counter has a tooltip in skirmish at all.
- Saves: since 2026-12-30 a loaded battle has its packs and counts the buildings that stand again (`saved-games.md`). The rule's running sums are not saved; after a load the damage total restarts from the broker's saved value
  and at most one second of pending income is lost.
- A match with the Tyranid plugin installed beside this one on Ork-donor pack slots: both hook the same Ork broker
  methods (each acts only on its own slots).
