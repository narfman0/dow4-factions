# Plan: seven complete factions, one repository each

Status: proposal, not started. Owner of this file: the coordinating session. Workers read it before anything else.

## Goal

Each Ultimate Apocalypse race that Dawn of War IV lacks is a complete lobby faction, documented in its own
repository the way `dow4-tyranids` is: own models and animations for every unit, commander and building, own unit
pictures and lobby pictures, own HUD colour, own voices, own names and numbers, a README with in-game screenshots
and a tested/not-tested list. Order: Eldar, Dark Eldar, Tau, Sisters of Battle, Inquisition, Chaos Daemons, Chaos
Space Marines last.

Rules from the owner: no more pre-releases (nothing is packaged or published as a release until he asks);
every completed step is shown with a screenshot from the game; game runs on `9900x` are short and batched.

## Layout

| Repository | Holds |
|---|---|
| `dow4-factions` | the one plugin all seven share (`plugin/`), the art and test tools (`tools/`), engine findings (`docs/`) |
| `dow4-<race>` (seven) | everything that is that faction: `pack/` tables (pack, units, names, mapping, voices, sources), `docs/` screenshots, README, credits; built art in `out/` (git-ignored) |

One plugin instead of seven copies of the Tyranid plugin: a fix lands once, and several factions can share a match
(proven with six). A faction repository is still self-contained for a reader: its README says what the faction
is, shows it, and says how to install plugin + pack.

## Who does what

| Work | Who | Where |
|---|---|---|
| Plugin features and fixes | one engine worker at a time (plugin code is never edited by two sessions) | `dow4-factions`, machine `ai` |
| A faction's tables, README, review of its built art | one worker per faction, in parallel | its own repository, machine `ai` |
| Building art from the source files (models, voices, pictures) | the owner, by command | machine `ai` (`tools/pack_all.sh`) |
| Game runs and screenshots | the coordinator only, from a queue | `9900x` |
| Checking workers' claims, merging requests, reports to the owner | the coordinator | |

The art build is not run by the coordinator or by any worker. Workers prepare the tables it reads and review what
it produced (render sheets, logs, game screenshots), then hand the owner the exact rebuild command for what
changed (`tools/pack_convert.sh <repo> <model> ...`). Built art never enters a repository.

Workers do not touch `9900x`, do not edit `dow4-factions/plugin/` unless they are the engine worker, do not touch
another faction's repository, and commit with explicit paths. What a faction needs from the plugin goes into
`dow4-factions/docs/requests.md` as one line (faction, need, evidence); the coordinator hands it to the engine
worker.

## Stages

### Stage 0: engine ready (engine worker; 2 game runs)

1. HUD recolour for Space Marine and Adeptus Mechanicus donors: needs the sprite names of those HUDs (one Census
   run each with a pack of that donor in slot 1).
2. Confirm the text keys of stratagems, abilities, research and upgrades in those same runs; fix the name tables'
   key form if wrong.
3. Port from the Tyranid plugin what the packs lack: showcase and gallery (spawn every unit and building of a
   pack near slot 1 and photograph each), lobby faction icon and commander pictures per pack, local model
   overrides (`models/override/`), hiding donor effects that sample the hidden donor mesh.
4. `tools/render_sheet.py` wrapper per pack (`out/sheet-units.png`, `out/sheet-buildings.png`) so a faction
   worker can judge a build without the game.

Done when: a pack with no art still passes a lobby run, the showcase runs for a pack that has a few models, and
both HUD donors recolour (screenshots of each).

### Stage 1: tables complete (seven faction workers in parallel; no game runs)

Per faction, against its donor's full twin list (`out/runs/*/factions/twins_<id>.tsv`):

- every donor unit, commander and building has a pack model in `sources.json`/`mapping.json`, or a written
  reason why it keeps the donor look;
- a loadout per model (`--show`/`--hide`), since the source models carry every wargear option at once;
- clip tables (idle, move, melee, fire, die), heights, building footprints;
- names for every unit, building, stratagem, ability, research and upgrade; stats reviewed against the roster
  survey (`dow4-tyranids/out/ua-survey/<race>.json`);
