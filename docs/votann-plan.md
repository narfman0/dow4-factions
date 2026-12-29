# Plan: Leagues of Votann as a lobby faction

Status 2026-12-29: **all seven stages done, not published.** What was seen and what was not: README of `dow4-votann`, "State". The zip was tested
from the lobby on a stock map with plugin 0.4.3 (this branch), which draws the bodies of fallen soldiers.
[chaos-legions-plan.md](chaos-legions-plan.md) section 4 (what "done" means) and [status.md](status.md).

Repo `dow4-votann` (public from the first commit), pack id `vot`, donor SpaceMarine, lobby value 20 (21 went to the Guard pack).

## 1. What was checked

- **No mod has them.** All 122 Nexus mods, names, summaries and full descriptions, searched for Votann, Squats, Kin, Hearthkyn, Demiurg
  (2026-12-29): no hit.
- **Dawn of War has no Kin**, so for this pack neither models nor voices nor buildings can be converted from Ultimate Apocalypse. Custodes lacked
  only the models. This is the first pack that needs all three made.
- **Print kits for the whole range** are on the file server (`Warhammer 40000/Votann/`, 19 GB, 12 kits and a head pack), all by one maker, The
  Exotic Greeble, so the army has one style. One loadout of each kit was rendered as it lies: section 4.
- **Rigs that fit exist and already run in the game:** `storm_trooper` (rifle, 12 clips), `terminator`, `purgation` (heavy weapon), `librarian`
  (sword, casting pose), `dreadnought`, all in `dow4-inquisition/out/glb`; two-handed weapons from `vigilator` in `dow4-custodes`.
- **No plugin work is known to be needed.**

## 2. Donor: SpaceMarine

| | SpaceMarine | AdeptusMechanicus |
|---|---|---|
| Commanders | 5, one is a psyker, one rides a bike | 2 in use (Tau) |
| Fit | bikes, heavy squads, terminators, three tank slots; two walker slots need an answer | builder, robots, relay network suit the Kin well |
| Proven | 9 of 13 packs, HUD colours seen | 1 pack; 6 to 9 unconfirmed building sites a match, HUD recolour not seen |
| Print-kit pipeline | done once end to end (Custodes) | never |

AdeptusMechanicus suits the lore better. SpaceMarine gives parity: five commanders and the tested path.

## 3. Roster

| Donor | Votann unit | Kit | Rig |
|---|---|---|---|
| `intercessor` 4+1 | Hearthkyn Warriors | Hearthkyn: legs (6 poses), torso, both arms with rifle | `storm_trooper` |
| `infernus` 5 | Hearthkyn, blasters (flamer rules) | same, `Nucleic Blaster` arms | `storm_trooper` |
| `infiltrat` 4+1 | Hearthkyn Salvagers | Kill Team upgrade set on Hearthkyn bodies | `storm_trooper` |
| `eliminator` 2+1 | Hearthkyn rail rifle team | same, `Fusion Rail Rifle` arms | `storm_trooper` |
| `asintjumppack` 4+1 | Salvagers with jet packs | `Jet Pack`, knife and fist arms | `storm_trooper`, jump clips |
| `asintercessor` 4+1 | Cthonian Beserks, axes | Beserks: bodies, legs, two-handed axe | `vigilator` |
| `bladeguard` 2+1 | Cthonian Beserks, power fists | same, `Power Fist` pair | `terminator` melee |
| `eradic` 2+1 | Brokhyr Thunderkyn (melta rules) | Thunderkyn: exo-frame, gun | `purgation` |
| `terminator` 4+1 | Einhyr Hearthguard | Hearthguard: body, pauldrons, crest, arms | `terminator` |
| `outrider` 2+1 | Hernkyn Pioneers | Pioneers: hover trike and rider | own, few bones |
| `dreadnoughtrdm` | Ironkin Steeljack, guns | **no kit**: own walker from the Thunderkyn exo-frame, enlarged, with vehicle guns | `dreadnought` |
| `invictor` | Ironkin Steeljack, fists | the same frame with gauntlets | `dreadnought` |
| `gladiator_reaper` | Sagitaur, autocannon | Sagitaur | own, wheels turn |
| `gladiator_valiant` | Sagitaur, beamer | same, other weapon | own |
| `repulsorexec` | Hekaton Land Fortress | Hekaton | own, wheels and turret |

