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
   `Register()`. Untested; whether `JsonUtility` handles the `[SerializeReference]` lists (`SystemDataList`)
   in this build is the open question.
3. **A real content pack built in Unity 6000.3.23f1** (the Linux editor is a plain download; it needs a
   Unity account for the free licence). This is the part of "decompile and rebuild" that works: Cpp2IL
   `--use-processor attributeinjector --output-as dummydll` gives 339 stub assemblies in 18 s with fields
   and `[SerializeField]`/`[SerializeReference]`/`[FormerlySerializedAs]` intact, enough for the editor to
   show and serialize `UnitData`, `ModelData`, puppet components. Open points: matching package versions
   (Addressables, HDRP, Entities) so the stubs load, and materials pointing at the game's shaders (a rebuilt
   project has no working shader source; re-point at load or patch the bundle's external reference).

## 4c. One unit as a real game model (trial, 2027-01-02)

**It works up to close combat: the game loads, draws, animates, hides and paints a model of ours itself, with no overlay. In
the game's paired moves, which is nearly every close fight, the model glides in its rest pose, and bodies do not stay.** No Unity editor and no Unity account
was needed. Code: branch `real-model` (`plugin/RealModel.cs`, `spikes/real-model/`), switch `[Test] RealModel=hormagaunt`, off by
default, in no released pack. The test model is the Tyranid Hormagaunt; its clips come from Retribution, so its bundle stays private.

### How

- `spikes/real-model/build.py` writes one bundle and one binary catalog (`catalog.py`) with UnityPy, in 2.4 s. The layout of every object
  (type trees) is read from the game's own bundles; mesh, skeleton, clips and pictures are ours. Prefab components and the material start from the
  settings of the donor's.
- The folder goes to `Addressables/RealModel/`. The game registers the catalog at start by itself. The mod Chaos Rises (Nexus 126) also has a
  catalog folder of its own there; only its public page and file list were looked at.
- The plugin only points the unit's `ModelData` copy at our prefab, clips, mask and falling model. From then on it has nothing to do each frame.

### What was seen

| Question | Result | Run |
|---|---|---|
| standing, running | right, by the game's animator | `realmodel8`, `realfall` |
| fighting | the game's fight runs to its end, but see paired moves | `realmodel8` |
| dying | the fall plays; **the body vanishes after it**, blood stays | `realdead` |
| paired moves | **no movement: rest pose, pushed along.** 26 noted in one fight, four filmed | `realpair` |
| fog | four enemy squads in the fog are not drawn | `realarmy` |
| out of view and back | there again | `realfall` |
| saving and loading in a match | drawn after loading | `realmodel8` |
| army colours | the game's own painter works: Bad Moons and Evil Sunz side by side | `realarmy` |

Frame time, 150 Hormagaunts, RTX 5070 Ti, 1920x1080 medium, same mesh, orders and plugin build; median of three windows of 4 s, milliseconds on the main thread:

| | empty map | 150 standing | 150 fighting |
|---|---|---|---|
| overlay (`rmperf0`) | 7.2 | 13.8 | 23.9 |
| real model (`rmperf1c`) | 7.4 | **11.9** | **19.0** |
| overlay, machine busier (`rmperf0b`) | 10.0 | 18.5 | 28.6 |
| real model, machine busier (`rmperf1b`) | 8.7 | 12.2 | 17.6 |

So about 2 ms less standing and 5 ms less fighting in the quiet pair. The fighting figure is flattering: bodies that vanish cost nothing. A first run
(`rmperf1`) never reached the battle: it waited for a piece of the map's scenery before any unit existed. Cause not looked into; the two repeats were fine.

### Where it stops

1. **Paired moves.** Their clips belong to the donor and address the donor's joints by name hash. Our skeleton has none of those. Leaving the
   moves out is no way: the simulation pairs fighters by tags, and a model without them ends the battle with an exception. Each skeleton needs clips of its own for the donor's list of moves.
2. **Bodies.** What stays after a fall is a breakable object of the game's own (`_setData`), not a mesh. A plain mesh there is not drawn, and a longer
   `AdditionalCorpseSpawnDuration` did not help. Either learn that format or keep the plugin's own bodies.
3. **Not tried:** buildings, vehicles, heroes, shooters with muzzle points, models with wargear parts, the Army Painter's screen, online play.
4. Painted parts come out flat: the painter lays plain colour over our picture. The mask for wear and edges (`_effectMaskTexture`) is still empty.

### Traps

- Every animation slot the game asks the length of needs a clip, a melee unit's `RangedAttack` too. Else `CombatLayer` throws, and the normal log does not show it: the unit is simply not there.
- A mesh made from a stock one keeps `m_StreamData`: clear it, or the vertices are read from the stock bundle and nothing is drawn. Nothing is logged.
- Never write a struct with references back into an Il2Cpp list (`list[i] = k`): it landed 16 bytes off and the game died at the first body. Change the objects inside it.
- Army colours: region picture red = body part, green = kind of material (each 0 to 31, times 255/31), `_regionMaskLookup[material]` = bits of the
  parts that have it. As archetype `ork_boy`, part 0 with material 26 takes the primary colour, part 1 with material 29 the secondary.

### What converting everything would take

About 630 models (600 in the 15 other packs' `out/models`, 34 Tyranid). Writing the files is minutes of computing. The work is once per kind, not per model: paired moves for each
donor and skeleton, bodies, then buildings, vehicles and heroes, none of them tried. The overlay has to stay until the last kind is done. Tyranid bundles would have to be written on the player's machine, like the conversion today.

**Recommendation: move real models to the front of #89, but in steps.** First only paired moves and bodies for this one Hormagaunt. If that
holds, infantry, then the rest. Until then the packs keep the overlay.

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
