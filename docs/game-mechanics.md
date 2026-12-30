# Game mechanics that matter for packs

Game Patch 2 (build 27447005). Gathered from a review of DoW-study (same build) against our own Cpp2IL dump
(`diffable-cs` fields, `isil` method bodies) and a UnityPy read of the skirmish AI bundle. Little of this has been
run in the game yet. Read with [native-faction.md](native-faction.md) (faction value, brokers) and
[modkit.md](modkit.md).

Each item gives the fact, the class/field names, how sure we are, and where it comes from.

- Confidence: **dump** = checked in our dump (field, enum or method body; "dump (bundle)" = read from the game's
  bundle by us); **theirs** = DoW-study's claim only, not checked by us; **game** = tested in the game. Shipped
  numbers (0.08, 0.7 ...) come from game config we cannot open, so they are **theirs** even when the code is
  **dump**.
- Sources, in [DoW-study](https://github.com/NewbornAI/DoW-study): HB = `notes/hidden-bonuses.md`, FM =
  `notes/faction-mechanics.md`, GC = `notes/game-config-values.md`, AI = `notes/ai.md`, AID = `mod-designs/ai.md`.
  "ours" = found by us while checking.

## 1. Combat math

- **Armour.** Damage multiplier = `1 - clamp(0.08 x max(0, armour - max(0, AP)), 0, 1)`; AP above the target's
  armour adds nothing. Armour caps at 10 (80 % less damage); damage never drops below 10 % of the hit unless an
  invulnerable save cancels it. `ArmorCalculation.CalculateDamageMultiplierFromArmor`,
  `GameConfiguration.DamageReductionPerArmor` / `MaxArmor` / `MinimumIncomingDamageRatio`,
  `UnitSimulationData._armor` (int), weapon `ArmorPenetration`. Formula: dump; 0.08 and 0.1: game (run `tsopass-least`: single
  blows at armour 3 to 9; the 10 % holds for armour and `IncomingDamageMultiplier` bonuses together); 10: theirs. HB 1.1, 1.4.
- **Invulnerable save vs armour.** They never stack: the lower damage of the two applies.
  `DamageModel.ApplyArmorAndInvulnerabilitySave`, `UnitSimulationData._invulnerabilitySave` (0-1),
  `InvulnerabilitySavePenetration` scales the save down. Fields: dump; rule: theirs. HB 1.2.
- **DPS vs signature weapons.** DPS weapons and splash take the save as a flat cut (`1 - save`); signature weapons
  and AoE direct hits roll it as all-or-nothing evasion. `DamageFlags.InvulnerabilitySaveAsDamageReduction` (1) /
  `InvulnerabilitySaveAsDamageEvasionChance` (2), `AoEDirectHit` 4, `AoESplashDamage` 8. Enum: dump; which path
  sets which flag: theirs. HB 1.2.
- **Hit chance.** `P(hit) = 1 - min(1, d / (25 x size)) x (1 - accuracy)`; inside `2.5 x size` every shot hits.
  Only for weapons with `UseSizeAndDistanceInHitChance` set (`WeaponSharedSimulationData`, `HitChance`); weapons
  also carry `HitChancePerSize` and the `AccuracyMultiplier` stat. `CombatSystem.CanHitTarget(targetSize,
  distance, accuracy)`. Formula: dump (ISIL); the flag gate: ours; where `targetSize` comes from: not traced. HB 2.
  For packs: short-range races lose little to accuracy, so `damage` on melee/short-range units counts for more.
- **Splash has no falloff.** Every squad member inside the blast takes the full splash value.
  `CombatSystem.CollectSplashDamage`. Theirs. HB 2. Consequence: units.json "squad x2, hp x0.5" keeps total HP
  against single-target fire but halves the squad's toughness against flamers, grenades and artillery.
- **Melee specialists** take 0.7x melee damage. `UnitSimulationData.IsMeleeSpecialist` ->
  `DamageModel.IsMeleeSpecialist`, `GameConfiguration.MeleeSpecialistMeleeDamageTakenMultiplier`. Fields: dump;
  0.7: theirs. HB 1.3.
- **Charge reach.** A charge adds 4 m of melee range, ramping in over 1 s and out over 3 s.
  `GameConfiguration.ChargeMeleeRangeIncrease` / `ChargeMeleeIncreaseTimeIn` / `TimeOut`. Fields: dump; values:
  theirs. HB 3.
- **Shooting into melee** does 0.7x, but only for weapons with `UsesShootIntoMeleeFightMultiplier`
  (`WeaponSharedSimulationData`; `GameConfiguration.ShootIntoMeleeFightMultiplier`). Fields and gate: dump; 0.7:
  theirs (they call it universal). HB 3. Moving fire (`InfantryMovingDamageModifier` 0.7) looks gated per weapon
  too (`MovingDamageReduction`, `MovingDamageModifier`); not traced.
- **Damage per target class.** Each weapon has `DamageEfficiency.DamageEfficiencies`, one multiplier per target
  `DamageModelTag`: None 0, LightInfantry 1, Infantry 2, HeavyInfantry 3, LightVehicle 4, Vehicle 5, HeavyVehicle
  6, **Monster 7**, Hero 8, Structure 9. The target's class is `CombatSimulationData.Tag`; buff stats
  `Against<Tag>DamageMultiplier` (incl. `AgainstMonsterDamageMultiplier`) stack on top. Enum and fields: dump;
  multiply rule: theirs. HB 3. Clones keep the donor's tag. Not checked yet: whether stock weapons have Monster
  entries other than 1.0 (`DumpFaction`).
- **Stealth is data.** `CombatSimulationData.ConcealedRange` / `InvisibleRange` (buffs `ConcealedRangeBuff`,
  `InvisibleRangeBuff`). Concealed units get `STEALTH_INCOMING_DAMAGE_MULTIPLIER_BUFF_IDENTIFIER` and
  `CombatSimulationData.ConcealedIncomingDamageModifier`; shots at them use
  `GameConfiguration.StealthUnitsVisualHitAccuracyModifier` (0.7). Weapons with `VisibilityRevealer` reveal the
  shooter for a time; the fog spotlight on a hidden attacker does not break stealth; `EnableChaseInFow` is off.
  Fields: dump; behaviour and 0.7: theirs. HB 3, 5.
- **Garrison and cover split.** Damage to a garrisoned/covered unit splits between structure and unit, fallback
  0.5/0.5; weapons, area effects and explosions can set their own `GarrisonStructureDamageFraction` /
  `GarrisonedUnitDamageFraction`. The unit's share is scaled by its `CoverEffectivenessMultiplier` stat (buff
  `CoverEffectivenessMultiplierBuff`). Cover protects through a 220° arc. `GameConfiguration.
  FallbackGarrisonStructureDamageFraction` / `FallbackGarrisonedUnitDamageFraction`,
  `ManableStructureSystem.GetDamageSplit`. Fields: dump; 0.5 / 220° and cover mode 2 (unit takes 0): theirs. HB 1.4.
