# Skirmish AI: where identifiers come from on a pack slot

Engine batch 6. Read from the Cpp2IL dump of Patch 2 (ISIL method bodies; `tools/isil.py <Type> <method>` prints a
method with its calls named, `tools/isil_calls.py <dir>` lists per method the calls and id constants). Nothing in this
file has run in the game yet unless it says so; the run that settles it is at the end.

The two tools need the ISIL dump (`<scratch>/cpp2il/out-isil`) and, for the names of call targets, a method address
list: build DoW-study's `scripts/il2cpp-dump` against the BepInEx pack's `BepInEx/core` (`-p:BepInExCore=<dir>`,
`net9.0`) and run it on a folder holding `GameAssembly.dll` and `DawnOfWar4_Data/il2cpp_data/Metadata/global-metadata.dat`
with output to `<scratch>/il2dump/out` (4 s). Calls to generic instantiations stay unnamed; the common ones here:
`0x1804F6CA0` string equality (after two `LoadAddress [x+0x14]`), `0x182AEA480` two-key dictionary `TryGetValue`,
`0x181F7F0D0` / `0x181F430E0` dictionary lookups, `0x180451710` object allocation, `0x1803E5CF0` write barrier.

A pack slot rides its donor faction: the slot's faction value is the donor's, its units, structures, construction
options, upgrades, research, stratagems and abilities are twins under the pack's ids. The skirmish AI of such a slot
gets identifiers from two sides.

| Side | What | Id space on a pack slot |
|---|---|---|
| The battle | entities of the slot (`ConfigDataProviderSystem.TryGetDataIdentifier`, `UnitSystem.GetUnitIdentifier`), spawn / removal / conversion messages, production options of its buildings, upgrade options of its entities, research options, running productions | **twin** |
| Data | the build order (`GamePhaseSimulationData`, seven per faction, from `GamePhaseSetupSimulationData.GamePhasesPerFaction[faction]`), army compositions (`CompositionSimulationData`, named by the phases), per-unit AI settings (`UnitSettingsSimulationData.IdentifierToUnitSettings`), the base template's build spots (`StructureLegalResults` per plot, made into `PurchaseScheduler.StructureOption`s) | **donor** |
| Code | id constants compiled into the AI (list below) | **donor** |

Wherever a value of one side is compared with a value of the other, a pack slot's AI gets "no".

## The choice: (b), the AI thinks in the pack's ids

Two ways to make the sides meet:

- (a) keep the AI in donor ids and translate at every place where a battle id enters it (the design until now:
  prefixes on blackboard questions, books filed under both ids);
- (b) give the AI of a pack slot its data in the pack's ids (what ModKit's `AiProfiles.cs` does for its factions).

(b) is implemented, because of what the audit shows:

1. **The battle side cannot be enumerated, the data side can.** Battle ids enter the AI through dozens of inlined
   reads (`TryGetDataIdentifier` alone is called from a dozen `Blackboard` methods, plus the agents, `SkirmishUnitStatus`,
   `DeployPlanner`; option models are read through field offsets), and they are compared by inlined string equality
   (`0x1804F6CA0` after two `LoadAddress [x+0x14]`), not through methods a prefix can catch. The data side is four
   objects per blackboard plus the constants, and the constants can be listed with one `grep` over the ISIL.
2. **(a) as it stood was wrong in several places, each found only by reading one more method**: see the "donor ids"
   column below. Three of the hooks of that design translate the wrong way round, a fourth only half.
3. **(b) needs no hot hooks**: the copies are made once per launch, swapped in once per blackboard; one prefix on
   `SkirmishAIPlanner.Plan` (a few calls a second per AI) keeps them in place and writes the census.
4. The translation hooks that exist stay correct under (b): `Hive.Translate` maps any id to the slot's own, so an id
   that already is the slot's passes through. They keep catching the constants that reach a system method.
   (Batch 7: the 51 hooks on the systems' lookups never did translate; see "Batch 7". The typed ones on
   `Blackboard` and the unit agents did.)

What (b) costs: the id constants in code need their own small hooks (below), and a copy can go stale if the game's
data classes gain fields (the copy is made field by field through reflection, so new fields are copied; a new field
that holds ids would stay in donor ids until it is added to `Ai.PhaseCopy`).

Fallback: if the copies of a pack cannot be made, or do not read back the same (`Ai.cs` reads every composition and
list back through the game's own accessors; `CompositionItem`, `CompositionSet` and `PrioritizedOption<string>` are
structs with a text field that the interop layer hands out boxed, so a made-up item is sent through a list first and
its numbers are checked before any text is read), that pack's AI stays on donor ids with the books filed under both,
and `factions.log` says so (`the phase data could not be copied (...)`). `[Test] AiPhases=false` forces that for all packs (comparison runs).

**State after the first match runs (`m02-*`, `m03-*`): every pack is in the fallback.** The made-up
`CompositionItem` comes back from a list as `x0 priority 0`, so no copy is built and (b) has not run in a game yet.
What the tables below say under "Pack ids (now)" is therefore untested; what the fallback does is the "Donor ids"
column plus the bridges of batch 7 (below).

## Audit table

