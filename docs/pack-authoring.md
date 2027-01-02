# DoW4 Factions developer guide

Run commands from the repository root unless noted otherwise.

## How a pack works

A pack is a folder `BepInEx/plugins/<any folder>/packs/<id>/`. A faction's release zip has a folder of its own there, `DoW4Eldar/` for example, with a copy of the
plugin beside `packs/`; BepInEx runs the copy with the highest version only, and that one loads the packs of all folders, in the order of their ids. `DoW4Factions/`
is the folder of the plugin alone, of packs without a copy of the plugin (Nexus, our test scripts, everything up to 0.7.0) and of whatever the plugin writes,
whichever copy runs. An id that is there twice: the higher version in `needs-plugin.txt` is used, then the one beside the running plugin, then the first folder by
name; the log names the one left out (`plugin/PackFolders.cs`, `tools/pack_folders_check.sh`). The files of a pack:

| file | what it holds |
|---|---|
| `pack.json` | `id` (2-8 letters, used in identifiers), `name`, `value` (optional: the lobby faction value the pack would like, 10-30; it gets that one when no other pack or mod has it, else the highest free one, see "Lobby faction values"), `donor` (`SpaceMarine`, `Ork`, `Necron`, `AdeptusMechanicus`), `heroes` (own id, donor commander, name, blurb, card; the first is the lobby's default; `"primarch": true` takes one off the lobby's list, he is then bought in the match beside the commander, by a person or by a computer player from Medium up, at the price and under the condition of `units.json` `offers`), optional `subfaction`, optional `hud` (donor HUD sprite name parts, the hue band to replace and the hue it becomes; `minSat` and `wash` for donor HUDs that are grey, see below), optional `hideEffects` / `keepEffects` (donor status effects, see below), optional `resource` (the pack's own name and income rule for the donor's faction resource, see "A resource of its own" below) |
| `units.json` | own units: `id`, `donor` unit, multipliers `squad`, `hp`, `speed`, `damage`, `cost`, `time`, `spacing` and combat keys `armor`, `invuln`, `ap`, `melee`, `tag`, `concealed`, `aoc`, `population`, `upkeep`, `limit`, `sweep`, `fall`, `transport`, `boards` (see "Unit numbers" below); `stats`: the same keys for every donor unit whose id starts with a prefix (longest prefix wins, a `units` entry wins over both); `buildings` multipliers |
| `names.json` | `names`: text key -> text; `prefixes`: id prefix -> name for every `_name` key starting with it; `words`: replacements applied to donor texts the pack has no text for (whole words; a plural s is carried over; the `resource` name of `pack.json` stands in for the donor's resource by itself); `weapons`: donor weapon -> name, read by `tools/pack_words.py` only; `keep`: names of the donor that suit the pack as they are, read by `tools/text_check.py` only. See "Texts" below |
| `mapping.json` | which model (`models/*.tyrm`, own skeleton and clips) is drawn over which donor unit or building, and which clip plays when; a key whose model is not built gives way to the next longest key that fits, and only when none is built does the unit keep its donor look. Wrecks (`..._wreck`) are only dressed by a key that names them whole. A key may give `"none"` instead of a model: that puppet is hidden and nothing is drawn in its place (made-up example: `"xyz_leader_escort*": "none"` hides the models that walk beside a commander `unit_xyz_leader` cloned from a vehicle-with-escort unit; their puppets are called `md_<unit id without unit_>_escort`; no pack does this now). Keys are tried against a clone's own puppet name first, then against the donor model it was cloned from. Per model: clip lists `idle`, `move`, `melee`, `fire`, `die`; `yaw`, `lift`, `moveSpeed`; `leftHanded` (true: the figure holds its blade in the left hand and a pistol, a gun, a shield or nothing in the right; the paired melee moves of a donor that strikes with the right are then shown mirrored, `tools/hand_check.py` names the models that may need it); `rightHanded` (true: the same for a blade in the right hand on a donor that strikes with the left: assault intercessors, terminators, the Intercessor sergeant, the captain with the assault cannon; `tools/blade_check.py` names them); `ring` (vehicles): the selection ring times this, for a hull so much larger than the donor's footprint that it hides the ring; `lamps` (false: the hidden donor's own lamps go out too, such as the glow under a grav tank that colours a tracked hull standing on it; in the plugin after 0.9.0, 0.9.0 itself ignores it); `aim`: the guns that follow the target (see "Attacks and guns" below); `paintedIn`: the nine colour numbers a model was converted in when they are not those of the pack's first scheme (see "Colour schemes"); size: by default the model is drawn as tall as the donor unit or building it stands on (measured in the game), `fit` multiplies that (default 1.0), and `height` (metres) sets the size outright instead; `levels` (since 0.9.0, no pack of ours uses it yet; the player can turn it off with `[General] CloseUpModels = false`): other meshes of the model for when it is large or small on the screen, `"levels": {"near": {"above": 0.08}, "far": {"below": 0.015}}`, shares of the screen's height. The files are `<model>~near.tyrm` and `<model>~far.tyrm` with a `.paint` each, made on the model's own skeleton in the same rest pose (`tools/dow2_level.py` for a Retribution one); the plugin refuses others and says why in `factions.log` |
| `voices.json` | which voice set (a folder of `audio/speech/`) answers for which units; `"advisorExact": true` for an advisor that speaks words: its events are the game's notification ids (`notify_base_attacked`), and one without a line stays silent. A folder `packs/<id>/audio/override/` in the game with its own `index.json` (and `voices.json`) replaces all of the pack's voices; Ogg Vorbis or 16 bit WAV |
| `icons.json`, `icons/` | the pack's own pictures for upgrades, research and stratagems (see "Icons" below) |
| `effects.json` | what shots, abilities, damage and engines look like in place of the donor's: other effects of the game, in the pack's colours. Pictures and sound only. Keys: [docs/effects-plan.md](effects-plan.md), section 3 |
| `ai.json` | the computer player's own build order: army lists, phases, three late armies, turrets, upgrades. Without it the pack plays its donor's. Keys and an example: [docs/ai/README.md](ai/README.md) |
| `sources.json` | for the art tools only: which of your source files each model is built from |
| `models/`, `cards/`, `audio/` | in the release zips, or built locally by the tools; never part of this repository |

When a battle starts, every unit, building, build option, upgrade, research, stratagem and ability of the
donor faction gets a twin with the pack's identifiers (`unit_spm_...` -> `unit_<id>_...`). A pack slot
builds, researches and fields only its twins; the skirmish AI keeps planning in donor ids and is translated
per slot. Nothing of the donor faction changes, so stock and pack players of the same donor can share a match.

### Texts

- The donor's own units keep their names and cards while a stock slot of that faction is in the battle.
- `tools/pack_words.py <pack repo>` writes the `words` that turn the donor's units, buildings and weapons into the pack's, from
  `prefixes`, `weapons` and `tools/donor_names.json`. A pair you wrote yourself is kept.
- `tools/text_check.py [<texts.tsv>] <pack repo>... [--list] [--all]` says without the game what the pack's player still reads of the donor. It
  needs a dump of the game's texts (dow4-mods `tools/textdump.sh`; one beside this checkout is found by itself). A donor name that suits the pack
  goes on its `keep` list. `tools/package_pack.py` runs the check first and packs nothing while it finds something.
- `tools/make_hud.py <pack repo>...` (Ork donor) draws the pack's own seven-letter word for the meter (`"word"` in `pack.json` `hud`) and puts
  its badge over the Ork skulls, from the game's own pictures: the result in `out/hud/<id>/` is not for a repository.

### Other languages

The game speaks twelve languages besides English: de-DE, es-ES, fr-FR, it-IT, ja-JP, ko-KR, pl-PL, pt-BR, ru-RU, tr-TR, zh-CN and zh-TW. A player
reads a pack in the language his game's texts are in, when the pack has `pack/lang/<code>.json`; voices stay English. What has no translation is shown
in English. Nothing has to be restarted after a change in the settings. `plugin/Lang.cs` does it, the plugin's own messages are in `plugin/lang/`.

```json
{
 "own":      { "Howling Banshees": "Kreischende Todesfeen" },
 "borrowed": { "unit_spm_asintercessor_chainswd_default_description": ["1a2b3c4d", "the whole text, translated"] }
}
```

- `own`: every English text of the pack (`names` and `prefixes` in `names.json`; name, commanders and resource in `pack.json`; `schemes.json`; the model
  names of the Army Painter) and its translation. The English text is the key, so the same text is the same everywhere.
- `borrowed`: texts of the donor in which `words` exchanges something. Exchanging words breaks cases and genders, so here the whole text is
  translated, under the donor's key. The code in front is made from the English that comes out of the exchange.
- Numbers, `{0}`, `$...$`, `<b>` and the other tags, and line breaks have to be those of the English.
- **To correct a translation** change it in the file, everywhere it occurs, and run the check. To try it in the game put the file into the pack's folder
  there, `lang/<code>.json`; for the plugin's messages into a folder `lang` beside the plugin's DLL.
- **When the English changes**, the old translation is not used any more, or is reported as stale. So after every change to a pack's texts:

```
tools/lang_check.py <pack repo>... [plugin] [--lang de-DE] [--list]      what is broken, missing, stale, unused, too long, or calls a thing by another name
tools/lang_check.py <pack repo>... --lang de-DE --todo todo.tsv          what has no translation, line by line, each phrase once
tools/lang_check.py <pack repo>... --lang de-DE --put done.tsv --of todo.tsv     lines "number<tab>translation" into the files
tools/lang_check.py --terms de-DE terms.tsv                              the game's own words in that language (game data: not for a repository)
```

- The lines of a unit's panel have little room before its picture, 140 to 250 pixels: about 20 letters. The check says which lines run "behind the picture",
  the English ones too (`tools/panel_lines.py`; why: [languages.md](languages.md)), `tools/lang_test.sh panel` photographs the units in the game.
- Name all packs in one call when you hand out or put in translations: what one pack has already is used for the next.
- `tools/lang/<code>.json` is the word list of that language, for all packs. Use the game's own words for its own things, and the established
  Warhammer 40,000 names.
- The check needs the game's texts in all languages (dow4-mods `tools/textdump.sh`). `tools/package_pack.py` runs it: a broken translation stops the
  packing, a missing one is said. `tools/lang_test.sh` shows the packs in the game in each language, `tools/lang_left.py` reads what was still English.
- A message in the plugin's code goes through `Say.T("English text {0}", ...)`; the check finds it there. Write a text that holds a unit's name with
  `Names.Compose`, and hand the game keys instead of finished texts where every player of a match gets the same thing.
- The files lie in a folder of their own because the online code of a pack is made from the `*.json` beside `pack.json`: two players with different
  languages, or different translations, have the same code.

The translations of 2027-01 were made by machine and read a second time by machine, not by native speakers. Corrections are welcome.

`tools/new_pack.py` starts a pack; `tools/testrun.sh` installs the plugin and packs on the game host, plays a
scenario unattended and fetches the logs. `tools/showcase.sh <pack id> <out dir>` is the one-run check of a pack's
art: its commanders, one unit per model and its buildings are spawned at slot 1's base and photographed one by one
(config key `Showcase=<pack id>`; pictures and a list of what was and was not drawn land in the plugin's `debug/`
folder). The game only draws what its camera sees, so the plugin then takes the camera to every spawned entry that
has no picture yet, and says for each one it could not photograph why not, down to what became of its puppets
(drawn as which model, appeared with no model mapped to it, or never appeared). A model is photographed from its
front as soon as it stands ready; one that will not stand still is taken moving (`..._Move.png`) and once more when
it does. Each `photo` line of the log ends with the model's `yaw`, the camera's heading off its front and the clip
it was playing. Structures that are no buildings (a construction site that drops a unit and goes) are left out and
named. Squad leaders and upgrade weapons are pack models of their own and get a squad and a picture each. The slot
that is shown gets no skirmish AI, so its units stay where they are put (`ShowcaseNoAI`, on by default; `NOAI=0` of
`tools/showcase.sh` keeps the AI). The camera tests its line of sight and names a picture it had to take through
something (`view blocked`), and the log says which spawned structures the game really made.

The photo camera never stands closer than the sphere around the model's own drawn box plus a margin, and a place
inside another model's or a piece of scenery's box, or under the ground, is refused unless every one of its 39
views has that fault (then a `view blocked: ... every one of ... camera places is inside something` line says so).
Each `photo` line also gives the box, the camera's distance and what it is inside of. With `Census=true` a
`photo effects:` line names the donor effects playing at that moment, and `facing <pack>/<model>: ...` lines say
whether a model travels along its own front (a model that `moves BACKWARDS` wants `"yaw": 180` more).

`tools/boxmatch.sh <pack id> <out dir>` is the same whole-match check run fast, on the machine the tools are on: a
sandboxed copy of the game without a window, started through a Steam that has no network, AutoPlay's `fast` start
and game speed 5. About six minutes from launch to a closed game and the same `match.md`; it does not need the
player's machine and can run beside a test there. Use it for everything that is read from logs (what the AI builds,
resources, errors, texts); use `matchrun.sh` on the player's machine when the pictures matter (low settings, 720p
here). It installs only the pack under test, from local disk, on the slot whose faction on the test map is the
pack's donor (Ork 1, AdeptusMechanicus 2, SpaceMarine 3), so SpaceMarine and AdeptusMechanicus packs have no stock
slot of their own faction beside them as a control. The sandbox and the Steam tools come from dow4-mods
(`tools/sandbox.sh`, `steam-isolated.sh`, `boxrun.sh`). `FAST=1 SPEED=5` in front of `matchrun.sh` asks the
player's machine for the same fast start and speed.