- **Attached heroes.** 2/3 of damage to a hero with an attached squad goes to the squad; when the squad's health
  ratio is above 1.2x the hero's, 90 % does. `DamageModel.AttachDamageSplit` / `LinkedDamageModelId`,
  `GameConfiguration.AttachmentDamageSplitBiasThresholdFactor` / `BiasedAttachmentDamageSplit`, buff stat
  `AttachmentDamageSplit`. Fields: dump; numbers: theirs. HB 1.5. Scaled hero HP shows less than on paper.
- **Buff stacking.** `Value = (base + abs) x (1 + sum of relative) x (1 + mult) x (1 + volatile mult)`; a result
  whose sign flips clamps to 0. A weapon buff with the same id refreshes its duration instead of stacking; DoTs
  refresh per source and stack across sources. `FinalizeValueWithVolatileModifierBurst`,
  `WeaponExtensionSystem_BuffActivator`, `CombatSystem.AddDamageOverTime`. Class names: dump; formula and refresh:
  theirs. HB 4.
- Not in the game (theirs, symbol search only, HB 6): flanking/rear armour, high ground, morale/suppression,
  random crits. Knockback (`ReactionType`/`ReactionForce`) and melee binding (`ResistMeleeBinding`) do exist.

## 2. Skirmish override keys

`SkirmishOverrides` (`KingArt.BattleLib.Data.Overrides`) defines 31 keys, prefix `OVERRIDE_KEY_`: dump. Data reads
the override when present, so a stat change must scale the override AND the raw field (as `plugin/Units.cs` does for
Health, Damage, ResourceCost, RequisitionUpkeep).

