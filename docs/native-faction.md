# A faction of its own: what it takes, and whether we need a decompile/recompile

Game Patch 2 (build 27447005). Evidence: Cpp2IL `diffable-cs` / `isil` / `dummydll` dumps, `Player.log`,
DoW4 ModKit 0.5.0 read with ilspycmd, and three probe runs with `spikes/native` (`out/runs/n01..n03`). Written
during the Tyranid plugin work ([dow4-tyranids](https://github.com/narfman0/dow4-tyranids)); "today" in the
table below is that plugin at v0.1, which this plugin was copied from.

## Short answer

Recompiling the game is not on the table and not needed. `GameAssembly.dll` is native code; Cpp2IL gives
types, fields and signatures but no method bodies that compile (its `dll_il_recovery` output is a reading aid).
What "native" needs is reachable three other ways, two of them proven in the game today:

| Piece | Tyranid plugin today (v0.1) | Native route | State |
|---|---|---|---|
| Faction resource logic | Ork broker with five methods skipped per slot | Our own broker class, injected into IL2CPP as a subclass of the game's `AbstractFactionResourceBroker` | **Works in game** (n02) |
| Faction value | 7 in the lobby, turned into Ork before the battle | Keep 7 through the battle, donor only for lookups | Done by ModKit ("faction-six"); not yet run by us |
| Data (units, buildings, research ...) | Clone every Ork asset, rewrite ids, translate per slot | Author our own assets; the game loads them itself | Path found, not yet run |
| Models and animation | Overlay mesh posed by our code over a hidden Ork | Own puppet prefab + `AnimationSet`, driven by the game's animator | Needs the Unity editor |
| New resource *type* (enum 8) | - | - | **Stalls the simulation** (n01) |
| New faction *tag* type | Ork tag | - | **Refused by the ECS** (n03) |

## 1. Own code inside the game: class injection (proven)

Il2CppInterop 1.5.3 (in our BepInEx pack) can register a C# class as a real IL2CPP class deriving from a
game class, virtual overrides included. `spikes/native/Spike.cs` does it for the resource broker:

- `AbstractFactionResourceBroker` is an abstract class with `Plan()`, `HandleMessages()`, `FinalizeTick()`,
  `Serialize`/`Deserialize` and one field (`BattleSlotId`). `ResourceSystem.CreateFactionBroker(Faction, slot)`
  picks SpaceMarine/Ork/Necron/AdMech brokers and `DefaultResourceBroker` for everything else.
- A postfix on `CreateFactionBroker` returned `new SpikeBroker(slot)` for slot 4. Run n02: the simulation
  thread called our `Plan`/`HandleMessages`/`FinalizeTick` on every one of 1000 ticks (16 per second), our
  own income rule granted the resource (0.6 -> 6.4), the match ran normally, no `OrkResourceBroker` existed
  for that slot.

So a faction resource (the Tyranids' Biomass) can be a class of ours with its own state and rules instead of
five skipped Ork methods. The same
mechanism should carry other subclass points (ability actions, conditions); each base class needs its own
check, because the injector is limited in the parameter types it can marshal.

Not tested: save/load. The game writes the broker's runtime type into the save and recreates it by type on
load; the injected type's name is `DoW4NativeSpike.SpikeBroker, InjectedMonoTypes`.

ModKit also injects classes (two MonoBehaviours), so an earlier crash of ours when injecting a MonoBehaviour
was something we did wrong then, not a limit of the loader.

## 2. Limits found by the probes

- **New `ResourceType` value.** Storage is a dictionary, so `GrantResource(slot, (ResourceType)8, ...)`
  worked and `GetResource` returned 2.5, but the simulation stopped a moment later (n01: no tick after the
  first grant, no exception in either log). Known throw sites for values above 7:
  `ResourceTypeExtensions.IsSubtractable`, `ResourceSystem.AddResourceTypeTag`. Until the stall is located,
  a faction resource has to live in one of the eight existing slots (Waaagh 3, Dominion 5, CommandPoints 6
  are per-faction ones; `FactionExtensions.HasResourceType` decides which a faction shows). With our own
  broker the slot is only storage: name, icon, meter, income and spending are ours.
- **New tag type.** The sim's ECS (a KingArt fork of HypEcs) keeps a type table filled at startup
  (717 entries). `TypeIdAssigner.Register` took an injected type as id 718 once registration was reopened,
  but `World.AddComponentType` refused it: "not unmanaged". Components must be value types and injection
  only makes classes. A faction tag therefore has to be one of the shipped tag structs (`Tag.Faction_*`,
  or a shipped tag no data uses as a marker on our units' `GameplayTags`).

## 3. Faction value kept through the battle (ModKit's map)

ModKit 0.5.0 keeps values >= 6 alive in single-player battles with a donor faction for lookups. Its hook
list maps most of what keys on the enum. It misses direct `BattleParticipantSystem.GetFaction(slot) == N` checks
(Necron resurrection, reserves, SM reservists, faction resource sharing ...): listed in
[game-mechanics.md](game-mechanics.md) section 4. ModKit's hooks:

- `FactionExtensions`: `AsFlag`, `Icon`, `GetFactionDefaultSubfaction`, `GetFactionDefaultUnitCardSubfaction`,
  `GetFactionDefaultColor`, `IngameHUDAtlasIconPrefix`, `GetShortcutName`, `HasResourceType`
- `StatsSystem.ResolveFactionTagType`, `ShoutDatabase.TryGetShoutIdentifierForFaction`
- `GamePhaseSetupData.ModifySimulationData` (adds the value to `GamePhasesPerFaction`, the AI's phase data)
- `AiUtils.GetSpeedReference`, `SkirmishUnitStatus.GetUnitRating`, `SkirmishAIPlanner.Prepare/Plan/Update`,
  `CombatUnitAgent.ChooseNextSpawn`, `PurchaseLord.RegisterPurchase`
- `UnitDataSetPerFactionHandler` (starting units per faction), `BaseTemplate.SpawnStartingStructure`
- `MusicManager.GetLastPlayedFaction`, `MatchResultViewModel.GetBackgroundImage`,
  `DropzoneModeSystem.GetFactionConfigIdentifier`, `RallyPointIndicator.Show`
- lobby/setup: `BattleSlotConfig.GetAvailableFactionsAsList`, `GameSetupConfig.GetBattleSetup`,
  `GameSetupService.SetupGame/SetupSingleplayerSlots`; army painter: 14 methods on
  `ArmyPainterSchemeService`, `ArmyPainterViewModel`, `ArmyPainterDecalCollection`, `SpriteAtlas.GetSprite`

It does nothing about brokers: its factions get `DefaultResourceBroker`, no faction resource. With the value
kept, `CreateFactionBroker(<value>, slot)` is where our broker goes in, and most of `Hive.cs`'s per-slot id
translation goes away (a pack's slot only ever sees that pack's ids). More on ModKit: [modkit.md](modkit.md).

HUD: `UiHudUtil.GetCurrentHUDGameObjectId()` picks `InGameHud`, `InGameHud_ADM`, `InGameHud_NEC` or
`InGameHud_ORK`.

## 4. Data and art the game loads by itself

- At start `ResourceLocationsControl` registers every `catalog_*.bin` in each folder under `Addressables/`
  and under `biomes/*/Addressables/` (`Player.log`: "Registered Addressables Content catalog ..."). A folder
  `Addressables/Tyranids/` with our own catalog and bundles would be picked up with no plugin.
- `LoadDataTask.LoadDataViaAddressables` loads every asset labelled `Data` (`IScriptableData`), sorts by
  identifier and registers it. `catalog_base.bin` carries that label key. Addressables merges a label over
  all registered catalogs, so `Data`-labelled assets in our catalog should be loaded and registered like
  stock ones. **Not yet run.**
- `ModelData.PuppetPrefab` is an `AssetReferenceGameObject` (a GUID resolved through the catalogs);
  `ModelData.Animations` is an `AnimationSet`, `Bones` a `BoneSet`. Our own prefab + clips referenced this
  way would be animated by the game's own animator: no overlay, and LODs, fog of war, selection and effect
  bones come with it.
- Bundle paths in a catalog read `{AddressablesPaths.GameDataPath}\Addressables\<folder>\<hash>.bundle`.

Three ways to make such data, cheapest first:

1. **Clone and rewrite** (what we have).
2. **Own assets from files, no editor**: `ScriptableObject.CreateInstance` + Unity's `JsonUtility.
   FromJsonOverwrite` on JSON in the game's own field layout, references fixed up by identifier, then
   `Register()`. Works, `[SerializeReference]` lists included: section 4b.
3. **A real content pack built in Unity 6000.3.23f1** (the Linux editor is a plain download; it needs a
   Unity account for the free licence). This is the part of "decompile and rebuild" that works: Cpp2IL
   `--use-processor attributeinjector --output-as dummydll` gives 339 stub assemblies in 18 s with fields
   and `[SerializeField]`/`[SerializeReference]`/`[FormerlySerializedAs]` intact, enough for the editor to
   show and serialize `UnitData`, `ModelData`, puppet components. Open points: matching package versions
   (Addressables, HDRP, Entities) so the stubs load, and materials pointing at the game's shaders (a rebuilt
   project has no working shader source; re-point at load or patch the bundle's external reference).

## 4b. One unit from a file (trial, 2027-01-02)

**It works: a unit can be registered from a file of ours with no copy of a stock unit underneath.** The first of the
three ways was enough, so building the objects in code and a Unity content catalog were not tried.
Test switch `[Test] OwnUnit=kabalite`, off by default, in no released pack.

`ScriptableObject.CreateInstance(type)` -> `JsonUtility.FromJsonInternal(text, object, type)` -> `Object.Instantiate` -> `Register()`

What the trial found out about that path (`plugin/OwnData.cs`):

- The open question was the mixed lists (`[SerializeReference]`, `SystemDataList`). They load. Each entry is
  `{"rid": n}` in its field, and the entry itself stands in `references.RefIds` with class, namespace and assembly.
- A reference to another object is `{"instanceID": n}`; any registered entry can be named that way.
- `FromJsonOverwrite` is stripped from the game, `FromJsonInternal` does the same.
- Unity passes over a field it does not know **without a word**. The reader therefore checks every field, enum name, class
  and tag against the game's classes and refuses the unit, and `spikes/own-unit/check.py` does the same without the game.
- The extra `Instantiate` turns fields nobody named from missing into empty, as they are in the game's own assets.
- **The game's classes have to be loaded before they can be found by name.** The buff classes are in `Dow4.Gameplay.Buffs.ComponentData`, others in
  `Assembly-CSharp`. In the first runs a test switch had loaded them by chance; without it the unit was missing. Now the reader loads
  all of the game's assemblies itself. That is slow, 4.5 s on one test machine and 25 to 31 s on the other, once per start and only with the
  test switch; before real use it has to be narrowed to the few that are needed. Making the unit itself takes 0.4 s.
- Entries of mixed lists carry a GUID. It is derived from the place in the file: a random one would differ between two PCs.

The unit: Kabalite Warriors of the Dark Eldar, `spikes/own-unit/kabalite.json`, 276 lines. Five objects (veterancy, two weapons, model,
unit), 221 values. Of the 99 plain numbers that have a counterpart in the stock squad 33 are different and 66 the same;
those are mostly technical (spacing, timing, collision).

| Run | What | Result |
|---|---|---|
| `owndata1` | player's orders, 5x speed | paid 175, built in 17 s, moved, lost four men (by a test order), reinforced, retreated; 0 plugin faults |
| `owndata2` | the same with `DonorDrift=true` and the stock Shoota squad changed (health x3, damage x5, armour, ranges, speed, price 999, ...) | all 10 entries of the unit (authored and registered) keep their checksums; 70 copied entries of the same pack changed |
| `owndata3` | the computer player has the unit too, and real fights | it was the computer player's first purchase; both squads of slot 1 fired, were shot down to the last man, 0 plugin faults |
| `owndata5` | the final build, `owndata2` and `owndata3` in one | bought, fought, shot down; the 10 entries have the checksums of `owndata1`, 70 of the pack's other 1258 entries changed; 0 plugin faults |
| `owndata-replay4` | the final build without any other test switch, recorded, then replayed | made in both halves, both squads fought and fell; the same checksums on all 3201 ticks |

`owndata1` to `3` ran on the build before the class lookup was repaired. `owndata-replay2` said "same" and is void: the unit was missing in both
halves. `run.sh` and `replay.sh` now fail when the unit was not made.

Not ours yet, or lost:

- **Looks and sounds** (prefab, animations, bones, shouts, corpses, effects) are read from the stock model at start, by name. A patch that
  changes those still reaches the unit. That is a trial of its own.
- **The buildings that sell it are still copies**, and so are the abilities and construction options it names. Its price is ours.
- The game's own retreat buff, retreat order and cover tables are named, not copied: a mod that changes them changes this unit too.
- **The squad's upgrades are not in the file**, so this squad cannot buy any. They would be written the same way; untested.
- It keeps the id of the copy it replaces, so the computer player, menus and texts find it without further work.
- Saving and loading, and a vehicle or commander from a file, were not tried.

What the rest would take, measured on the Dark Eldar pack: 634 copied entries, among them 113 units (19 of them on the pack's build list), 128 weapons,
100 upgrades, 68 models, 68 abilities, 50 research items, 40 vehicles, 25 buildings. Only what the faction uses has to be written.

- **A tool that writes the first file from a finished copy** is small: `JsonUtility.ToJson` gives the complete object. Its output is
  the game's data until the numbers are replaced, so it must not go into a public repository as it comes.
- **Buildings, upgrades, research, abilities** go through the same reader; only their classes are new. Abilities are the largest part,
  since they are made of many kinds of steps.
- **Own faction number** and **the computer player on own ids** are separate work that this trial does not make easier.
- Cost that stays: official balance patches no longer reach such a unit, and a field that a game update adds keeps the class's default until someone writes it in.

`spikes/own-unit/run.sh <out dir>` plays the match (`DRIFT=1`, `OWN=0` for the copy), `replay.sh <new out dir>` does the replay check.

## 5. What to do with it

The order of work for the Tyranid faction is in its roadmap: [roadmap.md](https://github.com/narfman0/dow4-tyranids/blob/main/notes/roadmap.md). For the faction
packs here the same two pieces apply to every pack at once: keeping the pack's faction value through the battle
removes the per-slot id translation, and a broker class per pack gives it a faction resource.

Multiplayer is unchanged by any of this: lockstep, every client needs the same plugin and data.

## Probe runs

`spikes/native/run.sh <out dir> <seconds> key=value...` installs the probe plugin, plays Labyrinth with
AutoPlay (from [dow4-custom-maps](https://github.com/narfman0/dow4-custom-maps), checked out beside this repo as
`dow4-mods`), fetches `spike.log`, removes the plugin again. `spikes/isil.sh <type> <method regex>` prints a
method from the Cpp2IL ISIL dump.

| Run | Flags | Result |
|---|---|---|
| n01 | `broker=1 res8=1 slot=4` | broker called for 100 ticks; type 8 stored 2.5; simulation stopped at tick ~100 |
| n02 | `broker=1 slot=4` | 1000 ticks, all three broker methods every tick, own income applied |
| n03 | `broker=1 slot=4 tag=1 tagFaction=2` | type table took id 718; `AddComponentType` refused the injected type; broker unaffected |
