# Sisters of Battle: abilities and icons

**Approved 2026-12-30 ("Yes" to every recommendation), built and tested in matches the same day**, not in a release. It needs a shared plugin newer than
0.4.7. Pack `sob`, Space Marine rules. What came out of it, and what differs from the plan: [Result](#result). Below that stands the proposal as approved.
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Shared things have the names of the
[Chaos Space Marines](csm.md) (same donor), [Guard](gua.md), [Tau](tau.md), [World Eaters](wea.md) and [Eldar](eld.md) proposals.

## Result

**As approved, except where it says so here. The matches showed no fault, so the pack's tables are the ones that were built.** The four models with
bought weapons (decision 4) came last: The owner said yes to all of them on 2026-12-30 ([picture sheet](models.md), numbers 41 to 44), and they are in the pack since `18d3ddb`; none was refused.

| | |
|---|---|
| Abilities | all 11 new, 5 swapped and 3 changed ones are in, with own names and texts, and each was seen in a match; Heavy Bolter Retributors and Canoness have lost their Stealth |
| Computer player | used every one that has to be used; the commanders' equipment was bought for it by order |
| Archangel | on sale at the headquarters for 1200 requisition and 150 power, not in the lobby, not for the computer player; bought and on the field in a match |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the matches showed (`--census`); 96 pictures, 63 of them sculpted for this pack; 91 of the 96 were shown in the matches |
| Names | the table "Names left over" is in; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem; `tools/selftest.py`: 321 of 321 |
| Prices | Battle Sisters 8 % up, Celestians and Vanguard Penitent Engine 10 % up, as approved |
| Simulator | +5 % (±1) against all four stock factions, before +8 %; early +3 % (before +9 %), late +8 % (before +8 %) |

![Wargear of Canoness, Confessor and Penitent Engine; research; Living Saint, Canoness, Battle Sisters, Legatines](https://raw.githubusercontent.com/narfman0/dow4-sisters/main/docs/panels.jpg)

**Different from the plan, or worth knowing:**

- **The simulator says +5 %, not the +3 % the proposal expected.** Late in a match it is still +8 %, because Legatines are stronger with the sword than with
  the gun. Raising their price by 10 or 20 % brings the total only to +4.7 and +4.5 %, less than the simulator can tell apart, so it was not done. It
  knows neither squads that start in melee nor silent guns; both, and the Retributors' lost Stealth, were put in by hand for this figure. No ability,
  bought weapon or commander is in it.
- **The Legatines' two swords** needed a small addition to the plugin: in `units.json` `use`, `silent` now works too. One Legatine then strikes with 2 times
  the damage (burning), or 1.5 times and 2 more armour penetration. She looks like the others.
- **The Living Saint does not turn into a hologram** when *Miraculous Intervention* saves her: she looks as always and folds her wings.
- **The Archangel's condition is missing:** he can be bought from the start, not only after the third production building is upgraded. That condition is
  to come for all primarchs together.
- **Names of decision 4 are in already** (Chainsword and Inferno Pistol, Blessed Chainsword, Relic Plasma Pistol), the figures are not. If he turns the models down,
  these names go back.
- **Battle Sisters have six places in the panel**, as the Chaos Space Marines, where the sixth was tried with mouse and key.
- **96 pictures instead of 101:** some things share one.

**Seen in the game** (five runs in `out/runs/`, scripts, film and pictures in `out/passes/sob/` on `ai`; no plugin fault and no `SimulationException` in any of them; plugin `efe22631`,
built from `3f514b5` of `main`; pack `92fb7c7`, the film on the trial copy with the four models, whose abilities, names, prices and icons are the same):

| Run | What |
|---|---|
| `sobpass-film` | 18 scenes on open ground: each of the 14 active ones started once by a player's order, the three passive ones ran, and the Legatines walked up and fought by hand. After it the four bought weapons on their models and both Legatine swords. Film: `film/film.mp4` |
| `sobpass-panels` | Every unit and commander with buttons and tooltips, wargear menus, research, *Lightning Strike* and *Divine Wrath* in the bar |
| `sobpass-ai` | Computer player, won. Of the new, swapped and changed ones it used all but Purging Heat, Angel's Fury and Whirling Saws; the Living Saint's miracle, which works by itself, was not needed |
| `sobpass-final` | Silent guns, both swords bought, the Archangel bought, the Living Saint struck down twice, *Holy Edict* and *Divine Guidance* in the bar |
| `sobpass-last` | Computer player against a stronger enemy, won: Purging Heat, Angel's Fury, Whirling Saws, Final Penance and Penitent Rush. *Acts of Faith* and *Descent of the Legatines* in the bar |

Measured in these runs:

- **Damage taken:** Steadfast Faith x0.70, Smoke Launchers x0.65, Sacred Guardians and Angelic Presence x0.90 on the Sisters near, Final Penance and Agony Unleashed x1.20.
- **Way:** Penitent Rush 29 m, Zealous Charge 31 m. **Whirling Saws:** the engine walks up to the enemy first; a squad of Orks lost 426 health in that second.
- **Miraculous Intervention:** at a deadly blow the Saint stayed alive with her weapons off for 20 s, then had her full 2200 health and could fight again. A second blow
  30 s after the first killed her.
- **Guns that are off:** Legatines (the bought ones too), Repentia, Arco-flagellants, Living Saint. **Not hidden:** Heavy Bolter Retributors, Canoness.

**Not proven:** Miraculous Intervention while the Saint leads a squad (the stock ability should take her out of it first; the test order addressed the wrong
Saint); how much Suppressing Fire, Captive's Scream, Purging Heat, Missile Salvo, Angel's Fury, Storm of Retribution, Fiery Sermon and Hunt the Heretic change (the log
says that they run, nobody measured the effect); the balance: both opponents were weaker, and the pack stood there with a ready army. Not shown on screen: the pictures of
Canoness's Retinue, Confessor's Flock, Saint's Protection, the listening post's third stage, and the Rocket Pod, which no unit has. Palatine's and Living Saint's wargear menus were
not photographed. Nobody clicked a button with a mouse.

**A matter of taste:** Suppressing Fire and Captive's Scream light up the whole place in red for about a second, Storm of Retribution and Fiery Sermon in gold. That is the
look of the stock abilities they come from. The buffs on oneself show nothing on the unit.

**The matches again:** `film.sh`, `panels.py`, `ai.sh`, `final2.sh`, `last.sh` in `out/passes/sob/`.

## Summary

- **The idea behind it:** faith makes them stand, penance makes them burn. No Sister hides, and nobody shoots a gun she does not carry.
- **New (11):** Battle Sisters *Steadfast Faith*, Repentia *Final Penance*, Heavy Bolter Retributors *Suppressing Fire*, Melta Retributors *Purging
  Heat*, Legatines *Angel's Fury*, Penitent Engine *Penitent Rush*, Immolator *Smoke Launchers*, Exorcist *Missile Salvo*, Celestians *Sacred
  Guardians* (passive), Arco-flagellants *Hunt the Heretic* (passive), Archangel *Angelic Presence* (passive).
- **Swapped (5):** Penitent Engine *Whirling Saws*, Vanguard Penitent Engine *Agony Unleashed*, Incarcerator *Captive's Scream*, Canoness *Storm of
  Retribution*, Living Saint *Miraculous Intervention*.
- **Changed (3):** Legatines fight with their swords; the computer player uses the Confessor's charge, and his sermon in melee too.
- **Kept:** Dominions, Seraphim, everything of the Palatine, all other commander abilities; some get a better name. *Litany of Hate* becomes *Litany
  of Castigation*.
- **The player loses:** Stealth on Retributors, on the Canoness and on her squad, the Legatines' shooting, the grenade launchers of the engines and
  the Incarcerator, the Saint's faster casting.
- **Icons:** 101 pictures. 48 upgrades and 6 stratagems drawn for this pack, 19 shared ones for research, 28 for abilities (18 shared signs). No
  Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Legatines carry only a great sword, but by the tables they stand up to 50 m off and shoot storm bolters nobody sees. Make them walk up and use the sword? The invisible pistols and bolters of Repentia, Arco-flagellants and Living Saint fall silent too. | **Yes.** It is the worst misfit in the pack. Same plugin addition as the Death Guard's decision 1. The two guns a Legatine can buy become two better swords. Without it everything stays, and you can already switch a squad to melee yourself. |
| 2 | Heavy Bolter Retributors and the Canoness are invisible from a distance, like the donor's snipers. Take that away? She can then buy a war cry for the army in place of Stealth for her squad. | **Yes.** Heavy bolters do not sneak, and a Canoness leads from the front. Both lose protection; if she dies too fast in the test, she gets more health. Same plugin addition as the Chaos Space Marines' decision 1; without it both stay hidden and get the new abilities all the same. Dominions keep Stealth. |
| 3 | The Living Saint's *Miraculous Intervention* only makes her attack and cast faster. Make it a real miracle: when she would fall, she cannot be hurt, heals to full and fights on, at most every 3 minutes? | **Yes.** Coming back is what a Living Saint is known for. Same price. The look comes from a Necron hologram; you see it on film first. |
| 4 | Show the bought weapon? | **Yes.** A conversion, no new art; the source models have the parts: chainsword and inferno pistol for the Superiors of Battle Sisters and Seraphim, a chainsword for the Palatine, a plasma pistol for the Canoness. You get pictures first. Without it the names marked "4" below stay as they are. |
| 5 | This is the strongest pack of all: +9 % in the simulator (stock Space Marines +4 %), +8 % (±7) in real fights. Raise prices? | **Yes:** Battle Sisters 8 % up (340 to 368 requisition), Vanguard Penitent Engine 10 % (470 to 517, power 40 to 44), Celestians 10 % (500 to 550, power 20 to 22), who also pay for their new passive ability. With decisions 1 and 2 the simulator then says +3 %, without them +4 %. It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. **Flamer Sisters** have model, numbers and name, but no
building makes them: that is the Chaos Space Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Dominion Squad | "Stealth": unseen from a distance | yes: they go ahead of the army | Keep. |
| | bought, one of two: "Simulacrum Imperialis" (+8 % Faith) or "Hospitaller" (lost members come back, free) | yes | Keep. |
| Battle Sister Squad | "Frag Grenades"; "Supercharged Plasma" with one of the Superior's weapons | yes | Keep. The second is renamed Searing Shot. |
| | nothing of their own | - | **New: Steadfast Faith.** 8 s of -30 % damage taken, cd 45. |
| Sisters Repentia | only the Mistress' "Supercharged Plasma" | - | **New: Final Penance.** 8 s of +30 % damage and +25 % speed, but they take 20 % more damage. cd 40. Those who become Seraphim swap it for the jump. |
| Seraphim Squad | "Jump Pack", 50 m, cd 25 | yes | Keep. |
| Celestian Squad | nothing | - | **New, passive: Sacred Guardians.** Sisters within 20 m take 10 % less damage. Several squads count once. |
| Heavy Bolter Retributors | "Stealth" | no | **Removed** (decision 2). |
| | nothing else | - | **New: Suppressing Fire.** Enemies within 45 m: -30 % speed, -15 % damage for 8 s, cd 45. As the Guard's Heavy Weapons Team. |
| Melta Retributors | nothing | - | **New: Purging Heat.** 8 s of +25 % damage and +4 armour penetration, cd 40. The numbers of the Guard's Storm Assault. |
| Legatines | shoot storm bolters they do not carry | no | **Changed:** they fight with the sword (decision 1). |
| | nothing to use | - | **New: Angel's Fury.** 8 s of +40 % speed and +15 % damage, cd 40, to reach the enemy. The numbers of the World Eaters' Howling Rush. |
| Arco-flagellants | nothing | - | **New, passive: Hunt the Heretic.** +50 % damage to retreating enemies. As the Chaos Bikers' Run Them Down. |
| Penitent Engine | "Frag Launcher" with the first weapon pattern | no: it has saws and flamers | **Swap: Whirling Saws.** Area damage 60 within 12 m, knocks enemies down, cd 30. |
| | "Plasma Overcharge" with the second | the effect fits, the name does not | Keep, renamed Melta Blast. |
| | nothing else | - | **New: Penitent Rush.** Charge up to 35 m, knocks enemies down, cd 35. The numbers of the Defiler's Claw Rush. |
| Vanguard Penitent Engine | "Frag Launcher" | no | **Swap: Agony Unleashed.** 8 s of +50 % attack rate, but it takes 20 % more damage. cd 45. The Chaos Dreadnought's Fire Frenzy; here it is the pilot's pain. |
| Immolator | nothing | - | **New: Smoke Launchers.** 8 s of -35 % damage taken, cd 45. As the Chaos tanks. |
| Exorcist | nothing | - | **New: Missile Salvo.** 8 s of +35 % attack rate, cd 40. As the Tau's Sky Ray. |
| Incarcerator | "Frag Launcher" | no: it carries a caged daemon | **Swap: Captive's Scream.** Enemies within 50 m deal 20 % less damage for 8 s, cd 45. |
| | "Plasma Overcharge" | yes | Keep. |
| Flamer Sisters | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Purging Heat: [flamer-squads.md](flamer-squads.md). |

Celestians and Arco-flagellants have no upgrade slots, so their passive abilities have no button. The units' descriptions will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Archangel | "Hymn of Battle": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. |
| | "Crusader's Charge": 52 m, three charges | yes | Keep. |
| | nothing passive | - | **New, passive: Angelic Presence.** Sisters within 25 m deal 10 % more and take 10 % less damage. The donor's bonus of this kind, "Martial Exemplar", works only in a campaign mission. |
| Canoness | "Stealth" | no | **Removed** (decision 2). |
| | "Retinue: Veiled": her squad is unseen from a distance, bought | no | **Swap: Storm of Retribution.** Sisters within 30 m attack 25 % faster for 10 s, cd 50, for the same price (decision 2). The numbers of the Farseer's Guide. |
| | "Condemning Shot", "Condemning Shot: Honed", "Melta Charge", "Vigilance", "War of Faith", "Marked for Judgement", "Canoness's Retinue" | yes | Keep. |
| | "Combi-plasma: Overcharge" | the effect fits, the name does not: she carries a pistol | Keep, renamed Plasma Pistol: Overcharge. |
| Confessor | "Litany of Hate": he deals more melee damage, bought | the effect fits, the name is the Space Marines' | Keep, renamed **Litany of Castigation**. |
| | "Litany of Faith": 40 % less damage taken within 30 m for 10 s, bought | the same: it is the stock game's own name | Keep, renamed Litany of Protection. |
| | "Zealous Charge": 50 m, cd 30, bought | yes | **Changed:** the computer player may use it; in the stock game it never does. As the World Eaters. |
| | "Fiery Sermon": +40 % damage within 30 m for 10 s, bought | yes | **Changed:** the computer player uses it in melee too. As the World Eaters. |
| | "Fire of Faith", "Confessor's Flock", "Litany of Zeal", "Litany of Martyrdom", "Spirit of the Martyr", "Fear of Judgement" | yes | Keep. |
| Living Saint | "Miraculous Intervention": +50 % attack rate, abilities ready 30 % sooner, bought | no: that is no miracle | **Swap, name kept:** when she would fall, she cannot be hurt and heals 100 health a second until she is whole, at most every 180 s (decision 3). |
| | "Wrath of the Saint", "Wrath of the Saint: Lightning", "Ardent Blade", "Shield of Faith", "Saint's Protection", "Saint's Protection: Zeal" | yes | Keep. |
| Palatine | "Rallying Cry", "Holy Dread", "Palatine's Guard", "Guard: Unbroken", "Armour of Martyrs", "Blessed Plate", "Righteous Wrath", "Emergency Withdrawal", "Fire Overwatch" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. "4" = only with decision 4.

| Where | Now | New | Why |
|---|---|---|---|
| All vehicles, the button for fast repair | Power of the Machine Spirit | Rites of Mending | the donor's word; the check skips it, as the CSM proposal says |
| Dominions, tooltip of the Simulacrum | Dominion Squad Comms Array | Simulacrum Imperialis | the name its upgrade has |
| Living Saint, tooltip of the bought lightning | Wrath of the Saint | Wrath of the Saint: Lightning | the same |
| Living Saint, texts | "psychic attack", "Powerful psyker", "for him" | "holy light", "Wields holy light", "for her" | she is no psyker, and no man |
| Palatine, text of Righteous Wrath | "Reduces all damage taken" | "Increases damage dealt" | a mistake of the stock game |
| Confessor, text of Fiery Sermon | "Increases ranged damage" | "Increases damage" | by the game's data it counts for every weapon |
| Upgrade that turns Repentia into Seraphim | Seraphim Chainswords | Redeemed as Seraphim | that is what it does; "Can equip Jump Packs" becomes "Can be redeemed as Seraphim" |
| Superiors of Battle Sisters and Seraphim, against armour | Power Maul and Plasma Pistol | Chainsword and Inferno Pistol | 4 |
| Mistress of the Repentia, both weapons | Power Maul and Plasma Pistol; Power Sword and Hand Flamer | Barbed Whips; Searing Whips | she carries two whips and nothing else |
| Palatine, weapon against vehicles | Power Maul | Blessed Chainsword | 4 |
| Canoness, third gun | Combi-plasma | Relic Plasma Pistol | 4; same rule as the approved Relic Bolt Pistol |
| Legatines' bought weapons | Heavy Flamer; Blessed Angel Sword | Burning Angel Sword; Blessed Angel Sword | with decision 1; one Legatine then strikes harder, against infantry or against armour |
| Vanguard Penitent Engine, gun against vehicles | Twin Autocannon | Melta Cannons | the model has no autocannon |
| Small turret's upgrade | Twin Lascannon | Heavy Inferno Cannon | the name the gun itself has |
| Heavy Bolter Retributors, role and description | Sniper Infantry, Invisible at a distance | Fire Support Infantry, Slows and weakens enemies | with decision 2 |
| Legatines, description | Good versus all targets | Excels in melee | with decision 1 |
| Canoness, description | Invisible at a distance | Strengthens ranged squads | with decision 2 |
| Penitent Engine, Incarcerator, description | Can launch grenades | Can charge; Weakens enemies | |
| Research with a I but no II | Zealous Advance I, Sanctified Wargear I | Zealous Advance, Sanctified Wargear | |
| Stratagem, reinforcements | Legatines Reinforcements | Descent of the Legatines | clumsy |

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Suppressing Fire, Purging Heat, Angel's Fury, Missile Salvo, Penitent Rush, Captive's
  Scream, Sacred Guardians, Angelic Presence, Storm of Retribution.
- **Not tried yet:** more damage taken as the price of a bonus (Final Penance, Agony Unleashed), Steadfast Faith and Smoke Launchers, Hunt the Heretic,
  Whirling Saws on a walker, Miraculous Intervention outside the Necrons, taking Stealth away, squads that start in melee.
- **Whirling Saws:** the computer player would wait until the engine is held in melee, which cannot happen to it. It gets another trigger.
- **Miraculous Intervention** takes her out of the squad she has joined, and she is helpless while she heals (about 20 s from nothing to full).
- **The Legatines' two swords** come from the table made for the Guard, which so far has only brought in other factions' models. If it does not take a
  copy of the Legatine herself, both upgrades leave the menu.
- **The computer player** buys and moves Legatines as shooters, and nobody knows yet how it copes when they fight by hand. The test will show it.
- **Decision 5:** early in a match the pack then stands at +1 %, late at +6 %, because Legatines are stronger with the sword than with the gun. If a
  match says the same, their price goes up, not the Battle Sisters'. The simulator counts neither the new abilities nor commanders.
- **Too much protection at once:** Steadfast Faith, Sacred Guardians, Litany of Protection and the Archangel can come together. If nothing dies any more,
  Steadfast Faith goes down first.
- **The research Vanguard Tactics**, for units with Stealth, helps only the Dominions after decision 2. It stays, with its text.
- **The charges of Confessor and Archangel** are stock and tear a commander from the squad he has joined. The Confessor moves like a bike and only
  Arco-flagellants can join him, because his donor rides one; our model walks. Not changed here.
- **Decision 4 on your machine:** your better Superiors, Canoness and Palatine from Battlesector have no such second weapons yet. The pack's own model
  would stand beside them once the weapon is bought.
- **Hand flamers** of the Superiors cannot be shown: their source models have none.
- **The Immolator** shoots 55 m far with flamers, by its donor's gun. The tables cannot give it a shorter reach. Not changed here.
- **The computer player** does not buy the Archangel, so the test has to put her on the field.
- **Looks:** the buffs on oneself show no effect of their own, except the Smoke Launchers: [abilities-plan.md](../abilities-plan.md#smoke-30-december).
- **Considered, left out:** a squad called by the Confessor, as Chaos has it (the only one that suits him is the Arco-flagellants, too much for free);
  taking the Palatine's withdrawal away; a second ability for the Seraphim; healing for the Celestians (it would work unasked and cost price).

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" = drawn once for all packs, coloured per pack.

**Look:** black and steel plates, white cloth, deep red, old gold trim, and a warm candle-gold glow. Stratagem sky: black to deep red with golden light.

### Upgrades: 48 pictures, own, from 35 sculpts

| Group | Pictures |
|---|---|
| Points (6) | Listening Post I to III: one shrine post with stage marks; Plasma Generator I to III: one generator with stage marks |
| Buildings (3) | expanded building (one picture on all three that train units); heavy inferno cannon; heavy flamers |
| Tanks (4) | Immolator: heavy flamers (the turret's sculpt); Exorcist: organ pipes with missiles; Incarcerator: the cage, once in plasma glow, once in lightning |
| Superiors (2) | chainsword with inferno pistol; power sword with hand flamer |
| Battle Sisters (3) | bolter with drum, bolter with scope (one sculpt); grenade launcher |
| Retributors (3) | heavy bolter with prayer strips, Condemnor boltgun; multi-melta |
| Legatines (2) | angel sword, plain and burning (one sculpt) |
| Penitent Engines (4) | saw blade; melta jet (on both engines); heavy flamers (the turret's sculpt) |
| Canoness (8) | weapons: bolt pistol, plain and with crossbow (one sculpt), plasma pistol; bonuses: Canoness's Retinue, Condemning Shot: Honed, War of Faith, Marked for Judgement, Vigilance |
| Confessor (6) | mace; bonuses: Litany of Castigation, Litany of Zeal, Litany of Martyrdom, Spirit of the Martyr, Fear of Judgement |
| Living Saint (1) | lance |
| Palatine (6) | weapons: blade, chainsword and inferno pistol (both from the Superiors' sculpt); bonuses: Armour of Martyrs, Blessed Plate, Righteous Wrath |

The other two open upgrades take the sign of their ability: *Stealth* and *Storm of Retribution*. If you turn down decision 2, Retinue: Veiled takes
`abi_stealth`. The Inquisition, still to come, can take over the bolters, the melta and flamer weapons, the grenade launcher and the
generator in its colours.

### Research: 19 pictures from 16 signs, all shared

The same 19 as all ten Space Marine packs, explained in the [CSM proposal](csm.md). Here on:

| Sign | Research | Sign | Research |
|---|---|---|---|
| `armour` | Blessed Ceramite | `veteran` | Veteran Sisters, Armoured Wrath |
| `armour_heavy` | Icons of Protection | `attack_all` | Sanctified Wargear |
| `health` | Dominion's Resolve, Reinforced Bulwarks | `stealth` | Vanguard Tactics |
| `health_heavy` | Penitent Fervour | `contempt` | Burning Hatred |
| `guard` | Blessed Vestments | `reserve` | Reserve Capacity |
| `melee` | Arco-flagellant Stimulants | `gate` | Shrine Capacity |
| `speed_squad` | Convent Muster, Legatine Muster | `reserve_speed` | Lightning Deployment |
| `capture` | Zealous Advance | `xp` | Reliquary Blessings |

### Stratagems: 6 pictures, own

| Stratagem | Subject |
|---|---|
| Lightning Strike | fighter diving, bombs falling |
| Divine Wrath | pillar of golden fire from the clouds |
| Acts of Faith | praying hands in a ray of light |
| Holy Edict | sealed scroll in flames |
| Divine Guidance | open eye over a candle |
| Descent of the Legatines | winged great sword, point down |

### Abilities: 28 pictures

18 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Stealth |
| `abi_regrow` | figure rising out of a broken one | Hospitaller |
| `abi_income` | the research sign's drop | Simulacrum Imperialis |
| `abi_grenade` | grenade | Frag Grenades |
| `abi_shot` | muzzle flash | all overcharged shots, Condemning Shot |
| `abi_missile` | missile, nose up | Rocket Pod (in the tables, no unit has it now) |
| `abi_strike` | blade through a plate | Purging Heat |
| `abi_frenzy` | three quick strokes | Final Penance, Agony Unleashed, Missile Salvo, Storm of Retribution |
| `abi_dash` | runner with speed lines | Angel's Fury |
| `abi_leap` | arc with landing mark | Jump Pack, Redeemed as Seraphim |
| `abi_blink` | figure, faded and solid | Emergency Withdrawal |
| `abi_charge` | wedge breaking a line | Penitent Rush, Zealous Charge, Crusader's Charge |
| `abi_sweep` | blade in a circle | Whirling Saws |
| `abi_screen` | shield in a haze | Steadfast Faith, Smoke Launchers, Litany of Protection, Shield of Faith |
| `abi_weaken` | broken blade in a ring | Suppressing Fire, Captive's Scream, Holy Dread |
| `abi_rally` | raised blade with rays | Hymn of Battle, Rallying Cry, Fiery Sermon |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Melta Charge |

10 own: Wrath of the Saint (a hand of light), Wrath of the Saint: Lightning, Ardent Blade (a sword in flames), and in a hexagon as lasting bonuses:
Miraculous Intervention (a winged figure rising), Saint's Protection, Saint's Protection: Zeal, Palatine's Guard, Guard: Unbroken, Fire of Faith,
Confessor's Flock. Angelic Presence takes the picture of Fire of Faith if the panel shows it. Ground for the others: the dark disc with a glowing rim
from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
