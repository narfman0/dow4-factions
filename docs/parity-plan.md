# Parity plan: own resource for every faction, Tyranids and packs level

> Since 2026-12-27 the standalone Tyranid plugin is dropped; the Tyranids exist only as a pack (section 3 is done). Kept as the
> record of how that was planned.

Owner's direction (2026-12-25): finish the open faults, then give every new faction a resource of its own, and bring
the Tyranids and the seven packs up to the same level in both directions. Status: plan; nothing here is built yet
unless a line says so. Read with [faction-plan.md](faction-plan.md), [native-faction.md](native-faction.md) and
[game-mechanics.md](game-mechanics.md).

## 1. Where the two plugins stand

| Feature | Tyranids (`dow4-tyranids`, own plugin) | Seven packs (`dow4-factions`) |
|---|---|---|
| Own resource | Biomass: the Ork meter, Ork income switched off, filled by kills (`Biomass.cs`) | none: the donor's meter and income |
| Resource name and meter art in the HUD | BIOMASS label, own meter art | donor's label and art, recoloured at most |
| HUD frames | own purple art (`tools/make_hud.py`) | hue shift / grey wash of the donor's (`Hud.cs`) |
| Advisor voice, stratagem icons | yes | advisor rule exists, unused; donor icons |
| Upgrades usable, AI sees what it owns | yes since `17d2463` (one AI match) | yes since `0c4b73f`, `cacbe72` (SpaceMarine and Ork donors; AdeptusMechanicus donor open) |
| Unit numbers | squad, hp, speed, damage, cost, time | those plus armour, invulnerable save, AP, melee, tag, stealth, projectile and blast damage, AI rating, price and build time on build options |
| Hide donor effects, hide a puppet (`"none"`), squad leader fallbacks | Waaagh effects only | `hideEffects`, `"none"`, next-key fallback |
| Art tools | first generation | `show`/`hide` lists, black-bake check and re-bake, sheets, incremental builds |
| Test tools | showcase, gallery, match test | showcase with tour and line-of-sight camera, match test with follow camera |
| Lobby start on stock maps | crashes with the plugin installed (cause unknown) | works |
| Runs beside the other plugin | untested since the AI fixes (both hook the same AI methods) | same |

## 2. Own resource: one mechanism, a table per faction

The engine facts that bound the design ([native-faction.md](native-faction.md)): a new resource *type* stalls the
simulation, so a faction's resource lives in its donor's existing slot (Waaagh for Ork donors, command points for
SpaceMarine and AdeptusMechanicus donors); the *income rule* can be ours (the Tyranid plugin skips the donor
broker's income per slot and grants its own; a broker class of our own also ran in the game). What the resource
*pays for* stays the donor's (the meter's levels, stratagem and ability costs).

So a pack's resource is: a name, a meter label and colour, and an income rule. In `pack.json`:

```json
"resource": {
  "name": "Soul Essence",
  "donorIncome": false,
  "income": {
    "kill":  { "model": 0.15, "vehicle": 1.5, "structure": 2.0, "manable": 0.5, "hero": 3.0 },
    "loss":  { "model": 0.0 },
    "time":  { "perMinute": 0.0, "perStructure": { "<twin stem>": 0.0 } },
    "damage": { "per1000": 0.0 },
    "capture": 0.0
  }
}
```

- `donorIncome: false` switches the donor broker's own income off for the pack's slots (as Biomass does for Ork);
  `true` keeps it and adds the rule on top.
- Every number is a first guess to be tuned from match logs (`resource <pack> slot N: +x from kills, +y from ...,
  meter a/b` once a minute in the census). The Tyranid numbers are the reference for Waaagh-slot packs (the Ork
  meter runs 0-70).
- Command points are spent on stratagems as they come in, so for SpaceMarine-donor packs the rule changes how fast
  stratagems come, not a meter that fills: say so in each pack's README.

First-guess rules (names are ours; the owner can rename or re-rule any of them in the JSON):

| Pack | Donor slot | Resource | Filled by | Donor income |
|---|---|---|---|---|
| Tyranids | Waaagh | Biomass | kills (as today) | off |
| Dark Eldar | Waaagh | Soul Essence | enemy models and heroes killed (infantry weighted up, buildings low) | off |
| Chaos Daemons | Waaagh | Warp Favour | every death the pack's units cause or suffer (kills and own losses) | off |
| Eldar | command points | Psychic Might | time, scaled by Soul Shrines and Webway structures owned; little from kills | off |
| Sisters of Battle | command points | Faith | own models lost (martyrdom) and shrines owned | off |
| Inquisition | command points | Sanction | heroes, vehicles and monsters killed (purges), research finished | off |
| Chaos Space Marines | command points | Dark Glory | kills and points captured | off |
| Tau Empire | command points (AdeptusMechanicus) | Unity | time per structure in the network; depends on the open Noosphere fault | to decide once that fault is understood |

Steps:
1. Engine: `plugin/Resource.cs` (income rule from `pack.json`, donor broker income off per slot for the three
   donor brokers, grants in the broker's plan step, census line), names through `Names.cs` (the meter label and
   tooltip keys per donor), meter colour through `Hud.cs`. Port of `Biomass.cs`, generalised.
2. Tables: `"resource"` in each pack's `pack.json`; label texts in `names.json`.
3. Proof: one AI match per donor kind (Dark Eldar, Eldar, Tau) with the census line; then all seven.
4. Tyranids: Biomass expressed as this table (see section 3).

## 3. Parity both ways: the Tyranids become a pack

The cheapest way to make every row of section 1 equal, and keep it equal, is one plugin: `dow4-tyranids` keeps its
repository, art, README and screenshots, but ships as a pack of `dow4-factions` (`pack/pack.json`, `units.json`,
`names.json`, `mapping.json`, `voices.json`, `resource`), and what only the Tyranid plugin has moves into the
shared plugin as pack options:

- Biomass -> the `resource` table of section 2.
- Own HUD art -> `pack/hud/` sprite replacements next to the recolour (the Tyranid `Hud.cs` path), so any pack can
  ship frame art.
- BIOMASS meter label, stratagem icons, advisor -> `names.json`, `cards/`, `voices.json` `advisor`.
- Own faction value 7 through the battle -> stays a later step for every pack ([native-faction.md](native-faction.md)).

Done on a branch of `dow4-tyranids` first and merged only when one showcase and one AI match of the Tyranid pack
match what the standalone plugin shows today; the standalone plugin and its 0.1.0 download stay as they are until
the owner says otherwise. This also answers "Tyranids beside the other factions": one plugin, eight packs.

## 4. Order

1. Open faults: AdeptusMechanicus-donor AI (Tau), unit variety of pack AIs, the six models with black parts, the
   three buildings that do not appear, HUD colours reviewed by the owner.
2. Resource engine and tables (section 2), proven per donor kind.
3. Tyranids as a pack (section 3), proven against the standalone plugin.
4. READMEs with in-game screenshots and tested / not-tested lists; the closing paste with every repository.
