# Own icons for the packs: findings and plan

Written 2026-12-29. Asked for by the owner the same day: own icons in all 15 packs. This page covers the shared part and the first pack,
Tyranids; the other packs follow later. Marks: **[seen]** in a picture or log of a match, **[checked]** worked out by a tool, **[code]** read
in the source, not seen.

## What a player sees today

Unit cards, commander pictures, the lobby's faction icon and the building pictures are the packs' own (a building shows its card; in the
build menu only since the fix of 2026-12-29, see State). What is left is one kind of picture: the icons of upgrades, research, stratagems
and abilities, all from the game's `UpgradeIconsAtlas`.

`tools/icon_dump.py` reads the game's own files (Game Patch 2) and follows what a faction can build, research, upgrade and call in on the
skirmish maps. Campaign and Last Stand are left out. `tools/icon_check.py` then applies the plugin's rules to a pack. Pictures, not ids: ten
upgrades that share one picture count once. [checked]

| Pack | Donor | Upgrades | Research | Stratagems | Buildings | Abilities |
|---|---|---|---|---|---|---|
| Imperial Guard | AdeptusMechanicus | 41 own, 10 keep | 24 own | 5 own | 9 own | 18 own |
| Tau Empire | AdeptusMechanicus | 57 own | 24 own | 5 own | 9 own | 11 own |
| Chaos Daemons | Ork | 53 own | 17 own | 6 own | 10 own | 26 own |
| Dark Eldar | Ork | 55 own | 17 own | 6 own | 10 own | 24 own |
| Tyranids | Ork | 55 own | 18 own | 6 own | 10 own | 24 own |
| Adeptus Custodes | SpaceMarine | 85 own | 19 own | 6 own | 8 own | 28 own |
| Chaos Space Marines | SpaceMarine | 79 own | 19 own | 6 own | 8 own | 26 own |
| Death Guard | SpaceMarine | 79 own | 19 own | 6 own | 8 own | 24 own |
| Eldar | SpaceMarine | 80 own | 19 own | 6 own | 8 own | 25 own |
| Emperor's Children | SpaceMarine | 80 own | 19 own | 6 own | 8 own | 27 own |
| Inquisition | SpaceMarine | 82 own | 18 own | 6 own | 8 own | 24 own |
| Leagues of Votann | SpaceMarine | 80 own | 18 own | 6 own | 8 own | 26 own |
| Sisters of Battle | SpaceMarine | 83 own | 19 own | 6 own | 8 own | 26 own |
| Thousand Sons | SpaceMarine | 80 own | 19 own | 6 own | 8 own | 27 own |
| World Eaters | SpaceMarine | 80 own | 18 own | 6 own | 8 own | 30 own |

The Tyranid row is the state after step 4; before step 3: 30 card, 8 DONOR and 14 ability upgrades, 2 and 16 research, 5 and 1 stratagems.

