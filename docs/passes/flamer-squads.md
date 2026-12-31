# The flamer squad on sale in ten packs

**Approved 2026-12-30, built 2026-12-31**, on `main`, not in a release yet (0.7.0); it needs a shared plugin newer than 0.6.0. Task: decision 4 of the
[Chaos Space Marines](csm.md) proposal. The Space Marines do not sell their flamer squad (`unit_spm_infernus_pyreblaster`) in a skirmish, so the squad
made from it had a model, numbers and a name in every pack on their rules, and no building made it.

It stands in the first infantry building beside the main squad: 15 s, no power, one squad size, no leader, nothing to buy. **Computer players do not buy it**;
that waits for the task that teaches them each faction's own units.

| Pack | Squad | Price (main squad) | Fire | Health | Ability | Grenades |
|---|---|---|---|---|---|---|
| Chaos Space Marines | Plague Marines | 320 (400) | x2.00 | as before | Unfeeling March | Frag Grenades |
| World Eaters | Burners | 320 (400) | x1.90 | as before | Blood Price | Frag Grenades |
| Death Guard | Plague Spewers | 370 (460) | x2.00 | x1.25 | Unfeeling March | Blight Grenades |
| Thousand Sons | Pink Horrors | 260 (480) | as before | as before | Splitting Flesh (always on) | Brimstone Bomb |
| Emperor's Children | Tormentors | 320 (400) | x2.00 | x1.05 | Rapture | Frag Grenades |
| Eldar | Storm Guardians | 260 (360) | x2.00 | x1.25 | Fleet of Foot | Plasma Grenades |
| Sisters of Battle | Flamer Sisters | 290 (368) | x1.78 | x1.14 | Purging Heat | Frag Grenades |
| Inquisition | Incinerator Squad | 350 (460) | x2.00 | x1.25 | Purging Heat | Psyk-out Grenades |
| Adeptus Custodes | Custodian Guard (Pyrithite Spears) | 320 (480) | x2.00 | x1.25 | Purging Heat | none |
| Leagues of Votann | Hearthkyn Warriors (Blasters) | 340 (448) | x2.00 | x1.25 | Judged Wanting | Gravitic Grenades |

"Fire" and "Health" are against what the pack had before; both count per man, and a squad's size has not changed.

## How the prices came about

Approved were about 80 % of the main squad's price, fire up to double and health up to a quarter more until the simulator (`dow4-balance`) rates the squad like
the main squad for the same money, and a lower price where that is not enough. "Like the main squad" is the mean of two measures against the four
stock factions: armies of nothing but this squad, and armies of the first two buildings with it in place of the main squad.

- **As planned:** Plague Marines, Burners, Tormentors 320, Plague Spewers 370 (all but level, at the full strength allowed). The Pink Horrors stay weak and cheap at 260.
- **Cheaper than planned,** because double fire and a quarter more health were not enough: Storm Guardians 260 (planned 290), Incinerator Squad 350 (370),
  Custodian Guard with Pyrithite Spears 320 (380), Hearthkyn Warriors with Blasters 340 (360).
- **Flamer Sisters: here the approved rule was not followed to the end.** They cost the planned 290 and are weaker than their main squad. The Battle Sister Squad is the strongest of all main squads in the simulator (+28 % alone,
  the others +2 to +9). A flamer squad to match it would cost 230 and lift the whole faction from +5 to +10 %. At 290 with the numbers above the faction stands at +6 %.
- **Whole factions,** simulator, against the four stock ones, before and after (`battle.py pack <id> --n 1000`): Chaos +3 / +4, World Eaters 0 / +1, Death Guard +4 / +4, Thousand Sons +4 / +5, Emperor's Children +2 / +4, Eldar +4 / +6, Sisters +5 / +6, Inquisition +3 / +4, Custodes +3 / +3, Votann +1 / +3 (each ±1).
- The simulator counts no ability on a button and no grenade, and it has never been compared with real fights of this squad.

Upkeep is 8 % of the price, as for the other squads.

## What was in the way

- **The squad could be paid for and never came out.** The game's data names no "base unit" for it (every squad the game sells has one), and the step that lets a
  finished squad walk out of its building throws an error over that, on every tick from then on; the rest of the tick is lost with it (no health bars, for
  example). Seen in the first run (`The key '' was not present in the dictionary`, 3091 times). The plugin now makes such a unit its own base unit, as
  the game does with its single units. It does so for every `offers` entry, so no pack has to know.
- **Commanders could not join it,** and wounds that bleed passed it by: it lacks the marks for both. `"marks": true` in the entry copies them from the main squad.
- **An enemy computer player counted it as worth nothing** (rating 0). `"rating"` in the entry gives it one: the main squad's, in proportion to the price.
- **Card and panel showed the wrong picture** (the main squad's card, a red Space Marine in the panel): the squad's id does not contain its model's name. One line `"cards"` in each `mapping.json`.
- **Five buttons that could never be bought** (two rifles, a grenade launcher, two leader's weapons) are gone (`"drop"`). The Custodes' squad has lost its grenades too, as their Guard did.

## Seen in the game

One run per pack, `out/runs/flamer-<pack>`, by `tools/sale_test.sh`: a player's slot, no computer player on it. The building was raised, the squad bought by order, and
everything after that done with the very squad that came out. Films: `film.mp4` in each run folder (`tools/sale_film.py`).

Ten runs in the night of 2026-12-31, all with the plugin of checksum `176baf47...`. In every one of them:

- the build menu shows the squad with its own card, name, price and 15 s; the right sum was taken (for example Custodes 3498 -> 3178), and the squad came out;
- its panel shows its own picture, full health, the grenade and the ability, and no upgrade that cannot be bought;
- it walks and fights with its own model, and the flames start at its guns;
- the ability was used, once per order. Splitting Flesh needs no order: the Pink Horrors went from 3 back to 5 by themselves;
- the grenade was thrown (not by the Custodes, who have none);
- the reinforcement order brings a man back (3 -> 4, Sisters and Eldar 5 -> 6, Custodes 1 -> 2; not tried on the Pink Horrors, who were whole again);
- a commander joined it (Custodes: the Allarus captain; Sisters: the Palatine; Eldar: the Autarch);
- no fault of the plugin and no `The key ''` error in the logs.

After the merge with the Custodes repairs of the same night (Teleportarium) one more match was run with the Custodes, on plugin `b33b8284...`
(commit 0f5ebb5): the same result, no faults (`out/runs/flamer-final-cus`).

**Not seen:** a mouse click on the button (the test gives the order in code); the squad in a long match; the squad with a computer player; what an enemy computer player makes of its rating.
**Weak spots:** the fire is the game's own flamer effect for all ten, also for the Votann blasters, the Eldar fusion guns and the Pink Horrors. An order to throw a grenade
is dropped by the game when Choppa Boyz are upon the squad at that moment.
