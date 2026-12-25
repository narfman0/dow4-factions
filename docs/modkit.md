# DoW4 ModKit: what it already does, and why these plugins do not sit on it

DoW4 ModKit 0.5.0 (Nexus mod 12, 2026-12-01; the only version published as of 2026-12-24) with its
"UA FactionPacks" Imperial Guard pack (Nexus 13). Read from the decompiled DLL (ilspycmd) and run on
game Patch 2 (build 7153.120364), runs mk02 and mk03 (`spikes/modkit_run.sh`, which installs ModKit and the
pack from the zips in the game host's `~/Downloads` and removes them afterwards). "Here" in the table is the
Tyranid plugin, which this plugin was copied from; the pack plugin has the same model code and no faction
resource.

## On the current game it applies nothing

| Run | Setting | Result (`LogOutput.log`) |
|---|---|---|
| mk02 | default | `Pack astra-militarum 0.4.3-ua18: skipped (game build 7153.120364 not in pack gameBuilds [6938.118397, 6968.118629])`, same for the gore pack, `no faction ops in packs; faction hooks not installed` |
| mk03 | `Compat/AllowUnknownBuild = true` | Guard pack `failed to load: invalid setUnitWeapons for 'unit_am_baneblade'`; gore pack loaded, its one op `skipped: setGoreFx requires an audited game build` |

In code, `addFaction`, `cloneUnit`, `setRecruits`, `setUnitMesh`, `setUnitVisual`, `setUnitAppearance` and
`setGoreFx` all require `GameBuild.IsCurrentAudited`, true for builds `6938.118397` and `6968.118629` only.
`AllowUnknownBuild` lifts the pack's own build list, not that check. Its page says the same: after a game
update packs are skipped until ModKit and the packs are updated. Check Nexus for a newer ModKit before relying
on this section.

## Feature by feature (on a build it supports)

| Feature | ModKit 0.5.0 | Here |
|---|---|---|
| Own lobby faction | yes, values 6-9 (four factions), value kept through the battle | value 7, turned into the donor at battle start |
| Units, buildings, research as clones of stock ones | yes, JSON ops | yes, whole donor roster cloned in code |
| AI plays the faction | yes, per-pack build orders | yes, by id translation |
| Faction resource | none (`DefaultResourceBroker`) | Biomass on the Ork broker; own broker class proven ([native-faction.md](native-faction.md)) |
| Infantry models | skinned mesh bound to a **stock unit's skeleton**, plays that unit's stock animations; 6 LODs | own skeleton and own clips, one LOD |
| Vehicle models | rigid hull/turret/barrel meshes on a stock vehicle, muzzle points | own skeleton and clips |
| Own animation clips | no (no clip loading anywhere in the code) | yes |
| Team colours, normal and mask maps | yes | no (base colour only) |
| Portraits, texts, transports, settings menu (F7) | yes | cards and texts yes; no menu, no transports |
| Player swaps a model | F7 toggle per unit between the pack's model and the stock one | `models/override/` file replaces the packaged model ([model-sources.md](https://github.com/narfman0/dow4-tyranids/blob/main/notes/model-sources.md); Tyranid plugin only so far) |
| Converters for model files | none in the download (meshes are its own `.mkmesh`/`.mkskin` formats; the separate source zip on Nexus was not examined) | `tools/ua_convert.py`, `glb2tyrm.py`, `make_override.py` |

## What follows

- Tyranids cannot be done as a ModKit pack even on a supported build: there is no humanoid stock skeleton
  that fits a Hormagaunt, Carnifex or Trygon, and ModKit cannot bring a skeleton or clips.
- Humanoid races (Guard, Eldar, Chaos Marines, Sisters) fit ModKit's method well, and its result is better
  than ours there: stock animation quality, LODs, team colours. If ModKit is updated for the current game,
  packs for those races are worth making for it instead of through this plugin.
- Worth taking from it: its hook list for keeping a faction value through the battle ([native-faction.md](native-faction.md)),
  and binding a mesh to a stock avatar by bone path for humanoid models.
