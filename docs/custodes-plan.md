# Plan: Adeptus Custodes as a lobby faction

Status 2026-12-29: **stages 1 to 6 done in the night run; the zip is built and tested, publishing waits for the owner's word.** What was seen and
what was not: README of `dow4-custodes`. The rules of the night run are in section 7. Read with [faction-plan.md](faction-plan.md), [chaos-legions-plan.md](chaos-legions-plan.md) and [status.md](status.md).

Repo `dow4-custodes`, pack id `cus`, donor SpaceMarine, lobby value 22 (free).

## 1. What was checked

- **No mod has them.** All 122 Nexus mods, names, summaries and full descriptions: no "custod" anywhere (2026-12-28).
- **Ultimate Apocalypse has no Custodes models.** Its `legio_custodes` folders hold one banner texture.
- **Rigs that fit exist** in `dow4-inquisition/out/glb`: Grey Knight with halberd and wrist gun (`melee_1_halberd`-`3`, `run_stormbolter_*`),
  Purifier with sword and shield, Terminator with halberd. All three already run in the game.
- **Print kits** are on the file server (`Adeptus Custodes/`, about 100 archives). 17 part sets were rendered as they lie; verdicts in section 4.
  Sheets and scripts: `~/.cache/dow4-build/custodes/`.
- **No plugin work is known to be needed** for stages 1 to 4.

## 2. Two looks, one pack

1. **Base look** (stage 1): the Grey Knight, Sisters and Inquisition models we already build, in gold and crimson. Playable early, same sources
   as the released packs. It will look like gold Grey Knights, not like Custodes.
2. **Real look** (stages 2 to 4): the print kits on those same rigs, one model at a time, each replacing its base model.

## 3. Roster

Donor squad sizes are from the game's data (`dump_SpaceMarine.txt`); 4+1 means four models and a leader.

| Donor | Custodes unit | Base model, rig | Print kit |
|---|---|---|---|
| `intercessor` 4+1 | Custodian Guard, spears | `id_grey_knight` halberd | Guard (Spear), jimsbeanz |
| `bladeguard` 2+1 | Custodian Guard, sword and shield | `gknight_champion` | Guard (Sword and Shield), jimsbeanz |
| `eradic` 2+1 | Custodian Wardens, pyrithite (melta) spears | `id_grey_knight` halberd | Warden (Spear), jimsbeanz + Pyrithite Spears, MikeTitan |
| `eliminator` 2+1 | Sagittarum Guard | `grey_knight_codex` | Sagittarum Guard |
| `asintjumppack` | Venatari | `grey_knight_codex`, jump clips | Venatari Builder |
| `terminator` 4+1 | Allarus Custodians | `grey_knight_terminator` halberd | Allarus Terminator Builder |
| `outrider` 2+1 | Vertus Praetors | `tempest` speeder, then Eldar jetbike rig | Dawneagle Jetbikes |
| `infiltrat` 4+1 | Prosecutors (Sisters of Silence, bolters) | `battle_sister_rt2` | Sisters of Silence |
| `infernus` | Witchseekers (flamers) | `battle_sister_rt2` | same kit |
| `asintercessor` 4+1 | Vigilators (greatswords) | `sister_repentia_rt2` | same kit |
| `dreadnoughtrdm` | Contemptor-Achillus | `grey_knights_dreadnought` | Achillus Dreadnought |
| `invictor` | Telemon | `dreadknight` | Telemon, Kit 1 |
| `gladiator_reaper` | Pallas | Razorback | Pallas |
| `gladiator_valiant` | Caladius | Predator | Caladius |
| `repulsorexec` | Coronus | Land Raider | Coronus |

