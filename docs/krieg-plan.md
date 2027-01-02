# Plan: Death Korps of Krieg as a lobby faction

Status 2027-01-02: **approved by the owner (section 9). Stage 1 is done: the faction plays whole matches on the unchanged 0.9.0 plugin ([section 10](#10-stage-1-playable-with-stand-ins-137)); its repository is local only, nothing is published. Stages 2 to 4 are done: every man on foot, the leaders, the gun teams and the Death Riders are our own models (sections 5a and 5b). Open: Earthshaker Carriage, voices, icons, finish.**
Tasks: Vikunja #57 (the faction), #136 (this plan), #137 to #140 (stages 1 to 6), #141 (Sentinels and Rogal Dorn in Krieg colours), #142 (finish); section 6 says which does what. What "done" means: [chaos-legions-plan.md](chaos-legions-plan.md) section 4.

Repo `dow4-krieg`, pack id `dkk`, donor **Adeptus Mechanicus**, starts as a copy of the Imperial Guard pack (`dow4-guard`, `4bbdbad`), lobby value 14
(16 to 30 are taken, 15 is reserved for the Cult).

**Own models instead of print kits.** The owner decided this for the Cult on 2027-01-01; it was taken over here, and he approved the plan with it. No kit was opened.

## 1. In short

- **It is built on the plugin of 0.9.0 without a change**, so that it can go out as 0.9.0. Three things are left out for that (section 7): Krieg colours on the game's
  own Sentinels and Rogal Dorn, one ability, and the rules of the game's own field gun.
- **Said plainly: as single units, most of it is Cadians in other coats.** Of eleven Krieg entries one plays in a way no Cadian unit does (Combat Engineers),
  four do so in part, six only look and sound different. Tanks, Ogryns, Enginseer and buildings are the Guard's in other colours. What sets the army
  apart is its numbers as a whole (tougher, slower, weaker shots) and its look.
- **The look works.** Long coats and a rider on a masked horse both moved properly in Blender (section 5).

## 2. Units

Approved by the owner on 2027-01-01 as it stands.

"New" = does it play in a way no Cadian unit does?

| Krieg unit | In place of | What it is | New |
|---|---|---|---|
| **Combat Engineers** | nothing, extra squad | Small squad in heavy trench armour with flamers. Has to get close, burns whatever holds cover and weakens it first with Gas Shells. | **yes** |
| Death Korps Squad | Shock Troops | Ten men with lasguns, plasma guns can be bought. Digs in with Hold the Trench and keeps its ground where Cadians throw grenades. | partly: no Cadian squad can dig in |
| Krieg Grenadiers | Kasrkin | Armoured assault troops with hellguns, plasma gun or flamer. Over the Top carries them through fire to the enemy; the Kasrkin only shoot harder. | partly: a charge under fire |
| Death Riders | Rough Riders | Lancers on masked horses. Seen from afar, but 10 % faster; the same Lance Charge. | partly: fast instead of hidden |
| Krieg Company Commander | Castellan | Joins a squad. Atonement makes the men around him hit harder and bleed more. | partly: his order has a price |
| Death Korps Platoon | Infantry Platoon | Twenty men with grenade launchers, cheap mass. Lost men come back one by one (Replacements). | no |
| Heavy Weapons Team | the same | Krieg crew with heavy bolter or lascannon, Suppressing Fire. | no |
| Krieg Commissar | Commissar | Joins a squad, Stand Fast!. The only one without a mask. | no |
| Krieg Marshal (commander) | Lord General | Leads the regiment with a bodyguard, same orders. | no |
| Krieg Astropath (commander) | Primaris Psyker | Blind, robed psyker with the same powers. | no |
| Earthshaker Carriage | Plasma Emplacement | Long gun on a wheeled carriage, a fixed defence. Fires by the emplacement's rules. | no |

- **As in the Guard, in Krieg colours:** Ogryns, Enginseer, Leman Russ, Vanquisher, Hydra, Basilisk, Baneblade, Chimera, all buildings.
- **As in the Guard, in Cadian green:** Scout Sentinel, Armoured Sentinels, Rogal Dorn. Krieg colours come with a later plugin version (#141, on hold; section 7).
- **Left out at first:** Medusa, Centaur, mortar, autocannon, sniper, medic, motorbike with sidecar.

**Combat Engineers, what they stand on.** The game's "flamer Cadians" turned out to be a squad of 20 with one or two flamers. The only unit of flamers alone is a
group of three (`mod_imp_guardsman_flamer`) that the game itself never fields. First try: that one as `extra` with `squad` 2. If it does not work: the Space Marines' flamer squad
(`unit_spm_infernus_pyreblaster`, sold in ten packs since 0.7.0) with a man's health. Price 130 requisition, 10 power, as decided. Computer players can buy
extra squads through `pack/ai.json` since 0.7.0, so they get the Engineers too.

## 3. Rules and abilities

Decided 2026-12-30 (#57, questions 3 and 4); first guesses, then the simulator.

- Infantry +15 % health, 10 % slower, 10 % less damage. Death Riders not hidden, 10 % faster. Guard prices. The simulator trims the army until it is as strong as the
  Guard for the same money, within 2 %. The Guard stood at -2 % (±1) against the four stock factions.

| Who | Ability | Instead of | Built from |
|---|---|---|---|
| Death Korps Squad | **Hold the Trench**: 10 s of 35 % less damage taken, 60 % slower | Frag Grenades | Guard's Overwatch (slower) and Thick Skulls (protection) |
| Grenadiers | **Over the Top**: 8 s of 30 % more speed, 25 % less damage taken | Storm Assault | the same two |
| Combat Engineers | **Gas Shells**: enemies within 25 m lose 2 armour and deal 15 % less damage for 8 s | - | Corroding Fog (Daemons, Death Guard) |
| Company Commander | **Atonement**: squads within 25 m deal 25 % more damage for 10 s and take 15 % more | For Cadia! | For Cadia! |
| Platoon | **Replacements**: lost men come back, free | Fresh Recruits, same rule | as it is |
| Death Riders, Commissar | Lance Charge, Stand Fast! | - | as they are |

All of these are patterns the 0.9.0 plugin already runs in other packs; none was tried with these numbers.

**To the Last Breath does not work on a squad** (read from the game's code and data, not tried in a match). The game's ability belongs to one commander. A squad has one
common pool of health: the ability would start for all men at once, and at its end it sets that pool to zero, so the whole squad would drop dead. The Platoon
therefore gets the fallback he agreed to: Fresh Recruits under the name Replacements.

## 4. Voices and colours

Decided (#57, questions 6 and 7), nothing to ask.

- Nine generated sets of about 40 lines, calm, flat, few words, muffled as through a mask: squad and platoon, Grenadiers, Engineers, Riders, heavy weapons, Company
  Commander, Commissar (no mask), Marshal, Astropath. The rest keeps the Guard's voices without lines that name Cadia. The muffled sound has not been tried.
- Colours (coat, armour, trim): **143rd Krieg** field grey, dark steel, brass (standard); 261st blue-grey, near black, silver; 1st dark brown, black, brass; 21st khaki, olive
  brown, pale bronze; 33rd grey-green, dark green, steel; Winter Front off-white, mid grey, brass; Ash Front ash grey, brown, dark red; Mourning Black black, dark grey, bone.

## 5. Look: three drafts and two Blender tests

Everything is in `~/workspace/dow4-own-art/krieg/` (private; models and pictures stay out of the repositories): `drafts.jpg`, `coat.jpg`, `rider.jpg`, the words in `descriptions.py`.
Made from our own descriptions only, no picture went in. Design, not copies: a low ridge on the helmet, plain round shoulder plates, no emblems.

- **Trooper, Death Rider and Combat Engineer** came out usable at the first try. Known faults: the trooper's coat has no slit at the back, and the draft colours are
  not yet split into coat, armour and trim.
- **Long coat on the Chaos Marine squad's skeleton and clips** (`art/infantry/`, proportions of a man): works. Tried in idle, run, fire, bayonet and two deaths, in three ways. Best: the
  coat follows the thighs. Then at most 1 % of the measured places on the thighs come through the cloth while running and firing, 5 % in the bayonet thrust and 7 % in the worst
  moment of a death. The closed back stretches between the legs in a long stride; a slit cures that. The rifle was a stand-in made of boxes.
  The Cadians' own skeleton was not tried: it is not needed.
- **Rider and horse on the Rough Riders' skeleton and its 12 clips:** works after turning the clips onto our joints. Gallop, idle, lance strikes, rearing and one fall look right. To
  mend: in the falls the bodies sink up to 0.4 m into the ground, and the second fall tears the mesh.
- The clips of the riders come from Ultimate Apocalypse, so its credit stays, as it does for tanks and buildings.

**Not proven:** anything in the game: size, look at game distance, effects, paired kills.

## 5a. Stage 2: the two pilots (#138, 2027-01-02)

Made from the approved drafts, in a test pack (copy of the Guard pack) on the published plugin 0.9.0 (`5233813c`), without a change to the plugin. Films and sheet: `dow4-own-art/krieg/show/`.

| | Trooper | Death Rider |
|---|---|---|
| Model | `art/infantry/figures/krieg_trooper.json`, 15,700 triangles, 2.0 m | `art/cavalry/krieg_rider.json`, 17,700 triangles, 3.95 m with the lance upright |
| Clips | shared motions; own table `clips_trench.py` (aimed shots from the shoulder, rifle carried steep) | idle and gallop from the old Rough Riders, three strikes and two falls written by hand (`art/cavalry/falls.py`) |
| Speed of the run clip | 3.5 m/s | 6.0 m/s |
| Takes | `skivanguard_radium` | `sicarian`; stays a mount with its own clips, no paired moves |
| Seen in a match | stands, walks, shoots, bayonet, falls, paired moves (runs krieg-1a, krieg-2a) | stands, gallops, strikes, both falls (krieg-2a, krieg-3a; as he is now krieg-4a) |

- **Coat:** slit from hem to belt at the back, so the halves part in a stride.
- **Rider's falls:** horse, man and lance are three closed bodies now. In one the horse goes over sideways, in the other it breaks down in front and the man goes over its neck. Nothing lies more than 2 cm in the ground
  (draft: up to 0.4 m), nothing tears. The old third fall is dropped.
- **Horse's hide** is a third darker than in the draft: in the game's light it came out cream (krieg-3a), `hide_look` in the figure file takes it back.
- **Colours:** coat, steel and brass follow the eight schemes of section 4; only the first (143rd) was seen in a match. Brass is a very small share.
- **For the next stages:** the test squads had five times the health for the film (`LONG=1 testpack.sh`); real numbers come with stage 1. `tools/muzzles.json` has the rifle's muzzle under `krieg/`, so the pack's folder has to be `dow4-krieg`.
  Every `sicarian` key has to name the rider, `adm_` and `mod_adm_` too, else the old Rough Riders stay.
- **Credits so far:** 230 and the charge for four textures (drafts included).
- **Not proven:** the other seven colour schemes in a match, unit cards, the lance charge ability, voices.

## 5b. Stages 3 and 4: the rest of the infantry and the leaders (#139, 2027-01-02)

Fourteen models on top of the two pilots, all from our own words (Tripo, HD), in the pack's `main`; nothing of them is the Cadians' any more. Not a change to the plugin (0.9.0, `5233813c`).

| Model (`krieg_...`) | Stands for | What it is |
|---|---|---|
| `leader` | leader of squad and platoon | the trooper with a brush crest across the helmet, laspistol, chain sword |
| `trooper_plasma`, `trooper_grenades` | bought weapons | the trooper's body, other guns |
| `engineer` | Combat Engineers | trench plates, leather apron, two fuel bottles and a hose to the flamer |
| `grenadier`, `_plasma`, `_flamer` | Krieg Grenadiers | full breastplate, knee-length coat, hellgun or the bought weapon |
| `gun_bolter`, `gun_lascannon` | Heavy Weapons Team | two men and a gun on wheels as one model: they kneel to fire, the gunner pushes, the loader carries the box |
| `commander`, `commissar`, `marshal`, `astropath` | the leaders | combed helmet and shoulder cape; high cap, bare face, black leather; death mask, spike, fur and cloak; iron blindfold and staff |
| `rider_leader` | leader of the Death Riders | the rider with the crest and a torn pennon on the lance |

- **Steel is darker and duller than in the pilots** (the trooper and the rider too): helmets came out almost white on snow. `steel_look`, `steel_metal`, `steel_rough` in the figure files.
- **Three leaders and the squad leader never fall forward:** there long coats and the cloak stood up like a tent. They have the other two falls.
- The Commissar takes none of the army's colours: his leather is black in every scheme. That is meant.
- **Credits:** 870 by the list and the charge for 21 textures (21 models, six of them cut into parts); with the pilots 1,100 and 25 textures. No motion was bought.
- **Trench mud (the owner's yes, 2027-01-02):** the pack draws all sixteen figures, the pilots too, with mud, soot and worn steel (`art/surface/`). Meshes and clips are the same. Seen on snow by day: the dried mud does not glare. Seen in the colours of the 143rd, the 261st and the Winter Front.
- **Seen in matches** on plugin 0.9.0 (`5233813c`, 0 plugin faults in every run), all on `Iceland_FrozenTombs_mp_4p_01` but the panels: `krieg4-squads14`, `krieg4-heroes4`, `krieg4-squads24`, `krieg4-rest1` (standing, walking, shooting, close combat, falls, still with the clean surface), `krieg4-last2` (mud, colours, the riders' falls), `krieg4-falls1` (falls with nothing in the way, the grenade launchers), `krieg4-panels1` (unit panels). Squad and Platoon showed a Cadian in the panel; since `unit_adm_skivanguard*` and `unit_adm_skiranger*` stand in `mapping.json` they show the trooper.
- **Not tried:** a whole match against the AI with these figures, and frame times with many of them (a gun team has about 23,000 triangles).
- `krieg4-last1` never left the lobby ("the match did not start within 5 minutes"); the same run a second time started. Cause not found.

## 6. Stages, time and credits

Times are the agent's own work, waiting for the test machines included. What they rest on:

- Votann went from plan to release in about 8 hours, Custodes in 8 h 40 min, both with finished print kits and Votann with new buildings and tanks.
- **The Cult has no real figures yet:** its first two stages started today. Its plan says 12 to 13 h one after the other. These numbers are to be checked against it before Krieg starts.
- Our first own squad figure, the Chaos Marine, took one morning, seven motions included. For these drafts it was about 20 minutes from ordering them to both tests moving;
  the clean figure with weapon, texture and film is what costs.

| Stage | Task | Work | Done when | Time |
|---|---|---|---|---|
| 1. Playable | #137 | copy of the Guard, names, numbers, abilities, colours on tanks and buildings; Cadians as stand-ins | AI match won, commander fielded | 1 to 1.5 h |
| 2. Pilots | #138 | Death Korps trooper with lasgun, Death Rider | both on film from a match: walk, shoot or strike, die; the owner sees film and sheet once | 2 to 2.5 h |
| 3. Infantry | #139 | Engineers, Grenadiers, gun crew, squad leaders, bought weapons | same film for each | 3 to 4 h |
| 4. Leaders | #139 | Company Commander, Commissar, Marshal, Astropath | film, plus each one's fall | 2 to 3 h |
| 5. Earthshaker Carriage | #140 | model, aiming, recoil | aims and fires in a match | 1 h |
| 6. Voices, icons, texts | #140 | section 3 and 4 | a match plays the lines and uses the abilities | 1.5 h, beside 3 to 5 |
| 7. Finish | #142 | simulator, build order, README, credits, zip | zip tested from the lobby on a stock map | 1.5 to 2 h |

**One after the other 12 to 15.5 h, with voices alongside 10.5 to 14 h.** The triage of 2026-12-30 said 5 to 7 h; that was with print kits and without own figures.

**Tripo credits** by the public price list (model 30, cut into parts 40, motion 20, export 0; the charge for textures is not listed, the account's own count is not visible):

| What | Credits |
|---|---|
| The three drafts of today, kept as the base of the real figures | 90, spent |
| Five more figures: Grenadier, Company Commander, Commissar, Marshal, Astropath | 150 |
| About nine weapons, one carriage, one squad leader's gear | 330 |
| Second tries, about eight | 240 |
| Parts for about four figures, about four motions | 240 |
| **Still to come** | **about 960 plus textures; count on 700 to 1,200** |

If credits run out, the card stops and says so. Disk space on `ai`: 112 GB free, the Guard's finished models take 218 MB.

**If a pilot fails three rounds:** trooper with a shorter coat; rider alone on today's horse; last, today's Rough Riders in grey.

## 7. What needs a change to the plugin

**Sentinels and Rogal Dorn in Krieg colours: on hold (#141).** The owner's decision of 2027-01-01: Krieg goes out on the unchanged plugin of 0.9.0, with these in Cadian
green; the README says so. The repaint comes with a later plugin version, on his word. Krieg does not wait for it.

- The game's Army Painter has entries for both, so it can probably be done, but today a pack's colours do not reach the game's own models. Not tried.
- The Cadians' colour schemes in the Guard pack gain from it too. Other packs and the stock Adeptus Mechanicus in the same match must keep their look.

**Left out:**

| What | Why | Instead |
|---|---|---|
| To the Last Breath, man by man | section 3 | Replacements |
| The game's own field gun (100 damage every 3 s, 50 m) | It is a finished building of the campaign without a construction phase; packs can borrow units, not buildings | the emplacement's rules (30 damage every 0.5 s, 60 m), as decided for this case |

## 8. Checked

- **No other mod has Krieg as playable units:** all 147 Nexus mods, names, summaries and full texts, searched on 2027-01-01 for Krieg, Death Korps, Death Rider, gas mask and greatcoat. One
  campaign mod (46) uses the name for a regiment.
- No named characters, no rulebook text. Nothing of the game's own Cadians goes into the download.

## 9. The owner's answers

2027-01-01, about 15:50: *"krieg looks perfect! no - we repaint sentinels and rogal dorn, but defer that until the rest is done depending on time."*

1. **Unit list of section 2:** approved as it stands.
2. **The three drafts:** approved as the base for all figures, with a slit at the back of the coat.
3. **Sentinels and Rogal Dorn:** Cadian green in the first release. About 15:55, on hearing that the repaint changes the plugin: *"oh oh i see, a factions plugin change? then lets hold off so we can keep it 0.9.0"*. That replaces the sentence on the repaint above; the repaint is #141, on hold.

Nothing is open.

## 10. Stage 1, playable with stand-ins (#137)

2027-01-02. Repository `~/workspace/krieg/dow4-krieg` on `ryza`, local, no remote. Every run used the released 0.9.0 plugin (`5233813c...`, the same checksum as the DLL in the 0.9.0 zip).

**What is there:** the Guard pack (47bf12a) as id `dkk` with the names, numbers and abilities of sections 2 and 3, the eight schemes of section 4, and a list of the 17 figures the
pack waits for (`art/models.json`). `art/from_guard.py` makes the 36 models out of the Guard's: colours moved to the 143rd, the white 8 of the 8th Cadian taken off tanks, buildings
and Ogryns, its relief too, and the olive green no army colour covers (barrels, hatches, crates, shield panels) turned grey.

**Proven in the game** (`out/runs/`, 0 plugin faults in every run)

| What | Evidence |
|---|---|
| Match won by a computer player | `dkk-duel-1`: Krieg (very hard) against Orks (easy), headquarters destroyed, `win` after 733 s of game time |
| Commander fielded | the Krieg Marshal in `dkk-duel-1` and `dkk-match-1`, used his orders 15 times in each |
| Longer match, three against three | `dkk-match-1`: 38 minutes of game time, **not decided**; 8 kinds of unit, Engineers and Company Commander among them |
| Computer players use the new abilities | Hold the Trench 39 and 9 times, Over the Top 10, Replacements all the time, Gas Shells 1, Atonement 3 |
| The values | `dkk-abilities-1`: Hold the Trench 0.65 of the damage and speed 4.95 to 1.98; Over the Top 0.75 and 4.25 to 5.53; Atonement 1.15 of the damage taken. `dkk-colours-2`: Gas Shells armour 7 to 5, the same blow does 0.60 instead of 0.44 |
| Combat Engineers on sale | bought in the Barracks for 130 requisition and 10 power, six men |
| Colours | `dkk-colours-4`: buildings in the standard scheme, tank and Grenadiers in all eight, Baneblade and Basilisk in Winter Front; barrels are neutral grey in every scheme |

**Chosen on the way**

- **Combat Engineers are the Space Marines' flamer squad**, the plan's second choice: six men, 182 health each, damage x1.5. The Cadian flamer group was tried in the simulator only,
  not in the game. It reaches 14 m instead of 30, and with three times its health the army was 7 % below the stock factions; even five times was 3 % below.
- **Strength:** simulator -2 % against the four stock factions, the Guard -2 % and the Mechanicus, whose rules both use, -1 % with the same settings (chance +-1). That is inside the 2 % of section 3.
- The computer player has the Guard's build order with Engineers added. A build order of its own belongs to the finish (#142).

**Not proven, or not right yet**

- The 25 % more damage of Atonement and the 15 % less of Gas Shells were not read back, only the other half of each.
- The stand-ins still speak the Guard's lines, those about Cadia included. The Earthshaker Carriage is the Plasma Emplacement under its name.
- Sentinels and Rogal Dorn are Cadian green, as decided.
- **The result screen does not always open after a won match, with or without Steam** (`ab1-csm`, `ai46-lv`, `ai46-w4`, `av5-ai11` with it, `dkk-duel-1` and `owndata3` without). With
  Steam our test plugin AutoPlay noticed the end all the same, wrote "no result screen 12 s after the end of the match" and quit. In the two runs without Steam that line never
  came and the run went on to its time limit: AutoPlay did not notice the end (dow4-mods `AutoPlay/Plugin.cs`, `_endingSince`). Why is not found, and it is not repaired.
  `tools/match_summary.py` now recognises such an end from the game's own log.
