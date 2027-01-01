# Plan: four Chaos legions as lobby factions

Status 2026-12-29: **all four are built and won an AI match in the sandbox; `dow4-chaos` has Abaddon.** World Eaters, Thousand
Sons, Death Guard and Emperor's Children are factions of their own beside `dow4-chaos`. Released as 0.4.0 on 2026-12-29. Nobody has played
them by hand. Since 2026-12-29 (`main`, not released) the leaders below are no lobby commanders any more but bought in the match, and
computer players get them from Medium up: [avatars-plan.md](avatars-plan.md#result-of-step-1b-the-primarch-in-every-match). Read with [faction-plan.md](faction-plan.md) and [status.md](status.md).

| | Models seen in the game | AI match | Leader | Leader's model now | Local stand-in |
|---|---|---|---|---|---|
| Chaos (undivided) | all 24 unit models photographed with Abaddon in the pack; its 15 buildings on 2026-12-26 | won, Abaddon fielded | Abaddon | UA Chaos lord with trophy rack and daemon sword | print kit, own rig and clips |
| World Eaters | 37 of 37 | won | Angron | UA Angron | none |
| Death Guard | 37 of 37 | won | Mortarion | UA Daemon Prince of Nurgle, **placeholder** | print kit, own rig and clips |
| Thousand Sons | 36 of 36 | won, Magnus fielded | Magnus | print kit (SebTheis, CC BY-NC-SA 3.0), own rig and clips, public since 0.4.2 | the same |
| Emperor's Children | 37 of 37 | won | Fulgrim | UA Daemon Prince of Slaanesh, **placeholder** | print kit, own rig and clips |

**Why no commander was ever fielded (stage 0).** Two faults. No building of the SpaceMarine faction builds the primarch (campaign unit):
`Hive.OfferHeroes` adds a build option. And the id rewrite passed over every object whose class sits in an assembly .NET had
not loaded, so the option's condition `IsHeroUnspawned` kept the donor's commander id and always failed: `Graph.LoadData` loads
the `Dow4.Data.*` assemblies first.

**Shared models** (section 3, point 1) were not needed: each pack has complete tables and its own copies.

## 1. What each one is

| Legion | Repo, pack id | Primarch | God's daemons borrowed from `dow4-daemons` | Resource (first guess) |
|---|---|---|---|---|
| World Eaters | `dow4-world-eaters`, `wea` | Angron | Bloodletters, Flesh Hounds, Juggernaut, Bloodthirster | Blood Tithe: kills and own losses |
| Thousand Sons | `dow4-thousand-sons`, `tso` | Magnus | Horrors, Screamers, Lord of Change | Cabal Power: time and research buildings |
| Death Guard | `dow4-death-guard`, `dgu` | Mortarion | Plaguebearers, Nurglings, Blight Drone, Great Unclean One | Contagion: points held and time |
| Emperor's Children | `dow4-emperors-children`, `emc` | Fulgrim | Daemonettes, Fiends, Keeper of Secrets | Excess: damage dealt and kills |

Donor: SpaceMarine for all four. It is the only donor with a `primarch` unit, and marine bodies fit its squads. Cost: the
stock SpaceMarine AI stalls on Medium, so those packs need VeryHard to field an army. World Eaters on the Ork donor (melee AI, works on
Medium) was considered and dropped: it has no primarch unit (owner's decision, 2026-12-27).

`dow4-chaos` stays as the undivided faction (Black Legion colours) and keeps its colour schemes.

Existing mod: Chaos Rises (Nexus 126, updated 2026-12-27) has one Chaos faction where a god is picked during the match. By its
page it has no separate legion factions; its page as read names no primarch. Re-read it before stage 2.

## 2. Where models and animations come from

Order of preference per unit:

1. **UA**: Ultimate Apocalypse / Chaos Daemons / Soulstorm files, own rig and clips. The default, what the packs use today.
2. **SM2 / Battlesector**: the player's own install, own rig and clips. Local override only, never in a repo or release.
3. **STL**: the owner's print kits on the file server. No rig, clips or colours: fitted onto a UA rig, painted by
   script. Local only.
   **Owner's preference since 2026-12-27: downloaded print kits, rigged and animated by us in Blender**, for the primarchs and
   for units with no good rigged source. Tested, see "Own rig and animation".
4. **Original design**: for a gap none of these fills, a unit of our own with its own name and shape. We do not sculpt or
   generate our own copies of the named characters; those come from the owner's files or stay open.

### Primarchs

| | Model file | Rig and clips | State |
|---|---|---|---|
| Angron | UA `demon_primarch_angron.whm`, 16,397 triangles. Better body later: STL `Angron (Forge).zip`, 157 entries, limbs, wings and torso as separate files | its own: 136 bones, 24 wing bones; `id`, `id2`, `walk`-`walk3`, `mel1`, `mel1a`, `mel2`, `mel2a`, `fly`, `roar`, `spawn`, `die`, 2 sync kills | **Ready to convert.** Names must be mapped by hand (automatic matching finds no idle or melee) |
| Magnus | STL `Magnus the red.zip` (Thingiverse 3102374, SebTheis, CC BY-NC-SA); 12 of its parts used, painted by script, 35,509 triangles | own skeleton (36 bones: two-part spine, both arms, wings of four bones each, loincloth, back robes, hair, lance) and own clips `idle_1`, `run_1`, `melee_1`, `melee_2`, `cast_1`, `die_1` | **Built 2026-12-27**, film waits for the owner's word. Scripts and files: `~/.cache/dow4-build/stl/magnus/` |
| Fulgrim | Cults3D `snakey-prince-full-of-grim` (terxpl, free, private use only): snake body, upper half and both wings; painted by script, 39,686 triangles | own skeleton (56 bones: coil ring, trunk chain, four arms, wings, hair) and own clips `idle_1`, `run_1`, `melee_1`, `melee_2`, `fire_1`, `die_1` | **Built 2026-12-28**, local only. Walked, fought and fell in the game. Files: `~/.cache/dow4-build/stl/fulgrim/` |
| Mortarion | Cults3D `smelly-moth-man` (loveofthegame, free, private use only, one 3MF): body, wings, scythe and pistol used; rock, Nurglings, smoke and censer bearers left out; 39,690 triangles | own skeleton (45 bones, he floats, no legs) and the same six clips | **Built 2026-12-28**, local only. Walked, fought and fell in the game. Files: `~/.cache/dow4-build/stl/mortarion/` |

Missing ground death: use `fly_die` or hold the last frame of `melee_damage_2`, judged in motion.

Every primarch also needs: size set by eye (the Angron source stands 14.85 units, banners and wings included), unit picture,
lobby picture, voice. Voices exist for Angron (`daemons/Primarch_Angron`, 36 lines; `daemons/angron`, 40). For the
other three use the matching UA lord or daemon prince set; no new voice acting is imitated.

### Line units

UA triangle counts are in brackets. "Shared" means the model already built for `dow4-chaos` or `dow4-daemons`, in legion colours.

| Role (donor) | World Eaters | Thousand Sons | Death Guard | Emperor's Children |
|---|---|---|---|---|
| Cheap infantry (`infiltrat`) | cultist, shared; SM2 cultist | cultist, shared; SM2 Tzaangor or STL Tzaangors | UA `plague_zombie`, `plague_zombie_alpha` (not probed yet) | cultist, shared |
| Main squad (`intercessor`) | `khorne_bezerker` (2,628); SM2 Berzerker | `rubric_marine` (5,870); SM2 `cc_rubric_marine` | `plague_marine` (8,260) | `noise_marine` with bolter clips (8,170) |
| Leader | `berzerker_champion` (4,128) | `aspiring_sorcerer` (3,854; 23 borrowed clips unresolved) | `plague_marine_champion` (6,225) | `noise_marine_champion` (4,917) |
| Assault (`asintercessor`, `bladeguard`) | Eightbound: STL `Eightbound - Gym Bros.zip` on the UA possessed rig | possessed, shared | possessed, shared | possessed, shared |
| Jump (`asintjumppack`) | raptor, shared; SM2 Raptor | Screamers, shared | `daemon_blight_drone` (2,179) | raptor, shared |
| Heavy weapons (`eradic`, `eliminator`) | havoc, shared | rubric with heavy weapon | plague marine with plasma or flamer | noise marine, blastmaster clips (`bm_*`) |
| Terminators | `khorne_terminator_codex` (5,819) | SM2 `cc_scarab_terminator`; else shared | shared; STL Nurgle terminators | shared |
| Walker (`dreadnoughtrdm`) | dreadnought, shared; SM2 Helbrute | same | same; STL Nurgle dreadnoughts | same |
| Daemon engine (`invictor`) | `daemon_blood_slaughterer` (6,086) | `daemon_deceiver` (4,360) | `daemon_plague_hulk` (4,698) | `daemon_seducer` (9,084) |
| Tanks | Predator, Vindicator, Land Raider, shared | same | same, plus `plague_reaper` (5,905) | same |
| Commanders | `chaos_lord_khorne`, `daemon_prince_khorne` | UA `sorceror_tzeentch`, `Tzeentch_Sorcerer_lord` (not probed), `daemon_prince_tzeentch` | `chaos_lord_nurgle`, `daemon_prince_nurgle` | `chaos_lord_slaanesh`, `daemon_prince_slaaneshi` |

Since 2027-01-01 the jump row no longer holds for World Eaters, Death Guard and Emperor's Children: the assault squad keeps its figure and gets a jump pack
([jump-packs.md](jump-packs.md)).

Known risk: `chaos_lord_khorne` did not build for `dow4-chaos` at first (crash while borrowing clips). The converter has since
got a fix for a borrowed-camera crash; whether it covers this model is not checked. The three god lords all borrow clips the same way.

Weakest art: Thousand Sons and Emperor's Children lean most on shared bodies. SM2 lifts the Thousand Sons clearly (Rubrics, Scarab
Terminators, sorcerers); SM2 has nothing found that is specific to the other three. Battlesector's Khorne DLC gives World Eaters
its daemons and a Daemon Prince. Its Black Legion DLC: see below.

### Battlesector: Black Legion DLC (owned since 2026-12-27)

17 variants converted in a scratch folder and rendered in idle, move, attack and death (one frame each): all whole, weapons in hand
(they are part of the meshes; hanging them on slots is not needed), 17,700-64,600 triangles. Not built into a pack, not seen in the game.
`battlesector2glb.py` reads the DLC as it is (`--faction blacklegion`).

| Unit | In `dow4-chaos` today | Use |
|---|---|---|
| Legionary, Havoc, Raptor, Terminator, Helbrute, Sorcerer, Cultist | yes, UA and SM2 | second source for players without SM2; Terminator: a plain Chaos one, where SM2's is a Scarab Occult |
| Chaos Lord (hammer, chainaxe, maul) | UA only | better `lord` |
| Master of Executions | no | better `champion` (now `chaos_lord_khorne`); World Eaters commander |
| Chosen | no | better `aspiring_champion`, or a unit of its own |
| Obliterator | no | new unit, all five Chaos packs |
| Forgefiend (autocannon, ectoplasma), Venomcrawler | no | new daemon engines, all five |
| Cultist Firebrand | no | cultist leader |
| Rhino | no | no donor unit found for a transport: scenery at best |

Needed first: `battlesector.json` holds one `faction` and one `dlc` per pack, and `csm` uses them for the Khorne Daemon Prince. Both have to
be allowed per model, in `pack_battlesector.py` and in the ownership question of `better_models.py`.
New units have no free SpaceMarine unit left in `dow4-chaos`; the way in is a donor weapon variant behind an upgrade (done once, for the
Norn). Which variants fit is not checked. Without the DLC such a unit has to fall back to a UA model.
Colours are black and gold; whether they take legion colours is not checked.

### Print kits, checked 2026-12-27

`Media/Art/Warhammer 40000/Chaos` (29 GB). 24 kits picked, 22 measured and rendered (front, side, largest part); none fitted to a rig yet.
"Good" = separate limbs, a pose near a rig's rest pose, and nothing better in UA or SM2.

| Kit | Use | Verdict |
|---|---|---|
| `disgusting-resilient-drone-of-nurgle` (7 parts) | Death Guard drone (UA one has 2,179 triangles) | **Good, start here**: hovers, no limbs to bend; hull, motors, mower and spitters are apart and need placing |
| `prince-demon-de-nurgle` (15 parts) | Daemon Prince of Nurgle | **Good**: wings, arms, legs, tail, heads separate and in place; two wing styles |
| `Part+of+Disgusting+Resilient+Terminator+Bodyguard` | Deathshroud, on the terminator rig | **Good**: 3 figures, most arms separate, in place |
| `Part+of+a+...+Terminator+Lord+Builder` (32 parts) | Blightlords | **Good**: 6 bodies, many arms; some arms lie apart |
| `Coronas+Typhon` | Typhus as a commander | **Usable**: arms, body, helmet separate but laid apart |
| `Magnus the red` | see above | **Usable** |
| `Angry Rhino Cheaftain` (5 parts) | World Eaters lord on Juggernaut, UA juggernaut rig (93 bones, 18 clips) | **Usable**: assembled, but the mount is mid-leap and in one piece |
| `Eightbound - Gym Bros` (47 parts) | Eightbound, which neither UA nor SM2 has | **Usable, much hand work**: every part sits at the origin, nothing in place |
| `All+is+Dust+Tzaangors` | Tzaangors | **Usable**: bodies with arms held out, weapons separate; SM2's Tzaangor has a rig already and goes first |
| `Winged Demon Prince_+Necrosphinx` (5 parts) | extra Thousand Sons monster | **Usable**: assembled, four-legged, so it needs a four-legged rig |
| Maulerfiend, Forgefiend | daemon engines for all four | **Later**: parts scattered, some limbs one side only, up to 4.9 million triangles each |
| Rubric builder, Scarab Terminators | Thousand Sons | **Skip**: SM2 has both with rigs and clips |
| `Disgusting+Remix+Squad`, Kakophanii, Palatine Blades, Ahriman, Master of Executions | infantry, characters | **Skip for now**: bodies are single posed pieces |
| `Slopo+Fat+Walkers` | Plaguebearers | **Skip**: seven figures in one file, posed |
| `Plague+Dreadprince` | Nurgle prince | **Not judged**: torso is an OBJ the check did not read |
| `khorne berserkers - busy bees`, `plagueburst crawler.rar` | | **Not checked**: archives inside the first were not read, the second did not open |

Rules: local only, never in a repo or release, except Magnus (CC BY-NC-SA 3.0, in the Thousand Sons download since 0.4.2 with credit). Many of these are marked CC non-commercial share-alike (the Magnus kit and the Sumbu kits among
them); others carry no clear licence. No kit has colours: each needs its palette painted by script.

### Own rig and animation, tested 2026-12-27

Test: a static, CC BY winged figure with a scythe from Sketchfab (`f72b0ce6dd374d68b3b44d02891fc354`, by s8819296, 35,112 triangles, one fused
piece, no skeleton). By script in headless Blender it got 26 bones, skin weights and four clips keyed from pose tables alone: idle 3.0 s,
walk 1.2 s, two-handed overhead chop 1.6 s, death 2.8 s. Rig, clips and film take about 20 s of machine time a round. Converted to `.tyrm`. **Not seen in the game.**

- Reads well in Blender at a distance: idle, walk, chop, death. Weak: in the death the scythe goes through the floor while he kneels; skin stretches where arm meets wing, the free hand is stiff, fingers do
  not move. Clean parts (kits with separate arms and wings) avoid the first.
- Traps: a fused prop leaves triangles to the foot or robe, cut them; measure the lowest body point on every third frame, a death sinks into the
  floor without looking wrong in a wide shot; imported parents carry the orientation, apply it before removing them.
- Still to key per primarch: second melee, ranged or cast, flight, spawn, hit. Not planned: the game's paired kill moves.
- An STL also needs decimating, UVs, a paint script and baked maps. The test figure came with a texture, so that part is not proven here;
  it is for the four Tyranid kits (`stl-models.md`).

### Magnus, built 2026-12-27

- The kit's parts lie exactly 25.4 mm (some a quarter of that) off their seats along the axes; `seats.py` found it from peg and socket faces.
- Paint is by connected shell: each shell gets a zone (skin, gold, enamel, bone, feather ...), each zone a dark and a light colour mixed by
  surface curvature, then occlusion. Baked to 2048 maps on a mesh reduced from the full sculpt.
- `build.py` (about 3 minutes) makes `body.blend`; `anim.py` with `clips.py` makes checks, film, `magnus.glb`; `glb2tyrm.py` makes `magnus.tyrm`
  (8 MB). `--fast` bakes at 512 for trying weights and poses.
- Known weak points: skin stretches at the waist and the left ankle in the widest poses; fingers do not move; the walk is a walk, no run.
- Still to key: flight, spawn, hit.

**Blender MCP.** Not installed. `ahujasid/mcp-for-blender` (GPL-3.0) sends Python to an open Blender window and returns pictures; the test did the
same through headless Blender. It adds one thing: the owner can watch and correct a pose by hand. `ai` has no screen in this session, so it
would run on a desktop PC. Its port has no authentication (keep it on localhost or an SSH tunnel) and it sends usage counts unless
`DISABLE_TELEMETRY=true`. Final builds stay scripts, so they can be repeated.

**Animation sources, in order:** UA clips where the body fits a UA rig; the Lion's 157 clips from the owner's DoW4 as timing reference or retarget for
two-legged primarchs (local only, he has no death clip and no wings; retarget not tried); own keys for the rest.

**Downloads.** Cults3D, Thingiverse, Printables, MyMiniFactory and Thangs block the automated browser, and Cults needs a login: the owner
downloads. Sketchfab works by API with his token. Its "Magnus the Red, Daemon Primarch" is a bust, not usable. "Private use" kits are
local only like all STLs. Uploads there of UA models under CC BY are not the uploader's to license.

### Fulgrim and Mortarion, built 2026-12-28

- Neither has legs. Bones called thigh, calf and foot are left out on purpose: with them the plugin takes a model for a humanoid and plays
  the game's two-legged paired moves on it.
- Fulgrim's coil ripples on the spot and does not uncoil, so he looks as if he slides when he moves. His glaive brushes a wing as he falls.
- Mortarion's wing seats were set by eye (the kit has no socket). A small dark gap shows under the left arm when he fires.
- How they were made, and what the next kit can reuse: dow4-notes `guide/references/stl-models.md`.

### Buildings

All four start from the 15 Chaos buildings of `dow4-chaos`, in legion colours. Then one landmark per legion (the HQ) as an original
design with the remake kit, accepted one by one as before. Building overlays only play idle, so they need no new animation.

## 3. Plugin work

1. **Shared models.** A pack cannot use another pack's models today (no such key found in the plugin or its README). Without it each
   legion ships its own copy of ~25 Chaos models. Add `"shares": ["csm", "dae"]` to `pack.json`: a model name missing in the pack is
   looked up in those packs. Paint must be applied per pack. The single-faction zips then need the shared models packed in.
2. **Primarch as a playable unit.** The donor unit is `unit_spm_primarch_lion`. Every SpaceMarine pack already gets a copy of it, and it
   spawns and is drawn: `dow4-chaos` shows its Daemon Prince there (photo in run `rm1-csm`), Eldar its Phoenix Lord. Open: whether it
   can be picked as a commander and fights in a normal match. Run `prim1-csm` (Chaos pack copy with it as the only commander): the lobby
   and the battle took it, the match was won with no plugin fault, but **no commander was fielded** in 224 s. That is not about the
   primarch: the AI fielded none in `v01-csm`, `x04-csm`, `v01-sob` and `x07-eld` (about 600 s) either, while the Ork and AdMech slots had
   theirs each time. A stock SpaceMarine AI does field one. Find out why the AI of SpaceMarine-donor packs does not, and call the
   primarch by hand once.
3. **Balance.** Confirmed in the game's data: the Lion's skirmish unit carries `abi_spm_primarch_c04m14_boost_allies`, a passive buff on
   the whole army of its slot, without range or end, made for one campaign mission. Copies go without it (`Hive.DropCampaign`, any ability
   whose id names a mission). What the buff changes was not read; the author of Nexus 89 says it doubles allies' health. All five Chaos
   packs won an AI match without it (2026-12-28).
4. **Abilities** stay the donor's rules under new names. Flight is a move clip, not a real flying unit.
5. **Lobby numbers**: 8 of 21 used (10-30); 12 fit.
6. **Release size**: the all-in-one zip is already 1.9 GiB against GitHub's 2 GiB limit. Four more packs need a split (Chaos zip apart).

## 4. "All the support of the others": done means

State 2026-12-29:

- [x] in the lobby with icon, commanders, colours; own presets and Army Painter (`.paint` files)
- [x] every unit, leader and building has its model, height, clips, attack states, turret aim
- [x] surface maps, unit pictures, HUD colour, own resource with one set of numbers in `pack.json`
- [x] names for units, buildings, upgrades, research; voices per unit (voices not checked by ear)
- [x] AI builds a normal base and wins its check match
- [x] showcase photo of every model, README with in-game pictures and a not-tested list
- [x] `better_models.py` for the player's own SM2 / Battlesector (the full install by a player was never run)
- [x] primarch seen idle, moving, attacking and dying in the game

## 5. Order

| Stage | What | Gate |
|---|---|---|
| 0 | Plugin: commanders of SpaceMarine-donor packs under the AI; shared models; primarch check; Black Legion models in `dow4-chaos` | a Chaos match with a primarch-slot unit fielded and photographed |
| 1 | World Eaters: tables, art build, showcase, match | Angron fights in the game. Proves the whole recipe with the one ready primarch |
| 2 | Death Guard, line units from UA; print kits: drone first, then the Nurgle prince for the primarch slot, Deathshroud | match won, all models seen |
| 3 | Thousand Sons with the UA Tzeentch prince in the primarch slot until Magnus is accepted | match won, all models seen |
| 4 | Emperor's Children with the UA Slaanesh prince in the primarch slot | match won, all models seen |
| 5 | Primarchs from kits with own rig and clips: Magnus (kit is here) first, then Mortarion and Fulgrim when downloaded; Eightbound; legion HQs; Angron's better body | one at a time, film in Blender accepted, then seen in the game |
| 6 | Zips and release | done: 0.4.0 on 2026-12-29, one zip per faction |

Machine times measured on earlier packs: a 28-model race converts in about 12 minutes, one print-kit fitting build takes 3 to 7
minutes (with several rounds per model), a check match about 6 minutes, a picture run about 4.5 minutes per pack. As before, the owner
starts the art builds. SpaceMarine-donor HUDs can be checked on `ai` after all: a two-player map whose slot 1 is Space Marine
(`HiveCity_HighStratum_mp_2p_01`, `SLOT=1`). All five Chaos HUDs were seen that way on 2026-12-28.

## 6. Decisions

1. Mortarion and Fulgrim: the owner downloaded both kits on 2026-12-28. Their terms allow private use only, so the models stay local and the
   downloads carry the stand-ins.
2. World Eaters donor: SpaceMarine (decided).
3. Black Legion DLC: bought by the owner on 2026-12-27.
