# DoW4 Factions

A BepInEx plugin for Dawn of War IV skirmish that loads **faction packs**: each pack is an
extra entry in the lobby's faction list that plays on a stock faction's rules.

Status: early, and hardly played by hand yet: nearly everything below comes from matches between AI players
and test runs on game Patch 2. Fifteen factions, on Space Marine, Ork and Adeptus Mechanicus rules, load from the lobby;
their AI builds a base and an army, and each has won its test matches. What a pack changes: its lobby entry,
commanders, the names of units and buildings, unit numbers (squad size, health, speed, damage, cost), a resource of
its own (name and how it is earned; it fills the stock faction's meter and pays for the same things) and the colour of
the in-game HUD. Most faction downloads include their models, unit pictures and voices.

**Tyranids (0.7.0 development version):** the old art downloads are retired. [Convert the models, pictures and audio locally](https://github.com/narfman0/dow4-tyranids#install-or-upgrade) from Dawn of War II: Retribution. Use matching plugin and pack versions. Without the conversion, this pack stays out of the lobby.

Skirmish battles can be saved and loaded with factions in them since 0.6.0. Not tested: Windows, a match online. Not tried:
Necron donor. Known faults and what is next: [docs/status.md](docs/status.md). Downloads:
one zip per faction under the Releases of its own repository (links below), with this plugin inside; they go over each other, so
take as many as you like. This repository's Releases hold the plugin alone, to update it without the art.
Faction downloads from Nexus Mods hold the faction only and need this plugin beside them; when it is older than a faction asks for, the lobby says so.

## Multiplayer: experimental, read this first

> [!WARNING]
> **No online match with faction packs has been played yet.** What is tested is one PC, offline. Expect a match to go out of sync and end
> at any time. This is an unofficial mod that changes an online game, and we do not know how the game's makers see that. Play only with
> people who agreed to it, at your own risk.

From 0.4.6 on (older versions play no packs online), packs can be picked in **private** multiplayer lobbies. They are never offered in public lobbies, matchmaking, co-op or Last Stand.

1. **Every player restarts the game first.** A pack stays loaded once it has been played, against the computer too, and that alone puts an
   online match out of sync, even one between stock factions. The plugin warns you when it sees this.
2. **Every player needs this plugin and the same version of each pack that is played.** Extra packs that nobody plays do no harm.
3. **The host sets the lobby to Private.** New lobbies are public; the packs appear in the faction list after the switch.
4. **Watch for the warning.** The players' plugins compare their versions through the lobby, and a message says who has something else, for
   example "Alex has another version of Death Guard". Do not start then. Whether the game's server passes this on is not tested yet, so also
   compare the code behind each faction's name, like `Eldar [4F2A]`: it must be the same on every player's screen.
5. **Do not start when a player's faction shows no proper name.** One of you does not have that pack.

For the comparison the plugin sends one line to the lobby, only in private lobbies and only once somebody has picked a pack: the plugin's version, the
packs picked or played earlier, and check codes. No names, no folders, nothing about the PC. `Check = block` under `[Multiplayer]` makes a match with
differences impossible to start instead of only warning. If a part of the plugin fails during an online match, the match ends with a message that names it.
(The comparison and the check codes since 0.6.0.)

To keep packs out of online lobbies altogether: `Packs = false` under `[Multiplayer]` in `BepInEx/config/narfman0.dow4.factions.cfg`.
What was tested and what was not: [docs/multiplayer.md](docs/multiplayer.md).

## Transports

Not in 0.6.0. Select infantry and right-click on one of your transports: they walk over and board. The transport's button "Unload" lets everybody out.
Squads and commanders on foot only. A squad inside keeps its card in the unit bar, grey; nobody shoots from inside, and when the transport is
destroyed its passengers are thrown out with 40 % less health. The computer player does not load its transports.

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
the Fire Caste Barracks (Devilfish, 200 and 15). Computer players do not buy them.

**The game's own Space Marines and Orks** have them in skirmish, as soon as one faction pack is installed. `StockTransports = false` under `[General]` in
`BepInEx/config/narfman0.dow4.factions.cfg` leaves both as the game made them. Campaign, crusade and Last Stand are never changed; online it counts only
in a match with a faction pack, and has to be the same for every player (the plugins compare it).

A game saved before there were transports loads as before; in it nobody boards.

## The factions

| | |
|---|---|
| [![Tyranids in battle](https://raw.githubusercontent.com/narfman0/dow4-tyranids/main/docs/swarm.jpg)](https://github.com/narfman0/dow4-tyranids#in-game-gallery)<br>[Tyranids](https://github.com/narfman0/dow4-tyranids) · Requires Retribution | [![Eldar](https://raw.githubusercontent.com/narfman0/dow4-eldar/main/docs/base.jpg)](https://github.com/narfman0/dow4-eldar)<br>[Eldar](https://github.com/narfman0/dow4-eldar) |
| [![Dark Eldar](https://raw.githubusercontent.com/narfman0/dow4-dark-eldar/main/docs/base.jpg)](https://github.com/narfman0/dow4-dark-eldar)<br>[Dark Eldar](https://github.com/narfman0/dow4-dark-eldar) | [![Tau Empire](https://raw.githubusercontent.com/narfman0/dow4-tau/main/docs/base.jpg)](https://github.com/narfman0/dow4-tau)<br>[Tau Empire](https://github.com/narfman0/dow4-tau) |
| [![Sisters of Battle](https://raw.githubusercontent.com/narfman0/dow4-sisters/main/docs/base.jpg)](https://github.com/narfman0/dow4-sisters)<br>[Sisters of Battle](https://github.com/narfman0/dow4-sisters) | [![Inquisition](https://raw.githubusercontent.com/narfman0/dow4-inquisition/main/docs/base.jpg)](https://github.com/narfman0/dow4-inquisition)<br>[Inquisition](https://github.com/narfman0/dow4-inquisition) |
| [![Chaos Daemons](https://raw.githubusercontent.com/narfman0/dow4-daemons/main/docs/base.jpg)](https://github.com/narfman0/dow4-daemons)<br>[Chaos Daemons](https://github.com/narfman0/dow4-daemons) | [![Chaos Space Marines](https://raw.githubusercontent.com/narfman0/dow4-chaos/main/docs/base.jpg)](https://github.com/narfman0/dow4-chaos)<br>[Chaos Space Marines](https://github.com/narfman0/dow4-chaos) |
| [![World Eaters](https://raw.githubusercontent.com/narfman0/dow4-world-eaters/main/docs/base.jpg)](https://github.com/narfman0/dow4-world-eaters)<br>[World Eaters](https://github.com/narfman0/dow4-world-eaters) | [![Death Guard](https://raw.githubusercontent.com/narfman0/dow4-death-guard/main/docs/base.jpg)](https://github.com/narfman0/dow4-death-guard)<br>[Death Guard](https://github.com/narfman0/dow4-death-guard) |
| [![Thousand Sons](https://raw.githubusercontent.com/narfman0/dow4-thousand-sons/main/docs/base.jpg)](https://github.com/narfman0/dow4-thousand-sons)<br>[Thousand Sons](https://github.com/narfman0/dow4-thousand-sons) | [![Emperor's Children](https://raw.githubusercontent.com/narfman0/dow4-emperors-children/main/docs/base.jpg)](https://github.com/narfman0/dow4-emperors-children)<br>[Emperor's Children](https://github.com/narfman0/dow4-emperors-children) |
| [![Adeptus Custodes](https://raw.githubusercontent.com/narfman0/dow4-custodes/main/docs/base.jpg)](https://github.com/narfman0/dow4-custodes)<br>[Adeptus Custodes](https://github.com/narfman0/dow4-custodes) | [![Imperial Guard](https://raw.githubusercontent.com/narfman0/dow4-guard/main/docs/base.jpg)](https://github.com/narfman0/dow4-guard)<br>[Imperial Guard](https://github.com/narfman0/dow4-guard) |
| [![Leagues of Votann](https://raw.githubusercontent.com/narfman0/dow4-votann/main/docs/base.jpg)](https://github.com/narfman0/dow4-votann)<br>[Leagues of Votann](https://github.com/narfman0/dow4-votann) | |

**Newest faction:** Leagues of Votann, on Space Marine rules, led by the High Kâhl. Its units are fan sculpts by The Exotic Greeble, rigged and
animated by this project; the walkers, buildings and generated voices are its own.

Imperial Guard, on Adeptus Mechanicus rules, since 0.4.4. Its Cadians, Sentinels and Rogal Dorn are the game's own campaign
units, with their own models and voices; the other units and the buildings come from Ultimate Apocalypse. It needs the plugin 0.4.4 or newer.

Adeptus Custodes with Sisters of Silence, on Space Marine rules, led by Trajann Valoris. Its units are fan sculpts made
for 3D printing, rigged and animated by this project; who made them: [its CREDITS.md](https://github.com/narfman0/dow4-custodes/blob/main/CREDITS.md).

**New in 0.4.0:** World Eaters, Death Guard, Thousand Sons and Emperor's Children, on Space Marine rules, each with its primarch as
a commander, and Abaddon for the Chaos Space Marines. All five have won a test match with their leader on the field.
**Since 0.5.0** these five are no longer on the lobby's commander list: you pick another commander and can buy the
primarch (or Abaddon) at the headquarters in every match, beside him.
**Since 0.6.0** he costs 1200 requisition and 150 power, only once you own the upgraded third production building, and computer players
buy him too, from Medium up. The same goes for the Eldar's Phoenix Lord, the Sisters' Archangel and the Inquisition's Supreme Grand Master.
Magnus, Mortarion, Fulgrim and Abaddon are 3D-print sculpts ([CREDITS.md](CREDITS.md)). Where each model and
animation comes from: [docs/chaos-legions-plan.md](docs/chaos-legions-plan.md).

In-game pictures; each links to the faction's repository, with a picture of nearly every unit and building. The models,
pictures and voices are in the release zips, not in the repositories (see Art and [CREDITS.md](CREDITS.md)).

## Balance

How much stronger each faction is than the four stock factions for the same money, in %, from
[dow4-balance](https://github.com/narfman0/dow4-balance): a simulator built from the game's combat rules, and 1,275 squad fights in the
real game to check it. Unit numbers of 29 December 2026.

| faction | simulator | early | late | real fights |
|---|---|---|---|---|
| Sisters of Battle | **+9** | +8 | +9 | +8 (±7) |
| Tyranids (pre-0.7.0 roster) | **+8** | +9 | +7 | +16 (±9) |
| Death Guard | **+8** | +11 | +4 | +6 (±9) |
| Chaos Space Marines (30 December) | **+4** | +5 | +4 | +10 (±8), before the abilities |
| Emperor's Children (30 December) | **+3** | +3 | +2 | +4 (±8), before the abilities |
| Inquisition (30 December) | **+3** | +5 | +1 | -7 (±6), before the abilities |
| Eldar | **+5** | +5 | +5 | +9 (±8) |
| Adeptus Custodes | **+4** | +5 | +4 | +5 (±6) |
| Thousand Sons | **+4** | +4 | +4 | +4 (±10) |
| *Space Marines (stock)* | *+3* | *+3* | *+3* |  |
| Chaos Daemons | **+3** | +4 | +1 | +3 (±10) |
| Leagues of Votann | **+2** | +4 | -1 | +3 (±4) |
| Tau Empire | **+2** | +4 | +1 | -3 (±8) |
| *Orks (stock)* | *+2* | *+2* | *+2* |  |
| World Eaters (30 December) | **+0** | +1 | -0 | +14 (±8), before the abilities |
| *Adeptus Mechanicus (stock)* | *-0* | *-1* | *+0* |  |
| Dark Eldar | **-1** | -0 | -2 | -6 (±6) |
| Imperial Guard | **-2** | -2 | -2 | |
| *Necrons (stock)* | *-5* | *-4* | *-6* |  |

The table does not count the flamer squads and transports on sale since 31 December; each moves a faction by 2 points at most ([measured](https://github.com/narfman0/dow4-balance#readme)).
Differences under about 5 points mean nothing, and the stock rows show the simulator's own lean (it underrates Necrons). The real fights are
few per faction (± = 95 % range). Squad fights only: no commanders, upgrades, economy or map control, and pack against pack is not
measured yet. To try other numbers, change a pack's `units.json` and run `battle.py pack <id>` there: seconds, without the game.

**The arena (test mode, off by default).** With `Arena=true` in section `[Test]` of the plugin's config, a skirmish has no AI and fights the
squads listed in `arena.tsv` beside the plugin (format: top of `plugin/Arena.cs`). It writes `debug/arena.jsonl`, one line per fight, and
`debug/unitcards.json`, the numbers and prices of every unit, which dow4-balance needs. `tools/arena.sh` and `tools/arena_run.py` run it
unattended in our own test sandbox; they need `boxrun.sh` of dow4-mods and will not work elsewhere as they are.

## How a pack works

A pack is a folder `BepInEx/plugins/DoW4Factions/packs/<id>/`:

| file | what it holds |
|---|---|
| `pack.json` | `id` (2-8 letters, used in identifiers), `name`, `value` (optional: the lobby faction value the pack would like, 10-30; it gets that one when no other pack or mod has it, else the highest free one, see "Lobby faction values"), `donor` (`SpaceMarine`, `Ork`, `Necron`, `AdeptusMechanicus`), `heroes` (own id, donor commander, name, blurb, card; the first is the lobby's default; `"primarch": true` takes one off the lobby's list, he is then bought in the match beside the commander, by a person or by a computer player from Medium up, at the price and under the condition of `units.json` `offers`), optional `subfaction`, optional `hud` (donor HUD sprite name parts, the hue band to replace and the hue it becomes; `minSat` and `wash` for donor HUDs that are grey, see below), optional `hideEffects` / `keepEffects` (donor status effects, see below), optional `resource` (the pack's own name and income rule for the donor's faction resource, see "A resource of its own" below) |
| `units.json` | own units: `id`, `donor` unit, multipliers `squad`, `hp`, `speed`, `damage`, `cost`, `time`, `spacing` and combat keys `armor`, `invuln`, `ap`, `melee`, `tag`, `concealed`, `aoc`, `population`, `upkeep`, `limit`, `sweep`, `fall`, `transport`, `boards` (see "Unit numbers" below); `stats`: the same keys for every donor unit whose id starts with a prefix (longest prefix wins, a `units` entry wins over both); `buildings` multipliers |
| `names.json` | `names`: text key -> text; `prefixes`: id prefix -> name for every `_name` key starting with it; `words`: replacements applied to donor texts the pack has no text for (whole words; a plural s is carried over; the `resource` name of `pack.json` stands in for the donor's resource by itself); `weapons`: donor weapon -> name, read by `tools/pack_words.py` only; `keep`: names of the donor that suit the pack as they are, read by `tools/text_check.py` only. See "Texts" below |
| `mapping.json` | which model (`models/*.tyrm`, own skeleton and clips) is drawn over which donor unit or building, and which clip plays when; a key whose model is not built gives way to the next longest key that fits, and only when none is built does the unit keep its donor look. Wrecks (`..._wreck`) are only dressed by a key that names them whole. A key may give `"none"` instead of a model: that puppet is hidden and nothing is drawn in its place (made-up example: `"xyz_leader_escort*": "none"` hides the models that walk beside a commander `unit_xyz_leader` cloned from a vehicle-with-escort unit; their puppets are called `md_<unit id without unit_>_escort`; no pack does this now). Keys are tried against a clone's own puppet name first, then against the donor model it was cloned from. Per model: clip lists `idle`, `move`, `melee`, `fire`, `die`; `yaw`, `lift`, `moveSpeed`; `leftHanded` (true: the figure holds its blade in the left hand and a pistol, a gun, a shield or nothing in the right; the paired melee moves of a donor that strikes with the right are then shown mirrored, `tools/hand_check.py` names the models that may need it); `rightHanded` (true: the same for a blade in the right hand on a donor that strikes with the left: assault intercessors, terminators, the Intercessor sergeant, the captain with the assault cannon; `tools/blade_check.py` names them); `ring` (vehicles): the selection ring times this, for a hull so much larger than the donor's footprint that it hides the ring; `aim`: the guns that follow the target (see "Attacks and guns" below); `paintedIn`: the nine colour numbers a model was converted in when they are not those of the pack's first scheme (see "Colour schemes"); size: by default the model is drawn as tall as the donor unit or building it stands on (measured in the game), `fit` multiplies that (default 1.0), and `height` (metres) sets the size outright instead |
| `voices.json` | which voice set (a folder of `audio/speech/`) answers for which units; `"advisorExact": true` for an advisor that speaks words: its events are the game's notification ids (`notify_base_attacked`), and one without a line stays silent. A folder `packs/<id>/audio/override/` in the game with its own `index.json` (and `voices.json`) replaces all of the pack's voices; Ogg Vorbis or 16 bit WAV |
| `icons.json`, `icons/` | the pack's own pictures for upgrades, research and stratagems (see "Icons" below) |
| `ai.json` | the computer player's own build order: army lists, phases, three late armies, turrets, upgrades. Without it the pack plays its donor's. Keys and an example: [docs/ai/README.md](docs/ai/README.md) |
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
| `transport` | `{"squads": N}` | the unit carries N squads of its player: right click on it with infantry selected = they board, a button "Unload" lets them out ([docs/transports-plan.md](docs/transports-plan.md)). Passengers take no place in the donor's reserve and do not show in its bar. The room is that of the unit as it is: an upgrade that makes another unit of it without `transport` lets everybody out |
| `boards` | `false` | this unit is never carried: for cavalry, bikes, beasts and commanders who are no man on foot. The game tags most of these as infantry (`HeavyInfantry`), so each needs the entry; vehicles and walkers are refused anyway |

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
| `extra` | new unit id -> `{ "donor": <any stock unit>, "card": ..., "cardFrom": ..., ...stats }`: a unit beyond the donor's roster. Its picture: `card` = a pack model's, `cardFrom` = a stock unit's (the game's own Cadian commander has none and shows a white box). `equipment` = an id of your own (`upg_<pack>_...`) for the weapon shown in its panel: names.json gives it `<id>_name` and `<id>_description`, icons.json a wide picture under that id; without it the panel names the donor's weapon |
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
choose from and what has been seen working: [docs/abilities-plan.md](docs/abilities-plan.md). Every rule gets an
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
sprite names, and first tables for the packs: [docs/resources.md](docs/resources.md). Not yet run in the game.

### Your own models over a pack's

`packs/<id>/models/override/<model>.tyrm` stands in for the pack's model of that name: a better model you converted
yourself from a game you own. An optional `<model>.json` beside it holds the `mapping.json` fields that differ
(`fit`, `height`, `yaw`, `lift`, `moveSpeed`, `leftHanded`, `rightHanded`, clip lists; the two hands and `muzzle` are never taken over from the pack's model); `packs/<id>/cards/override/<model>.png` replaces its
picture. If the file is broken or has none of the idle or move clips it names, the pack's own model is used.
`tools/pack_override.py <pack repo> <model> <your.glb>` makes the files. They are never part of a release.
A GLB material's normal, metallic-roughness and occlusion pictures are used too (`--maxmap 0` leaves them out).

### Feet that keep up

`moveSpeed` in `mapping.json` is the ground speed (m/s, at the model's size in the game) at which the `move` clip's feet do
not slide; the clip is played faster or slower to match the unit, from 0.45 up to `maxRate` times (2.2 when not given). Give it for
every model with a `move` clip: without it 3 m/s is taken, and as most run clips are made for 4 to 12, the legs race.
`tools/leg_speed.py <pack repo>` measures it from the built models (`--override` for your own ones), `tools/pack_check.py` (2f) names the
models that lack it; a model that floats gets its unit's run speed. More: [docs/leg-speed.md](docs/leg-speed.md). `run` names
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

What is done and what is open: [docs/icons-plan.md](docs/icons-plan.md).

### Close combat

The game's Combat Director decides who strikes when, and pairs fighters for kills, knockdowns and clashes. `[General] SyncMoves`
(on) shows these paired moves on every pack model with a humanoid skeleton. For the others `[Models] MeleeStrikes` (on) plays one
of the model's `melee` clips for each strike, stretched to the time the game gives it. After adding a model run
`tools/sync_check.py`, and `tools/hand_check.py`: a figure with its blade in the left hand needs `"leftHanded": true`, or it may cut with its pistol; `tools/blade_check.py <pack>` says whether one with the blade in the right hand needs `"rightHanded": true`; how it all works is in [docs/sync-kills.md](docs/sync-kills.md).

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

**Tyranids are the exception:** run `python ../dow4-tyranids/better_models.py` to make all 17 creature and 14 structure models,
colour masks, cards and voices from Retribution. Older installs need `--force` to archive previous art. See the pack README.
No Tyranid game art goes into a release. `tools/pack_dow2.py` converts the models and masks,
`tools/dow2_glb.py list|show|convert` handles single models, `tools/dow2_files.py` reads that game's archives, models and
Havok 4.5.1 clips, with no other program. It brings voices as well (`tools/pack_dow2_voices.py`, table `tools/dow2_voices.json`):
the creatures' calls, sorted by that game's own sound lists, and its Tyranid announcer as the advisor, each spoken line
matched to one of Dawn of War IV's notifications (required for this pack). Nothing of that game is here. Its
[licence](https://store.steampowered.com/eula/15620_eula_0) (Modding Terms 2 and 3(c)) allows mods for that game only, so
using it is your decision, and the results are for your machine only.

## Build

```bash
tools/build.sh          # needs a .NET 9 SDK and the game's BepInEx core/interop DLLs in ../dow4-mods/ref
```

## Art

This repository holds code and data tables only. The release zips carry the built models, pictures and audio; whose work they
are is in [CREDITS.md](CREDITS.md), and the MIT licence does not cover them. To build them yourself, the tools work on files you
already have; the results go to each pack's `out/` folder (git-ignored), and `tools/package_pack.py` makes the zips from there.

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
[docs/heads-check.md](docs/heads-check.md).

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
way round; a target outside the arc leaves the gun at its front), `front` where the gun looks in its zero pose, for one
modelled backwards. The zero pose is the start of the first `fire` clip, else of the first `idle` clip, else the bind
pose. A model without a `fire` clip gets a short recoil with every attack. `tools/aim_check.py <pack repo>` poses the
built models and says which guns do not look ahead there; with `Census=true` the log has one `aim check` line per model
with the angle between gun and target.

`"stages"` in a building's mapping makes its model show what it does: `{"build": clip, "fill": clip, "full": clip, "fall": clip}` = shown by how far construction is, by how full an
altar's meter is, while its bell tolls, and where it is destroyed. `"cast": {ability id: clip}` gives a unit a clip for an ability, `"quiet": true` keeps the donor's wreck from
blowing up under a creature's body (`plugin/Stages.cs`).

`"muzzle"` in a model's mapping says where its barrels end: `{"<bone of the game's vehicle>": ["<joint>", x, y, z]}`. Muzzle flash, shell and beam of that gun
start there instead of at the hidden vehicle's gun. `tools/muzzles.py --write` fills it in from `tools/muzzles.json` ([docs/muzzles.md](docs/muzzles.md)).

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
draws such a row smaller ([docs/unit-panel.md](docs/unit-panel.md)). `tools/selftest.py` runs the art tools' own checks on made-up files.

The skirmish AI of a pack slot plans in the pack's own ids: at battle start the plugin copies the donor's build
order (the seven phases, the army compositions they name) with every id swapped for the pack's, rewrites the base
template's build spots for the slot, and adds the pack's ids to the scenario's per-slot whitelists (without that a
pack slot has no upgrades at all on the shipped maps). `Census=true` writes a line a minute per pack slot and for
one stock slot of the same donor faction: `ai <pack> slot N: phase ..., army ..., income ..., owns structures {...},
units {...}, wants ..., purchases N, last [...]`. For comparison runs: `AiPhases=false` (the AI plans in the donor's
ids, translated at the hooks), `Whitelists=false` (lists left alone), `AiBooks=true`. What was read from the game's
code for this: [docs/ai-ids.md](docs/ai-ids.md).

A voice set from another race's speech folder is written `race/set` in `voices.json`
(`"chaos_marines/brass_scorpion"`); an empty list (`"_servitor": []`) makes those units silent.

## Findings

`docs/` holds what was learned about the game while building this:

- [docs/native-faction.md](docs/native-faction.md): what a faction needs to stand on its own instead of riding a
  donor. Checked in game: a resource class of our own runs inside the simulation; a new resource type and a new
  faction tag type do not. Plus how the game loads data, and the probe plugin in `spikes/native`.
- [docs/modkit.md](docs/modkit.md): what DoW4 ModKit already covers, feature by feature, and what it did on
  the current game build.
- [docs/ai/](docs/ai/README.md): the computer player's build orders, one page per faction, with what was measured.
- [docs/ai-ids.md](docs/ai-ids.md): every place the skirmish AI compares identifiers and which side of a pack slot
  each value comes from; the per-slot whitelists and what a missing entry means.
- [docs/game-mechanics.md](docs/game-mechanics.md): combat math, the 31 skirmish override keys, faction mechanics a
  pack can borrow, faction-value checks outside ModKit's list, skirmish AI facts.
- [docs/vehicle-deaths.md](docs/vehicle-deaths.md): how the game destroys a vehicle, how long each donor vehicle stays after its
  death, which pack models stand on them.
- [docs/dow-study.md](docs/dow-study.md): what we took from DoW-study, where it went, what is tested, what was not
  taken and why.

Unofficial fan project. Warhammer 40,000 and Dawn of War are trademarks of Games Workshop; Dawn of War IV
is by KING Art Games. See `CREDITS.md`.