"Donor ids" = the plugin as of `cacbe72` (AI plans in donor ids). "Pack ids" = this batch. OK = both operands in the
same id space. Offsets are `Blackboard` fields unless said.

### Blackboard

| Place | Operands on a pack slot | Donor ids (before) | Pack ids (now) |
|---|---|---|---|
| `_ownedUnitIdentifiers` 0x88, `_ownedStructureIdentifiers` 0xA8, `_ownedUnitConversions` 0x90, `_ownedStructureConversions` 0xB0: filled by `SetupGameStateInfos`, `HandleUnitSpawned/Removed`, `HandleStructureSpawned/Removed`, `HandleEntityConverted` from the entities | keys twin | every entry filed under the donor id too (`Book*` postfixes). Side effect: `FillOwnedUnitIdentifiers` (iterates the keys) hands out every unit kind twice | native; the `Book*` postfixes do nothing for a pack in pack-id mode |
| `OwnsUnit(id)`, `OwnsStructure(id)`: `GetValueOrDefault(table, id)`; `OwnsUnit` also counts running productions by `GetUnitIdentifier(progress)` | table twin, id from the caller | prefix translates the id to twin: OK | OK (prefix passes twin ids through) |
| `ProductionBuildingAgent.ComputeUtilityValue` / `GetOptionUtilityValue`: `GetValueOrDefault([bb+0xA8], option.StructureIdentifier)`, then `TryFindConvertedEntity` | table twin, option from the template | OK only through the double filing | OK |
| `GetDesiredStructureCount`, `TryGetDesiredStructureCount`, `TryGetDesiredFortificationCount(id)`: `GetValueOrDefault(phase table, id)` | phase table donor | **wrong**: the prefix turns the id into the twin, the table has donor keys: always "not listed" | OK (table and id twin) |
| `CanStructureProduceUnit(structureId, unitId)`: structure data by id, compares its production options' unit ids with `unitId` | structure id from the template (donor), unit id from the caller | **wrong**: only the unit id is translated, so a donor building's donor unit ids are compared with a twin id: always false (`ProductionBuildingAgent.GetOptionUrgencyValue` never finds a building urgent) | OK |
| `CanUpgradedBuildingProduceUnit(optionId, unitId)`, `HasPlanned/ConsideredProductionDependants` | upgraded structure from the slot's own option (twin), unit id translated | OK | OK |
| `FindProductionOptions`, `FindAnyProductionOption`, `FindAnyReserveProductionOption`, `AllowedToProduceUnit(id)`, `PostPlanned/ConsideredUnitProduction` | options twin | prefix: OK | OK |
| `TryGetUnitSettings(entity)`: `IdentifierToUnitSettings[identifier of the entity]`; read by `UtilityCalculator` (6 places), `UnitFightsToDeath`, `GetBehaviourUtility`, `HasUnitBehaviourUtilityOverride` | entity twin, table donor | **missed**: every pack unit got the default settings | the shared table gets a twin key per pack unit (same entry as its donor) |
| `IsBuilderUnit(id)`, `IsStructureListeningPost/PowerGenerator/ResourcePoint/CapturePoint`, `IsProductionBuilding`, `IsFortification`, `IsHq`, `FillOwnedNoosphereNetwork*Providers`, `GetOwnedBuilderUnitCount` | look the entity's data up by its id and test its system data | OK (twin data is registered) | OK |
| `TryGetBuilderUnitIdentifier` (phase `BuilderUnitIdentifier`) | donor | used through translated calls: OK | twin |
| Phase advance: `GamePhase<FAC>.IsGameInPhase` (`GetRequiredIncomeProbability`, `GetTargetIncomeProbability`, AdMech: `NoosphereNetworkSystem.GetHighestCurrentNoosphereNetworkLevel`), `SetGamePhase`, `UpdateArmyInfos` | numbers only (income, army count and rating, Noosphere level) | no ids | no ids |

### Purchase agents