| Commander donor | Commander | Note |
|---|---|---|
| `primarch_lion` | High Kahl | Kahl kit, big crest, axe |
| `termcptuniq` | Einhyr Champion | hammer and shield or gun. Known fault: pack numbers do not reach this donor in battle |
| `chflibruniq` | Grimnyr | psyker on psyker rules; the two CORV drones in the kit are left out at first |
| `phoboscptuniq` | Brokhyr Iron-master | body, cloak, gun and staff are one piece |
| `chaplainuniq` | Hernkyn Trailmaster | this donor rides a bike: Pioneer trike with another rider |

Generic ranks only, no named characters. No kit exists for Kapricus, Earthshakers, Memnyr or the current Steeljacks; the walker above is our own design, not a copy.

**Numbers, first guesses:** slow and hard to kill, strong guns, fast only on wheels.

| Unit | hp | damage | speed | cost |
|---|---|---|---|---|
| Hearthkyn, all kinds | 1.15 | 1.1 | 0.88 | 1.15 |
| Hearthguard, Thunderkyn | 1.2 | 1.1 | 0.85 | 1.2 |
| Beserks | 1.1 | 1.2 | 1.0 | 1.15 |
| Pioneers, Sagitaur | 0.9 | 1.05 | 1.15 | 1.0 |
| Hekaton | 1.25 | 1.1 | 0.9 | 1.25 |

Short legs also slide less at 0.85 to 0.9 speed.

**Resource** (command points): "Yield". Points held and captured, listening posts, a little from time, almost nothing from kills. Target as on this
donor: about 7.5 points at ten minutes.

**Colours:** default dark steel, warm orange and bone; about seven more schemes of our own for the Army Painter.

## 4. Print kits as rendered

**None of them is assembled.** Parts lie turned for printing, so every kit must be put together before it can be fitted. For Custodes about half
the kits lay in place. Helpful: joints are round plugs and sockets, arms and heads are separate, bodies stand with legs apart.

| Kit | State | Verdict |
|---|---|---|
| Hearthkyn, Salvagers | legs, torso, arm pair, head, pack, all apart; one torso for everything | **Pilot.** Seated once, it serves 5 of 15 units |
| Hearthguard, Champion | torso and legs one piece, arms, pauldrons, head, crest apart | **Good**, shares pauldrons and heads |
| Thunderkyn | body with exo-frame one piece, gun with both arms one piece | **Good** |
| Pioneers | trike whole, rider apart | **Good**, no legs to animate |
| Sagitaur | hull whole, right-hand wheels and panels to mirror | **Good**, rigid |
| Hekaton | three hull sections plus about 20 parts, right side to mirror | **Usable**, most seating work |
| Beserks | torso, legs, weapon arms apart | **Usable** |
| Kahl | body and cloak one piece, legs apart in the pose | **Usable**, cloak needs weights |
| Grimnyr | body, staff, robe one piece; cloak apart | **Usable**, robe hides the legs |
| Iron-master | everything but the head one piece | **Hard**, arms must be cut free; last |

Kits are 0.5 to 7 million triangles; a unit in the game gets 20,000 to 30,000. Seven of the 86 files rendered have a wrong triangle count in
their header and load empty in Blender: set it to (file size - 84) / 50. Sheets and script: `~/.cache/dow4-build/votann/`.

**Main risk: proportions.** The rigs are human or marine. Kin legs are short, so joints move and strides shrink; feet, two-handed grips and paired
kills can break. The pilot settles that first.

**Licence:** no kit states one, and the maker's Ko-fi page blocks our browser. Not known.

## 5. What the other packs convert and this one must make

- **Buildings, 13 models** (headquarters, three production buildings, research, redeployment, three listening post tiers, generator, node, small and
  large turret): own designs with `tools/remake/kit.py`, heavy bevelled blocks, forge glow, no skulls or eagles. Gun turrets reuse Hekaton weapons. Limits
  of the kit guide (45,000 triangles for the headquarters). Until they exist: Inquisition buildings recoloured, as a placeholder only.
