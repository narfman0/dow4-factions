# Units without heads: check of all 15 packs

A player wrote (2026-12-30) that "Tyranid Warriors or someone" lost their heads; no version, no picture. All 441 unit models of
the 15 packs were looked at, 104 of them better local models.

**Result**

| Unit | Fault | State |
|---|---|---|
| Broodlord (Tyranids) | no head, horn and upper claws in the 0.5.0 download | repaired before this check, dow4-tyranids `bcff277`; in no release yet |
| Vigilator squad leader, Prosecutor squad leader (Custodes) | head there, neck missing: the helmet floated above the collar with a gap one could see through | repaired, `dow4-custodes/art/neck.py`; in no release yet |
| Sagittarum Guard (Custodes) | head there, neck missing: under the helmet the collar was an empty black hole, about 12 cm of nothing on a 2.1 m figure. The first round of this check had listed him as faultless, its review found him | repaired, `dow4-custodes/art/neck.py`; in no release yet |
| Tyranid Warrior | none: head, teeth and tongue are in the model. From the game camera the hood covered them, from behind and above always, and in the dark scheme `moloch` from the front too | head made lighter (the owner's choice, 2026-12-30), see below; in no release yet |
| the other models | none. Two things seen and left as they are: the bare-headed leader of the Sagittarum has a neck, but it stands far back in the same deep collar, so there is black shadow under his chin; the sensor head of the two Votann Steeljacks hovers 2 to 3 cm above its turning ring, on a walker 4 m tall | |

So the feedback holds for the Broodlord. For the Warrior it was not a missing part but a head nobody could make out. Which of the two the
player meant is not known.

**The next release notes name:** the Broodlord, the Vigilator leader, the Prosecutor leader, the Sagittarum Guard and the Tyranid Warrior (lighter head).

The README pictures of these three Custodes (`docs/units/` in dow4-custodes) still show the old models.

## Seen in the game

Plugin sha256 `cf535700...`, built from dow4-factions `e365113`; run folders under `out/runs/`.

| Run | What |
|---|---|
| `heads-warrior-leviathan`, `heads-warrior-moloch` | Tyranid Warriors standing, running, fighting, dying, in two schemes; film from the ground and screenshots from the game camera |
| `heads-cus-film2` | both Custodes squads with their repaired leaders standing, running, fighting |
| `heads-cus-death` | both leaders under fire, falling and lying |
| `heads-sag` | the Sagittarum Guard with his neck, beside his leader, standing, running, shooting |
| `heads-sag-death`, `heads-sag-death3` | the same squad under fire: hit, falling, lying. `heads-sag-death3` at normal speed, with a test copy of the pack that gives the squad little health |

The Sagittarum runs used plugin sha256 `ef66b77f...`, built from dow4-factions `9a20827`. His neck was steel at first (`heads-sag-steel`): in
the game that looked as black as the hole, so it is gold like the armour. His own blow in close combat was seen in Blender only: in the game he
shoots, and the Orks that reached him hid him.

`heads-cus-film` filmed nothing: `UnitFilm` finds a squad by its FIRST member, so it needs the ordinary soldier's model name, not the leader's.
The game's own Ork Boyz look headless in the same pictures from behind and above. They are not: the head hangs in front of the chest.

Not looked at in the game: the other packs in motion (their clips were only measured, see below), paired kills, more than two schemes.

## The Warrior's lighter head

Asked with `out/runs/heads-check/warrior-proposal.jpg` (Blender): a lighter head, or one of the three unused crests over the hood. The owner
chose the lighter head, 2026-12-30.

- **The pack's model:** every point held by the head's joint times 1.9 plus 18 of 255, `"surface": {"lighten": "head:1.9:18"}` in
  `dow4-tyranids/pack/sources.json`. In every colour scheme, by as much: in `moloch` the head is a light red, not a pale one. Everything
  but the head is as it was: measured, the colour picture differs on 5.8 % of its points, all on the head, and the scheme shares nowhere else.
- **Better local models:** the Warriors made from Battlesector and Dawn of War II have a crest on the head that stands clear of the back
  already, and pale skin that burns out at 1.9, so they get `head:1.5:12` (`tools/battlesector.json`, `tools/dow2.json`). They look the
  same in every scheme, as before. The Space Marine 2 one was not touched: that game is not on the build machine.
- **Pictures:** new card, cut-out and portrait of the pack's model and of the Battlesector one, new README picture.

Seen in the game, at the game's own camera height (`tools/turn_shots.sh`), 1080p medium:

| Run | What |
|---|---|
| `whead-leviathan`, `whead-moloch` | the new model in two schemes: whoever faces the camera shows a light face under the hood |
| `whead-before-leviathan`, `whead-before-moloch` | the same orders with the old model, to compare: a dark hole there |
| `whead-standin-bs`, `whead-standin-dow2` | the two better local models |
| `whead-final` | the new model on the merged main, with close-ups and the card in the unit bar |

Side by side: `out/runs/heads-check/warrior-after.jpg`, `warrior-standins.jpg`, `warrior-card.jpg`. The first six runs used plugin sha256
`44edc2b1...`, built from dow4-factions `3f514b5`, the last one `03854060...`, built from `3174e6a` with this change on top; the plugin's code was not changed for this.

Limits: **from behind the hood still hides the head**, and a squad that walks away from the camera shows none; only a crest would
change that. The seven other colour schemes were looked at in Blender (Behemoth, Kraken and Titan) or not at all, not in the game.

## How it was checked

`tools/head_check.py <out dir> [pack repo[:model,model]] ...` reads the finished models the game loads. It draws the head of each from
close up (`pages/`, looked at one by one, doubtful ones again from five sides) and measures in every clip whether the head leaves the body
or shrinks (`heads.tsv`): no clip of any model does. The floating helmets were found by eye only, a number does not show them, because
the hair or the back of the collar touches. One view from the front is not enough either: a hole inside a deep collar looks like shadow.
So the 43 figures of Custodes and Votann, the packs built from print kits, were looked at again from three sides
(`out/runs/heads-check/print-kits-three-sides-1.jpg`, `-2.jpg`). Before that the parts of each unit model were compared with its
source; the parts left out are other weapons, badges and spare heads. That list does not cover Votann (built from print kits, no source
list) and World Eaters; both were judged by the pictures.

## List of the models

`*` = better local model. "Has no head": tanks, transports, drones, mines, closed walkers. Machines with a visible crew or face stand under "head seen".

| Pack | Head seen | Has no head |
|---|---|---|
| Tyranids | `biovore`, `broodlord`, `carnifex`, `gargoyle_tm05`, `genestealer`, `hive_tyrant`, `hormagaunt`, `lictor`, `norn`, `old_one_eye`, `ravener`, `ripper_swarm`, `swarmlord`, `termagant`, `trygon`, `tyranid_warrior`, `zoanthrope`, `biovore`*, `broodlord`*, `carnifex`*, `gargoyle_tm05`*, `genestealer`*, `hive_tyrant`*, `hormagaunt`*, `termagant`*, `trygon`*, `tyranid_warrior`* | `spore_mines`, `spore_mines`* |
| Eldar | `autarch`, `avatar`, `banshee`, `dark_reaper`, `farseer`, `fire_dragon`, `guardian`, `jetbike`, `phoenix_lord`, `ranger`, `scorpion`, `storm_guardian`, `swooping_hawk`, `war_walker`, `war_walker_lance`, `warlock`, `wraithguard`, `wraithlord`, `wraithlord_dcannon`, `autarch`*, `banshee`*, `dark_reaper`*, `farseer`*, `guardian`*, `phoenix_lord`*, `ranger`*, `scorpion`*, `wraithguard`*, `wraithlord`*, `wraithlord_dcannon`* | `falcon`, `fire_prism`, `wave_serpent`, `wave_serpent_lance`, `falcon`*, `fire_prism`* |
| Dark Eldar | `archon`, `beastmaster`, `dais`, `great_beast`, `haemonculus`, `hellion`, `incubus`, `mandrake`, `raider`, `reaver`, `scourge`, `slave`, `succubus`, `sybarite`, `trueborn`, `warp_beast`, `warrior`, `warrior_cannon`, `wrack`, `wych` | `drone`, `talos` |
| Tau | `broadside`, `commander`, `crisis_suit`, `crisis_suit_flamer`, `ethereal`, `fire_warrior`, `fire_warrior_carbine`, `kroot`, `kroot_shaper`, `krootox`, `overseer`, `pathfinder`, `pathfinder_rail`, `piranha`, `piranha_fusion`, `riptide`, `shasui`, `vespid`, `broadside`*, `commander`*, `crisis_suit`*, `crisis_suit_flamer`*, `ethereal`*, `fire_warrior`*, `fire_warrior_carbine`*, `pathfinder`*, `pathfinder_rail`*, `piranha`*, `piranha_fusion`*, `riptide`*, `shasui`* | `builder`, `hammerhead`, `hammerhead_ion`, `marker_drone`, `sky_ray`, `hammerhead`*, `hammerhead_ion`*, `marker_drone`* |
| Sisters | `arch_angel`, `arcoflagellant`, `battle_sister`, `canoness`, `celestian`, `confessor`, `dominion`, `flamer_sister`, `immolator`, `incarcerator`, `legatine`, `living_saint`, `melta_retributor`, `mistress`, `multimelta_retributor`, `palatine`, `penitent_engine`, `repentia`, `retributor`, `seraphim`, `seraphim_superior`, `superior`, `arcoflagellant`*, `battle_sister`*, `canoness`*, `celestian`*, `dominion`*, `flamer_sister`*, `melta_retributor`*, `multimelta_retributor`*, `palatine`*, `penitent_engine`*, `repentia`*, `retributor`*, `seraphim`*, `seraphim_superior`*, `superior`* | `exorcist`, `exorcist`*, `immolator`* |
| Inquisition | `chaplain`, `death_cultist`, `dreadknight`, `grandmaster`, `grey_knight`, `incinerator`, `inquisitor`, `interceptor`, `justicar`, `librarian`, `marksman`, `purgation`, `purifier`, `storm_sergeant`, `storm_trooper`, `supreme_grand_master`, `terminator`, `terminator_incinerator`, `terminator_justicar`, `terminator_psycannon` | `dreadnought`, `land_raider`, `land_speeder`, `predator`, `razorback` |
| Daemons | `alpha_hound`, `bloodletter`, `bloodthirster`, `blue_horror`, `brimstone`, `changer`, `daemonette`, `fiend`, `flesh_hound`, `fury`, `herald`, `horror`, `juggernaut`, `lost_soul`, `nurgling`, `plaguebearer`, `slaughterer`, `soul_grinder`, `tzeentch_herald`, `alpha_hound`*, `bloodletter`*, `bloodthirster`*, `changer`*, `flesh_hound`*, `juggernaut`*, `soul_grinder`* | `blight_drone`, `brass_scorpion`, `screamer` |
| Chaos Space Marines | `abaddon`, `apostle`, `aspiring_champion`, `berzerker`, `berzerker_champion`, `biker`, `champion`, `chaos_marine`, `cultist`, `daemon_prince`, `defiler`, `dreadnought`, `havoc`, `lord`, `noise_champion`, `noise_marine`, `plague_marine`, `possessed`, `raptor`, `raptor_champion`, `sorcerer`, `terminator`, `abaddon`*, `berzerker`*, `chaos_marine`*, `cultist`*, `daemon_prince`*, `dreadnought`*, `havoc`*, `raptor`*, `sorcerer`*, `terminator`* | `land_raider`, `predator`, `vindicator` |
| World Eaters | `angron`, `apostle`, `autocannon`, `berzerker`, `berzerker_champion`, `burner`, `dreadnought`, `executioner`, `havoc`, `jakhal`, `juggernaut`, `legionary`, `lord`, `possessed`, `prince`, `raptor`, `raptor_champion`, `slaughterer`, `terminator`, `angron`*, `berzerker`*, `dreadnought`*, `havoc`*, `jakhal`*, `juggernaut`*, `legionary`*, `prince`*, `raptor`* | `land_raider`, `predator`, `vindicator` |
| Death Guard | `blight_launcher`, `champion`, `dreadnought`, `herald`, `lord`, `mortarion`, `plague_champion`, `plague_cleaver`, `plague_flamer`, `plague_hulk`, `plague_marine`, `plague_melta`, `plaguebearer`, `poxwalker`, `raptor`, `raptor_champion`, `sorcerer`, `terminator`, `dreadnought`*, `mortarion`*, `raptor`* | `drone`, `land_raider`, `predator`, `vindicator` |
| Thousand Sons | `aspiring_sorcerer`, `cabalist`, `changer`, `cultist`, `deceiver`, `disc_herald`, `dreadnought`, `exalted`, `havoc`, `horror`, `lord`, `magnus`, `possessed`, `rubric`, `rubric_blade`, `sorcerer`, `terminator`, `aspiring_sorcerer`*, `cabalist`*, `changer`*, `cultist`*, `disc_herald`*, `dreadnought`*, `exalted`*, `havoc`*, `magnus`*, `rubric`*, `rubric_blade`*, `sorcerer`*, `terminator`* | `land_raider`, `predator`, `screamer`, `vindicator` |
| Emperor's Children | `blastmaster`, `cultist`, `daemonette`, `dreadnought`, `fiend`, `flamer`, `flawless_blade`, `fulgrim`, `herald`, `kakophonist`, `legionary`, `lord`, `noise_champion`, `noise_marine`, `raptor`, `raptor_champion`, `seducer`, `sorcerer`, `terminator`, `cultist`*, `dreadnought`*, `fulgrim`*, `legionary`*, `raptor`* | `land_raider`, `predator`, `vindicator` |
| Imperial Guard | `basilisk`, `commissar`, `enginseer`, `general`, `heavy_bolter_team`, `hydra`, `kasrkin`, `kasrkin_flamer`, `kasrkin_plasma`, `lascannon_team`, `ogryn`, `psyker`, `rough_rider`, `rough_rider_sergeant` | `baneblade`, `chimera`, `leman_russ`, `leman_russ_vanquisher` |
| Custodes | `achillus`, `allarus`, `allarus_captain`, `allarus_leader`, `custodian_guard`, `custodian_sentinel`, `custodian_warden`, `dawneagle_captain`, `guard_pyrithite`, `guard_vexilla`, `knight_centura`, `praetor`, `prosecutor`, `sagittarum_leader`, `sentinel_leader`, `shield_captain`, `telemon`, `trajann`, `venatari`, `venatari_leader`, `vigilator`, `warden_leader` | `caladius`, `coronus`, `pallas` |
| Votann | `beserk`, `beserk_gauntlet`, `einhyr_champion`, `grimnyr`, `hearthguard`, `hearthguard_heavy`, `hearthguard_hesyr`, `hearthkyn`, `hearthkyn_blaster`, `hearthkyn_rail`, `high_kahl`, `iron_master`, `pioneer`, `salvager`, `salvager_jump`, `steeljack`, `steeljack_gauntlet`, `theyn`, `thunderkyn`, `trailmaster` | `hekaton`, `sagitaur`, `sagitaur_beamer` |

Head seen, neck repaired: Custodes `vigilator_leader`, `prosecutor_leader`, `sagittarum`.