| Place | Operands | Donor ids (before) | Pack ids (now) |
|---|---|---|---|
| `PurchaseScheduler.SetupTemplate`: one `StructureOption` (construction id, structure id, costs, position) per legal result of a template plot; `ConstructionSystem.GetConstructionOptionByIdentifier(slot, id)` (also asked by `AbstractBuildingAgent.CollectOptions` for every option, every plan) | template: donor | donor ids; **the system call was NOT translated** until batch 7 (see "Batch 7"): the AI got the donor's construction option, which a pack slot also has | the options of a pack slot are rewritten to twin ids after `SetupTemplate` (also after a load); costs stay the donor option's (a pack's building cost multiplier is not in the AI's estimate) |
| `ProductionBuildingAgent.WantToBuild`: `phase.DesiredProductionStructures.IndexOf(option.StructureIdentifier)` | both data | OK | OK (both twin) |
| `FortificationAgent.WantToBuild`: `_excludeList.IndexOf(id)` (list made in the constructor from `bdg_adm_shieldsmall_s1`, `bdg_ork_cover_s1`), `IsNetworkPointProvider`, `OwnsStructure` | constants donor | OK | the twins of the listed ids are added to the list |
| `NoosphereNetworkAgent.WantToBuild`: `option.StructureIdentifier == "bdg_adm_pylon_s1"` | constant | OK | prefix answers for a twin by its donor id |
| `SteeleAgent.WantToBuild`: `== "bdg_nec_production1_s1"` | constant | OK | same prefix |
| `SteeleAgent.SetAgentActiveStatus`, `Initialize`: identifier of an owned entity `== "bdg_nec_production1_s1"` | entity twin, constant donor | **missed** | **missed** (Necron donor only; no pack rides Necron) |
| `AbstractUnitAgent._unitWhitelist` (0x68, re-read when `Blackboard.GamePhaseRevision` changes), `CanProduceUnit*`, `CombatUnitAgent.ShouldConsiderUnit`, `GetFilteredWhitelist` | phase list, then translated calls | OK | OK (list twin) |
| `PurchaseLord` (army compositions): `TryResolveComposition(id)` = `CompositionSimulationData.TryGetEntry`; `CanPurchase`, `ChooseUnit`, `IsFulfilled`, `RegisterPurchase(unit id)` compare the items' unit ids with the unit whitelist and with what was bought | all data: donor | OK among themselves | each composition a phase names gets a registered copy with twin unit ids (`<id>` with the pack's infix, else `<id>_<pack>`); the phase copies name those |
| `BuildingUpgradeAgent.ChooseBestOption` / `TryFindOption(id)` / `WantToUpgrade(id, entity)`: each id of `phase.DesiredBuildingUpgrades` is compared with the upgrade identifier of the slot's options | phase donor, option twin | **missed**: no production building tier upgrade was ever wanted | OK (both twin) |
| `UnitUpgradeAgent.WantToUpgrade(id, unit)` (`IndexOf` in a phase list), `SetOptionalUpgrade` (a `HashSet<string>.Contains`, read as: the options on offer against `phase.OptionalUnitUpgrades`) | phase donor, option twin | **missed**: no unit upgrade was ever wanted | OK |
| `ResourceUpgradeAgent` (listening post stages, power generators): `ResourceSystem.GetResourceProductionIds`, `AbstractUpgradeAgent.CollectOptions` (`UpgradeSystem.TryGetEntityUpgrades`, `IsAvailableUpgradeOption`, conditions, costs) | no id compare | OK, but there were **no options to collect**: see "Whitelists" | OK |
| `ResearchAgent.FindNextOption`: the research options of the slot's research buildings, `ResearchSystem.CanBeResearched` | no phase list | OK | OK |
| `HeroAgent` (`OwnsUnit`), `BuilderUnitAgent` (`OwnsUnit`), `ReinforceAgent` (entities only) | translated calls | OK | OK |
| `ReserveUnitAgent`: `phase.ReserveUnitWhitelist`, `ReserveCompositions`, `FindAnyReserveProductionOption`; `SetSlotsAvailableStatus`: `OwnsStructure("bdg_spm_redeployment_s1")` | data + a constant through a translated call | OK | OK |
| `ResurrectionAgent.SetResurrections` (a `HashSet<string>.Contains`, read as: `phase.DesiredUnitsToResurrect` against the restorer's production options) | phase donor, options twin | **missed** (Necron) | OK |
| `GamePhaseADM/SPM.GetBuildingUpgradeOptionUtility`: `CanUpgradedBuildingProduceUnit(option, posted unit id)` | posted ids are translated | OK | OK |

### Elsewhere

| Place | Operands | Donor ids (before) | Pack ids (now) |
|---|---|---|---|
| `BombardmentStratagemAgent`, `DropStratagemAgent`: `_whitelist` made in the constructor from `strat_adm_attack_radbombard`, `strat_nec_attack_gravity`, `strat_spm_attack_orbitalbeam`, `strat_ork_attack_rokdrop`; `StratagemAgentContext.FindAvailableStratagem` looks each id up in the stratagem system's own (slot, id) table, not through a method | constant donor, table **donor** (corrected 2026-12-30: the slot's stratagem carries the twin's id, the table entry kept the donor's) | **missed**: a pack's AI never used a bombardment or drop stratagem. With the twins on the lists it chose one and ordered it over and over, and nothing came of it | the twins of the listed ids are added to each agent's list (both modes), and the table knows the twin's id too: [Stratagems](#stratagems-the-slots-table) |
| `TemplateStructureSolver`: `NoosphereNetworkSimulationPlacementRule._forStructureIdentifier = "bdg_adm_pylon_s1"`; `QueryLegalStatus(plot, structure id, slot)` | constant | donor ids asked: OK | prefix asks in the donor id (no caller of `QueryLegalStatus` is named in the dump: the template's stored legal results are what the agents use) |
| `AbstractBuildingAgent.IsRelay`, `IsSteele` | constants | no caller in the dump | no caller |
| `UtilityCalculator`, `CombatTaskForceBuilder`, `AttackAssignment`, task forces | entity ids (ints) and unit settings | unit settings missed (above) | OK |
| `ConstructionScheduler.HandleStructureSpawned` (builder factions): `GetConstructionOption(slot, request.ConstructionOptionId).Data.StructureIdentifier == message.Identifier` (inlined string equality, ISIL 088-126), then the positions | option from the AI's lookup, message twin | **wrong (corrected in batch 7; batch 6 read this as "no string compare")**: donor option against twin structure, the request is never confirmed, the builders leave the ghost | OK when the option is the twin's (lookup translated, or the build spots rewritten); batch 7 also re-announces the spawn under the other id |
| `BuildAssignment.OrderNewConstruction`, `Blackboard.UnfinishedConstructionExistsAt`, `ConstructionScheduler.HandleConstructionFinished` | option ids, entity ids, positions | no string compare | no string compare |
| `SkirmishUnitStatus.GetUnitRating`, `DeployPlanner.TryFindBestPosition` | data of the entity by its id | OK | OK |
| `GameSituationSetupSimulationData` (base attack, base defence situations), `CompositionTiersSimulationData`, `SkirmishAiSettings`, `AIPurchaseSettings`, `DifficultySettings` | no unit or structure ids (a buff id per difficulty) | n/a | n/a |

Id constants in `AI/` (all of them, by `grep` for `"(bdg|unit|con|upg|res|strat|abi)_..."` over the ISIL):
`bdg_adm_pylon_s1` (4 types), `bdg_nec_production1_s1` (3 types, 5 places), `bdg_adm_shieldsmall_s1`, `bdg_ork_cover_s1`,
`bdg_spm_redeployment_s1`, the four `strat_*`. Setup names (`GamePhaseSetupDefault`, `GameSituationSetupDefault`,
`SkirmishAI_UnitSettings_default`, `CompositionTiersConfig_default`) are not faction ids.

## Batch 7: what the match runs corrected

### The lookups by identifier for a slot were never translated

`Hive.Install` hooks every method of `ConstructionSystem`, `ProductionSystem`, `UpgradeSystem`, `ResearchSystem` and
`StratagemSystem` that takes a `BattleSlotId` and a `string` (51 methods). Until batch 7 the prefix was
`SlotArgs(MethodBase __originalMethod, object[] __args)` and wrote `__args[i] = twin`. HarmonyX 2.10.2 (the game's
BepInEx) copies `__args` back into the arguments for by-ref parameters only: `HarmonyManipulator
.EmitAssignRefsFromArgsArray` skips every parameter whose type is not by-ref (read from `0Harmony.dll` with
Mono.Cecil: `get_IsByRef`, `brfalse` to the loop increment). The counter in the status line (`args 672985` in
`m03-tau`, 1.6 million in `m03-eld`) counted array writes that changed nothing. A prefix that changes a by-value
argument needs `ref <type> __N`.

Consequence on a pack slot in the fallback mode: `AbstractBuildingAgent.CollectOptions` and
`PurchaseScheduler.SetupTemplate` ask `GetConstructionOptionByIdentifier(slot, <donor structure id>)` and get the
**donor's** construction option. A pack slot has it: `InitializeConstructionOptions` sets up every option of the
slot's faction, and the pack rides the donor's faction. Its placement effect spawns the donor's structure id, which
the spawn prefix (`ref string __0`, typed, works) turns into the twin. That is why `spawns.tsv` (AutoPlay reads
`SpawnStructureAction._identifier` before that prefix) shows `bdg_adm_pylon_s1`, `bdg_spm_production1_s1` for slot 1
while Player.log says `Trying to spawn Structure with Identifier: bdg_tau_pylon_s1`.

Of the 51 methods the AI itself calls three with ids it holds (named callers in the ISIL):
`ConstructionSystem.GetConstructionOptionByIdentifier` (donor id in the fallback),
`ResearchSystem.CanBeResearched` and `IsOtherResearching` (ids of the slot's own research options: twin already).
The other callers are data conditions and actions (ids from the twin data: twin already), scripts, the campaign AI,
the recommendation list, and the capture of a neutral point (`InstantUpgradeAction` -> `StartInstantUpgrade` with the
donor faction's `upg_<fac>_listeningpost`, which works today through the spawn prefix).

Now: typed prefixes (`Hive.L<slot index><id index>`), `[Test] SlotLookups`:

| Value | What translates |
|---|---|
| `construction` (default) | `GetConstructionOptionByIdentifier`, `TryGetConstructionOptionByIdentifier`, `TryGetConstructionOptionId`, and only for an id whose twin option the slot has (asked once per slot and id through the game's own lookup; `hive: slot N construction option for <twin>: <option> status <s>; asked for <donor>: <option> status <s>`) |
| `all` | all 51 (untested: changes the capture path above and every script that names a donor id) |
| `off` | none (the plugin as it was) |

Every hooked lookup counts the donor ids it was asked on a pack slot; the census prints them once a minute:
`hive lookups (SlotLookups=...): donor id turned into the slot's own [...]; donor id on a pack slot left as asked [...]`.
The second list is the evidence for what `all` would change.

### Builder factions: the build request that was never confirmed (the Tau slot's phase 0)

Flow in [game-mechanics.md](game-mechanics.md) section 5, "Builder factions". On the Tau slot (AdeptusMechanicus
donor) in `m03-tau`:

1. the AI's option is the donor's `con_adm_pylon_s1` (above); a builder places it; the structure spawns as
   `bdg_tau_pylon_s1` (census: `bdg_tau_pylon_s1 slot 1 entity 1286 'bdg_adm_pylon_s1_preview(Clone)'`);
2. `ConstructionScheduler.HandleStructureSpawned` compares the option's `bdg_adm_pylon_s1` with the message's
   `bdg_tau_pylon_s1`: no request confirmed;
3. the blackboard books the ghost as owned (`owns structures {... bdg_tau_production1_s1: 1 ...}`, `production
   buildings 1` from the first census line on), the agent stops re-requesting, the request is dropped, the builders
   are taken off. Entities 1286 (relay) and 1300 (production 1) keep their `_preview` visual for all ten minutes; no
   second relay or production building is ever placed (`spawns.tsv`: one `bdg_adm_pylon_s1`, one
   `bdg_adm_production1_s1` for slot 1, against 14 relays and three production buildings for stock slot 2). That the request is dropped and the builders
   are taken off is read from the ISIL (`FlagPendingRequestsUnconfirmed`, `RemoveUnconfirmedRequests`,
   `GetNextNewConstructionTask`), not traced in a run;
4. no relay, Noosphere level 0 (`noosphere 0/0/2` in all ten census lines), phase 0 for the whole match: unit
   whitelist of two, army target 4 met by the four starting squads, nothing to buy. The listening posts
   and generators the slot does get need no builder.

SpaceMarine and Ork build without builders and file no request, which is why those packs play.

Fixes, either one is enough: the lookup now returns the twin option (`SlotLookups`), so option and structure agree;
and `Ai.SiteSpawned` (postfix of `HandleStructureSpawned`, `[Test] AiBuildConfirm`) calls the handler a second time
with the message's identifier swapped to the other id when the first call confirmed nothing for that entity.
`ConstructionScheduler._requests` is a `List<ConstructionRequest>` (48-byte structs: option id 0x4, placed entity
0x20, state 0x24: Unconfirmed 0, Pending 1, InProgress 2, Fulfilled 3); the plugin reads the states from the list's
array, not through the interop wrapper.

A human player on a pack slot does not go through the scheduler: the HUD offers the twin builder's own options
(`unit_tau_datasmith_standard_default` lists `con_tau_*` in the donor dump of `h02`), the option spawns the twin
structure, the construct order is by entity. Not seen in a run: no human-played Tau match is among the runs. With
`SlotLookups=construction` the AI uses the same option, builder and structure as a human would.

### The fallback's bridges (while the phase copy cannot be built)

| Gap (fallback) | Evidence | Batch 7 |
|---|---|---|
| Production building tiers are never bought: `BuildingUpgradeAgent.ChooseBestOption` walks `phase.DesiredBuildingUpgrades` (donor ids) and takes the first id `TryFindOption` finds among the slot's options (twin ids, inline compare) | every pack run: `production buildings 3 (0 upgraded)` to the end with `building upgrades wanted [upg_spm_production2_upgrade1, ...]`; the stock slot of the same match `3 (3 upgraded)` (`m03-eld`, `m02-csm`) | `[Test] AiUpgrades`: the pack's ids are appended to `DesiredBuildingUpgrades` and `RequiredUnitUpgrades` of the phases the pack slot's blackboard uses (`ai <pack> slot N: M upgrade ids of the pack appended ...`). These lists are the donor faction's data, shared with stock slots of that faction: a stock slot walks past the appended ids (it has no such option), the donor's entries stay first. `TryFindOption` is not hooked: its `out PurchaseOption<UpgradeOptionId>` is a struct with a text field, which the interop layer hands out boxed |
| `UnitUpgradeAgent`: `WantToUpgrade(id, unit)` is `IndexOf` in the required list; `ChooseBestOption`, `AllowOption` compare inline | same lists | covered for `RequiredUnitUpgrades` by the same append; `OptionalUnitUpgrades` is a list of `PrioritizedOption<string>` structs: for packs with `"abilities"` in units.json the agent's own sorted copy is rewritten in the pack's ids (`Ai.OptionalUpgrades`, seen in run `abi-12`), for others it stays donor-only |
| `Blackboard.CanStructureProduceUnit(structure id, unit id)`: only the unit id was translated; `ProductionBuildingAgent.ComputeUtilityValue` and `GetOptionUrgencyValue` pass the option's structure id (donor) and a posted unit id (twin) | always false: no production building was ever urgent for a planned unit | `[Test] AiProducers`: both ids in the slot's own |
| `GetDesiredStructureCount`, `TryGetDesiredStructureCount`, `TryGetDesiredFortificationCount`: id turned into the twin, phase table has donor keys | no named caller in the ISIL (the agents read the tables inline, with donor ids: fine) | `[Test] AiDesiredCounts`: asked in the id space of the phase table; no visible effect expected |
| More power generators than the control (`m02-csm` 6 against 3) | not an id gap: census `resource points 4 req 3 power` for the pack slot against `2 req 1 power` for the stock slot; two generators per captured power node against three | nothing changed |

### What one match shows (batch 7)

`tools/matchrun.sh tau out/runs/m04-tau`:

| Question | Line | Fixed looks like |
|---|---|---|
| Do the lookups translate? | `hive: 51 slot lookups hooked, 3 translate a donor id to the slot's own (SlotLookups=construction)`; `hive: slot 1 construction option for bdg_tau_pylon_s1: con_tau_pylon_s1 status Visible; asked for bdg_adm_pylon_s1: con_adm_pylon_s1 status Visible`; `hive lookups (...): donor id turned into the slot's own [Construction.GetConstructionOptionByIdentifier N]` | N > 0; no `none; looked up as asked`; `spawns.tsv` has `bdg_tau_pylon_s1` (not `bdg_adm_`) for slot 1 |
| Is the build request confirmed? | `ai tau slot 1: structure bdg_tau_pylon_s1 entity E spawned as GhostPreview: confirmed a build request` (`... when announced as bdg_adm_pylon_s1` = only the second mechanism matched); census `build requests N (InProgress a, Fulfilled b)`, `build sites confirmed X as asked + Y under the other id, Z not` | X > 0, Z = 0 |
| Does the relay get built, does the network level? | census of slot 1: `noosphere L/required/target (highest reached H)`; `owns structures {... bdg_tau_pylon_s1: n ...}`; plugin census `bdg_tau_pylon_s1 ... 'bdg_adm_pylon_s1_idle(Clone)'` or `_buildup` instead of only `_preview` | L climbs like slot 2's; phase index climbs |
| Are units bought? | census `can produce [unit: option yes/no, allowed yes/no, ...]` per whitelisted unit; `units {...}`; `spawns.tsv` unit rows for slot 1 | whitelist grows with the phase, `option yes` once production 1 stands |
| Building tiers | `ai tau slot 1: M upgrade ids of the pack appended ...`; census `production buildings N (K upgraded)` | K > 0 late in the match, like slot 2 (the AdeptusMechanicus control had `0 upgraded` and an empty wish list in `m03-tau`, so an SM-donor pack shows this better) |

Comparisons: `... SlotLookups=off` (only the second announcement fixes the request), `... SlotLookups=off
AiBuildConfirm=false AiUpgrades=false AiProducers=false AiDesiredCounts=false` (the plugin as in `m03-tau`).

## What still holds donor ids under (b)

| Thing | State |
|---|---|
| `GamePhaseSimulationData` (all id fields: `UnitWhitelist`, `ReserveUnitWhitelist`, `BuilderUnitIdentifier`, `DesiredProductionStructures`, `ProductionStructureToDesiredCount`, `FortificationToDesiredCount`, `DesiredBuildingUpgrades`, `DesiredUnitsToResurrect`, `RequiredUnitUpgrades`, `OptionalUnitUpgrades`, `ArmyCompositions`, `ReserveCompositions`) | copied per pack, swapped into every `GamePhase._config` of a pack slot's blackboard (`Blackboard.SetupGamePhases` postfix: runs in `Initialize` before the books are filled and the first phase starts, and in `Deserialize`) |
| `CompositionSimulationData` | registered copies |
| `UnitSettingsSimulationData` | twin keys added |
| `PurchaseScheduler` plot options | rewritten per pack slot |
| Constants: relay, stele (as a build option), fortification exclude list, stratagem lists, redeployment | covered |
| Constants compared with an owned entity: `SteeleAgent` | **not covered** (Necron donor) |
| A `GamePhaseSetup` other than `GamePhaseSetupDefault` (a scripted scenario may name its own) | copied when the blackboard is first seen, not at battle setup |
| Ids of the donor that have no twin (`unit_com_*`, anything `HiveSkip` leaves out) | kept as they are; `factions.log` lists per phase `donor ids WITHOUT a twin` |
| A saved game made before this batch | its books hold donor ids as well; not handled |

## Whitelists (the `Could not find Whitelist entry for con_<pack>_...` warnings)

Every `BattleSlotConfig` of a scenario carries five lists of `{Identifier, Status}`: `ConstructionWhitelist` (0x78),
`ProductionWhitelist` (0x88), `ResearchWhitelist` (0x90), `UpgradesWhitelist` (0x98), `StratagemWhitelist` (0xA8);
status = Visible 0 / Hidden 1 / Locked 2. Skirmish maps fill them for every slot with the stock ids of all factions
(Labyrinth: 39 constructions, 70 units, 87 research, 425 upgrades, 20 stratagems per slot; all Visible but one
Hidden unit; all 91 AdeptusMechanicus upgrades are among the 425). What the game does
with an id that is not listed:

| List | Reader | Not listed means |
|---|---|---|
| Construction | `ConstructionSystem.InitializeConstructionOptions`: for every construction option of the slot's faction, `FirstOrDefault(entry.Identifier == option)` | the warning, then the option is set up with status 0 = **Visible**. Not a restriction. The game sets twins up for every slot of the donor faction (a twin's `Faction` is the donor's), hence two warnings per twin when a stock donor slot is in the match |
| Research | `ResearchSystem.InitializeResearchOptions` | an asset error (`No Research Whitelist entry found for`), then set up anyway |
| Production | `AbstractProductionSystem..ctor` builds a (slot, id) -> status table | the option keeps its default; pack slots have always produced units |
| **Upgrades** | `UpgradeSystem..ctor` (`InitializeUpgradeOptions`): **if the slot's list is not empty, exactly the listed upgrades are registered** (`RegisterUpgradeOptionModel(slot, entry.Identifier, entry.Status)`); only an empty list registers every upgrade of the slot's faction | **the upgrade does not exist for that slot.** `RegisterUpgradeOptionsOnSlot` asks `TryGetUpgradeOption(slot, id)` for each upgrade of a spawned entity and skips what is not registered |
| Stratagem | `StratagemSystem.RegisterStratagemToBattleSlot` | checked with the donor id before the plugin's `RegisterStratagem` prefix swaps in the twin. The check is fine as it is; the table entry written after it was not: [Stratagems](#stratagems-the-slots-table) |

So on every map that lists upgrades (all shipped skirmish maps), **nothing a pack slot owned could be upgraded**, for
the AI and for a human player alike: a twin listening post found no stage 2, a twin power node no generator, a twin
production building no tier, a twin squad no weapon upgrade. The one upgrade that did work is the first one on a
neutral point (`upg_adm_listeningpost`, shout `action_upg_1` from `bdg_com_requisition_s1`): instant and pre-applied
upgrades (`StartInstantUpgrade`, `StartPreappliedUpgrade`) register a missing upgrade on demand; that this is the
path a capture takes is inferred from the runs, not traced. This is in every AI match run so far
(`out/runs/e16`..`e23`, `h01`, `m01-*`, `m02-tau`): listening posts of a pack slot 1 to 9 per run, stage 2 or 3,
power generators and `production*_s2` never, while the stock slots of the same matches have all of them.

Fix (`plugin/Whitelists.cs`, `Game.SetupBattle` prefix, before the battle and its systems exist): each pack slot's
construction, production, research and upgrade lists get an entry for every twin whose donor is listed, with the
donor's status. Stock slots get the construction entries only (silences the warning, changes nothing else).
`[Test] Whitelists=false` leaves the lists alone.

The Tyranid plugin (`dow4-tyranids`) has the same fault: its runs show `con_tyr_*` warnings and no upgraded Tyranid
structure. Not touched here.

## Stratagems: the slot's table

Until 2026-12-30 no stratagem of any pack did anything: it could be chosen and placed, cost nothing, started no cooldown and had no effect. Fixed in
`plugin/Stratagems.cs`; the fault was there since the first commit (0.1.0 to 0.5.0).

**Cause.** `StratagemSystem.RegisterStratagemToBattleSlot(id, slot)` makes the stratagem through `RegisterStratagem`, where the plugin puts the twin's id
in, and then writes (slot, id) into `_identifierToStratagemId` with its own copy of the id, the donor's. The button, the placing and the computer player send
the stratagem's own id, the twin's. `TriggerStratagemAction.Execute` does not find that in the table and returns without a word, before anything is paid.

**Fix.** A postfix enters the twin's id for the same stratagem; the donor's entry stays. A second one behind `StratagemSystem.Deserialize` does the same for a
saved game that was made without the fix. Do not translate in front of `RegisterStratagemToBattleSlot`: the slot's whitelist holds donor ids.

**A hole in the game's own data (Patch 2).** Every step of `strat_adm_buff_electricity` (Guard: Inspired Volley) pushes with `force_adm_strat_electricity`.
That object ships inside the stratagem's bundle without an address, so the game never loads it as data. The first step throws a `KeyNotFoundException` in the
simulation's tick, does not count as done, and is repeated every tick with everything it did before. **The stock Mechanicus have it too**: a stock slot using it
gave 1429 exceptions and 20 GB of memory within 20 seconds (run `strat-18-stock`, closed by the guard in `boxrun.sh`; the same took the game PC down
earlier that day). The plugin now registers the object from the stratagem that holds it, as soon as a Mechanicus pack is made. In a match with
no Mechanicus pack the stock fault is still there. How it ends without our test hooks on the tick (memory, or the battle just stopping) was not tried.
No other stratagem of the four factions has such a hole.

**Tests.** `tools/stratagem_test.sh <pack id> <out dir>`: a scripted player uses the stratagems, by the mouse of the test's own Windows session (`pick`: the
button, then the ground) or through `Game.TriggerStratagem` (`stratagem`). `[Test] StratagemIds=false` is the plugin before the fix, `StratagemForces=false`
leaves the hole open (only with the memory guard), `StratagemLog=true` logs every use by any slot with price, cooldown and the health around the target before and
35 s after. All runs are in `out/runs/`; build `1e2ef1e5` is the pushed code of this fix (commit `b208d6b`; the last rebase only brought
other people's `Abilities.cs` and `Units.cs`), `de2302e8` the same without a line of the test log and before a merge, `a088f1e0` the last one before the test tools were done.

| Stratagem | By | Paid | Seen | Run (build) |
|---|---|---|---|---|
| Guard, before the fix | mouse, order | nothing | no cooldown, no effect | `strat-03-before` |
| Smoke Barrage | mouse, order | 3 | the squads inside take 0.7 of the damage for 15 s, one outside all of it; same as the stock faction (`strat-29-stock`) | `strat-22-gua`, `strat-31-final` (1e2ef1e5) |
| Earthshaker Barrage | mouse, order | 9 | Orks near the target 5100 -> 2026 health, 360 s cooldown | `strat-24-oldsave`, `strat-31-final` |
| Inspired Volley | mouse | 5 | own army takes 0.5 of the damage for 16 s, no exception | `strat-25-gua`, `strat-31-final` |
| Gun Platform Drop | mouse | 6 | the platform and its crew stand there | `strat-25-gua` (de2302e8) |
| Leman Russ Reinforcements | mouse | 4 | the tank is in the unit bar | `strat-26-gua` (de2302e8) |
| Baneblade Deployment | mouse | 22 | building and tank (7000 health); wants network strength 9 | `strat-27-gua` (de2302e8) |
| Tyranids (Ork rules), all three | mouse, order | nothing: the Waaagh meter is only asked for | Rok Drop slot: Orks 5185 -> 0 | `strat-17-tyr` (a088f1e0) |
| Sisters (Space Marine rules), both | mouse, order | 13 and 2 | the beam kills the squad under it (it hits friends too); Veterancy 1372 -> 1646 health | `strat-23-sob` (de2302e8) |
| Saved without the fix, loaded with it | | 9 | nothing before the load, Earthshaker works after it | `strat-24-oldsave` (de2302e8) |
| Recorded and replayed (`tools/determinism.sh`, step H) | order | yes | two Smoke, one Earthshaker: 3841 of 3841 ticks the same | `strat-mp2` (1e2ef1e5) |

**Computer players.** They use their one bombardment or drop now, about as often as the stock ones. That makes packs a little stronger than in every balance run
before 2026-12-30; no price or number was changed. One match each, so these are samples, not rates:

| Match (slots 1-3 Tyranids, Guard, Sisters; 4-6 Ork, Necron, Ork) | Packs | Stock |
|---|---|---|
| before the fix, VeryHard against VeryEasy (`strat-ai-false`) | the Tyranids order Rok Drop 399 times, 0 carried out | 2 ordered, 2 carried out |
| after, VeryHard against VeryEasy, 2.9 min (`strat-ai-true`) | Tyranids 1 of 1 | 1 of 1 |
| after, all VeryHard, 12.8 min, not decided (`strat-ai-even`) | Tyranids 2 of 2, Guard 1 of 1, Sisters 1 of 1, the last two after 12 min | Ork 2 and 3, Necron 1, all carried out |

Enemy health within 30 m of the target, before and 35 s after, everything in that fight included: Tyranids 2937 -> 2859 and 9204 -> 0, Guard 12630 -> 5644,
Sisters 7390 -> 5392.

**Open.**

- Smoke Barrage shows nothing on Guardsmen: the mist is an effect of the Mechanicus' models (`Shroudpsalm`), the game's own Cadian models have no such entry.
  The protection works. A player may still think that nothing happened.
- After loading a saved game the plugin no longer knows which slots play a pack (`battle slot 1: AdeptusMechanicus`, all slots `stock`). Stratagems work, but
  whatever asks for the slot's pack (computer player, resource, build menu) does not. Older than this fix, not looked into.

## What one match shows

`tools/matchrun.sh tau out/runs/m03-tau` (pack on slot 1, stock AdeptusMechanicus on slot 2 as the control), then the
`## AI` section of `match.md`:

| Question | Line (factions.log unless said) | Fixed looks like |
|---|---|---|
| Are the pack's upgrades there at all? | `whitelists: slot 1 (tau): ... added for the pack's twins: N constructions, N units, N research, N upgrades`; `ai tau slot 1: N of 91 upgrades of the pack are registered for the slot` | N upgrades = 91 and "91 of 91" ("0 of 91" with `Whitelists=false`); Player.log has no `Could not find Whitelist entry for con_tau_` |
| Did the copies get made and read back? | `ai tau: 7 phases of the AdeptusMechanicus build order copied with the pack's ids, N army compositions registered as copies`; per phase `ai tau: phase data gp_...: N ids now the pack's` | no `could not be copied`, no `donor ids WITHOUT a twin` that matters |
| Does the slot's AI use them? | `ai tau slot 1: 7 phases read the pack's copy of the build order`; `ai tau slot 1: build spots: P plots, O structure options, M now name the pack's structures`; `ai tau slot 1: planning in the pack's ids` | present; `switched ... at planning time` would mean the early hook did not act |
| Does it advance like the donor? | one `ai tau slot 1: phase <i> <name>, army ..., income ..., noosphere ..., owns structures {...}, units {...}, wants structures [...], ..., purchases N, last [...]` a minute, and the same for `ai stock AdeptusMechanicus slot 2` | the phase index of slot 1 climbs like slot 2's; `owns` has `bdg_tau_listeningpost_s2/_s3`, `bdg_tau_powergenerator_s1`, `bdg_tau_production2_s1`; `last [...]` names BuildingUpgrade, ResourceUpgrade, UnitUpgrade and Research purchases |
| Side by side | `match.md`: structures per kind and slot, upgrade stages, production buildings, generators, research centres, units | the slot 1 column looks like slot 2's |

Comparison runs: `tools/matchrun.sh tau out/runs/m03-tau-old AiPhases=false Whitelists=false` is the plugin as it was
(`cacbe72`); `... AiPhases=false` alone shows what the whitelist fix does without the AI change.