AbsoluteBuffModifier, Armor, ArmorPenetration, ArmourOfContempt, BlastDamage, CommandPointsCost, Cooldown, Damage,
DamageEfficiencies, DominionUpkeep, Duration, FirstDeathHealthPercent, GarrisonStructureDamageFraction,
GarrisonUnitDamageFraction, Health, ImpactDamage, InvulnerabilitySave, InvulnerabilitySavePenetration, MaxRange,
MultiplicativeBuffModifier, PopulationCost, PowerUpkeep, Radius, RangedCombatRange, Rating, RelativeBuffModifier,
RequisitionUpkeep, ResourceCost, ResourceProduction, RetreatTime, UpgradeTime.

Gap in our stat scaling (ours, dump): `damage` only scales `WeaponSharedData.Damage`. `AreaBlastDamage`
(`BlastDamage`), `DamagePerSec` and the weapon's projectile (`ProjectileSimulationData` /
`ExplosionSimulationData`, `ImpactDamage`/`BlastDamage`) stay at donor values; AI strength
(`UnitSimulationData.RatingForSkirmish`, key `Rating`) is never scaled either. Unconfirmed in the game.

## 3. Faction mechanics a pack can borrow

- **Waaagh inputs.** `OrkResourceBroker` sums damage only from entities that carry the ECS stat
  `WaaaghGenerationMultiplier` (query `CollectModifiedWaaaghDamage`; buff `WaaaghGenerationMultiplierBuff`), so
  Waaagh per unit is data. Income is scaled by `GetWaaaghIncomeModifier()` = `1 +
  BattleSlot.ScenarioModifiers.AllWaaaghIncomeValue` (per slot). Veterancy rewards come from
  `_additionalWaaaghRewards` (`WaaaghReward[]`, matched by unit tags). Query, field and the income formula: dump
  (ISIL); "only those entities" and the veterancy matching: theirs. FM 2.1. `ScenarioModifiersConfig` also has
  a separate `WaaaghIncomeValue` whose reader we have not traced.
- **Necron resurrection.** `RestorationProductionSystem` registers structures with
  `UnitRestorationOptionSimulationData` as restorers; `OnUnitRemoved` acts only when
  `BattleParticipantSystem.GetFaction(slot) == 3` (Necron). With every slot busy, extra deaths speed up running
  restorations (`TriggerOverrestorationReduction`, stat `OverRestorationReductionTime`). Faction check: dump
  (ISIL); the rest: theirs. FM 3.3. A twin gallery plus a faction prefix on `OnUnitRemoved` gives any slot
  resurrection; a Necron-donor slot that keeps its own faction value loses it.
- **AdMech Noosphere** as a template for networks (Tyranid Synapse): `NoosphereNetwork` builds a graph of
  overlapping `NetworkRangeProvider`s, sums `NetworkPointProvider.Points` into `NetworkAccumulator` levels
  (`RequiredPointsPerLevel`) and gives every entity in the network a `NoosphereNetworkBuff`; the AdMech broker
  grants command points per node each resource tick. Names: dump; behaviour: theirs. FM 4. The network code is
  not among the `GetFaction` callers (ours), so it may run for any slot: unproven. The AI's
  `NoosphereNetworkAgent` does check for AdMech (AI). Checked since (dump, ours, [resources.md](resources.md)): the
  "command points per node" part is wrong. The broker's `OnResourceTickExecuted` pays per *conquerable* the slot holds
  (resource points, `ConquerSystem.ConquerableIdToBattleSlotId`) and is one native function shared with the
  SpaceMarine and Necron brokers; the Noosphere is not a resource and no broker touches it.
- **Command points.** Earned from damage (`SpmCommandPointDamageThresholdModel`, `Adm...`, `Nec...`) and actions
  (`CommandPointRewardSources`, `CommandPointsRewardConfig`): reinforcing SM 0.018 / AdMech 0.012 / Necron 0.0006,
  killing a unit SM 0.03 / Necron and AdMech 0.042, plus 0.06 per 1000 damage for Necron/AdMech. `buff_skirmish`
  gives +60 % `CommandPointsGrantMultiplier` in skirmish. Class names: dump; numbers: theirs. GC 2, 4; FM 1.2.
  SM-donor packs earn CP this way already, so Sisters' Faith = renamed CP; a different rate is a
  `CommandPointsGrantMultiplier` buff, not a broker. Since engine batch 8 a pack can have its own rule instead
  (pack.json `resource`): every reward source is a method of the broker and can be skipped per slot, and
  `ResourceSystem.GrantResource` applies the multiplier to any command point grant ([resources.md](resources.md)).