- voice table checked against the folders that exist (`tools/pack_audio.py <repo> --list`);
- HUD colour; README skeleton with the unit and building tables.

Done when: `DRY=1 tools/pack_all.sh <repo>` reports every job ready and the worker's report lists what is still
a stand-in.

### Stage 2: art built (owner; hours of machine time on `ai`, no game runs)

`tools/pack_all.sh ~/workspace/dow4-<race>` per faction, Eldar first. Voices for Eldar, Dark Eldar, Tau and Sisters
need Soulstorm's two speech archives (installed on `9900x`) unpacked on `ai` first.

### Stage 3: review and fix (faction workers; 1-2 game runs per faction)

- Read the build logs and look at the sheets: missing or doubled parts, black materials, wrong loadout, models
  that failed. Fix tables; list the rebuild command for the owner.
- One showcase run per faction when the sheet looks right: every unit and building in the game, photographed.
  From those: wrong scale, facing, floating or sunk models, clips that do not fit the donor's movement.
- Voices: one run with voice tracing on; which shouts found a line, which stayed silent.

Done when: the showcase screenshots show every roster entry as itself, and the open defects are written down.

### Stage 4: faction complete (coordinator + faction worker; 1 run per faction, 2 shared)

- Final showcase and lobby/HUD screenshots into `docs/` and the README gallery; "what is and is not tested".
- Shared runs: all factions through the lobby in AI matches (six per match, two matches), long enough for
  Space Marine donor AIs to produce on a map where the stock AI does.
- The owner plays each faction by hand; his findings reopen stage 3 for that faction.

No release is cut. When every faction is at stage 4 the coordinator says so and waits.

## 9900x

It is the only machine with the game, it is the owner's desktop, and a run takes over his monitor.

- One game at a time. Only the coordinator launches. Before every launch: no `DawnOfWar4.exe` running (if he is
  playing, wait and do not ask), monitor awake, his installed plugins moved aside and restored afterwards.
- Runs go through one queue (`dow4-factions/out/queue.tsv`: requester, purpose, command, status). The coordinator
  merges requests: six factions per lobby run, one showcase per faction covering units and buildings together.
- Budget for the whole plan, about 5 minutes each: stage 0 two runs, stage 3 up to two per faction, stage 4 one
  per faction plus two shared: about 25 runs, a little over two hours of his monitor in total. Per-step runs only
  when hunting a crash.
- Runs are grouped into windows he names (for example "tonight after 22:00"); outside a window the queue only
  grows. The machine is suspended overnight, so an unattended night batch needs him to leave it on.
- Nothing else heavy runs there. Builds, Blender, audio and reviews run on `ai`. `9900x` has Blender and 24 idle
  cores; using it to shorten the owner's art build is his choice, and never while a run is queued.

## Workers

- Each worker gets: this file, the `dow4-modding` skill, its repository, its stage, its definition of done, and
  the rule list above. It cannot ask questions; unclear points go into its report.
- A worker's report is a claim. The coordinator checks commits (`git log`, `git ls-files` for art), reruns the dry
  build, and looks at the screenshots before telling the owner anything is done.
- At most seven faction workers plus one engine worker at once. Stage 1 is the only fully parallel stage; stages
  3 and 4 are paced by the art build and the run queue.

## What will not be the faction's own

Stated so "everything" is not over-read: rules and weapons stay the donor's (own names and
numbers on top); abilities did too until 2026-12-29, see [abilities-plan.md](abilities-plan.md); effects and weapon sounds stay the donor's; pack models take the race's own colour schemes, picked or edited in the army painter (three colours, no decals); single-player skirmish only. `docs/native-faction.md` has what the engine refuses.

## Open decisions (owner)

1. One shared plugin (this plan) or a standalone plugin per faction like the Tyranid one.
2. The model the workers run on: subagents inherit the coordinator's model unless `delegation.model` is set in
   the Hermes config.
3. The run windows on `9900x`.
