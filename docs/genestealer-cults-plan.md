# Plan: Genestealer Cults as a lobby faction

Status 2026-12-30: **plan, nothing built.** What was checked: Nexus, the print kits (unpacked and rendered), the borrowed skeletons and their clips, the
Ork donor's data. No game run was made for it. What "done" means: [chaos-legions-plan.md](chaos-legions-plan.md) section 4.

Repo `dow4-genestealer-cults`, pack id `gsc`, donor **Ork**, lobby value 15 (16 to 30 are taken).

## 1. What was checked

- **No mod has them.** All 140 Nexus mods, names, summaries and full descriptions, searched for Genestealer, GSC, Neophyte, Patriarch, Brood Brother,
  Aberrant (2026-12-30): the only hits are our own Tyranids.
- **Ultimate Apocalypse has no Cult army**, only the Tyranids' Genestealer and Broodlord. Those two and the Guard's hulls and buildings can be used.
- **Print kits for most of the range** are on the file server (`Genestealer Cult/`, 3 GB, 42 archives): section 4.
- **Rigs that fit are built already:** `storm_trooper` and `storm_sergeant` (rifle, 12 clips), `death_cultist` (blades), `ogryn` (3 strikes, run, 2 deaths),
  `biker`, `psyker`, and the Tyranids' `genestealer` and `broodlord` (four arms, about 30 clips each).
- **No plugin work is needed to play.** Two additions already ordered for the faction passes make it better: giving Stealth to a squad, and choosing which
  unit an ability calls.

## 2. Donor: Ork

| | Ork | AdeptusMechanicus | SpaceMarine |
|---|---|---|---|
| Fit | squads of 10, melee and guns, bikes, trucks, a ram | Guard-like shooting | small elite squads |
| Commanders | 4, one a psyker | 2 in use | 5 |
| Computer player | builds an army on Medium | not judged on Medium | needs Very Hard |
| Resource | a meter the player sees, with our own word | command points, no meter | command points, no meter |
| Transports | no reserve in the way | done (Chimera) | reserve filter still open |
| Proven with | Tyranids, Dark Eldar, Daemons | Tau, Guard | ten packs |

**Against looking like the Tyranids on the same rules:** the Cult is mostly gunmen, bikes and mining trucks. Purestrains are one unit of fifteen.

## 3. Roster

| Donor | Cult unit | Model from | Rig |
|---|---|---|---|
| `shootaboy` 10 | Neophyte Hybrids, autoguns; heavy stubber as the bought weapon; own leader | Neophyte kit, 3 figures | `storm_trooper`, `storm_sergeant` |
| `choppaboy` 10 | Acolyte Hybrids, claw and knife; hand flamer as the bought weapon | Acolyte bodies and arms | `death_cultist` |
| `gretchin` 10 | Brood Brothers, the cheap workers | Chaos pack's `cultist`, recoloured without its icons | its own |
| `beastboy` 10 | Purestrain Genestealers | Tyranid pack's model first, then the print kit | `genestealer` |
| `stormboy` 10 | Hybrid Metamorphs, leaping | **no kit**: Acolyte bodies with claw arms | `genestealer` |
| `flashgitz` 5 | Neophytes with mining lasers | Neophyte kit, laser figure | `storm_trooper` |
| `meganob` 3 | Aberrants | **no kit**: the Abominant sculpt, smaller | `ogryn` |
| `squighogboy` 3 | Atalan Jackals | biker with autogun | `biker` |
| `deffkopta` 3 | Achilles Ridgerunners, squad of 2 | Ridgerunner (CorpseDragon) | own, wheels turn |
| `mekboy` 1 | Biophagus | kit | `psyker` |
| `wurrboybase` 1 | Clamavus | kit | `psyker` |
| `deffdread` 1 | Mining Sentinel, guns or claws | kit, parts apart | own |
| `gunwagon` 1 | Goliath Truck, carries 2 squads | Galyat kit | own, wheels turn |
| `gorkanaut` 1 | Goliath Rockgrinder: it keeps the donor's charge | same hull, grinder and mining laser | own |
| `bombsquig` 5 | Demolition charge carriers (our own unit) | Neophyte body | `storm_trooper` |

| Commander donor | Commander | Note |
|---|---|---|
| `bbossuniq` | Patriarch | melee; `broodlord` rig |
| `wurrboyuniq` | Magus | psyker on psyker rules; `psyker` rig |
| `warbossuniq` | Primus | pistol and blade; strikes, then vanishes home |
| `bbosssquiguniq` | Abominant | melee brute on foot, as the Swarmlord on this donor. Its beast `alphasquiguniq` becomes an Aberrant Hypermorph |

Later, as extra units a person can buy (the computer player never buys those): Cult Leman Russ and Chimera from the Guard pack, Kelermorph, Sanctus, Locus,
Nexos. All four figures have kits.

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
| Purestrains | Stealth until they attack | needs the plugin addition |
| Jackals | throw a demolition charge | donor's own |
| Biophagus | squads around him +15 % damage for 10 s | seen |
| Clamavus | Hailer: enemies within 25 m slower and weaker for 8 s | seen |
| Goliath Truck | carries 2 squads, throws them out hurt when destroyed | seen on the Guard's Chimera only |
| Patriarch | Brood Fury; Unseen Approach within 45 m | seen |
| Magus | Mass Hypnosis: enemies within 30 m deal 35 % less damage; psychic lightning | seen |

**Look:** worn orange-brown and off-white mining suits, purple skin and chitin, hazard stripes. Eight schemes of our own for the Army Painter.

## 4. Print kits as rendered