- **Armour of Contempt** comes with every SM-donor pack: an absorb pool charged by kills (200 x
  `ArmorOfContemptMultiplierPerKill`), shared 50/50 with an attached leader, soaking damage after all multipliers.
  `ModelSimulationData._armourOfContempt`, `VehicleSimulationData._armourOfContempt`,
  `CombatSimulationData.GainArmorOfContemptPerKill`, key `ArmourOfContempt`,
  `CombatSystem.MaybeGainAttackerArmourOfContempt`. Fields: dump; numbers: theirs. FM 1.1, HB 1.4.
- **Per-slot tuning block** `ScenarioModifiersConfig`: HitPointsValue, DamageDealtValue, DamageReceivedValue,
  ReinforcementSpeedValue / CostValue, AbilityCooldownValue, StratagemFrequencyValue, VeterancyXpGainValue,
  UpkeepMultiplier, starting and income values per resource. Held per slot by `BattleSlot.ScenarioModifiers`,
  `BattleSlotConfig.ModifiersConfig` and the battle setup's slot. Fields: dump. Unproven whether a per-slot change
  survives setup and whether every reader uses the slot's copy. FM 2.1.

## 4. Faction-value checks outside ModKit's hook list

`BattleParticipantSystem.GetFaction` has 48 caller types (49 call sites) in our ISIL (ours). They matter once a pack
keeps its own faction value through the battle ([native-faction.md](native-faction.md) section 3); a donor-ridden
slot is unaffected. Gameplay callers ModKit does not hook:

- `RestorationProductionSystem.OnUnitRemoved`: `== 3` (Necron resurrection).
- `AbstractAbilitySubSystem.CanExistWithoutSpatialData`: `== 3`.
- `AddUnitToReserveAction.GetDeploymentType`: `== 3` picks a Necron deployment type; `DeployableReservistActor`
  reads the faction too.
- `IsUnderConstructionScriptingCondition`: `== 3` or `== 1` (Necron / SM).
- `GrantReservistScriptingAction.Execute`: `== 1` (SM).
- `FactionResourceSharingDistributor.DistributeResource`: compares the factions of two slots (probably: a
  faction resource is shared only with same-faction allies; not traced further).
- `EntityUpgrades.RefreshFaction`, `ConquerSystem.RegisterConquerable`, `ConquerableRegisteredMessage`,
  `ConqueringStartedMessage`: store the faction.
- `BattlePlanSystem.SpawnStartingStructures`, `SpawnBattleSlotCrateScriptingAction`, `Blackboard` (AI) ctor:
  per-faction lookups.
- Outside the sim: `BattleParticipantService.TryGetFaction` (presentation), `IdleBuilderRecommendationEntityFilterData`
  (UI); campaign only: `CampaignAIKnowledge`, `SetupCrusadesAiDefenderAction`.

Already hooked by ModKit: `ShoutDatabase`, `AiUtils`, `SkirmishUnitStatus`, `SkirmishAIPlanner`. The rest are
statistic trackers (achievements).

## 5. Skirmish AI