| Commander donor | Commander | Note |
|---|---|---|
| `primarch_lion` | Trajann Valoris | kit body and cloak are one piece |
| `phoboscptuniq` | Shield-Captain, castellan axe | |
| `termcptuniq` | Shield-Captain in Allarus armour | known fault: pack numbers do not reach this donor in battle |
| `chaplainuniq` | Shield-Captain on Dawneagle | this donor rides a bike |
| `chflibruniq` | Knight-Centura | her null aura under the Librarian's rules; no Blade Champion kit was found |

**Numbers, first guesses.** The army should feel few and hard to kill:

| Unit | squad | hp | damage | cost |
|---|---|---|---|---|
| Guard with spears, Allarus | 0.5 (3 models) | 1.9 | 1.6 | 1.25 |
| Sword and shield, Wardens, Sagittarum (3 already) | 1.0 | 1.4 | 1.25 | 1.4 |
| Venatari, Praetors | 1.0 | 1.3 | 1.2 | 1.35 |
| Sisters of Silence | 1.0 | 0.6 | 0.75 | 0.65 |

Fewer, tougher models also suffer less from splash, which hits every model in full. That comes on top of these numbers, so check it first.

**Resource** (command points): "Vigilance", earned by holding ground: time, listening posts, captures. Target as in the other packs on
this donor: about 7.5 points at ten minutes.

**Voices:** Grey Knight sets (`gk_knight`, `gk_terminator`, `gk_commander`, `gk_dreadnought`). Sisters of Silence get an empty list and are silent.

**Buildings:** the 11 accepted Inquisition remakes through `remake_colours.py`. An own HQ later.

**Colours:** default gold and crimson, plus shield-host presets for the Army Painter.

## 4. Print kits as rendered

| Kit | State | Verdict |
|---|---|---|
| Guard (Spear) `cus2_*` | body, head, two arms, in place, no cloak | **Pilot** |
| Guard (Sword and Shield) `cus03_*` | body, head, shield arm, sword arm, in place | **Good** |
| Warden (Spear) `cus_*` | same split, long cloak fused to the body | **Good**, cloak needs weights |
| Venatari | legs, torso, arms, lance, wings, in place | **Good** |
| Achillus | torso, limbs, spear, in place; some limbs one side only, to mirror | **Good** |
| Dawneagle | bike and rider in one piece (`Jetbike.stl`), hovers | **Good**, no legs to animate |
| Allarus | torso and one leg set in place, arms to choose, shoulders apart | **Usable** |
| Sagittarum | bodies whole, arms and guns shifted sideways | **Usable** |
| Coronus | `Body.stl` whole, pods and turret apart | **Usable**, rigid |
| Caladius, Pallas | about 20 pieces each, laid out for printing | **Usable**, placing by hand, rigid |
| Telemon | parts scattered, but an assembled `Pose.stl` and `Assembly.blend` come with it | **Usable** |
| Trajann | axe and head separate, body and cloak one piece | **Hard**, last |
| Sisters of Silence | arms, torsos and helmets fit a rider on a lioness; two figures on foot | **Open**: standing legs still to be found or taken from another kit |

**Risk.** Legs, tabard and torso are one mesh in every infantry kit. Our fitting script has done monsters, never an armoured man on a
marine rig. The pilot answers that before anything else is started.

