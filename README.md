# DoW4 Factions

A BepInEx plugin for Dawn of War IV single-player skirmish that loads **faction packs**: each pack is an
extra entry in the lobby's faction list that plays on a stock faction's rules.

Status: early. Proven in the game (Patch 2): seven packs on Space Marine, Ork and Adeptus Mechanicus rules load
their twinned data and play AI skirmish matches started from the lobby, six of them in one match. What a pack
changes today is its lobby entry, commanders and the names of units and buildings; own models, unit cards and
voices are supported by the plugin but need files you build yourself (see Art). Not done: own HUD skin, own
faction resource, Necron donor (untested).
Multiplayer is off by design (lockstep: every client would need the same plugin and packs).

## How a pack works

A pack is a folder `BepInEx/plugins/DoW4Factions/packs/<id>/`:

| file | what it holds |
|---|---|
| `pack.json` | `id` (2-8 letters, used in identifiers), `name`, `value` (lobby faction value, 8-30, unique), `donor` (`SpaceMarine`, `Ork`, `Necron`, `AdeptusMechanicus`), `heroes` (own id, donor commander, name, blurb, card), optional `subfaction` |
| `units.json` | own units: `id`, `donor` unit, multipliers `squad`, `hp`, `speed`, `damage`, `cost`, `time`; `buildings` multipliers |
| `names.json` | `names`: text key -> text; `words`: replacements applied to donor texts the pack has no text for |
| `mapping.json` | which model (`models/*.tyrm`, own skeleton and clips) is drawn over which donor unit or building, and which clip plays when |
| `models/`, `cards/` | built locally by the tools from art you own; never part of this repository |

When a battle starts, every unit, building, build option, upgrade, research, stratagem and ability of the
donor faction gets a twin with the pack's identifiers (`unit_spm_...` -> `unit_<id>_...`). A pack slot
builds, researches and fields only its twins; the skirmish AI keeps planning in donor ids and is translated
per slot. Nothing of the donor faction changes, so stock and pack players of the same donor can share a match.

`tools/new_pack.py` starts a pack; `tools/testrun.sh` installs the plugin and packs on the game host, plays a
scenario unattended and fetches the logs.

## Build

```bash
tools/build.sh          # needs a .NET 9 SDK and the game's BepInEx core/interop DLLs in ../dow4-mods/ref
```

## Art

This repository holds code and data tables only. Models, pictures and audio are not included and are not
distributed with releases. The conversion tools (`tools/ua_convert.py`, `convert_whm.sh`, `glb2tyrm.py`,
`make_cards.py`) work on files you already have; what you build with them stays on your machine.

Unofficial fan project. Warhammer 40,000 and Dawn of War are trademarks of Games Workshop; Dawn of War IV
is by KING Art Games. See `CREDITS.md`.