- **Phase targets.** Build orders are per-faction `GamePhaseSimulationData` assets (`gp_<fac>_0N_*`, seven phases;
  `DesiredArmyCount`, `RequiredArmyCount`, `TargetIncome`, `RequiredIncome`, `UnitWhitelist`, `ArmyCompositions`,
  `DesiredProductionStructures`, `DesiredBuildingUpgrades`, `RequiredUnitUpgrades`, `AllowActiveBaseAttack`,
  `PurchaseHero`). `DesiredArmyCount` in the first three phases: SM 2 / 2 / 3, Ork and AdMech 4 / 5 / 7, Necron
  4 / 5 / 6. SM UltraEarly `TargetIncome` is Req 570 / Pow 30 and Early `RequiredIncome` Req 505 / Pow 30; Ork's
  are 570 / 15 and 500 / 15 (15 = Power base income per minute). Values: dump (bundle). **Hypothesis, pending a
  game run:** the SM AI meets its 2-unit target with its starting Infiltrators and hero, then waits for a power
  income it does not reach on low-power maps. That would explain SM-donor packs and stock SM AIs sitting on two
  squads on OrkTest (our runs: SM units ~10 min in on Labyrinth 8P, ~3 min on Scarred Land 8P). The exact
  phase-advance rule is untraced (`Blackboard.SetGamePhase`). AI, GC 3.
  **Game run (2026-12-25, dow4-mods `diag/run38`):** OrkTest with its `buff_6p_collection` income cut removed
  (req -50 % / power -67 % on every slot; OrkTest is built on Labyrinth, the only map that has it). In 7 min the
  other AIs made about twice as many units as in the run with the cut (`out/runs/e20`: Ork 3 -> 6-10, AdMech
  5 -> 8, Necron 8 -> 7), but the stock SM slot still made only 2 (it built power generators and no listening
  post at all). So the income cut slows every faction, and the SM stall is not explained by power income alone:
  the 2-unit target plus no requisition expansion fit better. Still open.
  **Second run (dow4-mods `diag/run43`, OrkTest with its income cut, team of slots 1-3 on VeryHard, the other
  team on VeryEasy):** the stock SM slot on VeryHard took listening posts from 68 s, upgraded them to stage 3,
  built production 2 and 3, research and drop pods, and made 7 units in 7 min (the VeryHard Ork 13, AdMech 6).
  So the stall belongs to Medium's settings (reserves, spending, one attack at a time), not to the SM phase data
  or the map. The match ended on its own after 9.6 min of play: VeryHard against VeryEasy is the recipe for
  AI-vs-AI tests that finish.
- **Phase advance.** `Blackboard.SetGamePhase` asks every phase object `IsGameInPhase(blackboard)`; the per-faction
  classes (`UltraEarlyGamePhaseADM` .. `EndGamePhaseSPM`) answer from numbers only: required and target income
  (`GetRequiredIncomeProbability`, `GetTargetIncomeProbability` over `Blackboard.GetPreTaxAndUpkeepIncomeAmount`),
  army count and rating, and for AdeptusMechanicus the Noosphere level
  (`NoosphereNetworkSystem.GetHighestCurrentNoosphereNetworkLevel`). No identifiers. So an AI that cannot upgrade its
  listening posts or build generators (income) or pylons (Noosphere) stays in its first phases. Dump (ISIL), ours.
- **Own build orders.** A phase object (`GamePhase`) holds its `GamePhaseSimulationData` in `_config` and is made per
  blackboard by `Blackboard.SetupGamePhases` (called by `Initialize` and `Deserialize`); agents cache the phase's
  lists and re-read them when `Blackboard.GamePhaseRevision` changes. ModKit copies the donor's phase list per AI
  blackboard with ids remapped (`AiProfiles.cs`); this plugin does the same since batch 6 (`plugin/Ai.cs`: a copy of
  every phase per pack, registered copies of the army compositions, the template build spots rewritten, twin keys in
  the unit settings). That is also the route to a pack's own army size, unit mix and building order (e.g. Ork-like
  early targets for SM-donor packs): change the numbers in the copy. Dump and ModKit source, read by us; in game:
  pending.
- **Identifiers in the AI.** Which id space every compare of the skirmish AI gets on a pack slot, what the earlier
  translation hooks missed (building and unit upgrade wishes, desired structure counts, `CanStructureProduceUnit`,
  unit settings, stratagem agents) and the id constants compiled into it: [ai-ids.md](ai-ids.md). Still open there:
  Necron `SteeleAgent` (compares owned entities with `bdg_nec_production1_s1`).
- **Whitelists.** A slot's `UpgradesWhitelist`, when not empty, is the complete list of upgrades registered for that
  slot (`UpgradeSystem..ctor`); the construction, research and production lists only set a status, and an id they do
  not name is allowed (construction logs `Could not find Whitelist entry for ...`). All shipped skirmish maps fill the
  lists with stock ids, so a faction made of copies has no upgrades until its ids are added
  ([ai-ids.md](ai-ids.md), `plugin/Whitelists.cs`). Dump (ISIL), ours; seen in every AI match run before batch 6.