**In the public zip (owner's decision, 2026-12-28): only the finished, baked models, under plain names** (`custodian_guard_spear`, not the
kits' joke names). No original STL goes into the repo or the zip. `CREDITS.md` still names every kit's title, maker and page. Read in the archives: CC BY-NC-SA for Guard (Spear) (jimsbeanz), Captain (Davey_With_Gravey), an Achillus (Winterburn) and
the Pallas weapons (OrionRS); that licence also asks for a link, a note of our changes and the same licence on the converted model. The
other kits: look up the licence on the maker's page before use. Page forbids sharing: that kit stays out of the zip and the unit keeps its
base look there. No licence to be found: included, as the owner decided, and listed in the morning report.

## 5. Stages

Times are the agent's own, from machine times measured on earlier packs. They leave out the sandbox queue. Added up: 13 to 15 h one after the
other, about 8 to 10 h with kits built side by side on both machines (section 7).

| Stage | Work | Done when | Time |
|---|---|---|---|
| 1. Playable | repo, tables, gold base look, buildings, voices, HUD | every model photographed, AI match won, commander fielded | about 1 h |
| 2. Pilot | Guard (Spear) on the halberd rig, painted by script | film from a match: walk, shoot, strike, die, paired kill; passes the checks in section 7 | about 45 min |
| 3. Core army | sword and shield, Wardens, Allarus, Sagittarum, Venatari, jetbike, Achillus | same film for each | 4 to 5 h |
| 4. Rest | Sisters of Silence, Telemon, three grav-tanks, captains, Trajann | same | 4 to 6 h |
| 5. Finish | balance over three or more matches, own HQ, README pictures | checklist of chaos-legions-plan section 4 | about 2 h |
| 6. Zip | public zip built and tested, notes and credits written | ready to publish; publishing waits for the owner's word | in stage 5 |

If the pilot fails, stages 3 and 4 shrink to what needs no leg weights (jetbike, tanks, dreadnoughts), and infantry gets kit heads, shoulders
and weapons on Grey Knight bodies.

## 6. Limits to know

- The stock Space Marine AI builds almost nothing on Medium, and a small elite army makes that worse. As an opponent the pack needs VeryHard.
- Rules, abilities and weapon effects stay the donor's under new names. Single player only.
- Disk on `ai`: 37 GB free of 929 (97 % full), 41 GB of it old test runs in `out/runs`. Kits and bakes go to `9900x` (751 GB free).
- Another session has uncommitted plugin changes in the main checkout and is using the sandbox: work in the new repo, tool changes in a worktree.

## 7. Unattended run

**Owner's decisions (2026-12-28):** print kits go into the public zip as baked models under plain names; Sisters of Silence are the cheap infantry; the agent starts
the art builds itself, for this pack; `9900x` may be used for this task.

**Names.** The faction is "Adeptus Custodes" in public, units carry their Games Workshop names. Models get plain names after the unit.

**Keep the minimum.** Per kit: the finished model, its textures and clips, the build script and the credit line. Unpacked STLs, high-detail
meshes and trial bakes are deleted once the model has passed its checks. The owner's own archives on the file server are only read, never
changed or deleted; a rebuild unpacks them again.

**Which machine does what**

| Machine | Work | Limits |
|---|---|---|
| `9900x` (24 threads, 56 GB free memory, Blender 5.3.1) | unpacking kits, fitting, bakes, Blender films | no game launches. 16 threads while nobody uses it, 6 while somebody does, none while a game runs. `nice 19`, in a systemd user unit |
| `ai` (22 threads, 31 GB, shared) | tables, base-look conversion, all matches | Blender gets 8 threads while a match runs, one job at a time; never core 4. Sandbox through `box_wait`, other sessions first |

- Look at load, memory, disk and who is using the machine before every job, not once at the start.
- `9900x` gone or asleep: go on alone on `ai`, look again every 30 minutes. Block sleep there only while a job runs.
- `ai` under 15 GB free: stop bakes there and copy results over one at a time. Never delete another session's files or old runs to make room.
- Two kit workers at most, one kit each in its own folder. Workers never launch the game.

**Instead of the owner's yes.** A kit replaces its base model only when all hold: `sync_check.py` within its stretch limit; feet and weapon
where they belong in every clip; no holes or black parts; walk, strike and death looked at in a film from a match. Three failed rounds: keep
the base look, write down why, go on. If the pilot fails, take the fallback under section 5 and go on.

**Order when time runs out:** stages 1, 2, 3, then 5 and 6 for what is there, then stage 4. The pack must be playable at every commit.

**Never overnight:** publish a release, make the repo public, touch another pack or session's files, reboot or change either machine's settings.

**Morning report:** what is in, what kept its base look and why, one film, in-game pictures, match results, licences not found, what is untested.