| Kit | State | Verdict | Licence in the archive |
|---|---|---|---|
| Neophytes (Bootlegfiledealer) | whole figures, legs apart, gun and arms one piece | **Pilot 1** | CC BY-NC-SA |
| Acolyte bodies, grinder figure (sirslamb) | standing, legs apart, **no heads**; arms partly apart | **Usable**, heads from another kit | CC BY-NC-SA |
| Acolyte builder (FelixTheCrazy) | 5 bodies, arms, claws, saw, apart, **no heads** | **Good** | none stated |
| Icon bearer (Bootlegfiledealer) | whole, with a hybrid's head | **Good**, gives the heads | CC BY-NC-SA |
| Jackals (KarnageKing) | bike and rider one piece | **Good**, wheels to cut free | CC BY-NC-SA |
| Ridgerunner (CorpseDragon) | hull whole, weapons in place, one wheel to copy | **Good** | CC BY-NC-SA |
| Goliath Truck (Gynovin), Rockgrinder (vivyg) | hull in one piece, sides, wheel, grinder, laser apart | **Good**, some seating | CC BY-NC, CC BY-NC-SA |
| Mining Sentinel (Wholan) | about 11 parts, scattered | **Usable** | CC BY-NC |
| Primus, Clamavus, Biophagus, Nexos (VoD) | body stands; head, arms, pack apart | **Good**, seat the parts | none stated |
| Magus (VoD) | long robe, one leg free | **Usable**, robe needs weights | none stated |
| Abominant (VoD) | one piece, hammer on the shoulder | **Usable**, arms to cut free | none stated |
| Patriarch (VoD) | body curled as on a throne; limbs apart | **Hard**, must be unbent. Until then the Tyranids' Broodlord, recoloured | none stated |
| Kelermorph, Sanctus (VoD) | crouching | **Hard**, later | none stated |
| Jackal Alphus (KarnageKing) | whole | **stays out**: CC BY-**ND**, no altered versions | CC BY-NC-ND |

No kit was found for Aberrants, Metamorphs, Reductus Saboteur or Benefictus.

## 5. What has to be made

- **Buildings, 17 models** (the Dark Eldar's list on this donor). First the Guard pack's buildings in Cult colours, then a mining colony of our own: headquarters as a drill rig
  with a hidden shrine, three production buildings, workshop, pumps, listening posts. Tools: `tools/remake/kit.py`, as for Votann.
- **Voices:** Purestrains and Patriarch take the Tyranids' `genestealer` and `broodlord` sets. The people get generated voices as in the Votann pack: about 10 sets of 40 lines.
- **Icons, HUD, badge:** the approved shared style; own word in the meter (`make_hud.py`).

## 6. Stages

Times are the agent's own. Yardstick: Votann went from plan to release in about 8 hours, Custodes in 8 h 40 min, waiting for the sandbox included.

| Stage | Work | Done when | Time |
|---|---|---|---|
| 1. Playable | repo, tables, names, Fervour, HUD; stand-ins from the Guard, Tyranid, Inquisition and Chaos packs | AI match won, commander fielded | about 1 h |
| 2. Pilots | Neophyte (fused gunman) and Acolyte (third arm, clawed feet, borrowed head) | both on film from a match: walk, shoot or strike, die, paired kill | 1 to 1.5 h |
| 3. Infantry | leaders, bought weapons, Metamorphs, Aberrants, Purestrains, Biophagus, Clamavus | same film for each | 2 to 2.5 h |
| 4. Vehicles | Jackals, Ridgerunner, Truck with transport, Rockgrinder, Sentinel | turrets aim, wheels turn, a squad boards and leaves | 1.5 to 2 h |
| 5. Commanders | Primus, Magus, Abominant, Patriarch | film, plus each one's fall | 1.5 to 2 h |
| 6. Buildings | three as a style test, then the rest | owner's yes to the style; seen in a base | 1.5 h |
| 7. Voices, abilities, icons | section 3 and 5 | a match plays the lines and uses the abilities | 1.5 h, mostly beside 3 to 6 |
| 8. Finish | simulator, README pictures, credits, zip | zip tested from the lobby on a stock map | 1.5 h |

One after the other about 12 to 13 h, with voices and buildings alongside 8 to 10 h. The pack stays playable at every commit.

**If a pilot fails three rounds:** Neophytes keep the Storm Trooper body with the kit's head, pack and gun; Acolytes take the Tyranid Genestealer's legs under the kit's torso.

## 7. Limits and risks

- **Aberrants look alike:** all three come from one sculpt. **Metamorphs** differ from Acolytes only in their arms.
- **Ambush has no digging effect:** the squad is simply gone and there again, as with the Tyranids' Burrow.
- The computer player drives the Truck as a gun truck; it will not load it. Transports have not run on Ork rules yet.
- Weapon effects and sounds stay the Orks'.
- `9900x` did not answer today, so the plan counts on `ai` alone (123 GB free). Kits are unpacked one at a time.
- The faction passes (tasks 18 to 31, 44) use the same sandbox and come first in the queue.

## 8. Owner's decisions

| # | Question | Recommendation |
|---|---|---|
| 1 | Print kits in the public zip as finished models with credit, as for Custodes and Votann, also the kits that state no licence? | **Yes**, except the Jackal Alphus, whose licence forbids altered versions |
| 2 | Fourth commander: Abominant on foot, or the Jackal Alphus on her bike, for your own machine only? | **Abominant**, so that everybody gets the same four |
| 3 | Start now, or after the faction passes? | **Stages 1 and 2 now**, the rest once the shared plugin additions (task 44) are in |

Taken as settled by earlier decisions: public repo from the start, the agent starts the art builds, generated voices, no release without a word from the owner.
