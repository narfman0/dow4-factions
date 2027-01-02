# Plan: Genestealer Cults as a lobby faction

Status 2027-01-02: **all stages are done, the zip 0.9.1 is ready and waits for the owner's word** ([section 18](#18-stage-8-matches-balance-texts-zip-135)). Earlier:

Status 2027-01-01: **stage 1 is done: the faction is in the lobby and plays whole matches, with models of our other packs standing in** ([section 9](#9-stage-1-playable-with-stand-ins)). **Stage 7 is done too: voices, abilities, icons, badge, colours** ([section 11](#11-stage-7-voices-abilities-icons-colours-134)).
**Stage 2 is done: the look is approved, Neophyte and Acolyte are our own and in the pack** ([section 10](#10-stage-2-the-two-pilots-of-our-own-129)).
Approved by the owner on 2026-12-30; on 2027-01-01 he changed one thing: **all models are our own, made from our own descriptions, no print kits**. What "done" means:
[chaos-legions-plan.md](chaos-legions-plan.md) section 4.

Repo [`dow4-genestealer-cults`](https://github.com/narfman0/dow4-genestealer-cults), pack id `gsc`, donor **Ork**, lobby value 15 (16 to 30 are taken).

## 1. What was checked

- **No mod has them.** All 140 Nexus mods, names, summaries and full descriptions, searched for Genestealer, GSC, Neophyte, Patriarch, Brood Brother,
  Aberrant (2026-12-30): the only hits are our own Tyranids.
- **Ultimate Apocalypse has no Cult army**, only the Tyranids' Genestealer and Broodlord. Those two and the Guard's hulls and buildings can be used.
- Print kits for most of the range are on the file server (`Genestealer Cult/`, 3 GB, 42 archives). Not used since 2027-01-01.
- **Rigs that fit are built already:** `storm_trooper` and `storm_sergeant` (rifle, 12 clips), `death_cultist` (blades), `ogryn` (3 strikes, run, 2 deaths),
  `biker`, `psyker`, and the Tyranids' `genestealer` and `broodlord` (four arms, about 30 clips each).
- **No plugin work is needed to play**: the pack runs on the plugin of 0.9.0 as it is. Stealth for a squad is in the plugin since.

## 2. Donor: Ork

| | Ork | AdeptusMechanicus | SpaceMarine |
|---|---|---|---|
| Fit | squads of 10, melee and guns, bikes, trucks, a ram | Guard-like shooting | small elite squads |
| Commanders | 4, one a psyker | 2 in use | 5 |
| Computer player | builds an army on Medium | not judged on Medium | needs Very Hard |
| Resource | a meter the player sees, with our own word | command points, no meter | command points, no meter |
| Transports | work, computer players load them too (since 0.9.0) | work | work |
| Proven with | Tyranids, Dark Eldar, Daemons | Tau, Guard | ten packs |

**Against looking like the Tyranids on the same rules:** the Cult is mostly gunmen, bikes and mining trucks. Purestrains are one unit of fifteen.

## 3. Roster

Every model is our own. The name under which the pack waits for each one, with its height and its stand-in, is in the pack's
[`art/models.json`](https://github.com/narfman0/dow4-genestealer-cults/blob/main/art/models.json) and `pack/mapping.json`.

| Donor | Cult unit | Model name (task) |
|---|---|---|
| `shootaboy` 10 | Neophyte Hybrids, autoguns; heavy stubber as the bought weapon; own leader | `neophyte` (#129), `neophyte_stubber`, `neophyte_leader` (#130) |
| `choppaboy` 10 | Acolyte Hybrids, claw and knife; hand flamer as the bought weapon; own leader | `acolyte` (#129), `acolyte_flamer`, `acolyte_leader` (#130) |
| `gretchin` 10 | Brood Brothers, the cheap workers | `brood_brother` (#130) |
| `beastboy` 10 | Purestrain Genestealers | `purestrain`: the own Genestealer of the Tyranids (#126) |
| `stormboy` 10 | Hybrid Metamorphs, leaping | `metamorph` (#130) |
| `flashgitz` 5 | Neophytes with mining lasers | `neophyte_laser` (#130) |
| `meganob` 3 | Aberrants, melee only | `aberrant` (#130) |
| `squighogboy` 3 | Atalan Jackals | `jackal` (#131) |
| `deffkopta` 3 | Achilles Ridgerunners | `ridgerunner` (#131) |
| `mekboy` 1 | Biophagus | `biophagus` (#130) |
| `wurrboybase` 1 | Clamavus | `clamavus` (#130) |
| `deffdread` 1 | Mining Sentinel, guns or claws | `mining_sentinel`, `mining_sentinel_claws` (#131) |
| `gunwagon` 1 | Goliath Truck, carries 2 squads | `goliath_truck` (#131) |
| `gorkanaut` 1 | Goliath Rockgrinder: it keeps the donor's charge | `rockgrinder` (#131) |
| `bombsquig` 5 | Charge Carriers, workers with a demolition charge (our own unit) | `charge_carrier` (#130) |

| Commander donor | Commander | Note |
|---|---|---|
| `bbossuniq` | Patriarch | melee; `patriarch`: the own Broodlord of the Tyranids (#126), larger and grander |
| `wurrboyuniq` | Magus | psyker on psyker rules; `magus` |
| `warbossuniq` | Primus | pistol and blade; strikes, then vanishes home; `primus` |
| `bbosssquiguniq` | Abominant | melee brute on foot, as the Swarmlord on this donor. Its beast `alphasquiguniq` becomes an Aberrant Hypermorph; `abominant`, `hypermorph` |

Later, as extra units a person can buy (the computer player never buys those): Cult Leman Russ and Chimera from the Guard pack, Kelermorph, Sanctus, Locus,
Nexos.

**Numbers, first guesses** (multipliers on the donor; the simulator sets the final ones):

| Unit | squad | hp | damage | speed | cost |
|---|---|---|---|---|---|
| Neophytes | 1.2 | 0.75 | 0.85 | 1.05 | 0.9 |
| Acolytes, Metamorphs | 1.0 | 0.8 | 1.2 | 1.15 | 1.0 |
| Brood Brothers | 1.0 | 1.1 | 0.9 | 1.0 | 1.0 |
| Purestrains | 0.8 | 0.95 | 1.35 | 1.35 | 1.05 |
| Aberrants | 1.0 | 1.1 | 1.15 | 1.0 | 1.05 |
| Jackals, Ridgerunners | 1.0 | 0.8 | 1.0 | 1.2 | 0.95 |
| Truck, Rockgrinder | 1.0 | 0.85 | 1.0 | 1.15 | 0.95 |

**Resource: Fervour** (seven letters, as the meter needs). The Cult gathers in secret and burns for its martyrs: it grows with time, buildings and captured points,
and with the Cult's **own losses**; kills give almost nothing. Tyranids, Dark Eldar and Daemons fill theirs by killing, so it plays differently. Target: about 40 of
70 after ten minutes, like a stock Ork.

**Signature: ambush.** All from stock abilities with our own numbers. "Seen" = the recipe ran in a match for the Tyranids.

| Unit | Ability | Recipe |
|---|---|---|
| Acolytes | From Below: gone, and up again within 45 m | seen |
| Neophytes | Fresh Converts, passive: lost members come back one by one | seen |
| Metamorphs | leap onto the enemy | donor's own |
| Purestrains | Stealth until they attack | in the tables (`stealth`) |
| Jackals | throw a demolition charge | donor's own |
| Biophagus | squads around him +15 % damage for 10 s | seen |
| Clamavus | Hailer: enemies within 25 m slower and weaker for 8 s | seen |
| Goliath Truck | carries 2 squads, throws them out hurt when destroyed | seen, section 9 |
| Patriarch | Brood Fury; Unseen Approach within 45 m | seen |
| Magus | Mass Hypnosis: enemies within 30 m deal 35 % less damage; psychic lightning | seen |

**Look:** worn orange-brown and off-white mining suits, purple skin and chitin, hazard stripes. Eight schemes of our own for the Army Painter.

## 4. Own models instead of print kits

Decided by the owner on 2027-01-01 ("yes to both"). Figures and creatures come from our own written descriptions through Tripo, vehicles and buildings are our own in Blender or
Tripo, as [own-art-plan.md](own-art-plan.md) describes. No kit and no borrowed model in the finished pack, so no outside credit for art. The table of the kits as they were rendered is in this file's
history (2026-12-30).

## 5. What has to be made

- **Buildings, 17 models**: a mining colony of our own, headquarters as a drill rig with a hidden shrine, three production buildings, workshop, pumps, listening posts.
- **Voices** (done, section 11): the people speak with generated voices as in the Votann pack. Purestrains and Patriarch have sounds of their own, not the Tyranids' sets: those come from Retribution and could not go into
  a download.
- **Icons, HUD, badge:** the approved shared style; own word in the meter (`make_hud.py`).

## 6. Stages

| Stage | Task | Work | Done when |
|---|---|---|---|
| 1. Playable | #128, **done** | repo, tables, names, Fervour, HUD; stand-ins from our other packs | AI match won, commander fielded, the Truck carries |
| 2. Pilots | #129, **done** | Neophyte and Acolyte, and the look of the whole Cult | both on film from a match; owner's yes to the look |
| 3. Infantry | #130, made and tested, section 15 | leaders, bought weapons, Brood Brothers, Metamorphs, mining lasers, Aberrants, Charge Carriers, Biophagus, Clamavus | same film for each |
| 4. Vehicles | #131, made, filmed and in the pack's `main` (66b70f3) since the review (section 14); the owner has not seen them yet | Jackals, Ridgerunner, Truck, Rockgrinder, Sentinel | turrets aim, wheels turn, a squad boards and leaves |
| 5. Commanders | #132, made and filmed, in the pack's `main` since the review (`9dae9ce`); the owner has not seen them yet | Primus, Magus, Abominant with his Hypermorph, Patriarch | film, plus each one's fall |
| 6. Buildings | #133, **done** (section 12) | three as a style test, then the rest; breathing growth, construction, work and gates | owner's yes to the style; seen in a base |
| 7. Voices, abilities, icons, colours | #134, **done** | sections 3 and 5 | a match plays the lines and uses the abilities |
| 8. Finish | #135 | simulator, README pictures, zip | zip tested from the lobby on a stock map |

The own Genestealer and Broodlord are made for the Tyranids first (#126). The pack stays playable at every commit.

## 7. Limits and risks

- **Ambush has no digging effect:** the squad is simply gone and there again, as with the Tyranids' Burrow.
- **Three Ridgerunners, not two:** no table can change the number of vehicles in the donor's squad.
- **Aberrants buy no second weapon and Purestrains no Brood Elder:** the donor's choices there are guns.
- Weapon effects and sounds stay the Orks'.

## 8. Owner's decisions (2026-12-30)

1. ~~Print kits go into the public zip as finished models with credit.~~ Replaced on 2027-01-01: own models only. Order: Genestealer, Broodlord, the rest of the Cult, then the
   Death Korps of Krieg.
2. Fourth commander: the Abominant.
3. Start after the faction passes, all stages in one go. The shared plugin additions (task 44) are in by then, so the Purestrains get their Stealth from
   the first version on.

Taken as settled by earlier decisions: public repo from the start, the agent starts the art builds, generated voices, no release without a word from the owner.

## 9. Stage 1, playable with stand-ins

2027-01-01, pack commit `92ccd3b`. Every unit, commander and building of section 3 is there by rule, name, text and price; the models are borrowed from our other packs **for tests only**, put into a copy by
`art/standins.py` of the pack repository. Nothing borrowed is in the repository. All numbers are still the first guesses of section 3.

**Seen in the game**, plugin built from `0c0dc8f` (checksum `af0299df...`, nothing changed in it), runs in `out/runs/` on `ai`. The first match, the first truck run and the lobby ran on the build of `cc094c7` (`29493c62...`).

| What | Result | Run |
|---|---|---|
| Match, computer players, the Cult on Very Hard with two allies against three Very Easy | won after 568 s of play, Patriarch fielded, 0 plugin faults | `gsc1-match2`; before it `gsc1-match1`, won after 582 s |
| Even match, all six on Very Hard, everybody given extra money, a Truck and squads set into the base three times | the Cult's team won after 980 s; the computer player loaded all three Trucks by itself, drove them to the front and let 5 squads out 35 to 40 m before the enemy | `gsc1-drive2` |
| Goliath Truck by a player's orders | two squads board, a third is told "No room in this transport", the Truck drives, both get out; a squad with the Primus rides; Jackals stay outside; a destroyed Truck throws its squad out with 40 % less health | `gsc1-truck1` |
| One of every unit and all four commanders set down | all drawn, the six panels looked at show our names and texts; the meter reads FERVOUR | `gsc1-truck1`, `gsc1-truck2` |
| Clamavus and Magus | both abilities start | `gsc1-truck2` |
| Lobby with all 16 packs | "Genestealer Cults" picked by click in rows 1 and 8, its commander picture beside it, value 15 as asked for, 16 lists opened, 0 faults | `gsc1-lobby` |
| Fervour | 32 and 35 of 70 after about 7.5 minutes (Orks in the same matches: 19 to 28). In the match with extra money it passed 70 in the eighth minute, the Orks' two minutes earlier, and at the end it stood at half of theirs (173 against 344) | the matches |
| `pack_check`, `text_check` | 0 open; not checked: voices, there are none | |

**Not proven:** 7 of the 42 models were never drawn in these runs (`bld_barricade`, `bld_gate`, `bld_grinder`, `bld_laboratory`, `bld_pump`, `hypermorph`, `mining_sentinel_claws`); the computer player buying a Truck by itself (the three were set down by the test); what the Clamavus's Hailer does to an enemy's numbers; the computer player choosing another commander than the Patriarch; saving and loading; online; nobody has played it by hand.

**Decided on the way:**

- The Magus and the Clamavus do not call the Orks' green jaws. The Magus throws the Space Marine Librarian's lightning, the Clamavus has his Hailer already now (15 % less damage, 30 % slower, 25 m, 8 s).
- Ork research and commander abilities that raise the Waaagh from damage dealt do nothing for Fervour: the research is off the menu, the abilities lose that part.
- The other ambush abilities, voices, icons, badge and colour schemes came with stage 7, section 11.
- **Nothing needed a plugin change.** Left out because it would need one: a squad of two Ridgerunners.

**For the art tasks:** a finished model goes to `out/models/<name>.tyrm` of the pack under the name in section 3; from then on `art/standins.py` uses it instead of the stand-in. The working checkout on `ai` is
`~/workspace/gsc/dow4-genestealer-cults`, outside the row of the other packs, so that tools which take every pack beside dow4-factions do not pick up a faction without models while 0.9.0 is built.
`tests/truck.sh` there is the test for stage 4.

## 10. Stage 2, the two pilots of our own (#129)

2027-01-01. What every unit, commander and building looks like: [genestealer-cults-look.md](genestealer-cults-look.md). Built from it: **Neophyte** and **Acolyte**. **Approved by the owner
on 2027-01-01 as the look for the whole Cult**; he wants the Neophyte's rifle as it is.

| | Neophyte | Acolyte |
|---|---|---|
| Triangles, bones, clips | 15,700, 20, 11 | 15,700, 23 (third arm), 9 |
| Weapon | rifle, both hands | knife right, claw left, pistol in the third hand (the donor shoots on his way in) |
| Motions | the seven of the Chaos Marine | own standing, running, two blows; the falls are the Chaos Marine's |
| In the pack | `height` 2.2, `moveSpeed` 3.7, muzzle on `gun` | `height` 2.5, `moveSpeed` 3.6, muzzle on `hand3` |

**Seen in the game** (test pack with only these two models mapped, plugin checksum `2c54ac5a...`, built from `cc094c7`): both load, stand, walk, shoot, charge and fall, Acolytes fight hand to hand; 0 plugin faults, no stopped simulation.
Runs `gsc2-film1` (on `mars`, all of it, paint a little paler than now) and `gsc2-film3` (on `ai`, final paint). `gsc2-film2` on a desert map showed only standing, walking and falling: the squads stood in high grass and nobody fought.
**In the pack since 2027-01-01** (`dow4-genestealer-cults` `556e4a6`, models and cards in its `out/`, kept on the asset server under `cooked/dow4_mods/genestealer-cults/<figure>/2027-01-01/`). Run `gsc2-pack2` on `ai`, the published 0.9.0 plugin
(`5233813c...`), all other models stood in for: both load and fight beside the bought weapons and leaders, 0 plugin faults, 0 error lines naming a `_gsc_` id. Shots start at their own barrels: Acolyte 169 of 169; Neophyte 676 of 688, the other
12 at the donor's gun (not looked into). The match was cut off at its time limit, nobody had won.
`sync_check`: both hold together in the game's paired moves. The Chaos Marine, made again with the changed scripts, has the same clips to 0.0001.

**Not proven:** the Neophyte's rifle blow was never seen in a match, he shot at every distance (it is in the Blender film); the paired moves were checked by numbers, not watched; saving, frame time, leaders and bought weapons (#130).

**Known faults:** in the army's view from behind the Neophyte is mostly orange air pack; both figures' shares of the third army colour are tiny (0.2 %), so stripes hardly change with it.

**Cost:** 310 Tripo credits by the price list plus the textures of five models, which the list does not price; about 0.70 dollars for five pictures. Sums: `~/workspace/dow4-own-art/gsc/README.md`.

**For the next figures:** `"skin": "one"` in the figure file keeps cloth and bare skin in one piece (armour: closed pieces, as the Chaos Marine); `clips_claw.py` is the clip table for arms that go their own ways;
`film_two.sh` films two squads in one match. Film in the hall map: at night, but without grass.

## 11. Stage 7, voices, abilities, icons, colours (#134)

2027-01-01, pack commit `cf9fc0f`. Runs on the published plugin 0.9.0 as it is (checksum `5233813c...`); nothing needed a plugin change.

| Part | What is there |
|---|---|
| Voices | 550 lines of our own in 14 sets: Neophytes, mining lasers, Acolytes, Brood Brothers, Aberrants, Jackals, vehicles, Charge Carriers, Biophagus, Clamavus, Magus, Primus, the announcer (the Magus' voice) and the buildings (the Clamavus over loudspeakers). Abominant speaks as the Aberrants, Metamorphs as the Acolytes, Ridgerunners as the Jackals. Spoken by Qwen3-TTS from written descriptions |
| Creatures | Purestrains and Patriarch, 45 sounds each, computed by `voices/creatures.py`: no recording, no other game |
| Abilities | new: From Below (Acolytes, 45 m, every 40 s), Fresh Converts (Neophytes), Battle Serum (Biophagus, +15 % damage, 25 m, 10 s, every 45 s), Mass Hypnosis (Magus, -35 % damage, 30 m, 10 s, every 50 s), Unseen Approach (Patriarch, 45 m, every 45 s, bought from level 1 on in the place of the Beastboss' Bomb Squigs) |
| Icons | 79 pictures for 104 places; `icon_check`: upgrades, research, stratagems and abilities all our own, open are only the ten buildings, whose cards come with their models (#133) |
| Badge | three claw marks through a hazard triangle in a drill crown, `art/badge.py` |
| Colours | Night Shift (the default, as the models are painted), Deep Vein, Violet Dawn, Red Lantern, Cold Store, Green Lung, Blue Collar, Salt Pan |

**Seen in the game**, runs in `out/runs/` on `ai`:

| What | Result | Run |
|---|---|---|
| Computer player, 174 s of play, the squads set down beside Orks | uses From Below 20 times, Fresh Converts 17, the Magus' storm 10, the Metamorphs' leap 9, demolition charges 8, Battle Serum 7, Brood Fury 6, Mass Hypnosis 4, the Hailer 4; 46 lines played from 9 sets; 0 plugin faults | `gsc7-ai` |
| Player's orders (`tests/abilities.sh`) | all five new abilities, storm, Hailer, Brood Fury, leap, charge, two stratagems; a Neophyte squad shot down from 12 to 11 is 12 again 44 s later, after the log shows Fresh Converts used; panels and tooltips show our names, texts and icons; Neophyte squads stand side by side in five schemes (Salt Pan, Blue Collar, Green Lung, Violet Dawn, Deep Vein); 22 lines played from 6 sets | `gsc7-abi2` |
| Army Painter | the Cult is listed with its badge, scheme Night Shift and Red Lantern on the own Neophyte, a changed scheme can be saved and chosen. This run had our own build of `eaa497f` (checksum `bbba7a88...`), not the published file | `gsc7-painter2` |
| Lines | a speech recogniser understood 549 of 550 word for word; the other is heard as "All ships, fall back" | `speak.py report` |

The matches ran with stand-ins and the two own pilots, on the tables of that commit before its last rebase; 13 of the 550 lines were spoken again (announcer 4, Primus 3, Clamavus 2, Aberrants, Jackals, Magus and Charge Carriers one each)
and one icon (the mortar) drawn again afterwards, so these have not been in a match. The creature sounds are the ones the matches had. Test sheets: `~/.cache/dow4-build/gsc7/pictures/`.

**Not proven:** the scheme Cold Store has not been picked out in a picture; nobody has listened to the voices or the creature sounds, they were judged by pitch, loudness and the recogniser; the sets of the lasers, Aberrants, vehicles, Charge Carriers and Biophagus were loaded or asked for, but none of
their lines was played in these two matches; the computer player buying Unseen Approach; the badge in the lobby row (seen in the Army Painter's list and in the match's corner); what the abilities do to the balance (stage 8, all numbers are first guesses).

**To know:**

- **A squad under Battle Serum or Brood Fury burns in tall golden flames.** That is the game's own sign for a buff, the same for every faction; with many squads close together it covers them. `"hideEffects": ["Buff"]` in `pack.json` should take it
  off (not tried), but then nothing shows who has the buff.
- Neophytes and Acolytes have six places in the wargear row, drawn a little smaller.
- The sound files are not in git: they lie in `out/audio` of the working checkout, their raw takes in `~/.cache/gsc/voices`. `voices/speak.py` makes them again, but not the same to the bit.
- **The meter's pictures are not in git either.** Without `out/hud/gsc` the meter shows the Orks' WAAAGH! in place of FERVOUR. They are made in the working checkout since 2027-01-01 (44 pictures, `pack_check` 0 meter problems); in any
  other checkout, and after a change of the badge, run `~/.cache/unitypy-venv/bin/python tools/make_hud.py <pack repo>` before packing (#135).
- `art/standins.py` left out the `.paint` files until now, so stand-ins could not change their colours and the Army Painter did not offer the Cult.

## 12. Stage 6, the buildings (#133)

2027-01-01. All 17 are made and animated, **approved by the owner** on the review sheet and both films, the violet included, and on the pack's `main` since then (commit `388bacf`; `gscb-match1` ran with its tables, stand-ins in place of the units still to be made). Nothing is released. Before that he had said yes to the style of the first three ("Genestealer Cult buildings are great, make sure to animate them, especially the pulsating purple
and doors opening for units that are created"). Scripted in Blender: no Tripo credits, no model of anybody else. Recipes, and how to build, install and test them: `art/buildings/README.md` in the pack
repository. Everything is pack data and model clips, nothing needed a plugin change.

| Building | What it is | Triangles | Size in metres, height |
|---|---|---|---|
| Hidden Shrine, headquarters | drill rig on its shaft house, a ramp up to the gate, the idol behind it | 44,589 | 28 x 32, 30 |
| Workers' Habitat, infantry | dwelling cells on a concrete hall, pithead with rope wheels | 29,242 | 22 x 20, 14.7 |
| Brood Nest, Purestrains and Jackals | sealed haulage tunnel, slantwise as the game's own way out; fan, four vats | 26,263 | 25 x 24, 12.9 |
| Machine Yard, vehicles | assembly hall with saw-tooth roof, gantry and slewing crane | 26,319 | 25 x 26, 13.2 |
| Charge Store | blast bunker, racks of charges, hoist | 11,845 | 10 x 11, 5.7 |
| Ore Works, research | crusher tower, belt, sorting drum | 17,359 | 15 x 16, 13.7 |
| Cult Icon | upturned drill head with banners and a small gun | 10,742 | 11 x 10, 12.1 |
| Biophagus Laboratory | great vat with a sleeper, needle arms | 12,944 | 10 x 10, 6.2 |
| Promethium Pump | nodding pump jack | 11,617 | 12 x 8, 7.9 |
| Power Node | coil between three insulators | 9,289 | 7 x 7, 8.4 |
| Ore Claim, 1 to 3 | survey drill; 2 and 3 with a gun post | 6,224 / 7,926 / 10,166 | 10 x 11, 7.7 to 9.7 |
| Seismic Cannon | resonator in a ring of ore sacks | 8,718 | 11 x 11, 3.5 |
| Ore Sack Barricade | along the line of the game's own wall | 4,898 | 16 x 5, 2.1 |
| Mine Gate | two towers and a gate | 6,134 | 15 x 5, 9.1 |
| Rockgrinder's building site | the vehicle is put together piece by piece | 7,542 | 11 x 13, 8.4 |

- **Growth:** swells and sinks with its glow, always, each building with its own length of breath. On the headquarters' deck and the habitat's roofs it shows from the front and from above too, not only at the back.
- **While something is made:** more growth creeps out round the gate, windows turn violet, the lamps beside the gate fill, the machines run three times as fast; the Ore Works do the same for research.
- **Gates** open for what was made, violet light out of them, and shut behind the last one. The Charge Store's opens once it is stocked and stays open: the game counts its waiting carriers as on their way out. The carriers themselves were not seen in it on film.
- **Floors** follow those of the Ork buildings, because units walk on those: a ramp up to 3.7 m in the headquarters, a slanting road in the nest.
- **Army colours:** steel, concrete and stripes take the three colours of all eight schemes, growth and lamps never do.

**Seen in the game**, always with the published plugin 0.9.0 (`5233813c...`), 0 plugin faults in every run. Units there are still stand-ins.

| Run | What it shows |
|---|---|
| `gscb-film3` (`mars`) | habitat, headquarters, store, works, Rockgrinder's site built and at work; every other building standing and moving. One error line with a `_gsc_` id, the game's own about a dying Gretchin, no building |
| `gscb-film5` (`ai`) | nest, yard and store with the final clips |
| `gscb-match1` (`mars`) | AI match with the pack rebased on its `main` (#134): won after 112 s of play, 29 buildings of 13 kinds, no error line with a `_gsc_` id. 11 of the 17 models came before the camera |
| `gscb-many1` (`ai`) | eight habitats at work: the plugin's posing for construction and work 0.16 to 0.41 ms a frame, gates 0.01 ms; steam and lamps -0.09, +0.53 and -0.07 ms in three rounds of 40 turns, which is within the swing of the frame time. Limit 1 ms |

Films: `~/workspace/dow4-own-art/gsc/show/buildings-hq-habitat.mp4` and `buildings-nest-yard-store.mp4`; all 17 in one picture: `buildings-all.jpg` there.

**Where the models are:** not in git. In use: `out/` of the pack's working checkout (model, army colours, card and cut-out each; the 17 models and colours are the files `gscb-match1` ran with). Kept: asset server, `cooked/dow4_mods/genestealer-cults/<model>/2027-01-01/`,
what they share (recipes, films, sheets) in `buildings/2027-01-01/` there; all 494 files compared by checksum.

**Not proven** (goes to stage 8, #135):

- Run `gscb-film4` on `mars` never got past loading the map ("the match did not start within 5 minutes"). The same orders ran through on `ai` in `gscb-film5` with the rebased pack. Cause not found.
- Saving and loading while one is being built or works (the plugin's part was tested with the Votann hall).
- The headquarters while a commander is made: only squads were filmed there.
- The Charge Store's carriers leaving through the gate.
- The small gun of the Cult Icon and the cannon hitting something: no fight was filmed.
- Laboratory, gate and barricade in a normal match: only set down by order.
- The other seven colour schemes on buildings in the game: seen on their pictures only.

## 13. Stage 5, the commanders (#132)

Night of 2027-01-01 to 01-02. Five models of our own, in the look he approved with the pilots: Primus, Magus, Abominant, the Aberrant Hypermorph (the donor's alpha beast) and the Patriarch. He has not seen them yet.

| | Triangles, bones | Clips | Height, run clip made for | Weapon |
|---|---|---|---|---|
| Primus | 18,000, 22 (third arm) | 10 | 2.45 m, 6.2 m/s | needle pistol right, bone blade on the left forearm |
| Magus | 20,700, 19 (beast on his shoulder) | 7 | 2.75 m with the staff, 5.6 m/s | psychic bolts from the open left hand, staff |
| Abominant | 21,300, 19 | 7 | 3.2 m, 7.7 m/s | two-handed hammer with an engine as its head |
| Hypermorph | 20,000, 19 | 7 | 3.4 m, 6.5 m/s | fists, on all fours |
| Patriarch | 23,000, 27 (four arms, jaw, tail) | 7 | 3.7 m with the raised claws, 6.7 m/s | claws and teeth |

**Different from the task:** the Patriarch does not take the Broodlord's model. He is a new one, made from a picture that was drawn from the Broodlord's: same body plan, swollen skull, cult collar and chains, a mane of sinew, on our own skeleton with our own
clips. The Broodlord hangs on Retribution's skeleton and clips, which would have put borrowed art into the pack. The Broodlord's `final_claws/` stays as it was.

**Seen in the game** (plugin built from tag `v0.9.0`, checksum `02f1fc64...`; pack tables as on branch `commanders`, but before the buildings came in), both on `mars`, 0 plugin faults, 0 error lines naming a `_gsc_` id, no stopped simulation:

| Run | What it shows |
|---|---|
| `gsc5-film51` | all five side by side, standing and running; Primus, Magus, Hypermorph and Patriarch each alone: run, stand, shoot, fight, fall. The Abominant ran after an enemy on his own and died before his scenes |
| `gsc5-film1` | the same for Primus, Magus, Abominant and Hypermorph. Since then the Magus has a livelier cast and another fall |
| `gsc5-last` | pack commit `9dae9ce` (branch `commanders`, buildings included) with the published plugin 0.9.0 (`5233813c...`): all five set down, headquarters, icon, cannon and habitat of our own loaded beside them, cards in the unit bar and panels right |

Two more runs failed by the machine (`gsc5-film2`: the sandbox's display went; `gsc5-film4`: Steam refused the start) and one, `gsc5-film3`, by the unexplained hang at the match start that `gscb-film4` had as well.

Film: `~/workspace/dow4-own-art/gsc/show/commanders.mp4` (2:03, lightened a little), sheet `commanders.jpg` there. Shots start at the pistol and at the Magus' open hand (log lines `barrel ends`). `sync_check`: all hold together in the game's paired moves.

**Not proven:** a whole match played with them, by the AI or to the end; commanders in the other seven colour schemes; their lobby pictures on screen (made, looked at as files);
bought weapons of the donor commanders, which our figures do not show; that the paired moves use the Primus' blade arm: the donor's moves are not mirrored for him, which would need the plugin.

**Cost:** 580 Tripo credits by the price list plus the textures of eight models; about 2.50 dollars for eight pictures.

## 14. Stage 4, the vehicles (#131)

Night of 2027-01-01 to 01-02. Six models of our own in the look he approved with the pilots. He has not seen them yet. Generated in parts from our own descriptions, put together, painted and animated by script: [art/vehicles](../art/vehicles/README.md).

| | Triangles, bones | Clips | Height, speed the move clip is made for | What moves |
|---|---|---|---|---|
| Goliath Truck | 23,800, 7 | 6 | 6.35 m with the gun, 7.7 m/s | four wheels, turret, gun |
| Goliath Rockgrinder | 29,400, 8 | 9 | 6.36 m, 5.1 m/s | four wheels, turret, mining laser, grinding drum |
| Achilles Ridgerunner | 22,300, 9 | 6 | 3.2 m with the gunner, 8.2 m/s | six wheels, gun with its gunner |
| Atalan Jackal | 14,500, 6 | 8 | 2.5 m, 9.8 m/s | two wheels, rider's body, head and gun arm |
| Mining Sentinel | 22,600, 14 | 8 | 5.9 m, 5.5 m/s | legs with hip, knee, hock and ankle; cabin, two guns |
| the same with claws | 23,600, 18 | 9 | 5.9 m, 5.5 m/s | the same legs; saw and gripper |

**Seen in the game**, always with the published plugin 0.9.0 (`5233813c...`), 0 plugin faults in the runs:

| "Done when" | Shown by |
|---|---|
| Turrets aim | `gsc4-film3`: truck, Rockgrinder, Ridgerunners and Sentinel turn to enemies left and right of them; log `aim check ... off 0 degrees` for each. Shots start at the barrel's end (`barrel check`, 0.00 m, those four; the Jackals' shots are not in that check) |
| Wheels turn | `gsc4-film3`, every `drive-` scene; the wheel's way per turn is the way of the clip, so they roll and do not slip at the speed in the table |
| Legs walk | `gsc4-film3`, both Sentinels; `tools/leg_speed.py` measured 5.50 m/s for 5.5 wanted |
| A squad boards and leaves | `gsc4-film3` (Neophytes, 1296 of 1296 health before and after), `gsc4-truck1` (two squads, a full truck), `gsc4-last` (Acolytes; a destroyed truck throws them out hurt) |

`gsc4-last` is the run of pack commit `66b70f3` (now the pack's `main`), with the buildings and commanders in it: all load together, no error line with a `_gsc_` id. Also filmed: the Rockgrinder's charge into a crowd, the Jackals' thrown charge, blows, a fall of each,
and a Sentinel that buys the claws and changes its model.

Film: `~/workspace/dow4-own-art/gsc/show/vehicles.mp4` (2:37; smaller: `vehicles-small.mp4`), sheet `vehicles.jpg` there. To repeat: `tests/vehicles.sh` and `tests/truck.sh` in the pack.

**Decided in the night, easy to change:**

- The Ridgerunner is 5.1 m long, not 6: the game places the three of a squad as close together as the donor's copters, and bigger ones stood inside each other. They still stand close.
- Wrecks stay on their wheels with the axles broken or lie on their side; the donor's fireball covers the first second.

**Not proven, or to know:**

- No whole match by the AI with these models, and no other colour scheme seen in the game. Hazard stripes (army colour 3) cover less than 1 % of each.
- The Rockgrinder's ordinary blow is in the log (`gsc4-film1`) but is seen only from behind; its charge is seen well. The Sentinel died in its melee scene, so its fall is at the end of that one.
- The Rockgrinder's building site (#133) shows a simpler vehicle than the one that drives off.
- The `state` lines of the log stop after eight changes per unit. A state that is missing there is no proof that it did not come.

**Cost:** 670 Tripo credits by the price list plus the textures of 13 models; about 2.50 dollars for 18 pictures.

## 15. Stage 3, the other infantry (#130)

2027-01-01, second round 2027-01-02. Twelve figures of our own (eleven, then the Purestrains), from the descriptions in [genestealer-cults-look.md](genestealer-cults-look.md): no print kit, no borrowed model, nothing of the Orks' skeletons or clips. They run on the published plugin 0.9.0 as it is
(checksum `5233813c...`). Settings of each: `art/infantry/figures/<name>.json`.

| Model | Triangles, bones, clips | Height | In his hands | Own clips (`art/infantry/`) |
|---|---|---|---|---|
| `neophyte_leader` | 15,597, 19, 10 | 2.25 | autopistol, mining pick | `clips_hands.py` |
| `neophyte_stubber` | 15,900, 20, 11 | 2.23 | heavy stubber (body of the Neophyte) | the Neophyte's |
| `neophyte_laser` | 15,707, 20, 11 | 2.54 | mining laser with a hose to his pack | the Neophyte's |
| `acolyte_leader` | 15,599, 22, 9 | 2.6 | saw, pistol in the third hand | the Acolyte's |
| `acolyte_flamer` | 17,008, 23, 9 | 2.5 | knife, hand flamer in the third hand, tank and hose (body of the Acolyte) | the Acolyte's |
| `brood_brother` | 14,999, 18, 11 | 1.9 | rivet gun | the Neophyte's |
| `metamorph` | 14,299, 25, 12 | 2.51 | bone blade, whip of four bones, pistol in the third hand | `clips_leap.py`: take-off, flight, landing |
| `aberrant` | 15,000, 18, 8 | 2.8 | mining hammer in both hands | `clips_hammer.py` |
| `biophagus` | 14,800, 19, 10 | 2.4 | syringe gun | `clips_hands.py`, Battle Serum |
| `clamavus` | 14,199, 21, 10 | 2.7 | microphone; cape of cables that swings | `clips_preach.py`, Hailer |
| `charge_carrier` | 13,999, 18, 10 | 2.4 | detonator | `clips_hands.py` |
| `purestrain` | 15,799, 27, 8 | 2.21 | four clawed arms | `clips_stealer.py`: crouch, hiss, bounding run; blows and falls are the Patriarch's, quicker |

**Seen in the game**, runs in `out/runs/` on `ai`, all with 0 plugin faults; what was not made yet was stood in for. `gsc3-2a` and `gsc3-4e` have 16 and 10 error lines with the Brood Brother's id, all the game's own harmless "Reaction ... has 0 flight length":

| What | Result | Run |
|---|---|---|
| Neophyte leader, stubber, mining lasers, Brood Brothers | stand, walk, shoot, fight hand to hand, fall | `gsc3-2a`, `gsc3-4e` |
| Acolyte leader, hand flamers, Metamorphs, Aberrants | the same; the Metamorphs leap with their own clips, 2 s in the air, down at 0.00 m above the ground | `gsc3-2b`, `gsc3-3d` |
| Biophagus, Clamavus, Charge Carriers | the same; both abilities with their own clip; a Charge Carrier goes off | `gsc3-2c`, `gsc3-3d` |
| The game's paired moves | in the log for ten of the eleven, as striker or victim. Watched close up: mining laser, stubber, leaders, hand flamer, Brood Brothers, Biophagus, Metamorph, Clamavus. The Charge Carrier has none, he blows up | `SyncFilm` pictures of these runs |
| Shots from their own barrels | all that hit the table start at most centimetres off on average: lasers 652, Brood Brothers 375, Metamorphs 55, leaders 24 and 22, stubber 21, Biophagus 8 (0.27 m on average), flamer 4 | `gsc3-4e`, `gsc3-m1` |
| Whole match, computer players | won after 125 s of play; the computer player buys Acolytes, lasers, Brood Brothers, Metamorphs by itself | `gsc3-m1` |
| Pack commit `86c57b7`, this stage together with buildings, commanders and vehicles: 41 of the 42 models our own, the Purestrain still stood in for | won after 141 s of play, 0 plugin faults, 0 error lines naming a `_gsc_` id; the computer player also fields Aberrants, Metamorphs, Brood Brothers | `gsc3-6m` |
| `sync_check` | 13 figures, none torn in a paired move | |
| The falls of Neophyte leader, Metamorph and Clamavus, made again after the other runs (pick, whip and cape stood up in the air) | lie down; 0 plugin faults, no error line naming a `_gsc_` id; the seventeen buildings were in this pack too. The other eight figures are unchanged since the runs above | `gsc3-5f` |

**The 12 stray Neophyte shots of section 10:** 4 of 50, 10 of 8,187 and 34 of 3,416 in the newest matches, and a few of the Metamorphs and stubbers. Read in the code, not proven by a test: the plugin gives a figure its own barrel in the frame after the game has looked up the
gun's bones, so a shot fired in that very moment (a figure that has just come into view) still starts at the Ork gun's place. A cure would be a plugin change, so it is left as it is.

**Not proven:** paired moves of the Aberrant close up (they are in the log, and in the film from a few metres away); frame time at normal speed: the test matches run five times as fast and fall to 7 to 10 pictures a second in the big fights, with these models as with the stand-ins before them (`gsc1-match2`) and with other packs; the Neophyte's rifle blow in a match; saving; nobody has played with them by hand.

**Decided for the night, the owner sees it in the morning:** the models go into the pack's `main` after the review, without his yes to the films (his rule for packs that are not published). Everything can be taken back.

**Second round, 2027-01-02: joints that turned over within one frame** (found with `turns.py`; stills do not show them). Causes and cures, largest turn in one frame before and after:

| Where | Cause | Before | After |
|---|---|---|---|
| Metamorph, run, whip: once every stride | `anim.py` used the first pose of a stride a second time as its last one and changed it twice (head, upright stance, arms), so frame 0 was a spike; the whip was thrown over by it | 165 | 43 (whip tip), arm under 24 |
| The same spike, smaller, in the runs of the three Acolytes (20), Neophyte leader, Biophagus, Clamavus, Charge Carrier (4 to 9) | the same line | 20 | gone in all seven |
| Aberrant, first blow, left arm | the arm goes up past the side its elbow is meant to point to, so the elbow jumped to the other side; now it points forward in this clip and the arm goes up by way of straight ahead | 166 | 30 |
| Metamorph, third fall, right leg | the leg swings past its own knee direction; now the knee goes along with the leg and turns by at most 8 degrees a frame (`"slow"`) | 118 | 37 (the whip 139, now 95) |
| Aberrant, third fall, right leg | the same, but that cure left 122 | 166 | left out, he has two falls |

Nothing else in these figures changed: meshes and all other clips are the same to the last number as in the first round. The Acolyte of the pilots got a new run clip too.

**Purestrain Genestealers:** the mesh is our own Genestealer of #126 (`gs_body2.glb`, from our own description); Retribution's skeleton and clips, on which that one hangs, are not used. Skeleton from our own joint lines on the sculpt, clips by hand. The two rows of
back fins gave way to one row of eight spines; colours after [genestealer-cults-look.md](genestealer-cults-look.md): blue-violet chitin over mauve flesh, bone claws, nothing in the army's colours. No new Tripo credits. Decided for the night, the owner sees it in the morning.

**Seen in the game** on the plugin of 0.9.0 (`5233813c...`), pack commit `afbbc50`, each run with 0 plugin faults and no error line naming a `_gsc_` id:

| What | Run |
|---|---|
| Purestrains beside Acolytes (lower than these), standing, running, fighting hand to hand, in the game's paired moves as striker and as victim, watched close up | `gsc3-7a` |
| Metamorphs running with the mended whip; Aberrants with the mended first blow (`blows aberrant ... melee_1` in the log); Purestrains again | `gsc3-7b` |
| The falls of all three, from standing to lying; the first two runs had missed them (the film began too late, mended in `film_squads.sh`) | `gsc3-7c` |

`sync_check`: 19 figures, none torn in a paired move. All 42 models of the pack are our own now. Not seen: a whole match with the Purestrains against a computer player; frame time at normal speed; nobody has played with them by hand.

**Known faults:** the Clamavus lies propped up on his loudspeakers when he falls on his back. In one of the three falls everybody ends sitting slumped on his heels, as the pilots do. Charge Carriers are hard to see in their own explosion.

**Cost:** about 1,060 Tripo credits by the price list (it names no price for the textures of 20 models), about 2.80 dollars for 20 pictures.

**To know:** the shared tools can do more now (list in `art/infantry/README.md`): parts that run over several joints, hoses, hanging things, weapons held round a shaft, `film_squads.sh` for any number of squads in one match. The scripts were merged with those of the
commanders: Primus, Magus, Patriarch, Clamavus, Metamorph and the Acolyte with the flamer, built again with the merged scripts, are the same to the last number (mesh, weights, clips); so was the Chaos Marine before the merge. After it he could not
be checked, his source files were being replaced by a new design.

## 16. Aberrant Hypermorph on sale

README and gallery showed him, no building sold him: he stood on the Orks' Squigosaur (`unit_ork_alphasquiguniq`), a campaign boss. Same story: Old One Eye in [passes/tyr.md](passes/tyr.md).

- **A unit of his own,** `unit_gsc_hypermorph`, on the Squighog Boyz as a squad of one (`"squad": 0.34`), not on the Deff Dread: he is flesh, 3.4 m high, and his run clip is made for 6.5 m/s (donor 10 x 0.65). `unit_gsc_alphasquiguniq_*` stays known for saved games.
- **Numbers:** Brood Nest, 450 requisition and 50 power, 30 s, 8 population, 40 requisition a minute, `"limit": 1`. 5,600 health, armour 6, damage x3.2, armour piercing +4; no room in a Truck. The donor's upgrades are off.
- **Battering Charge** (`abi_gsc_battering_charge`): the Gorkanaut's charge, as the Carnifex has it; the Dark Eldar's Reaver Jetbikes use the same one on this donor.
- **Strength** (simulator, late, armies of nothing but him): +14 %, beside the Metamorphs (+16) and under the Mining Sentinel (+29). Whole faction: no change beyond chance.
- **Computer player:** list `hypermorph` in `pack/ai.json`, mostly in the late armies "uprising" and "deepmine".
- **Not run in the game yet.** Unseen: the button in the Brood Nest's menu, one of him coming out instead of three, the refusal of a second one, the charge, his fall, a computer player buying him.

## 17. Dirtier trucks, Sentinels, Aberrant and Hypermorph (#153)

2027-01-02. The owner on the finished models: the trucks and the Sentinel look too clean, the Aberrant is too lilac. Seven models got new pictures: Goliath Truck, Rockgrinder, Ridgerunner, both Mining Sentinels, Aberrant, Hypermorph.
Made by script from what was there, without Blender, Tripo or a picture generator: [art/surface](../art/surface/README.md), settings in the `"wear"` block of each model's file.

| | What is new |
|---|---|
| Vehicles | caked mud and splashes from the ground up, on wheels and drum all the way round; dust on what faces up; soot at exhausts and barrel ends; rust and grime out of the gaps and down the walls; paint gone along the edges and in flakes; the Cult's sign as a worn stencil and claw marks torn into the plates |
| Aberrant, Hypermorph | grey, sallow skin with violet bruises, scars (some stitched), blemishes, dirty hands and feet; stained trousers, duller chitin, dried blood on the Aberrant's hammer |

**Only pictures changed.** `to_pack.py` compares each new `.tyrm` with the one before: same length, and the bytes that differ lie in one stretch no longer than its pictures; mesh, skeleton and clips are the same. Nothing in the pack's `pack/` folder changed.
Seven cards and their cut-outs are drawn again; no lobby picture shows one of these models.

**Seen in the game,** plugin of 0.9.0 (`5233813c...`):

| What | Run |
|---|---|
| all seven drive, walk and stand beside the pilots; Aberrants and Hypermorph beside their old selves, in melee; 0 plugin faults, 0 errors naming the pack | `gsc153-film2`, the final pictures |
| schemes Red Lantern, Blue Collar, Cold Store in the Army Painter's view | `gsc153-painter1`, **the version before** (a little less dirt, same army shares by the same rule); the final pictures in all eight schemes only in the offline viewer |

**Measured against the praised ones** (pilots, promethium pump, in one picture): a first version dulled the paint as well, and the trucks turned brown beside the orange of the buildings. Now the paint is a little stronger than before and the dirt lies on top.

**After the first film** (`gsc153-film1`) the trucks got more dirt and the Aberrant a darker, cooler skin: the game's light shows paint brighter than the viewer does.

**Repeatable:** Aberrant and Mining Sentinel made again from a clean checkout are the same byte for byte.

**Not proven:** the final pictures in the other seven schemes in the game; a whole match with them (only pictures differ from the models the matches were played with). The film ran on 0.9.0, the zip carries 0.9.1.

**To do after landing (#135):** build the Rockgrinder's building site again (`art/buildings/site_vehicle.py` in the pack), it holds the old pictures of the Rockgrinder.

**For the owner:** `~/workspace/dow4-own-art/gsc/show/`: `worn_film.mp4` (108 s), `worn_game.jpg` (before and after from the game), `worn.jpg` (all seven from two sides).

## 18. Stage 8, matches, balance, texts, zip (#135)

2027-01-02, pack commit `bc63272`, plugin 0.9.1 (`af861fc2...`, published). The pack is not released.

**Done**

| Part | What is there |
|---|---|
| Computer player | the pack's own build order `pack/ai.json`: 15 army lists, three late armies (uprising: Purestrains, Aberrants, Metamorphs; motorpool: Ridgerunners, Sentinel, trucks; deepmine: Aberrants, lasers, Sentinel). The Orks' order wanted units the Cult does not sell. The Patriarch asks for Unseen Approach |
| **The Magus could not be made** | neither by a player nor by the computer: each of the 27 skirmish maps has a list of units that may be made, and there his Ork donor (`unit_ork_wurrboyuniq_default`) is set to "hidden"; the plugin gives our unit the same status. He now rides on `unit_ork_wurrboyuniq_base`, the same commander under an id that is on no list, and `offers` sells him at the headquarters for 400 requisition and 20 power (`offers` knows no Fervour, the other three cost 10 to 18 of it as well) |
| Languages | all texts in the 12 other languages, each read by a second reader; `lang_check` 0 errors, 0 missing, no line behind the unit's picture (computed, not looked at in the game). No published plugin reads them yet: 0.9.1 shows English too |
| Rockgrinder's building site | holds the finished, dirty vehicle (`art/buildings/site_vehicle.py`; run it again whenever the vehicle changes) |
| Abominant's card | no more jagged shadows: the card alone is drawn with smoothed shading (`_cardSmooth` in `mapping.json`, `tools/render_portraits.py`) |
| README, credits, Nexus text | written, with pictures of 20 units and 15 buildings from the game |

**Balance.** No number in `units.json` was changed: nothing measured calls for it. Simulator, 1,000 fights per cell, under about 5 points means nothing: Cult +2 over all, +4 early, +1 late (the Orks it is built on: +3). With build orders, share of fights won (give or take 1):

| Level | Cult, own order | Cult, Orks' order |
|---|---|---|
| medium | **53 %** | 41 % |
| hard | **49 %** | 38 % |
| insane | **53 %** | 39 % |

Weak spot: against Necrons 15 to 26 %. The simulator does not know the new abilities of stage 7. With the Hypermorph on sale the first line reads +3, +4, +1; the Magus is not in the simulator (it has no card for his new donor).

**Seen in the game** (runs in `out/runs/`, all with 0 plugin faults unless a line says otherwise)

| What | Result | Run |
|---|---|---|
| Matches of computer players, finished models, 0.9.1 | `m5`: three Cults beat one Necron in 13.8 minutes of play, 30 of 42 models drawn; `m7` (after #153): two Cults, Primus and Magus both bought, both bought a Hypermorph, won, 34 of 42 drawn; `m4` (hard, 19 minutes) was not decided | `gsc8-m4`, `-m5`, `-m7` |
| Magus and Hypermorph bought by a player | button, price, panel; a second Hypermorph is refused; he charges and falls | `gsc8-magus2`, `-sold1` |
| **The final zip alone**, faction and Patriarch picked by clicks, map of the game | won after 573 s of play; Patriarch and Jackal with the new pictures drawn; 27 of 42 models | `gscz-final` |
| **The final zip beside all fifteen published ones** (Votann 0.9.1, the others 0.9.0) | 16 packs load, 20 entries in the lobby's list (4 of the game), six of them play, the newest plugin runs for all; stopped after 15 minutes, not decided | `gscz-all` |
| The same pack with the published plugin 0.9.0 (`5233813c...`) | match runs on another map of the game, no error line with an id of the pack | `gscz-old` |
| Lobby, picked through the lists | badge, all four commanders with picture, heads whole | `gsc8-m4/factions/click_*.png` |
| The other seven colour schemes | photographed on buildings and squads, Cold Store too | `gsc8-loose1` |
| Saving and loading while a hall goes up and while it makes something | goes on in both cases | `gsc8-loose1`, `-loose2` |
| Charge Store | the carriers wait inside and run only when a vehicle is near, as the Orks' squigs do. Four squads that stood in it blew up at Deff Dreads some 15 to 30 m away, the next squad stood ready | `gsc8-loose5` |
| Icon, cannon, barricade, Rockgrinder's site and its blow from the front | filmed | `gsc8-loose2`, `-loose5` |

**Not proven**

- Carriers passing the store's gate: the film shows the gate open and lit, not the carriers in it.
- Laboratory, barricade and gate were never seen in a match of computer players, only set down by a script.
- The price of the Magus (400 and 20) lacks the Fervour the other three cost.
- The computer player in front of Necrons at the end of a match; the Clamavus was never bought in the matches read for `docs/ai/gsc.md`.
- Frame times: the machines were shared. `gscz-with1` fell to 3 to 5 pictures a second with six armies at five times the speed, which says nothing about normal play.
- Nobody but the computer has judged the voices (sample: `~/.cache/dow4-build/gsc7/cult-voices.mp3`).

**Needs the plugin, left out:** weapons bought for commanders do not show on the figures.

**To know**

- Lobby clicks in a test (`LobbyClicks=`) need `"fast": false` in `EXTRA`. In fast mode the lobby screen has no rows, and nothing is clicked without any message.
- `dll.sha256` of a run with several zips lists one plugin per zip. Which one ran stands in `factions.log` (`DoW4 Factions 0.9.1`).
- The repository `narfman0/dow4-genestealer-cults` has been public since 2027-01-01 (section 8: "public repo from the start"). The order of 2027-01-02 says private. Left as it is; the owner decides.
- Zip, Nexus folder and scripts: `~/.cache/dow4-build/gsc-rel/` (`pack.py`, `run.sh`, `check.py`, `nexus.py`).
