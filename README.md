# DoW4 Factions

A shared BepInEx plugin for loading faction packs in Dawn of War IV skirmish. Every faction's download brings it along: choose the factions you want, nothing else is needed.

## Install

1. Install the [DoW4 BepInEx Pack](https://www.nexusmods.com/warhammer40000dawnofwariv/mods/2) and start the game once.
2. Close the game. Download the factions you want from their pages below and extract each zip next to `DawnOfWar4.exe`, in any order.

From 0.8.0 on each faction has a folder of its own, for example `BepInEx/plugins/DoW4Eldar/`, with its own copy of the plugin in it. Only the newest copy runs, and it loads the factions of all folders. To update a faction, extract its new zip over the old one; to remove it, delete its folder.

**From 0.7.0 or older:** just extract the new zips. Up to 0.7.0 everything lay in `BepInEx/plugins/DoW4Factions/`; factions you have not updated go on working from there, and of one that is there twice the newer one is used (to remove such a faction, delete its folder in `DoW4Factions/packs/` too). Your own models and pictures in the `override` folders there stay in use. While you still install zips of 0.7.0 or older: extract the one with the highest version last, and delete `DoW4Factions/packs/tyr` of older Tyranids before Tyranids 0.7.0.

The plugin alone, on [this page’s releases](https://github.com/narfman0/dow4-factions/releases), is only needed for factions downloaded without it (Nexus Mods). Settings are in `BepInEx/config/narfman0.dow4.factions.cfg`, the log is `BepInEx/plugins/DoW4Factions/debug/factions.log`.

On Linux/Proton, set `WINEDLLOVERRIDES="winhttp=n,b" %command%` in Steam’s launch options.

## The factions

| | | |
|---|---|---|
| [Adeptus Custodes](https://github.com/narfman0/dow4-custodes) | [Chaos Daemons](https://github.com/narfman0/dow4-daemons) | [Chaos Space Marines](https://github.com/narfman0/dow4-chaos) |
| [Dark Eldar](https://github.com/narfman0/dow4-dark-eldar) | [Death Guard](https://github.com/narfman0/dow4-death-guard) | [Eldar](https://github.com/narfman0/dow4-eldar) |
| [Emperor’s Children](https://github.com/narfman0/dow4-emperors-children) | [Genestealer Cults](https://github.com/narfman0/dow4-genestealer-cults) | [Imperial Guard](https://github.com/narfman0/dow4-guard) |
| [Inquisition](https://github.com/narfman0/dow4-inquisition) | [Leagues of Votann](https://github.com/narfman0/dow4-votann) | [Sisters of Battle](https://github.com/narfman0/dow4-sisters) |
| [Tau Empire](https://github.com/narfman0/dow4-tau) | [Thousand Sons](https://github.com/narfman0/dow4-thousand-sons) | [Tyranids](https://github.com/narfman0/dow4-tyranids) |
| [World Eaters](https://github.com/narfman0/dow4-world-eaters) |  |  |

## Languages

After version 0.9.1 the factions follow the language of the game’s texts, all thirteen of them; voices are English. The translations are machine-made. Corrections are welcome, as an issue or a pull request: [how to change one](https://github.com/narfman0/dow4-factions/blob/main/docs/pack-authoring.md#other-languages).

## Multiplayer: experimental, read this first

Private lobbies only; players report that it works; we have not measured it ourselves. Use matching plugin and pack versions and restart the game before playing. See [multiplayer setup and known limits](https://github.com/narfman0/dow4-factions/blob/main/docs/multiplayer.md#player-setup).

## Art

See the individual pack pages for installation, art and credits. For authoring, see [the art tools](https://github.com/narfman0/dow4-factions/blob/main/docs/pack-authoring.md#art), [colour schemes](https://github.com/narfman0/dow4-factions/blob/main/docs/pack-authoring.md#colour-schemes), and [model overrides](https://github.com/narfman0/dow4-factions/blob/main/docs/pack-authoring.md#your-own-models-over-a-packs).

## Project links

[Developer guide](https://github.com/narfman0/dow4-factions/blob/main/docs/pack-authoring.md) · [Skirmish transports](https://github.com/narfman0/dow4-factions/blob/main/docs/pack-authoring.md#transports-in-skirmish) · [Status](https://github.com/narfman0/dow4-factions/blob/main/docs/status.md) · [Balance and simulator](https://github.com/narfman0/dow4-balance) · [Plugin credits](CREDITS.md) · [MIT licence](LICENSE)
