# DoW4 Factions

A BepInEx plugin for Dawn of War IV single-player skirmish that loads **faction packs**: each pack is an
extra entry in the lobby's faction list that plays on a stock faction's rules.

Status: early. Proven in the game (Patch 2): seven packs on Space Marine, Ork and Adeptus Mechanicus rules load
their twinned data and play AI skirmish matches started from the lobby, six of them in one match. What a pack
changes today: its lobby entry, commanders, the names of units and buildings, unit numbers (squad size, health,
speed, damage, cost) and, for packs on Ork rules, the colour of the in-game HUD. Own models, unit pictures and
voices are supported by the plugin but need files you build yourself (see Art); without them a pack looks and
sounds like its donor. Not done or not confirmed: stratagem and ability names on screen, HUD colour on Space
Marine and Adeptus Mechanicus rules, own faction resource, Necron donor.
Multiplayer is off by design (lockstep: every client would need the same plugin and packs).

## How a pack works

A pack is a folder `BepInEx/plugins/DoW4Factions/packs/<id>/`:

| file | what it holds |
|---|---|
| `pack.json` | `id` (2-8 letters, used in identifiers), `name`, `value` (lobby faction value, 8-30, unique), `donor` (`SpaceMarine`, `Ork`, `Necron`, `AdeptusMechanicus`), `heroes` (own id, donor commander, name, blurb, card), optional `subfaction`, optional `hud` (donor HUD sprite name parts, the hue band to replace and the hue it becomes) |
| `units.json` | own units: `id`, `donor` unit, multipliers `squad`, `hp`, `speed`, `damage`, `cost`, `time`; `stats`: the same multipliers for every donor unit whose id starts with a prefix; `buildings` multipliers |
| `names.json` | `names`: text key -> text; `prefixes`: id prefix -> name for every `_name` key starting with it; `words`: replacements applied to donor texts the pack has no text for |
| `mapping.json` | which model (`models/*.tyrm`, own skeleton and clips) is drawn over which donor unit or building, and which clip plays when; models that are not built are skipped. Per model: clip lists `idle`, `move`, `melee`, `fire`, `die`; `yaw`, `lift`, `moveSpeed`; size: by default the model is drawn as tall as the donor unit or building it stands on (measured in the game), `fit` multiplies that (default 1.0), and `height` (metres) sets the size outright instead |
| `voices.json` | which voice set (a folder of `audio/speech/`) answers for which units |
| `sources.json` | for the art tools only: which of your source files each model is built from |
| `models/`, `cards/`, `audio/` | built locally by the tools from art you own; never part of this repository |

When a battle starts, every unit, building, build option, upgrade, research, stratagem and ability of the
donor faction gets a twin with the pack's identifiers (`unit_spm_...` -> `unit_<id>_...`). A pack slot
builds, researches and fields only its twins; the skirmish AI keeps planning in donor ids and is translated
per slot. Nothing of the donor faction changes, so stock and pack players of the same donor can share a match.

`tools/new_pack.py` starts a pack; `tools/testrun.sh` installs the plugin and packs on the game host, plays a
scenario unattended and fetches the logs. `tools/showcase.sh <pack id> <out dir>` is the one-run check of a pack's
art: its commanders, one unit per model and its buildings are spawned at slot 1's base and photographed one by one
(config key `Showcase=<pack id>`; pictures and a list of what was and was not drawn land in the plugin's `debug/`
folder).

Donor status effects that are drawn from the donor's own (hidden) mesh, such as the Ork Waaagh! fire, are taken
off units that have a pack model (`HideDonorEffects` in the plugin's config, on by default). A pack without
`cards/faction.png` shows its donor's faction icon in the lobby.

### Your own models over a pack's

`packs/<id>/models/override/<model>.tyrm` stands in for the pack's model of that name: a better model you converted
yourself from a game you own. An optional `<model>.json` beside it holds the `mapping.json` fields that differ
(`fit`, `height`, `yaw`, `lift`, `moveSpeed`, clip lists); `packs/<id>/cards/override/<model>.png` replaces its
picture. If the file is broken or has none of the idle or move clips it names, the pack's own model is used.
`tools/pack_override.py <pack repo> <model> <your.glb>` makes the files. They are never part of a release.

## Build

```bash
tools/build.sh          # needs a .NET 9 SDK and the game's BepInEx core/interop DLLs in ../dow4-mods/ref
```

## Art

This repository holds code and data tables only. Models, pictures and audio are not included and are not
distributed with releases. The tools work on files you already have; what you build with them stays in each
pack's `out/` folder on your machine (git-ignored) and `tools/package.sh` refuses to pack it.

```bash
DRY=1 tools/pack_all.sh     # check that every model job finds its source files; builds nothing
tools/pack_all.sh           # models, contact sheets, voices and unit pictures for every sibling pack repo (hours)
```

Per pack the same steps are `tools/pack_convert.sh <pack repo> [model ...]` (models, from `pack/sources.json`),
`tools/pack_sheet.sh <pack repo>` (contact sheets `out/sheet-units.png` and `out/sheet-buildings.png` of what was
converted), `tools/pack_audio.py <pack repo>` (voices, from `pack/voices.json`; needs `vgmstream-cli` and `ffmpeg`)
and `tools/pack_cards.sh <pack repo>` (unit pictures from the converted models, and a lobby icon from the first
commander's picture unless you supplied `out/cards/faction.png`). `tools/draft_art.py` drafts a pack's
`mapping.json` from a survey of your source files. The tables in the pack repos are drafts made from file and clip
names: look at every converted model and adjust.

The model step is incremental: a model converts again only when its source file is newer than the result or its
job (source, team colour, options) changed; `FORCE=1` converts everything, and `ADOPT=1` once takes over models
converted before this was tracked. `DRY=1` builds nothing and writes its lists to `out/dry-<step>.log`.

## Findings

`docs/` holds what was learned about the game while building this:

- [docs/native-faction.md](docs/native-faction.md): what a faction needs to stand on its own instead of riding a
  donor. Checked in game: a resource class of our own runs inside the simulation; a new resource type and a new
  faction tag type do not. Plus how the game loads data, and the probe plugin in `spikes/native`.
- [docs/modkit.md](docs/modkit.md): what DoW4 ModKit already covers, feature by feature, and what it did on
  the current game build.

Unofficial fan project. Warhammer 40,000 and Dawn of War are trademarks of Games Workshop; Dawn of War IV
is by KING Art Games. See `CREDITS.md`.
