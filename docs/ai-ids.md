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

What (b) costs: the id constants in code need their own small hooks (below), and a copy can go stale if the game's
data classes gain fields (the copy is made field by field through reflection, so new fields are copied; a new field
that holds ids would stay in donor ids until it is added to `Ai.PhaseCopy`).

Fallback: if the copies of a pack cannot be made, or do not read back the same (`Ai.cs` reads every composition and
list back through the game's own accessors; `CompositionItem`, `CompositionSet` and `PrioritizedOption<string>` are
structs with a text field that the interop layer hands out boxed, so a made-up item is sent through a list first and
its numbers are checked before any text is read), that pack's AI stays on donor ids with the books filed under both,
and `factions.log` says so (`the phase data could not be copied (...)`). `[Test] AiPhases=false` forces that for all packs (comparison runs).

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
| `PurchaseScheduler.SetupTemplate`: one `StructureOption` (construction id, structure id, costs, position) per legal result of a template plot; `ConstructionSystem.GetConstructionOptionByIdentifier(slot, id)` | template: donor | donor ids; the system call is translated | the options of a pack slot are rewritten to twin ids after `SetupTemplate` (also after a load); costs stay the donor option's (a pack's building cost multiplier is not in the AI's estimate) |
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
| `BombardmentStratagemAgent`, `DropStratagemAgent`: `_whitelist` made in the constructor from `strat_adm_attack_radbombard`, `strat_nec_attack_gravity`, `strat_spm_attack_orbitalbeam`, `strat_ork_attack_rokdrop`; `StratagemAgentContext.FindAvailableStratagem` looks each id up in the stratagem system's own (slot, id) table, not through a method | constant donor, table twin (the slot registers the twin) | **missed**: a pack's AI never used a bombardment or drop stratagem | the twins of the listed ids are added to each agent's list (both modes) |
| `TemplateStructureSolver`: `NoosphereNetworkSimulationPlacementRule._forStructureIdentifier = "bdg_adm_pylon_s1"`; `QueryLegalStatus(plot, structure id, slot)` | constant | donor ids asked: OK | prefix asks in the donor id (no caller of `QueryLegalStatus` is named in the dump: the template's stored legal results are what the agents use) |
| `AbstractBuildingAgent.IsRelay`, `IsSteele` | constants | no caller in the dump | no caller |
| `UtilityCalculator`, `CombatTaskForceBuilder`, `AttackAssignment`, task forces | entity ids (ints) and unit settings | unit settings missed (above) | OK |
| `BuildAssignment.OrderNewConstruction`, `ConstructionScheduler.HandleStructureSpawned / HandleConstructionFinished` | `ConstructionOptionId`s and the model's data | no string compare | no string compare |
| `SkirmishUnitStatus.GetUnitRating`, `DeployPlanner.TryFindBestPosition` | data of the entity by its id | OK | OK |
| `GameSituationSetupSimulationData` (base attack, base defence situations), `CompositionTiersSimulationData`, `SkirmishAiSettings`, `AIPurchaseSettings`, `DifficultySettings` | no unit or structure ids (a buff id per difficulty) | n/a | n/a |

Id constants in `AI/` (all of them, by `grep` for `"(bdg|unit|con|upg|res|strat|abi)_..."` over the ISIL):
`bdg_adm_pylon_s1` (4 types), `bdg_nec_production1_s1` (3 types, 5 places), `bdg_adm_shieldsmall_s1`, `bdg_ork_cover_s1`,
`bdg_spm_redeployment_s1`, the four `strat_*`. Setup names (`GamePhaseSetupDefault`, `GameSituationSetupDefault`,
`SkirmishAI_UnitSettings_default`, `CompositionTiersConfig_default`) are not faction ids.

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
| Stratagem | `StratagemSystem.RegisterStratagemToBattleSlot` | checked with the donor id before the plugin's `RegisterStratagem` prefix swaps in the twin: fine as it is |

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
