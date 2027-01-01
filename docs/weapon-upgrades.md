# Weapon upgrades that put another model into a squad

Written 2026-12-29. Marks: **[game]** seen in a match, **[data]** read in the game's data, **[code]** read in the game's code.

## The fault

A squad of a pack could not buy some weapon upgrades: the button was greyed out, for players and computer players. Seen on Dark Eldar
Kabalite Warriors, Tyranid Termagants and Hormagaunts, while stock Ork Boyz could buy theirs at the same moment **[game]**.

Such an upgrade takes one model out of the squad and puts another one in (`ReplaceModelInUnitActionConfigData`), or swaps all models of
a kind (`ReplaceModelsInUnitActionConfigData`). It names the model it puts in and, mostly, a list of the models it may take out. The
game compares ids (`IsReplaceable`) and offers the upgrade only when somebody in the squad is on the list
(`AvailableIfAnyEffectCanExecute`) **[data, code]**. Where a pack has numbers of its own for a unit (`units.json` `units` or `stats`), its
squad is made of copies with ids like `md_dke_shootaboy_shoota_default`. The list still said `ork_shootaboy_shoota`.

Reach, from the data: on Ork rules the big shoota and the burna; on Space Marine rules the grenade launcher, both rifle swaps and the leader's
weapons of the Intercessors, the leader's weapons of both Assault Intercessor squads and of the Eliminators. A unit without own
numbers was never affected. The upgrades of the Mechanicus rules have empty lists ("any model").

## What the plugin does now (`plugin/Wargear.cs`)

When a pack is prepared, between the rewrite of the copies and their registration:

- Every list names the pack's own copies: those the squads start with and those other upgrades put in. The game's model stays on it only
  where a squad of the pack really is made of it.
- The model put in is a copy too, `md_<pack>_wg_<name>`, with the health, speed, damage and other numbers of the squad it joins. Before, the
  upgrades with an empty list (Thumpgun, both Kombi weapons of the Meganobz, both heavy weapons of the Terminators, the Mechanicus ones) did
  work, but put in a model with the donor's numbers. **They change with this**: a Dark Eldar Incubus with the Kombi weapon now has 0.9
  times the health and 1.15 times the damage, like the rest of his squad.
- A weapon that an ability names by id is not copied, else the ability finds none. That is the plasma pistol of the Space Marine leaders
  (`..._plasma_overcharge`): it keeps the donor's damage.
- After registration the lists are read back from the simulation. `factions.log`: `wargear dke: after registration 5 model swaps in 5
  upgrades, 0 upgrades look for a game's model where the squad has a copy`. With `Census` the same goes to `debug/wargear_<pack>.tsv`.

`tools/pack_check.py` reads that file (section 8) and lists every upgrade that still looks for a game's model, or puts one in.
`tools/selftest.py` checks the check with a good and a bad file. `[Test] StockWargear=true` leaves the upgrades as they were.

## Test

`tools/wargear_test.sh <pack> <out dir> <unit>:<upgrade>,... ...`: a human slot, each squad is spawned and buys its upgrades by order, then
fights. The order script has a new line `members <unit> [picture]`: each model of the squad in the simulation, what is drawn for it, and
the squad's weapons.

Matches of 2026-12-29/30, folders in `out/runs/` **[game]**:

| Run | Plugin | What was bought by order |
|---|---|---|
| `wg-12-dke` | `96e09539` (the pushed state) | Dark Eldar: big shoota (Kabalite Warriors), burna (Wyches) |
| `wg-11-inq` | `3334896d` | Inquisition: grenade launcher and power weapon (Grey Knights), leader's hammer and plasma pistol (Death Cult), heavy flamer (Terminators) |
| `wg-07-sob` | `1887c57d` | Sisters: rifle swap, grenade launcher and leader's plasma pistol (Battle Sisters), leaders' weapons of Repentia, Seraphim and Retributors; the plasma pistol's overcharge fired |
| `wg-04-tyr` | `76abd7f3` | Tyranids: big shoota (Termagants), burna (Hormagaunts) |
| `wg-06-spm` | `76abd7f3` | stock Space Marines, for comparison: leader's weapon bought; the change to the other one refused |
| `wg-13-sob-ai`, `wg-14-dke-ai` | `3334896d`, `96e09539` | computer players: both won, no plugin fault, both fielded such models by themselves |

