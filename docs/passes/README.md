# Faction passes: overview

**Approved by the owner on 2026-12-30, every recommendation.** The shared plugin additions below are built, and so are the Dark Eldar, the Chaos Daemons,
the Tau, the Imperial Guard, the Chaos Space Marines, the Emperor's Children, the World Eaters, the Thousand Sons, the Death Guard, the Eldar, the Inquisition, the Sisters of Battle, the Leagues of Votann and the Adeptus Custodes: all 14, all tested. New or
changed models are shown to him before they go in: [picture sheet](models.md), 56 numbers in nine packs, waiting for his answer. Votann's nine weapon models (vot 3) are a task of their own, after its pass.

| Pack | Decisions | They are about |
|---|---|---|
| [Dark Eldar](dke.md) | 6 | Wracks, Beastmaster, a research without effect, Kabalite model, shared ability signs, prices |
| [Chaos Daemons](dae.md) | 5 | Bloodthirster, squad leaders, Juggernaut, cover wall, prices. Built and tested; three models wait for the owner |
| [Tau Empire](tau.md) | 4 | bodyguards as drones, Ethereal, Hammerhead guns, prices. Built and tested |
| [Imperial Guard](gua.md) | 6 | Castellan and Commissar, Commissar shooting his men (no), Psyker, Rough Riders, the game's own Guard icons, prices. Built and tested |
| [Chaos Space Marines](csm.md) | 5 | Noise Marines, Icon Bearer, bought weapons shown, the flamer squad nobody can build, prices. Built and tested |
| [World Eaters](wea.md) | 6 | Daemon Prince, Stealth, Lord, Red Butchers, bought weapons shown, prices. Built and tested; four models wait for the owner |
| [Death Guard](dgu.md) | 5 | Poxwalkers in melee, Herald, Stealth stays, weapons shown, balance. Built and tested; the shown weapons wait for the owner |
| [Thousand Sons](tso.md) | 4 | Magnus and Lord of Change, Screamers' leader, bought weapons shown, prices. Built and tested; decisions 2 and 3 wait for the owner |
| [Emperor's Children](emc.md) | 4 | Stealth, Lord Exultant, sonic weapons, prices. Built and tested; the sonic weapons' models wait for the owner |
| [Eldar](eld.md) | 6 | Stealth from Reapers to Scorpions, Avatar, Autarch, bought weapons shown, Hawks as shooters (no), prices. Built and tested; nine models wait for the owner |
| [Sisters of Battle](sob.md) | 5 | Legatines in melee, Stealth, Living Saint, bought weapons shown, prices. Built and tested; four models wait for the owner |
| [Inquisition](inq.md) | 6 | Land Speeders, Assassins, Interceptors, missing greatest heroes (also Eldar, Sisters), weapons shown, prices. Built and tested; nine models wait for the owner |
| [Adeptus Custodes](cus.md) | 6 | Knight-Centura, Stealth, grenades, Trajann, weapons shown, price of the Venatari. Built and tested; four models and the Telemon's second gun wait for the owner |
| [Leagues of Votann](vot.md) | 4 | Pioneers, Iron-master, bought weapons shown, prices. Built and tested in matches; its weapon models are a task of their own |

72 decisions in all. [Tyranids](tyr.md): the abilities are built; the icon style is approved for all packs (decision 5 of the Dark Eldar).

## Plugin additions several packs waited for

Built on 2026-12-30, each a table entry in `units.json`; no pack uses one yet. Format: [README](../../README.md) ("Unit numbers", "Squad leaders,
research and another faction's upgrades") and [abilities plan](../abilities-plan.md), section 2.

| Addition | Entry | Asked for by |
|---|---|---|
| Give Stealth to a squad or take it away, commanders included | `"stealth"` of a unit or `stats` rule | csm 1, wea 2, emc 1, eld 1, sob 2, inq 2, cus 2, vot 2 |
| A squad starts in melee or as a shooter; guns its model does not carry stay silent | `"style"`, `"silent"` | dgu 1, sob 1, inq 1 and 2, cus 1, vot 1 |
| Which unit an ability calls | `"calls"` in `abilities` | dke 2, dae 3, csm 2, dgu 2 |
| Take a research out of the menu | `"dropResearch"` | dke 3, wea 2, inq 1, vot 1 |
| A squad's leader has a figure of his own | `"leaders"` | dae 2 |
| *Added:* a name and picture of the pack's own for an upgrade the game borrows from another faction, such as Stealth on Ork and Mechanicus donors | `"ownUpgrades"` | whichever Ork or Mechanicus pack has a hidden squad (dke, dae, tau, gua) |
| *Added:* `damage` of an ability also reaches the hit a charge deals by itself | `"damage"` in `abilities` | dke (*Razor Pass*), every pack that uses the Gorkanaut's charge |

Added by the Imperial Guard's pass, for every pack:

- `"icons"` in `units.json` also takes a picture of the game by its key (`UpgradeIconsAtlas$$...`), for one that hangs on no upgrade.
- A weapon that only an ability fires (Fragstorm, overcharged plasma, the Hammerhead's Seeker Missile) is not scaled by a unit's `damage` or `ap` any
  more. It was a copy under another id, and the ability found no weapon. It deals the game's damage now, and so does a gun it aims
  with. By the logs of older runs that second case hits only the Cadian commander's plasma gun (Castellan, Commissar). The log names every such weapon:
  `an ability names it, not copied`. Seen in run `merge1-gua`: Overcharged Shot, Earthshaker Salvo and the Rogal Dorn's cannon shot fire (the first two
  also by order, all three used by the computer player).
- `tools/text_check.py` also reads titles that end in "repair" or "reinforcement". One open name each came up in csm, cus, eld, inq, sob and vot: "Power of the
  Machine Spirit" (`..._vehicle_reinforcement_title`). Their passes have to name it.

Added by the Emperor's Children's pass, for every pack: `"without"` of an ability also takes actions out of its steps (`plugin/Abilities.cs`), not only out of its
start and end. The Skorpekh aura without its damage (*Stupefying Musk*) needed it. Run `merge2-emc`:
the log says that the action went out, the Fiends used the aura eight times and nothing broke; that no health is lost to it was not measured.

Added by the passes of the Eldar and the Sisters, for every pack; both seen in run `merge3-sob`:

- A greatest hero (`"primarch"` in `pack.json`) with an entry of his own in `units.json` `"offers"` is sold at that price only (`plugin/Hive.cs`): 1200 requisition and
  150 power for the Phoenix Lord, the Archangel and the Supreme Grand Master, whatever a commander costs. The entry has to name him by the pack's id
  (`unit_eld_phoenix_lord`), else he is on the menu twice. The Archangel was on the menu once, was bought and took the field.
- `"silent"` works in `units.json` `"use"` too (`plugin/Units.cs`), for a model an upgrade puts into a squad: the Sisters' two bought Legatines have their guns off, only
  the blade is on.

The simulator (`dow4-balance`) leaves out a pack with `"style"`, `"silent"` or `"abilities"`, says the Death Guard's pass; its page tells how the figure was made all the same.

More than five buttons in a unit's panel are fine since 2026-12-30: the row is drawn smaller. An ability or Stealth for a commander always makes six.
Which units it touches: `tools/pack_check.py`, section 9; [unit-panel.md](../unit-panel.md).

Seen and not seen:

- One match with all of it on trial copies of the Daemons, Tau and Death Guard packs (run `add-02`, `tools/additions_test.sh`, plugin sha256
  `12608bb3...`; Daemons played by a script on slot 1 and by the computer player on slot 4). [checked: log and pictures]
  - Bloodletters and Horrors each get a leader of their own, larger, from the same Ork upgrade; the script and the computer player bought both.
    The Bloodletters' leader also brings an ability the Horrors' does not.
  - Nurglings called Flesh Hounds, on order and by the computer player; the Herald of the Death Guard's computer player called Poxwalkers four times.
  - Furies are hidden (40 / 15 m), shown in the panel as "Warp Shroud" with its own text; Poxwalkers and the Champion are not hidden any more.
  - Poxwalkers start in melee, all their guns are off in the live battle; bikes start as shooters, Tau Rangers in melee.
  - The research *Boost Waaagh* is missing from the Daemons' menu (four tiles, the stock building has five), the Phobos one from the Death Guard's.
- A melee squad without a gun that fires cannot be switched to shooting. In `add-02` it still could (the game's `UnitData.Register` had overwritten
  the entry); fixed in 5c2b445 and seen in run `add-style2` (plugin sha256 `72939c44...`): the live battle says `style Melee (fixed)` for the
  Poxwalkers and for Nurglings with the same entries, the scripted player's order to switch the Nurglings did nothing, the same order switched the
  Bloodletters, and a stock Infiltrator squad in that battle, the Poxwalkers' donor, can still be switched. [checked: `factions.log`, `orders.tsv`]
- `"style"` cannot make a squad do what it has no weapon for: Crisis Battlesuits with `"style": "melee"` stay shooters, they have only guns.
  A donor that may not be switched but has both kinds of weapon was not tried.
- A recorded battle with these packs, a scripted player and five computer players replays the same, 3841 of 3841 ticks: `add-det` (step H, first
  plugin) and again `add-style2` with the fixed one. [checked]
- A pack without the entries behaves as before: a battle of the Tyranid, Tau and Death Guard packs as they are on `main`, recorded with the plugin
  from before (7c5214d), replays the same with the new one, 3841 of 3841 ticks (`add-same`, steps B and O). [checked]
- Not seen: a commander who joins a squad after `"stealth": false` (only the log says that the upgrade is gone), a leader's figure with bones
  of its own (the trial used the squad's models at another size), the additions in an online battle.
- An ability that calls a squad sets it down 10 m in front of the caster and is free; the computer player uses it as soon as the
  120 s are over, a free squad every two minutes for as long as the caster lives, so each pass has to weigh that in its prices. The simulator does not count called squads or leaders.

The flamer squad that no building makes (csm 4) is a task of its own for all ten packs on Space Marine rules.