- `card`: today a unit card of the pack stands in, because the donor's unit is named in the picture's name (a Carnifex card on each of the
  Carnifex's guns). Not the donor's look, but it says nothing about the upgrade. Counted as open.
- `DONOR`: the donor's picture. `stock`: another stock faction's (two Guard weapons).
- `ability`: a stock ability's picture, on an ability or on the upgrade that brings it. Counted as open since 2026-12-30. For a pack with an
  ability table of its own the check follows that table: what was swapped, what is new.
- Found on the way: the Custodes had models for all their buildings but no cards of them, so their build menu showed eight Space Marine
  buildings. `tools/pack_cards.sh` makes such cards; theirs are made since 2026-12-30 and seen in the build menu (`cuspass-last`). The Daemons' cover wall has no model of its own either.

The numbers in the task text (50 / 41 / 41 upgrades) counted the unit dumps; the table counts what a skirmish player reaches.

### The pictures, by donor

Drawn once for all packs and coloured per pack (**general**), or drawn for one faction (**own**). Names without the game's `Icon_` and
donor prefix.

**General**, research unless said otherwise:

| Subject | Ork (3 packs) | Space Marine (10) | Adeptus Mechanicus (2) |
|---|---|---|---|
| Armour | `basicinfantry_armor_1` `mekvehicles_armor_1` | `startingunits_armor_1` `vanguard_armor_1` | - |
| Health and toughness | `choppa_toughness_1` `gunwagon_health_1` | `vehicle_listeningpost_toughness_1` `walker_toughness_1` `resistance_meleedamage_1` `tank_invulsave_1` `aoc_boost_1` | `production1_ironstrider_buff` `production2_electropriest_buff` |
| Damage in melee | `boost_meleedamage_1` | `outrider_meleedamage` | - |
| Damage at range | `shoota_strength_1` `turrets_damage_1` | `advancedprod_damage_1` `stealth_strength_1` | `garrisoned_buff` `hq_damage_cult` `hq_damage_skitarii` `tank_damage` |
| Armour penetration | `beastsnaggas_ap_1` | - | - |
| Price | `construction_price_reduced_1` `unitcostreduction_prod2_1` `unitcostreduction_prod1_advanced_1` | - | `fortification_price_reduction` `upkeep_decrease` `datasmith_free_1` `datasmith_free_2` `datasmith_free_3` |
| Production speed | `productionspeed_overall_1` `unitcostreduction_prod1_1` | `productionspeed_prod1_1` `production2_productionspeed_terminator` | - |
| Reserves | - | `redeployment_slots_1` `reserve_slots_1` `reservespeed_skipmarker_1` | - |
| Capture speed | `squigrider_conquerspeed_1` | `conquerspeed_1` | - |
| Experience | `boost_xp_1` `veterancy_basicboys_1` | `production3_xp_buff_1` `veterancy_common_1` `veterancy_production2_1` | `veterancy_production2` |
| Resource | `boost_waaagh_1` | - | - |
| Repair | `selfheal_vehicle_1` | - | `selfrepair_basebuilding` `selfrepair_vehicle` `upg_repair_ability` |
| Vision | - | - | `noovision_range` |
| More members | - | - | `modemodels_electropriest_upgrade2` `moremodels_kastelan_upgrade1` `moremodels_kastelan_upgrade2` `modemodels_sicarian_upgrade1` `modemodels_sicarian_upgrade2` `production1_moremodels_upgrade1` `production1_moremodels_upgrade2` `production2_moremodels_upgrade1` `production2_moremodels_upgrade2` |

**Own**, one sculpt per faction with marks for its stages:

| Subject | Ork | Space Marine | Adeptus Mechanicus |
|---|---|---|---|
| Squad larger | `upg_moremodels1` `upg_moremodels2` | - | `upg_forceaugment1` `upg_forceaugment2` |
| Stage of a requisition point | `upg_listeningpost1` `upg_listeningpost2` `upg_listeningpost3` | `upg_listeningpost1` `upg_listeningpost2` `upg_listeningpost3` | `upg_listeningpost1` `upg_listeningpost2` `upg_listeningpost3` |
| Stage of a power point | `upg_powergenerator1` `upg_powergenerator2` `upg_powergenerator3` | `upg_powergenerator1` `upg_powergenerator2` `upg_powergenerator3` | `upg_powergenerator1` `upg_powergenerator2` `upg_powergenerator3` |

**Own**, one picture each:

- Ork, stratagems (6): `strat_attack_bombsquig` `strat_attack_rokdrop` `strat_buff_bannerovercharge` `strat_buff_moredakka` `strat_reinforce_beastboy` `strat_reinforce_beastrider`
- Ork, commanders' lasting bonuses (7): `upg_bbossuniq_damagereduction` `upg_bbossuniq_combat_specialist` `upg_bbosssquiguniq_squigcharge` `upg_warbossuniq_attach_buff` `upg_warbossuniq_deflectdamage` `upg_warbossuniq_retreatdamage` `upg_warbossuniq_toughness`
- Ork, weapons and squad members (23): `upg_bbosssquiguniq_weapon_axelarge_wide` `upg_bbosssquiguniq_weapon_axesmall_wide` `upg_bbosssquiguniq_weapon_default_wide` `upg_bbosssquiguniq_weapon_kustombigshoota_wide` `upg_bbossuniq_weapon_default_wide` `upg_bbossuniq_weapon_knockback_Wide` `upg_bbossuniq_weapon_meleeswing` `upg_beastboy_thumpgun` `upg_boy_nob` `upg_choppaboy_burna` `upg_deffdread_megablasta_wide` `upg_deffdread_melee_wide` `upg_deffdread_rokkit_wide` `upg_deffdread_skorcha_wide` `upg_gunwagon_killkannon_wide` `upg_gunwagon_zzapgun_wide` `upg_meganob_kombirokkit` `upg_meganob_kombiskorcha` `upg_shootaboy_bigshoota` `upg_warbossuniq_weapon_default_wide` `upg_warbossuniq_weapon_kustom_wide` `upg_warbossuniq_weapon_shokk_wide` `upg_warbossuniq_weapon_twin`
- Space Marine, stratagems (6): `strat_attack_bombingrun` `strat_attack_orbitalbeam` `strat_buff_veterancy` `strat_debuff_globalcombat` `strat_reinforce_terminator` `strat_util_globalreveal`
- Space Marine, commanders' lasting bonuses (15): `upg_chaplainuniq_attackers_debuff` `upg_chaplainuniq_boost_charge` `upg_chaplainuniq_delaydeath` `upg_chaplainuniq_boost_melee` `upg_chaplainuniq_lowhpbonus` `upg_phoboscptuniq_attach_buff` `upg_phoboscptuniq_attach_buff_stealth` `upg_phoboscptuniq_bettersniper` `upg_phoboscptuniq_stealth` `upg_phoboscptuniq_strategist` `upg_phoboscptuniq_target_debuff` `upg_phoboscptuniq_vision` `upg_termcptuniq_aoc` `upg_termcptuniq_boost_defense` `upg_termcptuniq_boost_offense`
- Space Marine, weapons and squad members (29): `upg_intercessorsgt_hmrplasma` `upg_intercessorsgt_pwrflame` `upg_chaplainuniq_weapon_default` `upg_chflibruniq_weapon_forcestaff` `upg_dreadnoughtrdm_onsgatling_wide` `upg_dreadnoughtrdm_plasmainci_wide` `upg_eliminator_lasfusil_wide` `upg_eliminator_weapon_debuff` `upg_eradic_heavymeltarifle_wide` `upg_gladiator_reaper_wide` `upg_gladiator_valiant_wide` `upg_intercessor_autoboltrifle_wide` `upg_intercessor_auxgrenade` `upg_intercessor_stalkerboltrifle_wide` `upg_invictor_incendium_wide` `upg_invictor_twinautocannon_wide` `upg_phoboscptuniq_weapon_debuff` `upg_phoboscptuniq_weapon_default` `upg_phoboscptuniq_weapon_plasma` `upg_production3_upgrade1` `upg_repulsorexec_lasdestroyer_wide` `upg_repulsorexec_plasmainci_wide` `upg_termcptuniq_weapon_cannonfist` `upg_termcptuniq_weapon_default_wide` `upg_termcptuniq_weapon_hammershield_wide` `upg_terminator_assaultcannon_wide` `upg_terminator_hvyflamer_wide` `upg_turretlarge_heavyflamer_wide` `upg_turretsmall_twinlastalon_wide`
- Adeptus Mechanicus, stratagems (5): `strat_attack_radbombard` `strat_buff_electricity` `strat_buff_shroud` `strat_knightcastellan` `strat_reinforce_fortification`
- Adeptus Mechanicus, commanders' lasting bonuses (5): `upg_skimarshaluniq_attach_buff_ap` `upg_skimarshaluniq_statboost_addcharges` `upg_tchnoarchuniq_electricity` `upg_tchnoarchuniq_repairarm` `upg_tchnoarchuniq_servoclaw`
- Adeptus Mechanicus, weapons and squad members (25): `upg_dunecrawler_deadalus_wide` `upg_dunecrawler_eradicbeamer_wide` `upg_dunecrawler_neutronlaser_wide` `upg_ironstrider_cognisauto` `upg_ironstrider_cognislas` `upg_kastelan_hyvphosphor_3` `upg_kastelan_incencomb` `upg_katabreach_torsioncannon` `upg_katadestroy_cognisflamer` `upg_katadestroy_plasculv` `upg_skimarshaluniq_weapon_arcrifle_wide` `upg_skimarshaluniq_weapon_default_wide` `upg_skimarshaluniq_weapon_plasmacaliver_wide` `upg_skimarshaluniq_weapon_tasergoad_wide` `upg_skiranger_arquebus` `upg_skivanguard_plasmacaliv` `upg_skorpius_belleroscannon_wide` `upg_skorpius_ferrumitecannon_wide` `upg_tchnoarchuniq_cognisflamer` `upg_tchnoarchuniq_weapon_default_wide` `upg_tchnoarchuniq_weapon_dendrites_wide` `upg_tchnoarchuniq_weapon_phosphorblaster_wide` `upg_tchnoarchuniq_weapon_plasmacaliver_wide` `upg_turretsmall_cognishvystubber` `upg_turretsmall_cognislascannon`

The small white symbols over units and in tooltips (`Generic_Icon_*`, `Attachment_Icon_*`) and the order buttons (`Icon_Order_*`) are the same
for every faction of the game. They stay.

## How it works

- `pack/icons.json`: `"icons"` maps a donor id or a donor picture to `pack/icons/<name>.png`, `"keep"` names those that stay, with the reason.
  README, "Icons".
- `plugin/Icons.cs`: every twin gets the pack's picture key when it is made; `Cards.cs` answers the key from the pack's folder. A pack without
  `icons.json` behaves as before.
- Requisition and power points are neutral and get no twin, so their stage upgrades keep the stock keys. For the pack's own player those keys
  are answered by the pack's picture; only those, or a stock Ork opponent's things would change too.
- `tools/package_pack.py` packs `pack/icons/`. The pictures are our own work and lie in the pack's repository, unlike models and cards.

## Style

Six kinds of ground, so that a player sees what kind of thing it is before he sees what it shows. The kinds follow the game's own
habit; the pictures do not copy its pictures.

| Kind | Look |
|---|---|
| Weapon, squad and point upgrades | the thing alone, without a ground; small sculpt in the pack's armour and trim colours; one to three chevrons for the stage |
| Commander's lasting bonus | sculpt in a hexagon, calm ground in the pack's colour |
| Stratagem | sculpt before a burning sky |
| Research | worn flat sign on the pack's skin colour: drawn once for all packs |
| Ability, and the upgrade that brings it | light, clean sign on a dark disc with a rim glowing in the pack's colour: drawn once for all packs; or a sculpt of the faction's own on the same disc |
| Building | the pack's card, as now |

Weapons, squads, stratagems and a few abilities are sculpted per faction. `tools/icons/draw_icons.py` makes everything from tables and code in this repository,
in about 15 seconds for six pictures.

## State

**Step 1, shared part: done.** `plugin/Icons.cs`, `tools/icon_dump.py`, `tools/icon_check.py`, `tools/icons/`, packing.

**Step 2, style: approved by the owner for all packs** (2026-12-29), with two changes, both made: the armour sign is a breastplate (as
three plates it looked like the stage marks), and the point upgrade is one tall tower with two hooks and no ring.

**Step 3, the Tyranid set: done.** 62 pictures for the 38 upgrade, 18 research and 6 stratagem icons. `tools/icon_check.py` finds none
open; the ability pictures followed in step 4. [checked]

- Seen in the player's own HUD, runs `icons-07` (18 menus) and `icons-08` (the other three stratagems), plugin `62c472df`; all of them on
  one page: `out/runs/icons-07/tyranid-icons.png`. Build menu, research of four buildings, wargear of three commanders and six squads and
  monsters, stages of requisition and power points (taken neutral points too), all six stratagems. The check compared with the picture
  keys of both runs (`--census`) finds no picture of the donor's. [seen]
- **Fault found on the way, all packs: the build menu showed the donor's buildings**, recoloured, although the packs have cards for them and
  the check called them own. The card was looked up by a field the game fills in later. Fixed in `plugin/Hive.cs`; the log now names every
  building that keeps the donor's picture, and `icon_check.py --census` finds such a thing in any run's log. The menu itself is seen for Tyranids;
  for Chaos (run `icons-09-csm`) the log shows all eight own cards asked for and no Space Marine one, without a picture of the open menu.
  The other packs were not run. [seen]
- One picture has not been seen in a menu: `synapse`, for the bonus the Hive Tyrant has from the start (`attach_buff`); the wargear menu does
  not list it. [code]
- Three of the bonuses' pictures also stand for abilities of the same commanders, as in the stock game.
- A weak spot: the cards of the Chitin Barricade and the Bio-Artillery Node are nearly the same at HUD size, because their models are.
- `package_pack.py` takes the folder along: no zip has been built and played with it. [code]
- A pack without an `icons.json` keeps its pictures, but gets its building cards in the build menu through the fix above.

**Step 4, the Tyranids' ability pictures: done** (2026-12-30; style approved by the owner for all packs). 15 shared signs and 2 sculpts, on all
28 abilities and the upgrades that bring them; which takes which, and what was seen: [passes/tyr.md](passes/tyr.md). `tools/icon_check.py`:
0 open, nothing on `keep`. [checked] All pictures seen in the player's own HUD, runs `abicons-02` and `abicons-03`. [seen]

**Dark Eldar: done** (2026-12-30), 36 pictures from 31 sculpts for the 38 upgrades, 6 stratagems, 3 ability sculpts, the rest shared signs: [passes/dke.md](passes/dke.md).

**Chaos Daemons: done** (2026-12-30), 80 pictures, 78 of them seen in a match: [passes/dae.md](passes/dae.md). A building without a card (the cover wall) takes its
build-menu picture from `icons.json` too, by `con_...` id; style `card` of `draw_icons.py`.

**Tau Empire: done** (2026-12-30), 88 pictures, 75 of them seen in a match. **Imperial Guard: done** (2026-12-30), 77 pictures, 63 of them seen in a
match. `tools/icon_check.py`: 0 open in each [checked]. It misses a weapon the unit starts with when its upgrade is under `drop`, and an upgrade that borrows another one's
picture: look at the panels too. The Guard keeps ten of the game's own Guard pictures: [passes/tau.md](passes/tau.md), [passes/gua.md](passes/gua.md).

**Chaos Space Marines: done** (2026-12-30), 97 pictures: 64 sculpted (33 weapons, points and buildings, 21 lasting bonuses, 6 stratagems, 4 abilities;
`subjects_csm.py`) and 33 shared signs:
[passes/csm.md](passes/csm.md). The first pack on Space Marine rules, so the signs that donor still lacked are drawn: research `stealth`,
`health_heavy`, `contempt`, `reserve`, `gate`, `reserve_speed`; abilities `abi_income`, `abi_mine`. The
sculpts are for all five Chaos legions: they take them in their own colours (`"subject": "csm_..."`). `"bone"` in a palette's `sculpt` is new and may be
left out: skulls beside a trim of metal.

**World Eaters, Death Guard, Thousand Sons, Emperor's Children: drawn** (2026-12-30), 96, 97, 97 and 98 pictures, of them 13, 15, 16 and 20 for that pack alone; the rest are shared
signs and the Chaos Space Marines' sculpts in the pack's colours. `tools/icon_check.py`: 0 open in each [checked]; seen in the game: the World Eaters' (84 of 96 seen), the Thousand Sons' (90 of 97), the Death Guard's (90 of 97) and the Emperor's Children's (91 of 98).
Whoever changes a part of `subjects_csm.py` redraws all four: [passes/wea.md](passes/wea.md), [passes/dgu.md](passes/dgu.md), [passes/tso.md](passes/tso.md), [passes/emc.md](passes/emc.md).

**Eldar, Sisters of Battle, Inquisition, Adeptus Custodes, Leagues of Votann: drawn** (2026-12-30), 91, 96, 92, 100 and 95 pictures, of them 58, 63, 60, 65 and 57
sculpted for the pack (`subjects_<pack>.py`), the rest mostly shared signs. `tools/icon_check.py`: 0 open in each [checked]; seen in the game: the Eldar's (84 of 91), the Inquisition's (84 of 92) the Sisters' (91 of 96) and the Custodes' (93 of 100). Sisters, Inquisition and
Custodes use parts of `subjects_csm.py` and `subjects_gua.py`, Votann of the first: whoever changes those redraws them. The Custodes' 8 missing building cards are made. [passes/eld.md](passes/eld.md),
[passes/sob.md](passes/sob.md), [passes/inq.md](passes/inq.md), [passes/cus.md](passes/cus.md), [passes/vot.md](passes/vot.md).

**All 15 packs have their pictures now.** For a new one: the 18 research signs and 17 ability signs are done: a pack needs only its
colours (`"palette"`) and the tables. Tried with the Dark Eldar's trial colours: all 15 ability signs come out right. [checked] The Tau's pass added the signs the Mechanicus
research needed. The Space Marine packs' signs are drawn too. Weapons, squads, points,
commanders' bonuses and stratagems are sculpted per faction (Tyranids: 38 upgrade pictures from 33 sculpts, 6 stratagems).

### Tools for the next pack

- `tools/icons/draw_icons.py <pack repo> [name ...] [--out DIR]`: all 62 Tyranid pictures in 2.5 minutes on `ai`.
- `tools/icons/sheet.py <folder> <out.png> [name ...]`: large and at 56 pixels, side by side. Look at the small one: the sculpts that
  failed there had too many small parts, or lay on a ground as bright as themselves.
- **Look that git takes the pictures:** most packs' `.gitignore` has `*.png`; add `!pack/icons/*.png` below it.
- An ability sign: `"abi_leap": { "style": "ability", "subject": "abi_leap" }` in `"draw"`, and the ability's id and that of its upgrade in
  `"icons"`. The 17 signs: leap, rally, charge, blink, weaken, summon, sweep, strike, frenzy, volley, devour, regrow, grenade, repair, shock,
  dash, screen. Since the passes of 2026-12-30 nine more: `abi_corrode` (cracked, dripping shield: takes armour away), `abi_stealth`, `abi_aim`, `abi_missile`,
  `abi_switch` (between two modes), `abi_shot` (muzzle flash: one overcharged shot of a gun), `abi_mark` (figure in a target ring: marks an enemy), `abi_income`, `abi_mine`. A pack's own sculpts go into `tools/icons/subjects_<pack>.py`, functions named `<pack>_...`; they can use the parts in `scene.py`.
- Research signs since the same passes: `stealth`, `health_heavy`, `contempt`, `reserve`, `gate`, `reserve_speed` (Space Marine rules), `vision`, `cover`, `attack_all`, `ranged_heavy`, `more` (a squad larger; `"figure"` names the unit's outline, a function
  `figure_<pack>_<unit>` in `tools/icons/signs_<pack>.py`). `"steps"` 1 to 3 puts stage marks under a research sign.
- A cut (boolean) through a sculpt needs closed slabs, else it leaves fragments.
- To photograph the menus: `[Test] SelectShots=<ids>` selects each unit or building and saves the screen, a unit with its wargear menu
  open; `<id>:closed` leaves the menu shut, which shows a builder's build menu. `SelectMoney=true` pays first and keeps the slot's
  computer player from spending it. `Stratagems=<donor ids>` puts other stratagems into the bar: it has room for three, and the commander
  chosen in the lobby decides which of the faction's six they are.
- Points: `SpawnStructures=bdg_com_requisition_s1,bdg_<pack>_powernode_edge_s1` gives the slot a taken requisition and power point.