The builds, oldest first, by their sources: `76abd7f3` to `1887c57d` is only the rebase onto "Donor words 1" (names, cards, HUD, tooltip tour);
`3334896d` adds the fix for swapped-out models described below; `96e09539` is the rebase onto 0.5.0. The code that makes the lists and the
model copies is the same in all four. The Tyranids were not run again after `76abd7f3`, so not with that fix either.

In every pack run the new member was the pack's copy with the squad's health, drawn as a pack model, and the new weapon was in the squad's list.
`pack_check.py` on the Tyranid and Sisters runs: 0 upgrades naming stock models. Dark Eldar were refused before the change (`syb-a2-dke`).

The pictures of `wg-07-sob` showed a second fault: the model that was taken out fell over dead beside the squad, because the plugin took its
disappearance for a death. `Wargear.OnReplace` marks it now; no body in `wg-11-inq` and `wg-12-dke`.

Not proven: the overcharge of the Assault Intercessors' leader did not fire in `wg-11-inq` (its target had probably been cut down already; not
followed up). The other packs were not run; they use the same code. `StockWargear` was not run.

## Upgrades that replace a vehicle or a whole unit (2026-12-30)

After such an upgrade a dead copy lay beside the new one: the Tau Commander after every weapon, a second Dreadnought, three dead Noise
Marines at the feet of the living ones.

![Tau and Chaos units before and after the weapon swap fix](img/swap-bodies-tau-chaos.jpg)