- **Builder factions (AdeptusMechanicus, Necron).** A building agent of a faction with builder units does not
  place the building itself. `AbstractBuildingAgent.ExecuteBestPurchase` files a request with the
  `ConstructionScheduler` (`RequestConstruction(option id, plot, position, rotation, costs)`, state Pending);
  `GetNextNewConstructionTask` makes a `BuildTask` of every Pending or InProgress request; a `BuildAssignment`
  walks builders there and calls `OrderNewConstruction` (a `PlaceConstructionSiteAction` for the option, which
  spawns the ghost, plus an `OrderConstructStructureAction`) or, when `Blackboard.UnfinishedConstructionExistsAt`
  the spot, `OrderFinishConstruction`. The scheduler keeps a request only while it is confirmed:
  `HandleStructureSpawned` sets it InProgress (Fulfilled for a finished structure) when the spawned structure's
  identifier equals the `StructureIdentifier` of the request's construction option and the positions match; every
  planning round `FlagPendingRequestsUnconfirmed` turns Pending into Unconfirmed, the agents re-request what they
  still want, and `RemoveUnconfirmedRequests` drops what stays Unconfirmed for `SkirmishAiSettings` ticks. The
  blackboard counts a building as owned from its spawn message on, ghost or not, so the agent stops asking once the
  ghost stands. A ghost whose request was not confirmed is therefore abandoned for the rest of the match: the
  builders are taken off, the books say the building exists, the plot is taken. Factions without builders
  (SpaceMarine, Ork) place the construction site in `ExecuteBestPurchase` and file no request. Dump (ISIL), ours;
  the abandoned ghosts are in `out/runs/m01-tau`..`m03-tau` (one relay and one production building, `_preview`
  visuals to the end).
- **AdeptusMechanicus phases and the Noosphere.** The AdeptusMechanicus phase classes read the slot's highest
  network level (`NoosphereNetworkSystem.GetHighestCurrentNoosphereNetworkLevel`) in `IsGameInPhase` and compare it
  with the phase data's `RequiredNoosphereLevel` (0x50), next to army count and income; the exact rule is not
  worked out (the stock VeryHard slot of `m03-tau`, level/required/target per census line: phase 0 at 0/0/2 and
  1/0/2, phase 1 at 3/2/4 and 4/2/4, phase 2 at 4/4/6, phase 3 at 5/6/8 and 7/6/8, phase 5 at 9/9/10; 14 relays
  placed). The level is the number of thresholds of the accumulator's config
  (`NoosphereNetworkAccumulatorSimulationData`) that the summed points of the point providers in range reach
  (`NetworkAccumulator.CalculateAccumulatedPoints`, `UpdateLevel`); relays (`bdg_adm_pylon_s1`) are what the AI
  builds for it (`NoosphereNetworkAgent`). Nothing in `NoosphereNetwork/` holds an id constant; providers and
  accumulators are set up from the system data of the spawned structure, found by the structure's own identifier,
  so copies of the structures should work (not seen in a run: no copy of a relay has been finished in one). A slot
  whose level stayed 0 stayed in phase 0 for a whole match (`m03-tau` slot 1), with that phase's two-unit whitelist
  and army target of 4, which the four starting squads meet. Dump (ISIL) and run, ours.
- **Purchase rate.** After each purchase `PurchaseScheduler._nextPurchaseCooldown` = 10, counted down once per
  `Plan()`, and `AISystem` runs one planner's `Plan()` per tick (`tick % plannerCount`), so one purchase per
  10 x number-of-AIs ticks (2.5 s with 4 AIs, 5 s with 8). Caveat: `GameConfiguration.AIUpdateTickCount` = 4 is
  never reconciled with this (no named caller of its getter in our ISIL). `AISystem._planners` is keyed by slot
  (dump), so every AI slot counts. Rule: theirs. AI 6.1.
- **AI build spots.** ModKit's `AiPlotOptions.cs` builds the AI's build spots from the base template plots'
  `StructureLegalResults` (`IsLegal` per structure id) into `_productionBuildingAgent` / `_fortificationAgent`
  plot options. So plots need legal results for the structures the AI should place there; twin structures are
  fine because the AI asks in donor ids. ModKit source, read by us. (For this plugin see
  [ai-ids.md](ai-ids.md), "Batch 7": the AI asking in donor ids gets the donor's construction option unless the
  lookup is translated.)

Credits: DoW-study (MIT) by NewbornAI.