- **Voices, 12 sets of about 40 lines**: other packs have 660 to 1,600 recorded lines, Custodes 311. Own short lines, spoken by the text-to-speech
  voices already used for The Last Dawn (`dow4-campaign/tools/voice.py`), designed from a description, no actor imitated. Events as in the
  other sets: selection, move, attack, combat, capture, under fire, damage, die, unit complete, ability.
- **Badge and frames:** own emblem (`tools/pack_icon.py`), HUD wash in the pack's colours.

## 6. Parity: done means

- [x] lobby entry with badge, five commanders, eight schemes, Army Painter on every model
- [x] 15 units and 5 commanders: model, squad leader, weapon variants, height, clips, turret aim, foot speed measured
- [x] walk, shoot, strike, paired kill and death of every unit seen on film from a match; a fallen commander lies down. *Walk and fight: all. Death on film: Hearthkyn, Theyn, axe
  Beserks, High Kâhl; the rest with `die_check.py`. Paired kills: 12 kinds of unit*
- [x] 13 buildings, surface maps, unit pictures, HUD colour
- [x] names for units, buildings, abilities, stratagems, upgrades, research; voices for every unit
- [x] own resource, one set of numbers in `pack.json`
- [x] AI builds a normal base, fields its commander, wins its check match; paper balance within 5 % of the donor, then the arena
- [x] README with in-game pictures and a not-tested list, `CREDITS.md`, zip tested from a lobby start on a stock map

Not applicable, as for Custodes: `better_models.py`.

## 7. Stages

Times are the agent's own. Yardstick: Custodes went from first look to tested zip in 8 h 40 min, sandbox queue included. This pack adds the
seating of every kit, the buildings and the voices.

| Stage | Work | Done when | Time |
|---|---|---|---|
| 1. Playable | repo, tables, names, resource, HUD; stand-in models from the Inquisition pack | AI match won, commander fielded | about 1 h |
| 2. Pilot | Hearthkyn Warrior seated, fitted, painted, animated | film from a match: walk, shoot, strike, die, paired kill | 1 to 1.5 h |
| 3. Core army | other Hearthkyn, Hearthguard, Thunderkyn, Beserks, Pioneers, Sagitaur, Hekaton | same film for each | 4 to 5 h |
| 4. Commanders, Steeljacks | five commanders, two walkers | same, plus each commander's fall | 3 h |
| 5. Buildings | three as a style test, then ten | owner says yes to the style; seen in a base | 2 to 3 h |
| 6. Voices | script, cast, about 480 lines | recogniser understands every line; a match plays them | 1.5 h, runs beside 3 to 5 |
| 7. Finish | balance, README pictures, credits, zip | section 6 all ticked | 2 h |

One after the other 14 to 17 h; about 10 to 12 h with voices and buildings alongside the units. The pack stays playable at every commit.

If the pilot fails three rounds: Kin bodies get their own short-legged skeleton with own clips (done before for Magnus and Angron), which adds about
3 h, or infantry keeps the stand-in look and only vehicles, bikes and buildings come from this plan.

## 8. Machines

`ai` has 131 GB free since two games were removed there on 2026-12-29, but its matches need the processor. Kits, seating and bakes go to `9900x`
(746 GB free, idle at the time), under the limits of [custodes-plan.md](custodes-plan.md) section 7. Matches stay on `ai`, in turn with the other sessions.

## 9. Limits to know

- As an opponent the pack needs VeryHard: the stock Space Marine AI builds almost nothing on Medium.
- Rules, abilities and weapon effects stay the donor's under new names. Single player only.
- No walker kit: the Steeljacks are the part most likely to need a second design.

## 10. Owner's decisions (2026-12-29)

1. Print kits go into the public zip as baked models, with credit; never the original files. The repository is public from the start.
2. The agent starts the art builds itself. `ai` has room again and does the work; `9900x` may be used too.
3. Generated voices are fine.