For the current Tyranid models, see the [Retribution gallery](https://github.com/narfman0/dow4-tyranids#in-game-gallery).

**Cause [code, game].** The game never changes the weapon on the vehicle that stands there. It makes a new entity and takes the old one out of
the battle, and the plugin took "the entity is gone" for a death (`Overlay.Release`). Two ways lead there, and squads go the second one too:

| Kind | What the game does | Who |
|---|---|---|
| vehicle | the unit stays, its vehicle is replaced (`UnitSystem.ReplaceVehicle`) | the commanders with a choice of weapons, on foot too; the Kastelan (Crisis Suits), one suit per upgrade |
| unit | the whole unit becomes another unit | dreadnoughts, walkers, tanks, transports, and some squads (Eliminators, Eradicators, Kataphron Destroyers, Assault Intercessors who get jump packs) |

**Repair.** Both end in `UnitSystem.RemoveMember`, which is told why: "Replace" or "Converted" here, "FatalDamage" for a death. `Wargear.OnRemove`
reads that and marks the entity; a marked one leaves no body. The new vehicle has a new entity number each time, so its own death later is
not touched **[game]**. Should the drawing ever be quicker than the mark, the body is taken away again and the log says so; it never was.

**Since when.** Since the first version (0.1.0) **[code]**: the line that takes a missing entity for a death is that old. Seen in the game with 0.5.0
(`147cd4a`; the release's tag `264975b` has the same line) and with the vehicle deaths (`fecd811`), the same bodies in both, so the vehicle deaths did not cause it. The squad repair in
`bad4dc2` covers only upgrades that replace single models of a squad.

**Test.** `tools/swap_test.sh <pack repo> <out dir> <unit>:<upgrade>,... ...` buys the upgrades by order, photographs each unit half a second and
3 seconds later, then kills it. `tools/swap_upgrades.py --log <factions.log>` gives the verdict: nothing replaced left a body, every dead vehicle
left exactly one. `[Test] SwapBodies=true` brings the fault back. `tools/selftest.py` covers the list and the verdict.

Runs in `out/runs/`; the first three are the repaired plugin, `ae4e8949`:

| Run | Replaced, no body | Killed afterwards, one body each |
|---|---|---|
| `sw-tau-1` (Mechanicus rules) | Commander twice, joined to a squad; Ethereal; one of two Crisis Suits; Piranha; Hammerhead; three Broadsides | 6 vehicles, 3 Broadsides |
| `sw-csm-1` (Space Marine rules) | Lord, Champion, Dreadnought, Predator to Vindicator, Defiler, three Noise Marines | 5 vehicles, 3 Noise Marines |
| `sw-tyr-1` (Ork rules) | Hive Tyrant, Broodlord, Swarmlord, Carnifex to Norn and back, Biovore | 5 vehicles |
| `sw-eld-final` (the pushed commit `ac3f695`, plugin `83ac2c73`) | Avatar, Autarch, Wraithlord, Falcon to Fire Prism, five Banshees to Swooping Hawks | 4 vehicles |
| `sw-tau-old`, `sw-csm-old` (`SwapBodies=true`) | every one of them left a body | |
| `sw-tau-050b`, `sw-tau-fecd811b` (old builds) | every one of them left a body | |

The two old builds have one line of the test script changed: their order "upgrade" could not change a weapon that is already there
(`sw-tau-050` and `sw-tau-fecd811` without it: no upgrade was carried out).

Seen in the log only, not in a picture: the Piranha (another vehicle stands in front of it) and the Defiler (a wall stood before the camera).
The Falcon and the Banshees too: out of the picture. Not tried: the other eleven packs (same code), an upgrade that finishes out of the player's view, and one in the middle of a paired melee move.

**All packs.** From the tables (`tools/swap_upgrades.py --md <pack repos>`; `*` = the pack's id). "a -> b" = another model afterwards; without an
arrow the unit looks the same and the bought weapon does not show. "game's ..." = the game's own model, which never had the fault.

| Rules | Kind | Upgrade | Models |
|---|---|---|---|
| AdeptusMechanicus | unit | `upg_*_dunecrawler_deadalus` | gua leman_russ/leman_russ_vanquisher -> hydra, tau sky_ray |
| AdeptusMechanicus | unit | `upg_*_dunecrawler_eradicbeamer` | gua hydra/leman_russ_vanquisher -> leman_russ, tau sky_ray |
| AdeptusMechanicus | unit | `upg_*_dunecrawler_neutronlaser` | gua hydra/leman_russ -> leman_russ_vanquisher, tau sky_ray |
| AdeptusMechanicus | unit | `upg_*_ironstrider_cognisauto` | gua game's imp_sentinel_missile -> game's imp_sentinel_multilas, tau piranha_fusion -> piranha |
| AdeptusMechanicus | unit | `upg_*_ironstrider_cognislas` | gua game's imp_sentinel_multilas -> game's imp_sentinel_missile, tau piranha -> piranha_fusion |
| AdeptusMechanicus | unit | `upg_*_katadestroy_cognisflamer` | gua kasrkin -> kasrkin_flamer, tau broadside |
| AdeptusMechanicus | unit | `upg_*_katadestroy_cognisflamer_plasculv` | gua kasrkin_flamer, tau broadside |
| AdeptusMechanicus | unit | `upg_*_katadestroy_plasculv` | gua kasrkin -> kasrkin_plasma, tau broadside |
| AdeptusMechanicus | unit | `upg_*_katadestroy_plasculv_cognisflamer` | gua kasrkin_plasma -> kasrkin_flamer, tau broadside |
| AdeptusMechanicus | unit | `upg_*_skorpius_belleroscannon` | tau hammerhead_ion -> hammerhead |
| AdeptusMechanicus | unit | `upg_*_skorpius_ferrumitecannon` | tau hammerhead -> hammerhead_ion |
| AdeptusMechanicus | vehicle | `upg_*_kastelan_hyvphosphor_3` | gua game's imp_sentinel_missile/game's imp_sentinel_plasmacannon, tau crisis_suit/crisis_suit_flamer |
| AdeptusMechanicus | vehicle | `upg_*_kastelan_incencomb` | gua game's imp_sentinel_missile -> game's imp_sentinel_plasmacannon, tau crisis_suit -> crisis_suit_flamer |
| AdeptusMechanicus | vehicle | `upg_*_skimarshaluniq_weapon_arcrifle` | gua general, tau commander |
| AdeptusMechanicus | vehicle | `upg_*_skimarshaluniq_weapon_plasmacaliver` | gua general, tau commander |
| AdeptusMechanicus | vehicle | `upg_*_skimarshaluniq_weapon_tasergoad` | gua general, tau commander |
| AdeptusMechanicus | vehicle | `upg_*_tchnoarchuniq_weapon_default` | gua psyker, tau ethereal |
| AdeptusMechanicus | vehicle | `upg_*_tchnoarchuniq_weapon_mechadendrites` | gua psyker, tau ethereal |
| AdeptusMechanicus | vehicle | `upg_*_tchnoarchuniq_weapon_phosphorblaster` | gua psyker, tau ethereal |
| AdeptusMechanicus | vehicle | `upg_*_tchnoarchuniq_weapon_plasmacaliver` | gua psyker, tau ethereal |
| Ork | unit | `upg_*_deffdread_megablasta` | dae soul_grinder, dke talos, tyr carnifex/norn |
| Ork | unit | `upg_*_deffdread_melee` | dae soul_grinder, dke talos, tyr carnifex -> norn |
| Ork | unit | `upg_*_deffdread_rokkit` | dae soul_grinder, dke talos, tyr carnifex/norn |
| Ork | unit | `upg_*_deffdread_skorcha` | dae soul_grinder, dke talos, tyr carnifex/norn |
| Ork | unit | `upg_*_gunwagon_killkannon` | dae slaughterer, dke raider, tyr biovore |
| Ork | unit | `upg_*_gunwagon_zzapgun` | dae slaughterer, dke raider, tyr biovore |
| Ork | vehicle | `upg_*_bbosssquiguniq_weapon_axelarge` | dae juggernaut, dke beastmaster, tyr swarmlord |
| Ork | vehicle | `upg_*_bbosssquiguniq_weapon_axesmall` | dae juggernaut, dke beastmaster, tyr swarmlord |
| Ork | vehicle | `upg_*_bbosssquiguniq_weapon_default` | dae juggernaut, dke beastmaster, tyr swarmlord |
| Ork | vehicle | `upg_*_bbosssquiguniq_weapon_kustombigshoota` | dae juggernaut, dke beastmaster, tyr swarmlord |
| Ork | vehicle | `upg_*_bbossuniq_weapon_default` | dae herald, dke succubus, tyr broodlord |
| Ork | vehicle | `upg_*_bbossuniq_weapon_knockback` | dae herald, dke succubus, tyr broodlord |
| Ork | vehicle | `upg_*_bbossuniq_weapon_meleeswing` | dae herald, dke succubus, tyr broodlord |
| Ork | vehicle | `upg_*_warbossuniq_weapon_default` | dae bloodthirster, dke archon, tyr hive_tyrant |
| Ork | vehicle | `upg_*_warbossuniq_weapon_kustom` | dae bloodthirster, dke archon, tyr hive_tyrant |
| Ork | vehicle | `upg_*_warbossuniq_weapon_shokk` | dae bloodthirster, dke archon, tyr hive_tyrant |
| Ork | vehicle | `upg_*_warbossuniq_weapon_twin` | dae bloodthirster, dke archon, tyr hive_tyrant |
| SpaceMarine | unit | `upg_*_asintjumppack_chainswd` | csm berzerker -> berzerker_jump, cus venatari/vigilator, dgu plague_cleaver -> plague_cleaver_jump, eld banshee/swooping_hawk, emc flawless_blade -> flawless_blade_jump, inq death_cultist/interceptor, sob repentia/seraphim, tso rubric_blade/screamer, vot beserk/salvager_jump, wea berzerker -> berzerker_jump |
| SpaceMarine | unit | `upg_*_dreadnoughtrdm_onsgatling` | csm dreadnought, cus achillus, dgu dreadnought, eld wraithlord_dcannon -> wraithlord, emc dreadnought, inq dreadnought, sob penitent_engine, tso dreadnought, vot steeljack, wea dreadnought |
| SpaceMarine | unit | `upg_*_dreadnoughtrdm_plasmainci` | csm dreadnought, cus achillus, dgu dreadnought, eld wraithlord -> wraithlord_dcannon, emc dreadnought, inq dreadnought, sob penitent_engine, tso dreadnought, vot steeljack, wea dreadnought |
| SpaceMarine | unit | `upg_*_eliminator_lasfusil` | csm noise_champion/noise_marine, cus sagittarum/sagittarum_leader, dgu blight_launcher/plague_champion, eld dark_reaper, emc noise_champion/noise_marine, inq marksman, sob retributor/superior, tso cabalist, vot hearthkyn_rail, wea autocannon |
| SpaceMarine | unit | `upg_*_eradic_heavymeltarifle` | csm havoc, cus custodian_warden, dgu plague_melta, eld fire_dragon, emc blastmaster, inq purgation, sob melta_retributor -> multimelta_retributor, tso havoc, vot thunderkyn, wea havoc |
| SpaceMarine | unit | `upg_*_gladiator_reaper` | csm vindicator -> predator, cus caladius -> pallas, dgu vindicator -> predator, eld fire_prism -> falcon, emc vindicator -> predator, inq predator -> razorback, sob exorcist -> immolator, tso vindicator -> predator, vot sagitaur_beamer -> sagitaur, wea vindicator -> predator |
| SpaceMarine | unit | `upg_*_gladiator_valiant` | csm predator -> vindicator, cus pallas -> caladius, dgu predator -> vindicator, eld falcon -> fire_prism, emc predator -> vindicator, inq razorback -> predator, sob immolator -> exorcist, tso predator -> vindicator, vot sagitaur -> sagitaur_beamer, wea predator -> vindicator |
| SpaceMarine | unit | `upg_*_invictor_incendium` | csm defiler, cus telemon, dgu plague_hulk, eld war_walker_lance -> war_walker, emc seducer, inq dreadknight, sob penitent_engine, tso deceiver, vot steeljack_gauntlet, wea slaughterer |
| SpaceMarine | unit | `upg_*_invictor_twinautocannon` | csm defiler, cus telemon, dgu plague_hulk, eld war_walker -> war_walker_lance, emc seducer, inq dreadknight, sob penitent_engine, tso deceiver, vot steeljack_gauntlet, wea slaughterer |
| SpaceMarine | unit | `upg_*_repulsorexec_lasdestroyer` | csm land_raider, cus coronus, dgu land_raider, eld wave_serpent -> wave_serpent_lance, emc land_raider, inq land_raider, sob incarcerator, tso land_raider, vot hekaton, wea land_raider |
| SpaceMarine | unit | `upg_*_repulsorexec_plasmainci` | csm land_raider, cus coronus, dgu land_raider, eld wave_serpent_lance -> wave_serpent, emc land_raider, inq land_raider, sob incarcerator, tso land_raider, vot hekaton, wea land_raider |
| SpaceMarine | vehicle | `upg_*_phoboscptuniq_weapon_debuff` | csm champion, cus shield_captain, dgu champion, eld autarch, emc kakophonist, inq inquisitor, sob canoness, tso exalted, vot iron_master, wea executioner |
| SpaceMarine | vehicle | `upg_*_phoboscptuniq_weapon_default` | csm champion, cus shield_captain, dgu champion, eld autarch, emc kakophonist, inq inquisitor, sob canoness, tso exalted, vot iron_master, wea executioner |
| SpaceMarine | vehicle | `upg_*_phoboscptuniq_weapon_plasma` | csm champion, cus shield_captain, dgu champion, eld autarch, emc kakophonist, inq inquisitor, sob canoness, tso exalted, vot iron_master, wea executioner |
| SpaceMarine | vehicle | `upg_*_termcptuniq_weapon_assaultcannon` | csm lord, cus allarus_captain, dgu lord, eld avatar, emc lord, inq grandmaster, sob palatine, tso lord, vot einhyr_champion, wea lord |
| SpaceMarine | vehicle | `upg_*_termcptuniq_weapon_default` | csm lord, cus allarus_captain, dgu lord, eld avatar, emc lord, inq grandmaster, sob palatine, tso lord, vot einhyr_champion, wea lord |
| SpaceMarine | vehicle | `upg_*_termcptuniq_weapon_hammer` | csm lord, cus allarus_captain, dgu lord, eld avatar, emc lord, inq grandmaster, sob palatine, tso lord, vot einhyr_champion, wea lord |

## A commander's own numbers (2026-12-30)

`units.json` gave the Custodes' Shield-Captain twice the health; in the match he had 880 instead of 1760 **[game]**. A commander is a vehicle to the game, and the weapon he starts
with (`upg_*_weapon_default`) is an upgrade like the others: it puts another vehicle in his place (`ReplaceVehicleInUnitActionConfigData`,
`ReplaceVehicleEnableDisableSubMeshesActionConfigData`), and the pack's upgrade still named the game's. So `hp`, `speed`, `damage`, `ap`, `aoc` and the like were gone as soon as he stood on
the field.

`Wargear.Vehicles` now puts a copy with the unit's numbers into the upgrade, made in the same way as the unit's own vehicle (`Units.ScaledVehicle`). The commander the pack names
decides: the game's template (`..._base`) and campaign variants of him list the same weapons with stock numbers, and nobody fields them. A gun that an ability fires by its id stays the game's, with the
game's damage. A unit without numbers of its own is left alone.

Read on the field in `cuspass-six` (six packs in one match, plugin `214b6c4f`) and `cuspass-last` **[game]**; the rest from the lines `wargear md_...` in `factions.log`:

| Commander | The game's vehicle | Now |
|---|---|---|
| Custodes Shield-Captain | 800 health | 1600 (1760 with one level) |
| Eldar Autarch | 800 health, 5.5 m/s | 720, 6.05 |
| Eldar Avatar | 3000 health, 4.5 m/s | 3900, 5.2, and 15 % more damage |
| Dark Eldar Archon | 3500 health, 5.5 m/s | 2800, 6.05 |
| Tyranid Hive Tyrant | 3500 health | 4200, 5 % slower, 15 % more damage |
| Tyranid Broodlord | 2800 health | 2380, 30 % faster, 30 % more damage |
| Tyranid Swarmlord | 2800 health | 3780, 25 % more damage |
| Imperial Guard Psyker | 2200 health | 1870 |
| Tau Crisis Suit with a bought weapon | 1100 health, 5.5 m/s | 935, 6.05, like the suits beside it |

The balance simulator has no commanders in it; nobody has played against the changed ones yet.

## Not changed, worth knowing

- **The new model looks like the rest of the squad.** The packs map `ork_shootaboy*` to one model, so for example the Termagant with the heavy weapon
  is drawn like the others; the weapon exists in the simulation only. Where a pack maps a model of its own it is
  shown: since 2026-12-30 the Kabalite with the splinter cannon (`dkepass-merged`, [passes/dke.md](passes/dke.md)), and the Grey Knight Terminator with the heavy flamer (`squad_terminator_stormbolter_default_1.png` of `wg-11-inq`). More such models are art work per pack.
- A leader's weapon cannot be exchanged for the other one once it is installed ("Upgrade was not allowed to start"). Stock Space Marines
  are refused in the same way **[game]** (`wg-06-spm`). Found 2026-12-30: that was the test, not the game. The order script always sent the
  order for an empty place; the game's own button sends `Game.ReplaceUpgrade` for a place that is taken **[code]**. The script does so now,
  and commanders change their weapon with it **[game]** (`abicons-02`). The leaders' weapons were not tried again.
- Upgrades that **add** a model (`upg_ork_boy_nob`, more Deffkoptas, more Squighogs, the Marshal's escort) still add the game's one, with the
  donor's numbers. They always worked, so this was left alone.