`tools/matchrun.sh <pack id> <out dir>` is the whole-match check: one skirmish from the lobby on the test map with
the pack on slot 1, played by the AI (slots 1-3 VeryHard, 4-6 VeryEasy, until the match is decided or `SECS`
seconds of play, default 900), the game's camera kept on the pack's army and base (`Follow=<pack id>`), a
screenshot every 60 s, `Census=true`. Afterwards `tools/match_summary.py <out dir> <pack id>` prints a summary and
writes `<out dir>/match.md`: result and length; what every slot's AI built, side by side (structures per kind with
their upgrade stages, production buildings, generators, research centres, units; a stock slot of the pack's donor
faction is the control) and the plugin's AI lines; units the pack's AI produced per unit id; pack models drawn at
least once and never; buildings; voice lines per voice set and shouts that got no line (with the reason); texts by
source and name keys left without one; unit card pictures served and missed; the HUD's sprite names with their
tints and what their pixels are made of; every `<Error>` class and exception type with a count; `Battle Disposed`
before the end; `failed to find its SharedAimBoneWeapon`. `DRY=1` prints the request and the config without
running anything; `SUMMARY_ONLY=1` reads a finished run again.

Donor status effects that nothing under the donor object draws stay visible when the donor is hidden: effects that
sample the donor's mesh (the Ork Waaagh! fire), and effects played by one shared effect graph that is handed the
place of every model's target bone (the AdeptusMechanicus Noosphere buff: a column of cyan glyphs above the chest
of every model standing in its own network). They are taken off the effect list of units that have a pack model
(`HideDonorEffects` in the plugin's config, on by default): the mesh samplers, the three Waaagh statuses, per donor
what is plainly that faction's own look (AdeptusMechanicus: `NoosphereBuff`), and what the pack names in
`pack.json` `"hideEffects": ["<status or effect name>"]` (a `StatusEffectType` name as the `donor effects:` log
lines print it after `status`, or the effect's own name in quotes there). `"keepEffects"` takes a donor default
back out. Every removal is one `donor effects: ... -> removed (<reason>)` line.

A `hud` block recolours the donor's in-game HUD for the pack's player: `"sprites"` (parts of sprite or atlas
names), `"from": [lo, hi]` (hue band of the donor's colour, degrees; may wrap), `"to"` (the hue it becomes),
`"sat"` and `"val"` (multipliers), `"minSat"` (how saturated a pixel must be to count, default 0.25), and
`"wash": {"to": hue, "sat": s, "val": v, "below": 0.2}` for the grey pixels of the named sprites (the Space Marine
HUD is stone with pale gold trim, the AdeptusMechanicus one steel: there is little colour to shift). Tints on
shared `Generic_*` sprites inside the band are shifted too. The tint shift only touches the game's own pictures:
sprites from the game's atlases (texture names starting `sactx-`), sprites named in the block, the plugin's own,
and plain coloured panels inside the donor's own HUD object. An image another mod puts under the HUD with a picture
of its own keeps its colour (`hud tint left alone: ...` lines, counted in the status line). It cannot tell a mod's
element that uses one of the game's sprites from the game's; `[Test] HudForeign = true` plants three such images
and logs what became of them. A run with `Census=true` lists every sprite of the local
player's HUD (`hud sprite <name> tex <atlas> tint hue .. sat .. at ..; pixels: grey ..%, coloured ..% around hue ..`).
A pack without `cards/faction.png` shows its donor's faction icon in the lobby.

### Lobby faction values

A faction in the lobby is a number. The game keeps sets of factions as bits of a 32-bit number (stock factions 0-5,
the map's destructibles on bit 6), so a mod's faction has to be below 31 and there are few to go round: numbers
written into mods collide (the ModKit hands out 6-9; this plugin used 8-15 until 2026-12-25). So `value` in
`pack.json` is only a wish. At load each pack gets the value it asked for when no other pack has it, else the
highest free one from 30 down to 10. When the lobby builds its faction list the plugin runs after other mods'
hooks, and a value in that list that it did not put there itself is another mod's: a pack holding the same value
moves to a free one before it is offered (`pack <id>: lobby faction value N (...)` lines in `factions.log`). The
value only lives in the lobby; when the battle is set up the slot becomes the donor faction. What cannot be seen:
a mod that adds its faction after this plugin has added its own. `[Test] ForeignFactionValues = 30,29` treats those
values as another mod's, to try it.

### Unit numbers (`units.json`)

Keys a `units` entry or a `stats` rule may carry; a key left out keeps the donor's value, so a pack without the
combat keys behaves as before. Every twin gets one `stats <unit id> from <donor>: ...` line in `factions.log` that
lists each field it changed as `old->new` (skirmish overrides in brackets), its weapons, projectiles and rating
included. `tools/pack_check.py <pack repo>` reports values the plugin would refuse (section 6).

| key | kind | what it changes in the game data |
|---|---|---|
| `squad` | multiplier | member count of each model line that has more than one member |
| `hp` | multiplier | `ModelSimulationData` / `VehicleSimulationData._maxHealth` and `OVERRIDE_KEY_Health` |
| `speed` | multiplier | run, charge and combat speed of models, motion speed of vehicles |
| `damage` | multiplier | everything the twin's weapons deal: `WeaponSharedData.Damage` (`OVERRIDE_KEY_Damage`), `AreaBlastDamage` (`OVERRIDE_KEY_BlastDamage`), `DamagePerSec` (and `DamageDecreasePerSec`, so the fall-off lasts as long), the weapon's projectile (`ProjectileSimulationData` impact and blast damage, `OVERRIDE_KEY_ImpactDamage` / `_BlastDamage`) and through it the projectile's explosion (the game builds that from the projectile's own numbers, see below), adaptive projectile sets and the attached combi (alternate fire) weapon. Not a weapon that only an ability fires (Fragstorm, overcharged plasma): the ability finds it by the game's id, so it stays as it is, and so does a gun it aims with (the Cadian commander's plasma gun: his ordinary shots keep the game's damage too) |
| `cost` | multiplier | purchase price: every resource of `UnitBuildOptionSimulationData._buildCost` and of `OVERRIDE_KEY_ResourceCost` in the build options of the pack's own buildings that make this unit (and the same fields of `ReserveBuildOptionSimulationData`), rounded to whole numbers like the game's; plus requisition upkeep (`UnitSimulationData._requisitionUpkeep`, override dropped as before) |
| `time` | multiplier | build time: `UnitBuildOptionSimulationData._buildTime` and `OVERRIDE_KEY_Duration` (same in `ReserveBuildOptionSimulationData`), and `UnitRestorationOptionSimulationData.RestorationTime` (bringing a fallen unit back) |
| `spacing` | multiplier | only for a unit that is a vehicle with models beside it (the Skitarii Marshal; the Tau Commander uses it): how much room he gets. The models appear that many times farther from his middle (the donor's ring is 1.2 m, right for a man and inside a battlesuit; 2.2 makes it 2.7 m), and when the squad stands, his own or one joined with him, a model nearer than 0.76 m times this (1.7 m) is given a place at 0.95 m times this (2.1 m). On the move the squad keeps the donor's spacing (`plugin/Escort.cs`). Test: `tools/escort_test.sh` |
| `armor` | points added | `UnitSimulationData._armor` and `OVERRIDE_KEY_Armor`, kept within 0-10; -10 to 10 |
| `invuln` | set, 0-1 | `UnitSimulationData._invulnerabilitySave` and `OVERRIDE_KEY_InvulnerabilitySave` |
| `ap` | points added | `ArmorPenetration` (`OVERRIDE_KEY_ArmorPenetration`) of every weapon, projectile and explosion of the twin, never below 0; -10 to 10 |
| `melee` | true / false | `UnitSimulationData.IsMeleeSpecialist` |
| `tag` | name | `CombatSimulationData.Tag`, the damage model class: `LightInfantry`, `Infantry`, `HeavyInfantry`, `LightVehicle`, `Vehicle`, `HeavyVehicle`, `Monster`, `Hero`, `Structure` |
| `stealth` | true / false / `[invisible, concealed]` | Stealth given to a squad or taken away, commanders included: both ranges in the combat data (true = 40 and 15 m; a unit that is hidden takes 30 % less damage, as the game's own) and the "Stealth" entry in the unit panel. `false` on the Space Marines' Phobos captain also removes the upgrade that hides the squad he joins |
| `style` | `"melee"` / `"ranged"` | what the squad does when it appears, before anybody switches it (`UnitSimulationData.DefaultStyle`). A donor that may not be switched may then be, if it has guns and melee weapons; with only one of the two it stays with that, whatever stands here |
| `silent` | true / list | weapons that never fire, because the model does not carry them: donor weapon ids (`wpn_...`, prefixes count), or true = every gun the squad comes with. Guns it buys later and the weapons of its abilities go on. A squad with `"style": "melee"` and no gun left cannot be switched to shooting |
| `concealed` | metres, 0 = none | `CombatSimulationData.ConcealedRange` (`InvisibleRange` stays the donor's and is logged beside it) |
| `population` | set, whole number | how much of the population cap the unit takes: `PopulationCostSimulationData._amount` and `OVERRIDE_KEY_PopulationCost`. A unit without that entry (the stock commanders take none) gets one |
| `upkeep` | set, per minute | what the unit costs while it lives: requisition, or `[requisition, power]` (`UnitSimulationData._requisitionUpkeep`, `_powerUpkeep` and their overrides). With it `cost` no longer scales the upkeep |
| `limit` | `1` | one at a time: while one lives or is being built, a second one cannot be bought. Every build option of the unit gets the game's own condition `IsLimitedUnitSpawnable` (the Necron headquarters uses it). Per unit id, so not for a unit whose upgrades turn it into another unit |
| `sweep` | `{"radius": m, "damage": n, "every": s, "ap": n, "buildings": times, "heavy": times}` | a giant's blows (`plugin/Giants.cs`): while a melee weapon of the unit has somebody in reach, every `every` seconds each enemy fighter within `radius` takes `damage`; a building takes it `buildings` times, heavy infantry, vehicles, monsters and heroes `heavy` times (both 1 when left out). The donor's own blow comes on top |
| `fall` | `{"radius": m, "seconds": s, "damage": n, "ap": n}` | where the unit dies, the ground hurts every fighter in the radius, friends too: `damage` a second for `seconds` |
| `aoc` | multiplier, 0 = none | Armour of Contempt: `ModelSimulationData` / `VehicleSimulationData._armourOfContempt` with `OVERRIDE_KEY_ArmourOfContempt`, and `CombatSimulationData.ArmorOfContemptMultiplierPerModelKill`; 0 also clears `GainArmorOfContemptPerKill` |
| `transport` | `{"squads": N}` | the unit carries N squads of its player: right click on it with infantry selected = they board, a button "Unload" lets them out ([docs/transports-plan.md](transports-plan.md)). Passengers take no place in the donor's reserve and do not show in its bar. The room is that of the unit as it is: an upgrade that makes another unit of it without `transport` lets everybody out |
| `boards` | `false` | this unit is never carried: for cavalry, bikes, beasts and commanders who are no man on foot. The game tags most of these as infantry (`HeavyInfantry`), so each needs the entry; vehicles and walkers are refused anyway |
| `own` | object | the pack's own numbers in place of the donor's, see "Numbers of the pack's own" below |
| `icon` | sign, or `{"the donor's": "ours"}` | the sign over the squad (since 0.9.0): `LightMelee`, `HeavyMelee`, `LightRanged`, `HeavyRanged`, `Sniper`, `Psychic`, `ArmorPen`, `EnergyBlast`, `Flame`, `Rocket`, `Shell`, `Throwable`, `Jump` or `Mobility`. The object is for a rule that covers several loadouts; `"*"` in it = every sign it does not name. Looks only |

### Numbers of the pack's own (`own`)

A twin is a copy of what the donor is when the battle is set up. When another mod has changed the donor (a balance mod for the Lion), the twin
is changed too. `own` puts the pack's numbers there first; the multipliers and points of the table above then work on these
(`plugin/Own.cs`). What is not named still comes from the donor, and so do changes by an official patch.

```json
{ "id": "unit_tst_hero", "donor": "unit_spm_primarch_lion", "own": {
    "hp": 17500, "contempt": 250, "speed": 5.5, "turn": 1000,
    "armor": 8, "invuln": 0.2, "vision": 70, "shootRange": 12, "meleeRange": 11, "attackRange": -5,
    "retreatTime": 14, "retreatSpeed": 5.5, "downedAt": 30, "rating": 20,
    "weapons": { "wpn_spm_primarch_melee": { "damage": 2700, "ap": 10, "invulnAp": 0, "minRange": 0, "maxRange": -1, "optimalRange": 14, "cooldown": 0 } },
    "orders": ["abi_com_retreat", "abi_com_general_hero_reinforcement"],
    "abilities": ["abi_spm_primarch_aggroreduction"],
    "slots": ["upg_spm_lion_battlecry", "upg_spm_lion_charge"] } }
```

- Values are plain, in the game's units, and are the ones that count in a skirmish: an override of the game's is set to the same. `hp`, `contempt`,
  `speed` and `turn` belong to the vehicle when the unit has one (commanders are vehicles; their escort keeps its own), else to every model.
  `weapons` takes `damage`, `blast`, `ap`, `invulnAp`, `minRange`, `maxRange`, `optimalRange`, `cooldown` by the donor's weapon id.
- `orders` (abilities with a button in the command grid), `abilities` (linked to the unit) and `slots` (upgrades that sit in a slot from the start) are
  whole lists in donor ids: what the donor has beyond them goes, what he lacks comes back. What `abilities` gives by `give` comes on top.
- What an ability does is set in `abilities` under the donor's id: `"abi_spm_lion_battlecry": {"cooldown": 45, "duration": 15, "radius": 30, "buff": {...}}`; for charges and
  leaps also `refill` (seconds for one charge) and `hit` (`{"damage": 80, "ap": 10, "radius": 18}`, the circle at the end).
- The price is no part of `own`: a build option in `offers` with `price` and `time` has the pack's own.
- `[Test] DonorDrift=true` changes the Lion first, the way a balance mod does; `[Test] DataDetail=<id prefixes>` writes every value of the entries
  to `debug/data_detail_N.txt`. The copies of a unit whose numbers are all its own are the same with and without the first.

Projectiles and combi weapons are assets shared by every unit that fires them, so a twin whose `damage` is not 1 or
whose `ap` is not 0 gets its own copies (`prj_`, `apj_`, `wpc_<pack>_<unit>_<n>`, weapons `wpn_<pack>_<unit>_<n>` as
before). The link is the object field on the weapon asset (`WeaponSharedData.Projectile`, `AdaptiveProjectile`,
`AttachedCombiWeaponSharedData`); `Register()` (`WeaponSharedData.ModifySimulationData`) writes the simulation's
`ProjectileIdentifier` / `AdaptiveProjectileIdentifier` / `AttachedCombiWeaponSimulationDataIdentifier` from those
fields, and the battle looks the projectile up by that string. The plugin swaps the fields, registers, and reads the
strings back: each weapon's part of the stats line says `projectile <copy> linked` (or `NOT linked`), and
`hive <pack>: ... projectile links read back after registration: N linked, M not linked` counts them. Explosions are
not copied: `ProjectileData.ModifySimulationData` makes a fresh `aoe_<projectile id>` explosion from the projectile's
own (already scaled) numbers whenever a projectile registers, so the copy's line names its `explosion aoe_prj_...`
with the values it got. Config key `StatsNoProjectiles=true` (test) leaves projectiles and combi weapons alone.
With `Census=true`, `census fire: slot <n> (<pack>) fired projectile <id> from weapon <id> (the twin's own copy | a
donor projectile)` is logged the first time a pack slot fires each projectile id; ability actions that throw a
projectile by id (Ork stikkbombz) still name the donor's projectile and show up as donor projectiles.

Price and build time live in the build options (`UnitBuildOptionData` in a building's `UnitySystemData`), not in the
unit. Every pack building is a copy with its own build options, so the plugin changes those copies (never the donor
building's) after the twin rewrite, when their `Unit` field already names the twin. The `stats` line is written after
that and adds `price <old> -> <new> (override ...)` and `build time <old>-><new>` (with the number of build options when
several buildings make the unit), or says that no pack building makes the unit (commanders). After registration one
`price read back <unit> in <building>: <cost>, build time <s>` line per twin shows what the game's own getters give.
A multiplier that is not a positive number is refused with a note and stays 1.

The skirmish AI weighs a unit by its rating times its current health share (`UnitSimulationData.Rating`, read by
`AiUtils` and `SkirmishUnitStatus`). A twin's rating (`_rating`, `OVERRIDE_KEY_Rating`, and `RatingForSkirmish`
where it is set) is multiplied by **squad ratio x sqrt(hp x damage)**: a squad's fighting value grows with its total
health (squad x hp) times its output (squad x damage), and the square root of that product keeps the rating in step
with the squad: twice the members count double, twice the health alone counts 1.41, and `hp` 2 with `damage` 0.5
leaves it as it was. The combat keys do not enter the rating.

What the combat keys do, from the combat code as read by DoW-study (MIT, `NewbornAI/DoW-study`,
`notes/hidden-bonuses.md`; field names and the enum checked against our own Patch 2 dump, the formulas not
tested in the game by us):

- Armour: a hit does `1 - 0.08 x max(0, armor - AP)` of its damage; armour counts up to 10 (80 % less) and a hit
  never does less than 10 %. AP above the target's armour adds nothing.
- Invulnerable save and armour do not stack: the better of the two applies (damage-per-second weapons take the
  save off as a share, signature weapons and direct hits of area weapons roll it).
- Splash damage has no falloff and every member inside the blast takes all of it. `squad` 2 with `hp` 0.5 is as
  tough as the donor against single shots but half as tough against flamers, grenades and artillery.
- Melee specialists take 0.7 x melee damage.
- Shots at a concealed unit hit with accuracy 0.7 (`StealthUnitsVisualHitAccuracyModifier`), and the unit gets the
  `buff_stealth_incoming_damage_multiplier`.
- `tag` picks the entry of each attacking weapon's `DamageEfficiencies` list (a multiplier per target class), so it
  changes what kills the unit without touching its health. In our dump the game first sets the class from
  `UnitSimulationData.DetermineDamageModelTag` (Monster for one tag, Vehicle with vehicles, else Infantry) and then
  `CombatSystem.RegisterCombatData` overwrites it with `CombatSimulationData.Tag`.
- Stealth ranges reach the damage model as stats only when it has visibility stats (`DamageModel.HasVisibilityStats`).
- Armour of Contempt is an absorb shield charged by kills (Space Marine rules); packs on the Space Marine donor
  carry it unless `aoc` is 0.

With `Census=true` the first puppet of each twin that has combat keys adds a `combat <unit id> (<model>) entity
<n>: tag ... size ... armor ... melee ... invuln ... aoc ... visibility stats ... concealed ... invisible ... max hp
...; unit data: ...; want ...` line: what the live damage model and the registered unit data hold, next to what
the plugin wrote.

Example (a made-up pack `tst` on Ork rules):

```json
{
  "units": [
    { "id": "unit_tst_warboss", "donor": "unit_ork_warboss", "hp": 1.3, "armor": 2, "invuln": 0.3, "tag": "Monster" }
  ],
  "stats": {
    "unit_ork_boyz": { "squad": 1.5, "hp": 0.7, "damage": 0.8, "armor": -1, "melee": true, "tag": "LightInfantry" },
    "unit_ork_kommando": { "concealed": 25, "ap": 1 }
  }
}
```

### Units of a faction that is not the donor (`units.json`)

The game holds units no faction can field in a skirmish: Cadians, Sentinels and the Rogal Dorn of the campaign. A pack can use them with
their models, weapons, animations and voices, and no file of its own (`plugin/Native.cs`; Imperial Guard, `dow4-guard`):

| Key | What it does |
|---|---|
| `use` | donor model or vehicle id -> `{ "model": <stock id>, ...stats }`. A scaled copy of that stock model takes the donor's place in every unit and in every upgrade that swaps a model. `silent` works here too, also on a model of the donor itself: a second Legatine who only strikes harder |
| `useUpgrades` | donor upgrade id -> stock upgrade id that stands in for it (keeps the donor's slot and price rule) |
| `icons` | donor upgrade id -> stock upgrade whose icons it shows, or a picture of the game by its key (`UpgradeIconsAtlas$$Icon_upg_imp_sentinel_multilaser`) |
| `looks` | donor unit id prefix -> stock unit whose card, icon, voice name and `Attach_*` tags it takes |
| `drop` | donor unit id prefix, or an extra unit's id -> upgrade ids it does not offer; `"*"` = all; `"loadout"` = also the button of the weapon it comes with, for a unit that does not use it |
| `extra` | new unit id -> `{ "donor": <any stock unit>, "card": ..., "cardFrom": ..., ...stats }`: a unit beyond the donor's roster. Its picture: `card` = a pack model's, `cardFrom` = a stock unit's (the game's own Cadian commander has none and shows a white box). `equipment` = an id of your own (`upg_<pack>_...`) for the weapon shown in its panel: names.json gives it `<id>_name` and `<id>_description`, icons.json a wide picture under that id; without it the panel names the donor's weapon. `bought` = `{ <donor upgrade id>: <an id of your own, upg_<pack>_...> }` for weapons a man of the squad can buy, when the pack also fields the donor's squad with other numbers or another figure: the extra unit then buys a copy, names.json needs its `_name` and `_description`, and `mapping.json` draws the man by the copy's id without `upg_` (`csm_raptor_hmrplasma`; the squad itself by `csm_raptor`, its leader by `csm_raptor_1`) |
| `offers` | `{ "at": <donor building prefix>, "like": <donor unit it makes>, "unit": <extra or donor unit>, "price": [requisition, power], "time": s }`. Also for a hero no building of the donor makes (`"primarch"` in `pack.json`): `at` the headquarters, `like` one of the commanders; he then has this price in place of a multiple of theirs. `"needs"`: the donor id of a building the slot must own, finished and at exactly that stage (`bdg_spm_production3_s2` = the third production building, upgraded). Until then the button is grey and its text says `Requires an upgraded <building>`. `"marks": true`: whoever may join the `like` unit may join this one too, and it can bleed like that one (the game's flamer squad lacks the marks for both). `"rating"`: how much a unit is worth to an enemy computer player, for one the game gave 0 (the Space Marines' main squad has 8; the number stands as written, `stats` do not scale it). The price stands as written only when the unit has no `cost` in `stats`, which would multiply it: give its running cost as `upkeep` |
| `altars` | new building id -> `{ "donor": <donor building>, "needs": <donor building>, "price": [requisition, power], "time": s, "unit": <extra unit>, "full": worth, "bell": s }`: a building beyond the donor's that takes squads and brings one unit for them (`plugin/Altars.cs`). It has the donor building's health, size and delivery, and sells nothing. The player sends infantry in by right click; each squad is gone for good and adds its price (1 power = 5 requisition, less for men lost; a commander who leads it stays outside and does not count). At `full` a bell tolls for `bell` seconds, then the unit comes and the building is used up. If it falls before, all is lost. One at a time, none while the unit lives. A computer player builds one from Hard up (`plugin/AltarAi.cs`): it saves for it when its army is as large as the phase asks for, then sends in the squads it has beyond that. Everyone sees it, with a message and a mark on the map. Its model goes into `mapping.json` under the new id. No released pack has one yet |

Ids are the game's identifiers, without `md_` or `vehicle_` for models (`imp_guardsman_lasgun`). In `voices.json` the voice `"game"` lets a unit
speak its own stock lines. A puppet drawn over with a pack model is named `<pack>_x_<donor model id>` in `mapping.json` when an upgrade
swapped it in. The skirmish AI plans in the donor's roster and never buys an `offers` unit, but for a `"primarch"`: computer
players from Medium up save for him and buy him (`plugin/Primarch.cs`), Easy and Very Easy do not get him.

### Squad leaders, research and another faction's upgrades (`units.json`)

```json
"leaders": { "unit_ork_choppaboy": { "figure": "bloodreaper", "hp": 1.2 }, "unit_ork_shootaboy": { "figure": "iridescent" } },
"dropResearch": ["res_ork_boost_waaagh_1"],
"ownUpgrades": ["upg_spm_phoboscptuniq_stealth"]
```

- **`leaders`** gives a squad's leader a figure of his own (`plugin/Leaders.cs`). The game has one leader upgrade for several squads, which
  puts the same model into each: the Nob of Shoota Boyz and Choppa Boyz. Key: the start of the donor unit's id, the longest counts. The squad
  is offered a copy `upg_<pack>_<figure>` of that upgrade, same price and conditions, which adds the model `md_<pack>_<figure>`. It needs a key
  `<pack>_<figure>` in `mapping.json`, `_name` and `_description` in `names.json`, and its picture in `icons.json` goes by that id. `hp`,
  `damage`, `speed`, `ap`, `aoc`, `tag` and `silent` work on the figure; without `speed` it walks as fast as its squad. Squads that get another
  ability from the leader upgrade (`"by"` in `abilities`) keep it. Only for upgrades that ADD a model: a sergeant who stands in the squad from
  the start is a model of the squad and has his own mapping key anyway.
- **`dropResearch`**: donor research ids no building of the pack offers, to a person or to the computer player. The log warns when no
  building had it or when another research waits for it.
- **`ownUpgrades`**: the game puts some upgrades of one faction on units of another (the Mechanicus' assassins carry the Space Marines'
  Stealth). Listed here, the pack gets a copy `upg_<pack>_...` and can name it in `names.json`; its picture goes by the game's id. Needed for
  the name of Stealth on packs with an Ork or Mechanicus donor.

`tools/pack_check.py` checks all three and the keys above. One match with everything in use: `tools/additions_test.sh <out dir>`, on trial
copies of three packs that `tools/trial_packs.py` makes.

### Abilities of a pack's own (`units.json` `abilities`)

A pack may change the numbers of its copies of the donor's abilities, put a stock ability of any faction in the place of
one, and give units abilities they do not have. Without the table nothing changes. Keys, an example, the stock abilities to
choose from and what has been seen working: [docs/abilities-plan.md](abilities-plan.md). Every rule gets an
`abilities <pack>: ...` line in `factions.log`. `[Test] AbilityLog = true` logs which unit used which ability, and
every unit whose share of incoming damage changes (`damage taken: ... x1.15`);
`tools/ability_match.sh` plays one match for it. All fifteen packs use the table.

### Price of an upgrade (`units.json` `upgrades`)

`cost` and `time` are multipliers on the donor upgrade's price and duration; the key is a prefix of the donor's upgrade
id, the longest one that fits counts:

```json
"upgrades": {
  "upg_ork_deffdread_melee": { "cost": 2.0, "time": 1.5 }
}
```

An upgrade may turn the unit into another one (that one is the pack's own twin, with its `stats`, name and model). A unit
that only exists through an upgrade has no build option, so its price is set here. To see it happen in a test, add
`BuyUpgrade=<unit id>:<upgrade id>:<unit id it becomes>` (section `Test`) to a showcase: the unit buys it the way a player
does, and the log says the price, the unit it became and that unit's health.

### A resource of its own (`pack.json` `resource`)

A pack plays on its donor's faction resource: Waaagh on an Ork donor (the meter of seven letters, 0 to 70),
command points on SpaceMarine and AdeptusMechanicus donors (a counter spent on stratagems as it fills; there is no
meter, and the AdeptusMechanicus Noosphere level is not a resource and stays what the buildings make it). A new
resource type is not possible (the simulation stalls), so the slot is the donor's; the name and the way it is earned
can be the pack's:

```json
"resource": {
  "name": "Soul Essence",
  "blurb": "One sentence of the pack's own for the tooltip.",
  "donorIncome": false,
  "income": {
    "kill":  { "model": 0.25, "vehicle": 1.5, "structure": 0.5, "manable": 0.25, "hero": 4.0 },
    "loss":  { "model": 0.0 },
    "time":  { "perMinute": 0.0, "perStructure": { "listeningpost": 0.0 } },
    "damage": { "per1000": 0.0 },
    "capture": 0.0
  }
}
```

- Every number is an amount of the donor's resource. Command points are counted before the game's own skirmish
  bonus (+60 %), which it applies to the pack's income too; on an Ork donor the scenario's Waaagh income setting
  scales the pack's income as it scales an Ork's.
- `donorIncome: false` switches the donor's own income off for the pack's slots only (damage dealt, reinforcing,
  veterancy, captured and held points, kills, construction, production, upgrades: every reward its resource broker
  pays); `true` (the default) keeps it and adds the rule. What the donor's *data* grants stays either way (an Ork
  banner's twin still raises the meter when built).
- `kill` / `loss`: per enemy the pack's units kill / per own entity lost, by kind (`manable` = a garrisonable
  building, `hero` = a downed hero). `time.perStructure`: per minute for every living building whose id, after
  `bdg_<pack>_`, starts with the stem. `damage.per1000`: per 1000 damage as the donor's own broker counts it.
  `capture`: per power node or requisition point taken.
- `name` (and `blurb`) answer the meter's tooltip and replace the donor's word in borrowed texts for the pack's
  player. The Ork meter's word itself is made of sprites: a pack that wants its own word puts pictures named after
  them in its `hud/` folder (`packs/<id>/hud/<sprite name>.png`, which works for any HUD sprite, frames included).
- `tools/pack_check.py <pack repo>` checks the block (section 7). With `Census=true` the log has one line a minute
  per pack slot (`resource <id> slot N: <name>, meter ..., +x kills (n), ...`) and one per stock slot of those
  factions; `tools/match_summary.py` puts them side by side. `[Test] Resources=false` runs a match without the
  feature.

How each donor earns its resource in the game's code, which of it can be switched off per slot, the text keys and
sprite names, and first tables for the packs: [docs/resources.md](resources.md). Not yet run in the game.

### Your own models over a pack's

`packs/<id>/models/override/<model>.tyrm` stands in for the pack's model of that name: a better model you converted
yourself from a game you own. An optional `<model>.json` beside it holds the `mapping.json` fields that differ
(`fit`, `height`, `yaw`, `lift`, `moveSpeed`, `leftHanded`, `rightHanded`, clip lists; the two hands and `muzzle` are never taken over from the pack's model); `packs/<id>/cards/override/<model>.png` replaces its
picture. If the file is broken or has none of the idle or move clips it names, the pack's own model is used.
`tools/pack_override.py <pack repo> <model> <your.glb>` makes the files. They are never part of a release. When the pack's own folder has no `override`
folder of that kind, the one in `DoW4Factions/packs/<id>/` is used, so that files from before 0.8.0 stay in use (not for the Tyranids, whose whole art is such a folder).
A GLB material's normal, metallic-roughness and occlusion pictures are used too (`--maxmap 0` leaves them out).

### The name in the Army Painter

The Army Painter lists a model under its file name (`hive_tyrant` = "Hive Tyrant"). `"title"` on the model in `mapping.json` gives another
one (since 0.7.0), for a model whose unit has been renamed.

### Feet that keep up

`moveSpeed` in `mapping.json` is the ground speed (m/s, at the model's size in the game) at which the `move` clip's feet do
not slide; the clip is played faster or slower to match the unit, from 0.45 up to `maxRate` times (2.2 when not given). Give it for
every model with a `move` clip: without it 3 m/s is taken, and as most run clips are made for 4 to 12, the legs race.
`tools/leg_speed.py <pack repo>` measures it from the built models (`--override` for your own ones), `tools/pack_check.py` (2f) names the
models that lack it; a model that floats gets its unit's run speed. More: [docs/leg-speed.md](leg-speed.md). `run` names
clips for a fast unit and `runSpeed` their ground speed. A clip loops when its name contains idle, move, run or walk. When no
clip can keep up, lower the unit's `speed` in `units.json`.

### Pictures

`cards/<model>.png` is the unit's card. `cards/cut/<model>.png`, the same creature without a background, is shown in the
panel of the selected unit, where the game would film the donor's own portrait; without it the card is used.
`cards/lobby/<model>.png` is a commander's head and shoulders for the commander boxes of the lobby, which show only the middle of a
picture: 57 % of its width and height in the closed box and the collapsed row, 43 % in the opened list. Without it the card is
used, and a card of the player's own (`cards/override/<model>.png`) wins unless `cards/override/lobby/<model>.png` exists too.
`tools/pack_cards.sh` makes all three; `HEADS=1 tools/pack_cards.sh <pack repo>` only the lobby pictures. It finds the head by the
skeleton's head bone; `tools/lobby_heads.json` holds the angle, size and place for the models where that is not enough.

### Icons

Upgrades, research, stratagems and abilities show the donor's picture until `icons.json` names another:
`"icons": { "<donor id or donor picture>": "<name>" }` shows `icons/<name>.png`. An id (`upg_ork_boy_nob`) changes that one
thing; a picture (`Icon_upg_ork_moremodels1`) changes everything that shares it, neutral points included. Abilities go by id, the pack's
own ones too (`abi_tyr_leaping_assault`), and the upgrade that brings one gets the same picture under its own id. `"keep"` lists donor
pictures that stay on purpose, with the reason. Size: 200 x 200, or 400 x 200 where the donor's name ends in `_wide`.
Buildings show their card. One without a model of its own, such as a cover wall that stays the donor's, takes a picture for the build menu by
its construction option's id (`con_ork_cover_s1`; style `card` of `draw_icons.py` gives it the ground of the cards).

- `tools/icon_check.py <icons.json> <pack repo>... [--list] [--census <imagekeys.tsv>]` lists what is still the donor's, without the
  game; `--census` compares that with what a match really showed (a run with `Census=true`). Its first
  argument comes from `tools/icon_dump.py`, which reads the game's own files.
- `tools/icons/draw_icons.py <pack repo> [name ...]` draws the pictures from `"palette"` and `"draw"` in the same file:
  small sculpts (`tools/icons/scene.py`, needs Blender) and flat signs. General subjects are drawn once and take each pack's colours:
  the research signs, and the ability signs `abi_...` (style `ability`; the rim is the palette's `"rim"`, else that of `"sculpt"`).
- `tools/icons/sheet.py <folder> <out.png> [name ...]` puts them on one page, large and at the size of the HUD.
- With `Census=true` the log names every icon shown and its size on screen (`card shown (icon) ...`).

What is done and what is open: [docs/icons-plan.md](icons-plan.md).

### Close combat

The game's Combat Director decides who strikes when, and pairs fighters for kills, knockdowns and clashes. `[General] SyncMoves`
(on) shows these paired moves on every pack model with a humanoid skeleton. For the others `[Models] MeleeStrikes` (on) plays one
of the model's `melee` clips for each strike, stretched to the time the game gives it. After adding a model run
`tools/sync_check.py`, and `tools/hand_check.py`: a figure with its blade in the left hand needs `"leftHanded": true`, or it may cut with its pistol; `tools/blade_check.py <pack>` says whether one with the blade in the right hand needs `"rightHanded": true`; how it all works is in [docs/sync-kills.md](sync-kills.md).

If you own Warhammer 40,000: Battlesector, the Tau, Sisters, Daemon and Chaos repositories each have a
`better_models.py` that does this for every model with a match in that game (16, 17, 6 and 1; the list is
`tools/battlesector.json`). If you own Warhammer 40,000: Space Marine 2, 8 Chaos and 1 Daemon models come from
that instead (`tools/sm2.json`; it also needs that game's free Mod Tools from Steam and the .NET 8 SDK):

```bash
python ../dow4-tau/better_models.py            # find both games through Steam, ask, convert, install
python ../dow4-tau/better_models.py --check    # only say what is there
python ../dow4-tau/better_models.py --remove   # back to the pack's own models
```

The work is in `tools/better_models.py <pack repo>`. The pack's own models stay the default, overrides you made yourself are
left alone, and the Python packages it needs go into a folder of their own. Tau, Sisters and Daemons of Khorne are DLC
there: the files are installed either way, so the script asks whether you own them. Nothing of that game is in this
repository or in a release, and what the script makes must not be passed on. That game's licence (`End Users
Agreement.pdf` in its folder, section 3.4) does not allow copying or reusing its content: read it and decide for
yourself. `tools/pack_battlesector.py` only converts, and `tools/battlesector2glb.py list|show|convert` handles single units.

Space Marine 2 models are read with the converter and the clip reader from Saber's own Mod Tools, which stay in their
folder: nothing of them or of the game is in this repository, and its licence does not allow taking the contents out
either. `tools/sm2.py index|find|show|clips|export` handles single models, `tools/pack_sm2.py` a pack's. What a row of
`tools/sm2.json` can say:

- **Parts:** characters there are kits; `show` picks the parts, `tris` the shipped detail level.
- **Weapons:** separate models, put on a bone of the hand (`weapons`). A dying model keeps its weapon in the hand.
- **Paint:** `tint` colours the armour that game paints by mask, `swap` a hue that is in the picture itself.
- **Clips of a relative:** `borrow` (the Trygon has no crawl there and takes the Ravener's).
- **Rippers:** they have no skeleton there, only a picture with the place of every vertex in every frame.
  `tools/sm2_swarm.py` finds bones that move the same way and builds a swarm.

Limits that keep it cheap: 120 bones a model (the end bones that carry least go into their parents), and pictures no larger
than a model of 1,400 pixels height needs.

The Eldar repository has the same script for Dawn of War III: 13 of its 23 unit models (`tools/dow3.json`), taken from your
own installed copy, Windows or Linux build. [Comparison shots](https://github.com/narfman0/dow4-eldar#better-models-if-you-own-dawn-of-war-iii). `tools/pack_dow3.py` only converts, `tools/dow3_glb.py list|show|convert`
handles single units, `tools/dow3_files.py` reads that game's files. The same rules hold: nothing of that game is here, its
[licence](https://store.steampowered.com/eula/285190_eula_1) (6(e)) does not allow copying, modifying or derivative works,
so using it is your decision, and the results are for your machine only.

[Tyranids: how their art is made](https://github.com/narfman0/dow4-tyranids#making-the-art-again).

## Build

```bash
tools/build.sh          # needs a .NET 9 SDK and the game's BepInEx core/interop DLLs in ../dow4-mods/ref
```

## Art

Each faction repository has its own install instructions and credits. The shared build tools write to each pack’s `out/` folder from its own sources; `tools/package_pack.py` makes the pack ZIPs from there
(`RELEASE_ZIP="<zip> <zip> ..."` with `tools/box_away.sh` tries them in the game, unpacked in that order).

```bash
DRY=1 tools/pack_all.sh     # check that every model job finds its source files; builds nothing
tools/pack_all.sh           # models, contact sheets, voices and unit pictures for every sibling pack repo (hours)
```

Per pack the same steps are `tools/pack_convert.sh <pack repo> [model ...]` (models, from `pack/sources.json`),
`tools/pack_sheet.sh <pack repo>` (contact sheets `out/sheet-units.png` and `out/sheet-buildings.png` of what was
converted), `tools/pack_audio.py <pack repo>` (voices, from `pack/voices.json`; needs `ffmpeg` and `vgmstream-cli`, which
`tools/vgmstream_setup.sh` builds; speech files made without the FileBurnInfo chunk, which vgmstream refuses, are
handled, and a failure says what kind of file it was)
and `tools/pack_cards.sh <pack repo>` (unit pictures from the converted models, and a lobby icon from the first
commander's picture unless you supplied `out/cards/faction.png`). `tools/draft_art.py` drafts a pack's
`mapping.json` from a survey of your source files. The tables in the pack repos are drafts made from file and clip
names: look at every converted model and adjust.

`tools/glb_black.py <pack repo>` reads the converted models and lists, per model and material, how much of the
surface the model shows is black (a bake that wrote nothing there); `tools/pack_rebake.sh <pack repo>...` converts
again only the models it lists, then their runtime models, the sheets and their cards (`DRY=1` only lists;
`ALSO="name name"` adds models). The sheets are also written as pages of three model rows
(`out/sheet-units-01.png`, ...). A model entry of `sources.json` may name its own `"teamcolour"` file in place of
the pack's.

`tools/head_check.py <out dir> [pack repo[:model,model]] ...` draws the head of every finished unit model close up, 25 to a
page, and measures whether it comes off in a clip. Look at the pages: result of the last check in
[docs/heads-check.md](heads-check.md).

The model step is incremental: a model converts again only when its source file is newer than the result, its
job (source, team colour, options, name lists) changed, or the converter itself changed (`CONVERTER_VERSION` in
`tools/ua_convert.py`; `TYRM_VERSION` in `tools/glb2tyrm.py` does the same for the runtime files). `FORCE=1`
converts everything, and `ADOPT=1` once takes over models converted before this was tracked. `DRY=1` builds
nothing and writes its lists to `out/dry-<step>.log`.

### Attacks and guns

Infantry tells the plugin through its animation layer when it shoots or strikes. Commanders, vehicles and buildings
have no such layer: for them `plugin/Combat.cs` reads the simulation at the end of every tick (is a weapon of this
entity attacking, and whom), and they play their `fire` and `melee` clips from that. `AttackAnimations = false` in the
config turns it off.

`"aim"` in a model's mapping lists its turning parts:
`[{"yaw": "<joint>", "pitch": ["<joint>", ...], "arc": 60, "front": 180}]`. The `yaw` joint turns to the target about the
model's upright axis and the `pitch` joints under it tilt. `arc` is how far it may turn to each side (left out = all the
way round; a target outside the arc leaves the gun at its front), `left` / `right` another limit on that side, so that a side gun
does not swing into its own hull, `down` how far the `pitch` joints may tilt down (30 when left out), so that a long barrel stays out of its own
deck (these three since 0.9.1; 0.9.0 ignores them), `front` where the gun looks in its zero pose, for one
modelled backwards. The zero pose is the start of the first `fire` clip, else of the first `idle` clip, else the bind
pose. A model without a `fire` clip gets a short recoil with every attack. `tools/aim_check.py <pack repo>` poses the
built models and says which guns do not look ahead there; with `Census=true` the log has one `aim check` line per model
with the angle between gun and target.

`"stages"` in a building's mapping makes its model show what it does: `{"build": clip, "fill": clip, "full": clip, "fall": clip}` = shown by how far construction is, by how full an
altar's meter is, while its bell tolls, and where it is destroyed. `"front": "camera"` turns a building with a face by quarters to the player's camera, `"corner"` the corner between its front and its right side, `"camera-round"` a round one exactly; places in `effects.json` then count from that front. Such a building keeps none
of the everyday effects of the donor building under it. `fill` lays only the joints over the rest that it moves or makes larger. `"cast": {ability id: clip}` gives a unit a clip for an ability, `"quiet": true` keeps the donor's wreck from
blowing up under a creature's body (`plugin/Stages.cs`).
`"door": clip` opens a building for what it has made and shuts it again. `"work": clip` = a loop while it makes a unit, `"make": clip` = shown by how far that unit is,
`"study": clip` = a loop while it is upgraded or researches, `"pace": [4, 0.4]` = the speed of its idle clip meanwhile (making, studying). Sparks, steam and light
for the same moments: `"work"` in `effects.json`. All of it: [docs/building-doors.md](building-doors.md).
`"drop"` on a drop pod's model, with the key `"deploy_spm_droppod*"` beside `"bdg_<id>_droppod*"`: it comes down from the sky as the pack's own (plugin after 0.9.1); same page, "Drop pods".

`"oneEach": ["chaos_marine_star", "chaos_marine_maw"]` in the lines of a model makes the men of a squad differ (plugin after 0.9.1): one man of every squad wears each of the models named, the others the
model itself. Those models have entries of their own under `"models"`, with clips and height, and no donor unit. Who wears what stays with the man, also when he was out of view. Only drawn, the simulation knows nothing of it.

`"jump"` in the mapping of a model over jump troops names its clips for a jump (since 0.9.0): four (off the ground, up, down, landing), for example `["fly_launch", "fly_climb", "fly_descend", "fly_land"]`,
or one for all of it. The model rises with the donor's jump in any case; without the key it keeps its pose up there. It can also stand in the `mapping` block of `sources.json` (`plugin/Jumps.cs`).

`"burst": [shots, seconds between them]` on a line of `"shots"` in `effects.json` draws so many shots for each one the game's gun fires (since 0.9.0), for a model whose gun fires faster than the donor's. What hits, and when,
stays the game's (`plugin/Shots.cs`; example: the Retributors in dow4-sisters).

`"muzzle"` in a model's mapping says where its barrels end: `{"<bone of the game's vehicle>": ["<joint>", x, y, z]}`. Muzzle flash, shell and beam of that gun
start there instead of at the hidden vehicle's gun. `tools/muzzles.py --write` fills it in from `tools/muzzles.json` ([docs/muzzles.md](muzzles.md)).

### Colour schemes

A pack army is drawn in its race's own colours, never in the paint of the faction it borrows its rules from. The first
scheme of `pack/schemes.json` is the look the models were made in and the default; the others (eight per race, nine for
the Tyranids) come from the source's team colour files.

**In the Army Painter** every pack whose models are installed (see Art) is a faction of its own, with its schemes as presets and its own models on the stage.
"Create basic user scheme" copies a preset; its three colours (primary, secondary, tertiary) can then be changed and
saved, and the check mark makes a scheme the army's. Advanced schemes, decals, patterns and sharing codes are for the
game's own factions only. The choice is kept in this plugin's config, not in the game's profile: the faction numbers of
packs mean nothing without the plugin (`plugin/Painter.cs`, `Preview.cs`; `ArmyPainter = false` under `[General]` turns
it off). Models under `models/override/` have no `.paint` file and keep their own colours.

**In the config file** `BepInEx/config/narfman0.dow4.factions.cfg`, which lists the names after the first start with the
plugin, the same choice can be written by hand:

```ini
[Colours]
tau = Vior'la
eld = Biel-Tan, Saim-Hann
```

The second name is for other players of that faction in the same battle. A scheme of your own is written as
`name #primary #secondary #trim`. A change in the file counts from the next start of the game.

`tools/pack_paint.py <pack repo> [model ...]` (last step of `pack_convert.sh` for a pack with a `pack/paint.json`;
`PAINT=0` skips it) writes `schemes.json` and one `<model>.paint` beside every `.tyrm`, half a megabyte on average: the
share each of the three colours has in every point of the model's colour picture. A converted model's shares are measured
by converting it twice more with other team colours; for a remade building `paint.json` says which of its Blender
materials stand for which colour. The plugin (`plugin/Paint.cs`, `Recolour.cs`) mixes the picture of another scheme when
the model is first drawn, 10 to 80 ms each, and leaves the default untouched. `tools/paint_check.py <pack repo> [model ...]`
runs that code without the game against the Python version. What the source never gave a team colour (most daemon
flesh, a few buildings) looks the same in every scheme.

For other packs, the two extra conversions have to follow the original model conversion. A model with an `out/glb/<model>.job` beside it came
through `pack/art.tsv` (`pack_convert.sh`). Models from the retired converter lack that file even if a generated `art.tsv` names them.
The tool then checks that the shares give the model's
own picture back and reports the model as `FAILED`, with the reason, when more than 8 % of its painted surface does not fit.
The shares then take the light and shade the finished model has. `tools/surface_glb.py --keep` writes the factor it put on the colour
of every point (`times.npy`), and that factor is used, not the change in brightness: the step also lays a little grey over dark places,
and counted as army colour it made grey armour teal on models converted in a dark red. For a grey or black army colour the factor is
held at 1.1, or dark armour would come out too bright in every lighter scheme.

`pack_paint.py <pack repo> --compare <folder>` makes every `.paint` afresh into that folder, leaves the pack alone and says
which of the pack's files differ and by how much. Models built outside `pack_convert.sh` (print kits, sculpts) are listed
as `FAILED` there: this tool cannot measure them.

The plugin adds the difference between two sets of colours: those of the chosen scheme and those the model was converted in. The second set is the
pack's first scheme, unless the model's entry in `mapping.json` names another: `"paintedIn": [124, 112, 40, 73, 133, 87, 115, 99, 71]`
(primary, secondary, trim). The daemons of the four Chaos legion packs need it, they are converted in their god's colours (`"teamcolour"` of the model
in `sources.json`). In the first scheme they keep those, in every other one they wear the army's. `pack_paint.py` compares the entry
with the colour file: a wrong one is an error, and it says what to write when one is missing. A plugin before 0.7.0 ignores the entry.

### Surface maps

A converted model has a colour picture and nothing else. `tools/pack_surface.py <pack repo> [model ...]` (the last
step of `pack_convert.sh`; `SURFACE=0` skips it) gives it what the game's own units have, and writes
`out/surface/<model>.glb`, from which the runtime model, the sheets and the cards are then made:

- one picture set for the whole model, every face with its own place in it, 1024 to 4096 points a side;
- a normal map: hard edges rounded, painted rivets, seams and folds turned into shallow relief;
- metal, smoothness and glow, from the source's own shine and glow maps (`.rsh` files) where it has them, else read
  from the colours (gold trim, bare grey);
- occlusion, traced in Blender, and the colours lifted out of near-black (black armour stays black armour);
- holes where the old picture is transparent (feathers, torn cloth), cut by the game's shader.

Skeleton, weights and clips are copied untouched. In the game such a model is drawn with a copy of the game's own
unit shader `DoW/Models`, buildings too. What that shader reads: `_BaseColorMap` (transparency cuts holes with the
keyword `_ALPHATEST_ON`), `_NormalMap` as (1, y, y, x), `_MaskMap` with R metal, G occlusion, B glow (in the colour
picture's colour), A smoothness. The game's own units sit at a brightness of 55 to 140 of 255, middle 70 to 100.

`"surface"` in `sources.json`, for the pack or in a model's entry, sets the options of `tools/surface_glb.py`:
`{"organic": true}` for flesh (grey is not metal), `"lift"`, `"relief"`, `"edges"`, `"glow"` (strengths, 1 = normal), `"solid"`
(no holes), `"trim"` (0.5 = leave out triangles that are more than half see-through: a skirt round a small part, as on the
Broodlord's horn, is drawn black otherwise), `"lighten"` (`"head:1.9:18"` = every point held by a joint with "head" in its name times
1.9 plus 18 of 255, in every colour scheme: for a part the game camera does not make out, as the Tyranid Warrior's head under its
hood; `tools/turn_shots.sh` photographs a unit from there), `"size"`, or `false` to leave the model as converted. A row of
`tools/battlesector.json` or `tools/dow2.json` takes `"lighten"` too (`tools/lighten_glb.py`).
A build line ending in `LOOK:` names what is worth a look.
Needs numpy, Pillow (11.2 or newer for the packed pictures, else they stay PNG) and Blender, no graphics card;
a pack takes three to five minutes on 24 threads. Delete `out/surface/` and run `tools/pack_models.py` to go back.

**Blender on a second machine.** The art tools start Blender through `tools/blender_away.py`. Put the ssh name of another
Linux machine in `~/.config/dow4/blender-host` and jobs run there while no game runs on it, with the files staying on this
one; a game started there sends its jobs back here. Without that file everything runs here, as before. What the other
machine needs stands at the top of the script; `tools/blender_away.py --away-status` says where a job would go now.

A server without a graphics card can help too: `tools/blender_worker/` is a docker container (`docker compose up -d --build`
there) for the jobs that need the processor only, conversion and baking. List the machines in `~/.config/dow4/blender-hosts`,
best first, one a line, the container as `server:blender-worker`. Finished models come out byte for byte the same as here.

`UPSCALE=1 tools/pack_surface.py` first upscales the old pictures with Real-ESRGAN (`tools/upscale.py`; needs
`upscale.py --setup` once and a graphics card with Vulkan). It is off because it made no visible difference in the game,
at the game camera or close up, for about 60 % more texture data. `"upscale": true` in `"surface"` does it for one model.

### Which parts of a source model, which clips

A source model carries every wargear option at once. Per model, `pack/sources.json` says what to export:

```json
"wych": { "source": "wych", "donor": ["choppaboy"],
          "show": ["wych body", "wych cult arena"],        // exactly these meshes
          "hide": ["banner pole"],                         // or: everything but these ([] = hide nothing)
          "vis": ["vis_splinter_pistol"],                  // or: the look these vis_* animations switch on
          "clips": ["idle_1", "melee 2"],                  // the animations to export ([] = none, "all" = every one)
          "keys": ["tls_bdg_dke_mekgun*"],                 // extra mapping keys, written as given
          "args": "--allparts 0",                          // any other converter option
          "mapping": { "fit": 1.1, "move": ["run_1"] } }   // hand corrections to the drafted mapping entry
```

The same figure with other gear needs no source model: `"graft"` in place of `"source"` puts it together from two converted models of the pack
(their bones must have the same names), here a squad that gets jump packs:

```json
"berzerker_jump": { "graft": { "on": "berzerker", "cut": {"korn_body": -0.3}, "drop": [], "from": "raptor",
                               "parts": ["chaos_jump_pack"], "clips": ["fly_launch", "fly_climb", "fly_descend", "fly_land"] },
                    "donor": ["asintjumppack"], "mapping": { "height": 3.05 } }
```

`pack_convert.sh` does it after the conversions (`tools/pack_graft.py` explains the keys). `"lender": true` on a model: converted only to lend, not in the game.

The lists are JSON arrays of whole names, spelled as the model spells them, so names with spaces or commas work;
`tools/whm_info.py <model.whm>` lists a model's meshes, their sizes and what each animation shows or hides, without
Blender. Without a `clips` list a model exports the clips its mapping entry plays. `tools/draft_art.py` turns
`sources.json` into `mapping.json`, `art.tsv` and one small job file per model (`pack/art/<model>.json`, generated,
ignored by git), and reports every name the source model does not have. The older comma lists inside `args`
(`--show a,b --clips a,b`) still work for names without blanks.

What the converter leaves out or flags by itself: the shadow copy of a mesh (`<mesh>_shadow`) is never exported
unless `show` names it, and a line starting `UA_CONVERT_WARN` in a model's log says that something asked for did
not happen: a name that is not in the model, a list that matched nothing, the default look replaced by "every
mesh" because it kept under a quarter of the triangles, a clip that does not exist, a material that is black on
the meshes the model shows (measured as `tools/glb_black.py` does), a material without a picture.
`pack_convert.sh` prints the number of such warnings per model. `pack_models.py` prints how many clips it wrote
per model and names the ones it did not find.

`tools/pack_check.py <pack repo>` checks a pack's tables without any art: donor units and buildings that no
mapping key matches, keys that match nothing, commander pictures, voice sets and name prefixes that point nowhere.
It reads a donor dump (`DumpFaction=<donor>`) and a twin list (`Census=true`) from an earlier test run when there
is one. Section 9 names the units whose buttons need more than the five places of the unit panel's WARGEAR row; the plugin
draws such a row smaller ([docs/unit-panel.md](unit-panel.md)). `tools/selftest.py` runs the art tools' own checks on made-up files.

The skirmish AI of a pack slot plans in the pack's own ids: at battle start the plugin copies the donor's build
order (the seven phases, the army compositions they name) with every id swapped for the pack's, rewrites the base
template's build spots for the slot, and adds the pack's ids to the scenario's per-slot whitelists (without that a
pack slot has no upgrades at all on the shipped maps). `Census=true` writes a line a minute per pack slot and for
one stock slot of the same donor faction: `ai <pack> slot N: phase ..., army ..., income ..., owns structures {...},
units {...}, wants ..., purchases N, last [...]`. For comparison runs: `AiPhases=false` (the AI plans in the donor's
ids, translated at the hooks), `Whitelists=false` (lists left alone), `AiBooks=true`. What was read from the game's
code for this: [docs/ai-ids.md](ai-ids.md).

A voice set from another race's speech folder is written `race/set` in `voices.json`
(`"chaos_marines/brass_scorpion"`); an empty list (`"_servitor": []`) makes those units silent.

## Transports in skirmish

*Since 0.7.0.* Select infantry and right-click on one of your transports: they walk over and board. The transport's button "Unload" lets everybody out.
Squads and commanders on foot only. A squad inside keeps its card in the unit bar, grey; nobody shoots from inside, and when the transport is
destroyed its passengers are thrown out with 40 % less health. Small figures under the bar over your own transports show how full they are: filled = a squad
inside, outline = a free place (since 0.9.0; `TransportSeats = false` under `[General]` takes them away). Since 0.9.0 computer players from Medium up
use theirs: they load squads at the base, drive to the front, let them out about 40 m before the enemy and fight on as a tank.

| Faction | Carries one squad | Carries two squads |
|---|---|---|
| Space Marines (the game's own) | Repulsor Executioner | |
| Orks (the game's own) | | Gunwagon |
| Imperial Guard | Chimera | |
| Eldar | Falcon | Wave Serpent |
| Dark Eldar | Raider | |
| Inquisition | Razorback | Land Raider |
| Sisters of Battle | Immolator | Rhino |
| Adeptus Custodes | | Coronus Grav-Carrier |
| Leagues of Votann | Sagitaur | Hekaton Land Fortress |
| Chaos Space Marines, World Eaters, Death Guard, Thousand Sons, Emperor's Children | | Chaos Land Raider, Chaos Rhino |
| Tau Empire | | Devilfish |

The Rhinos and the Devilfish are bought for carrying: cheap, fast, lightly armed, from the first vehicle building (Rhino, 280 requisition and 20 power) and from
the Fire Caste Barracks (Devilfish, 200 and 15). Computer players buy them since 0.9.0.

**The game's own Space Marines and Orks** have them in skirmish, as soon as one faction pack is installed. `StockTransports = false` under `[General]` in
`BepInEx/config/narfman0.dow4.factions.cfg` leaves both as the game made them. Campaign, crusade and Last Stand are never changed; online it counts only
in a match with a faction pack, and has to be the same for every player (the plugins compare it).

A game saved before there were transports loads as before; in it nobody boards.

## Findings

`docs/` holds what was learned about the game while building this:

- [docs/native-faction.md](native-faction.md): what a faction needs to stand on its own instead of riding a
  donor. Checked in game: a resource class of our own runs inside the simulation; a new resource type and a new
  faction tag type do not. Plus how the game loads data, and the probe plugin in `spikes/native`.
- [docs/planetary-conquest.md](planetary-conquest.md): the conquest map mod (Nexus 49) beside this plugin: what was tested, what is missing
- [docs/modkit.md](modkit.md): what DoW4 ModKit already covers, feature by feature, and what it did on
  the current game build.
- [docs/ai/](ai/README.md): the computer player's build orders, one page per faction, with what was measured.
- [docs/ai-ids.md](ai-ids.md): every place the skirmish AI compares identifiers and which side of a pack slot
  each value comes from; the per-slot whitelists and what a missing entry means.
- [docs/game-mechanics.md](game-mechanics.md): combat math, the 31 skirmish override keys, faction mechanics a
  pack can borrow, faction-value checks outside ModKit's list, skirmish AI facts.
- [docs/vehicle-deaths.md](vehicle-deaths.md): how the game destroys a vehicle, how long each donor vehicle stays after its
  death, which pack models stand on them.
- [docs/dow-study.md](dow-study.md): what we took from DoW-study, where it went, what is tested, what was not
  taken and why.

Unofficial fan project. Warhammer 40,000 and Dawn of War are trademarks of Games Workshop; Dawn of War IV
is by KING Art Games. See [plugin credits](../CREDITS.md).