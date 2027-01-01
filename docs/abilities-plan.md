# Abilities that fit the lore

Owner's request, 2026-12-29: every unit gets abilities that fit its lore, in the end for all 15 packs. This page is the
plan for it: how the plugin does it, the Tyranid table (first pack), what is proven, and how the next pack is done.
It changes the earlier rule in [faction-plan.md](faction-plan.md) that ability mechanics stay the donor's.

**Historical design and test notes (pre-0.7.0).** The [current Tyranid roster and abilities](https://github.com/narfman0/dow4-tyranids#roster) supersede the original table below. The flying broods are no longer available.

## 1. Tyranids: the table, as built

"Now" is what the unit had before, with the Ork name the player saw. A unit marked "Leave" or "Keep" is unchanged but for its texts. Numbers: cd = cooldown in seconds, m = metres.
Everything is taken from a stock ability of some faction, with its own numbers, name and text.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Termagants | grenade with the squad-leader upgrade ("Throw Stikkbomb") | half | **New, passive: Restless Brood.** Lost members come back one by one, free (one per 9 s). Grenade kept, renamed Spore Sac. |
| Hormagaunts | the same grenade | no | **New with the leader upgrade: Leaping Assault.** Jump onto the enemy, 25 m, cd 35. Grenade **removed**. |
| Rippers | "Repair": heals vehicles and buildings | yes | Keep, renamed Knit Flesh. |
| Genestealers | nothing | - | **New: Tearing Frenzy.** 8 s of +25 % attack rate and +3 armour penetration, cd 35. |
| Tyranid Warrior Brood, Tyranid Warriors | nothing | - | **New, passive: Synaptic Web.** Tyranids within 20 m: +10 % damage dealt, -10 % damage taken. Several webs count once. |
| Gargoyles | "Rokkit Jump" | yes | Keep, renamed Swooping Dive. |
| Raveners | "Stikka Throw", an explosive spear | no | **Swap: Burrow.** Gone, and up again at a place within 45 m, cd 40. |
| Zoanthropes | "Bitin' Jawz", makes a green jaw that runs at the enemy | no | **Swap: Mind Lance.** One strong psychic hit (540) on a target within 50 m, cd 30. |
| Carnifex and Norn | nothing | - | **New: Battering Charge.** Charge up to 35 m, knocks enemies down, cd 35. |
| Harpy | nothing | - | **New: Shrill Cry.** Enemies within 50 m deal 20 % less damage for 8 s, cd 45. |
| Biovore | nothing | - | **New: Birth Spore Mines.** A group of Spore Mines beside it, cd 70. |
| Lictor | "Mekaniak Repair" | no | **Swap: Scent Trail.** Tyranids within 25 m: +20 % speed, +15 % damage for 10 s, cd 45. Rippers stay the healers. |
| Trygon | "Superfuelled Boiler" (charge) and "Try Dat Button!" (faster fire, hurts itself) | charge yes, button no | Charge kept, renamed Undermining Charge. **Swap** the button for **Static Discharge**: area damage 56 within 15 m, vehicles stopped 4 s, cd 45. |
| Spore Mines | run at the target and blow up | yes | Keep. |
| Old One Eye | nothing | - | Leave: the unit has no upgrade slots, so it would get no button. |

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Hive Tyrant | "I'm Outta 'Ere": drops bombs and teleports home, cd 120 | no | **Swap: Hive Will.** Tyranids within 30 m: +30 % damage, +20 % speed for 10 s, cd 45. He loses the escape. |
| | "Flashy Stikkbombz" | no | **Swap: Mind Shriek.** Enemies within 30 m deal 35 % less damage for 10 s, cd 50. |
| | "Eat Dakka!", "Might is Right", "'Ard as Nails", "Kunnin' but Brutal", "Youz Fight For Me Now!" | the effect fits, the name does not | Keep, renamed Living Hail, Scything Sweep, Living Shield, Run Them Down, Guiding Mind. |
| Broodlord | "Beastly Rage": +50 % damage around him, more Waaagh! | yes | **Changed:** Waaagh! part out, renamed Brood Fury. |
| | "Beastgob": makes a Bomb Squig horde | no | **Swap: Unseen Approach.** Vanish and appear within 45 m, cd 45. |
| | "Beastchoppa Swing", "Cybork Strength", "Bosspole", "Da Old Ways" | the effect fits | Keep, renamed Whirling Claws, Crushing Grip, Brood Bond, Hunt as One. |
| Swarmlord | "Beastly Rage" | yes | **Changed:** Waaagh! part out, renamed Rising Frenzy. |
| | "Beastgob", "Single-Minded Predator", "Ferocious Roar", "Bigkilla Boss", "Bosspole" | the effect fits | Keep, renamed Birth Spore Mines, Devour, Numbing Roar, Hardened Broods, Brood Bond. |
| Neurothrope | "Bitin' Jawz" | no | **Swap: Mind Storm.** Psychic lightning, area damage 80, 50 m, cd 25. |
| | nothing passive | - | **New: Synaptic Web**, as the Warriors. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

What the player will notice:

- **Pictures:** every ability has one of the pack's own since 2026-12-30 ([passes/tyr.md](passes/tyr.md)).
- **Effects and sounds** are stock too, and an ability from another faction may show no effect at all (section 3).
- **Yellow rings** under squads inside a Synaptic Web: probably the game's own mark for a buff. They were not there without the table.
- **Strength:** eight kinds of unit and the Neurothrope gain something for free. Both kinds of Tyranid Warriors cost 1.2 times as much for it (section 3, balance).
- **Leader upgrades** need the squad's first veterancy level, a stock rule: Hormagaunts leap only after that.

## 2. How the plugin does it

`units.json` of a pack takes a table `"abilities"`; code in `plugin/Abilities.cs`, key list at its top. A pack without the
table behaves as before.

```json
"abilities": {
  "abi_ork_mekboy_repair":   { "like": "abi_spm_termcptuniq_battlecry", "radius": 25, "cooldown": 45, "buff": { "AllDamage": 0.15 } },
  "abi_tyr_battering_charge": { "like": "abi_ork_gorkanaut_charge", "give": ["unit_ork_deffdread"], "range": 35, "cooldown": 35 }
}
```

- **A donor ability's id as key** changes the pack's copy of it: numbers only, or with `like` a different stock ability of any
  faction in its place. Whatever gave the unit the old one, unit or upgrade, gives the new one.
- **An id of the pack's own** (`abi_<pack>_...`) is a new ability; `give` lists the units, by the start of the donor unit's id.
- `take` removes an ability a unit has by itself. It does not reach one that an upgrade brings.
- `by` names a donor upgrade that brings an ability. The `give` units are then offered a copy of that upgrade which brings the new
  ability instead. Needed where two squads share an upgrade: Termagants keep the grenade, Hormagaunts get the leap. The copy is
  called `upg_<pack>_<ability>` and needs its name and description.
- Numbers: `cooldown`, `duration`, `radius`, `range`, `amount`, `period`, `charges`, `damage` (a multiplier; also on the
  hit a charge or bite deals by itself), `buff` (the stat
  changes by name, 0 takes one out), `with` (a stat change copied from another stock buff), `stack`, `fallen`, `without` (an action left
  out, such as an effect; since 2026-12-30 also one in a step of the ability, such as its damage), `auto` (when the computer player uses it), `icon`.
- `fallen: true` is for healing given to a squad (new 2026-12-30). Many stock healing abilities stop at what the members still standing can hold; "at 30 %
  health" means one of three stands, so the Possessed got 6 health instead of 500. With it the health goes on rising; the fallen do not get up. [checked,
  `csmpass-heal1` and `heal3`] An `amount` counts per simulation tick, 16 a second, when the period is 0.1 s.
- `smoke: true` shows smoke round the unit for the ability's `duration` (new 2026-12-30, `plugin/Smoke.cs`): section 3, "Smoke". Only for a tank or walker; an
  older plugin leaves out an ability with a key it does not know, so pack and plugin have to be put in together.
- `calls` names the unit an ability brings to the field instead of its own: a donor unit's id or one of the pack's. The game's ability for it
  is `abi_nec_skorpekhlduniq_spawn_skorpekh` (free, cooldown 120 s, the squad appears 10 m in front, the computer player uses it).
- An ability that fires a weapon (`TriggerWeapon` in section 5) finds it by the game's id among the unit's weapons. Since 2026-12-30 such a weapon is
  not copied when the unit's `damage` or `ap` is scaled, so the button works on a scaled unit too; the shot deals the game's damage.
- An extra unit of the pack shares its donor's id. To leave it out of a `give`, name the pack's own id there (`unit_gua_ironstrider`: the Scout Sentinel,
  not the Chimera). `drop` with `*` leaves the slot of an ability the pack gives itself.
- Texts go into `names.json`: `tooltip_abi_<pack>_<ability>_title` and `_content`. When an upgrade brings the ability, its
  `upg_<pack>_..._name` and `_description` too.

What was learned from the game:

- **An area bonus cannot shorten waiting times.** The game applies `AbilityCooldownSpeedMultiplier` to one unit, a whole player or by unit type, never to
  an area round somebody. [read in the code, `StatsSystemsCenter`; Thousand Sons' pass]
- **Shares of damage taken add up**, they are not multiplied, but at least 10 % of every blow gets through, whatever armour and bonuses come to together. The
  stock Lion's battle cry (-80 % within 30 m) with two area bonuses of -10 % gives `x0.00` in the `damage taken` lines of `[Test] AbilityLog`: that is the bonuses'
  sum, before the minimum. A unit there still lost exactly 20 health to a blow of 200, with armour 3 to 9, pierced or not. So `x0.00` is no fault and no
  reason to lower a number; it means that a further bonus on that unit is wasted. The order `hit unit damage [ap]` in `PlayerOrders` measures it. [checked, run `tsopass-least`]
- **An ability alone has no button.** Given as a plain entry on the unit it works and the computer player uses it, but the
  unit panel only draws abilities that sit in an upgrade slot (seen in run `abi-01`). So `give` adds a slot that comes
  filled, as the Gorkanaut has for its charge (more than five places: [unit-panel.md](unit-panel.md)). A unit without upgrade slots gets the plain entry, and the log says "no button".
- **The computer player needs a fitting `AutoAbilityInfo`.** It holds the distance at which it looks for a target. `melee_damage`
  on an ability used on oneself (reach 0) is never triggered; `aoe_debuff` looks only at 70 % of the ability's radius, too
  near for a unit that shoots from far away. `melee_damage` looks at half the reach and only while held in melee: at 6 m of reach it was
  never used. `ranged_damage_model_count_prio` looks at the whole reach and cured four abilities. `gorkanaut_selfDmgBuff` (an enemy within 52 m, in combat) suits both cases.
  For a bonus on oneself of a unit that shoots from farther away take `allied_target_buff`: whenever the unit fights, at any distance. [checked, `eldpass-ai2`: Dark Reapers at about 80 m]
- **The computer player buys by list.** Each phase of its plan has required and optional unit upgrades, by id. Commanders' equipment is
  only on the optional list, which it starts on with a full army and its required upgrades bought. That list never held a pack's ids;
  now it does, for packs with this table (`plugin/Ai.cs`, `OptionalUpgrades`).
- **Several squads with the Skorpekh aura count once, measured** (Purifying Fire; also Creeping Rot and Burning Aura): with `stack: false` one blow does the same on a target beside one
  squad and beside three, 2 armour less, though the game lists up to nine entries. The entries come from the members, so do not read the `buffs` line as a sum. [checked, `inqpass-final`]
- **A repair on a commander works only while he walks alone** (`abi_adm_datasmith_repair` on the Iron-master). Joined to a squad it heals nothing: with the stock reach of 0.5 m the squad never
  gets near enough to begin, with `"range": 6` it begins on the way, walks on past the vehicle and is out of reach at the first healing step. Say so in the ability's text.
  When measuring it, look who else repairs: an allied Datasmith healed the same vehicle. [checked, `votpass-panels`, `votpass-final`]
- **Area buffs that count once** (`stack: false`) work only for armour, damage taken, speed and the damage stats: the game
  has no code for the others. It also passes over a buff that is marked as a whole as "processed by its owner" (`abi_spm_termcptuniq_offense_debuff`,
  `..._battlecry`): with `stack: false` such a copy did nothing to damage taken, armour or speed until 2026-12-30, now the plugin moves the mark
  (run `taupass-final`). `[Test] AbilityLog` logs each unit whose share of incoming damage changes, so an effect like this can be read off.

Tools: `tools/ability_list.py` (the list in section 5), `tools/ability_match.sh` (one match with chosen units and enemies next to
them, logs who uses what), `[Test] AbilityLog`, and `tools/pack_check.py`, which checks the table and finds missing texts.

## 3. Proven and not proven

In a match (game Patch 2, sandbox on `ai`, computer player on the Tyranid slot; the units stood ready beside the base
with Orks next to them, so this shows that the abilities work, not how often they come up in an ordinary match).
Run folders are in `out/runs/` of the main checkout:

| Run | What | Result |
|---|---|---|
| `abi-01` | first draft, new abilities as plain entries | used by the computer player, but no button; Tearing Frenzy and Shrill Cry never used (wrong `auto`) |
| `abi-02` | new abilities in slots of their own, `auto` corrected | every new or swapped ability used at least once except the two below; buttons with icon and key on seven panels (`factions/select_*.png`) |
| `abi-03` | the finished draft with all texts (DLL sha256 `43da3762...`) | match won in 180 s, no plugin fault, own name and text for every new or swapped ability on screen |
| `abi-04` | the Tyranid pack of `main` without the table, same plugin | no rule applied, only the Ork abilities used, no plugin fault |
| `abi-05` | the finished draft, plugin merged with 0.4.7 (DLL sha256 `db882365...`) | match won in 178 s, no plugin fault, all 18 rules loaded; every new or swapped ability used, except the two below |
| `abi-06` | short run of the committed plugin (`559c212`, with the pack icons of `bd8804a`; DLL sha256 `de4c7aed...`) | same abilities used, no plugin fault; stopped by its time limit |

Static Discharge was used in `abi-01`, `abi-02` and `abi-05`, not in `abi-03`.

After the owner's yes (2026-12-29), with the finished pack:

| Run | What | Result |
|---|---|---|
| `abi-09` | computer player, bought leader upgrades | match won; two Hormagaunt squads bought `upg_tyr_leaping_assault` and leapt 9 times, Termagants bought theirs and got the Spore Sac |
| `abi-11-player` | a human slot with scripted orders, through the calls behind the game's buttons (`Game.StartUpgrade`, `Game.UseAbility`) | four upgrades bought, 17 ability orders sent on time, none refused by the test; the game started 16. The Spore Sac's order was sent but not started here (target 55 m away); it is seen in `abi-15-film` |
| `abi-12` | computer player with extra money, strong opponents | match won in 12 min; the list of optional upgrades is in the pack's ids; all abilities of the units it had were used |
| `abi-14-film`, `abi-15-film` | every ability by order, filmed on open ground, away from the turrets | film and stills in `out/abilities-film/` (`film.mp4`, 4 min 36 s; `index.txt` has the times); Mind Shriek and Unseen Approach bought first |
| `abi-16`, `abi-17-player` | the same two tests with the plugin as pushed, merged with the primarch and icon work (built from `1491994`, DLL sha256 `91dcf452...`) | match won in 5.8 min, leap and Spore Sac bought and used; the player's orders worked again. Panels: `out/abilities-film/panels.png` |
| `rev-abi-18-ai` | review run, same plugin: the test bought Mind Shriek and Unseen Approach for the computer player | it used them 9 and 10 times; match over after 354 s of play |

No plugin fault in any of these. Measured in the film runs: Mind Lance takes 540 off its target, as set (1400 to 860). Mind Storm
took 508, 568 and 228 off three squads at once, the Spore Sac 269 off one. Lost Termagants come back one at a time.

How it looks:

- **Clear effect:** Shrill Cry and Mind Shriek (red), Hive Will, Scent Trail, Brood Fury and Rising Frenzy (yellow), Static Discharge
  (bright green flash), Mind Lance and Mind Storm (violet sparks), Spore Mines, Synaptic Web (yellow rings under the squads inside it).
- **Weak:** Leaping Assault. The squad glides over the ground in its pose, with dust on landing: the models have no jump
  (the packs over jump troops rise since 0.9.0, [sisters-feedback.md](sisters-feedback.md); the Tyranids were not looked at again).
  The two charges show the run and dust.
- **No effect of its own:** Tearing Frenzy, Restless Brood, Burrow and Unseen Approach. The last two are simply gone and there again,
  with no digging.

Balance (`dow4-balance`, which now counts abilities that work unasked: Synaptic Web and Restless Brood). Strength against the stock
factions for the same money, all +-1:

| Tyranids | all fights |
|---|---|
| before the abilities, old prices | +9 % |
| with abilities, both kinds of Tyranid Warriors at 1.2 times the price | +8 % |
| the same prices without the abilities | +1 % |

So the price takes back what the two passive abilities add. The pack stands where it stood, still above its donor (+3 %). The
simulator cannot judge abilities somebody has to use, commanders (Synaptic Web on the Neurothrope included), or upgrades.

Not proven:

- **A mouse click.** The orders went through the calls behind the buttons, nobody clicked one.
- **The computer player buying Mind Shriek or Unseen Approach.** They are on its list now, but it buys larger squads first and had
  not got to them when the 12 minute match was won. In the same runs the stock Ork players bought no commander's equipment either.
- **The strength of the buffs in a fight.** The numbers were set and read back, only the damage abilities were measured.
- Balance of the abilities somebody has to use: only play can tell.

**Later packs.** Tested: Dark Eldar, [passes/dke.md](passes/dke.md), Tau (8 new, 2 swapped, [passes/tau.md](passes/tau.md)), Chaos Daemons (8 new, 6 swapped, 2 changed, [passes/dae.md](passes/dae.md))
and Imperial Guard (9 new, 7 swapped, [passes/gua.md](passes/gua.md)). The Daemons are the first to use
Creeping Rot (`abi_nec_skorpekhlduniq_auradot_burst`; `radius` does nothing to it, its 15 m stay) and Blind Rage (`..._madness`; `duration` sets only the
time without control, the damage keeps its 30 s).

Built and tested on 2026-12-30, the first on Space Marine rules: Chaos Space Marines (11 new, 1 swapped, [csm](passes/csm.md)). The Noise Marines lost their Stealth, the
Icon Bearer calls Cultists instead of charging, and the Possessed's healing brought the key `"fallen"` (section 2). Its result page ends with a list for the other packs on
these rules.

Built and tested the same day: World Eaters (11 new, 6 swapped, 2 changed, [wea](passes/wea.md)). On a squad Blind Rage needs `"auto": "gorkanaut_selfDmgBuff"`, else
the computer player leaves it alone (the Bloodthirster uses it as it is).

Tested the same day: Thousand Sons (10 new, 3 swapped, [tso](passes/tso.md)), Emperor's Children (10 new, 3 swapped, 2 changed, [emc](passes/emc.md))
and Death Guard (9 new, 1 swapped, 3 changed, [dgu](passes/dgu.md)). **Shares of damage taken add up**: a primarch's Battlecry (-80 %) and bonuses of 20 % together
come to the game's minimum, 10 % of every hit (measured, section 2, "Shares of damage taken add up"). `x0.00` in `AbilityLog` is the buffs' share only.

Also tested: Eldar (10 new, 6 swapped, 1 changed, [eld](passes/eld.md)). A commander who has joined a squad takes orders only through that squad: in a test give the order
to the squad, its list holds his abilities.

Also tested: Inquisition (11 new, 2 swapped, 3 changed, [inq](passes/inq.md)). A match with two slots of the same pack (`tools/box_away.sh`, `LobbySlots=1:inq,3:inq` on
the six-player Labyrinth) shows orders and the computer player at once: `foes <unit> x y 3` puts squads into the computer player's hands.

Also tested: Sisters of Battle (11 new, 5 swapped, 3 changed, [sob](passes/sob.md)). `abi_nec_chronomancuniq_emergencyholo` works on a commander of another faction
and shows no hologram there: at a deadly blow she stays alive, disarmed, and is back at full health after 20 s. The order `hit unit 100000 100` sets it off; `fell` would strike
again and again.

Also tested: Adeptus Custodes (10 new, 8 swapped, 2 changed,
[cus](passes/cus.md); the order `buffs unit` also says how fast its men or its vehicle are now, so a slowing ability can be read off) and Leagues of Votann (13 new, 1 swapped, 4 changed, [vot](passes/vot.md)).

### Smoke (30 December)

![Smoke Barrage and Smoke Launchers](img/smoke.jpg)

*Smoke Barrage* (Guard) and *Smoke Launchers* (tanks of the Guard, the five Chaos Marine packs, Inquisition and Sisters) stand in smoke as long as they protect.

- **How:** the game shows a status by an entry in the effect list of the unit's model. *Smoke Barrage* is the Mechanicus' Shroudpsalm, and only Mechanicus models have an
  entry for that status, a blue mist. Now every man, rider and tank of the Guard has one, with two steam effects the game ships (`Steam_Pressurised_falling_wide`, on tanks
  also `Steam_Pressurised_Base`); the blue mist on Ogryns and others is out. *Smoke Launchers* give the tank the same status for their 8 s. Nothing new is shipped, no number changed.
- **The mist's length:** the game shows its own for 20 s and protects for 15. The Guard's smoke lasts 15. The stock Mechanicus and the Tau keep their mist and its 20 s.
- **Looked at and left:** more than a dozen other smokes of the game. The dark ones cannot be seen on dark ground, the white columns of `Smoke_Exhaust_adm_prod3` hide the squad.
- **Seen** at the usual camera height, protection measured beside it (`damage taken` lines): Guard, `out/runs/smoke-gua3` and `smoke-gua4` (Cadians, Ogryns, Leman Russ,
  Chimera; the smoke goes along with a moving squad and tank); Chaos Predator and Vindicator, `out/runs/smoke-csm4`.
- **The end:** *Smoke Barrage* protects for 15 s; the picture 14.0 s after its start shows smoke on every unit, the one at 16.2 s none (`smoke-gua4`). *Smoke Launchers*
  protect for 8 s; the first picture after the end shows none.
- **Same battle on replay:** `out/runs/smoke-det3`, two Smoke Barrages, 1601 of 1601 ticks the same. No *Smoke Launchers* were ordered in it.
- **Cost:** 14.5 ms a frame with six units in smoke, 10.0 before and 12.0 after it (`smoke-gua4`, one match, 1080p medium, game speed 5).
- **Not seen:** the other six packs (same tanks, same code, tables checked by `tools/pack_check.py`); an ability broken off by a retreat (its smoke is told to stop too);
  a saved game loaded while smoke stands; buildings inside a Smoke Barrage, which show nothing.

## 4. The next pack

Tyranids need nothing more here; their ability pictures are done too ([icons-plan.md](icons-plan.md), [passes/tyr.md](passes/tyr.md)).

1. List what its units have, as in section 1, from the donor's unit data and `tools/ability_list.py`.
2. Fill the table with keep, change, swap, new or remove. Prefer stock abilities with the right effect; check "Needs" in section 5.
3. Show the owner the table before building.
4. Build `units.json` and `names.json`, run `tools/pack_check.py`, then ONE `tools/ability_match.sh` with every changed unit. Look at
   the log for an ability nobody used and at the pictures for effects that carry the wrong faction's look. Equipment a commander must buy
   first: `PlayerOrders="700 grant 9000 5000|730 upgrade <unit>#1 <upgrade>"` buys it for the computer player too, who then uses it.
5. An upgrade that two squads share and that should bring them different abilities needs `by` (section 2). Leader upgrades can only be
   bought from the first veterancy level on: a test raises it with the order `veteran <unit>`.
6. Read the units' short descriptions again: one that names an ability the unit lost is wrong (the Hive Tyrant's "Can teleport to
   safety"). Keep them under about 25 letters, or they run into the portrait.
7. Film each ability: `[Test] UnitFilm` with `unit id=model=ability id>self|enemy|metres[>upgrade[>own units beside it]]`, `HumanPlayer`,
   `AbilityLog`, `UnitFilmFoes`, on open ground (`SpawnPos=-32;-198` on the test map; beside the base the turrets' shots hide everything).
   A weapon that is bought: `unit id=model=bought>upgrade id>model it becomes` shows before, after, a walk and a fight, with `HumanPlayer`; `tools/bought_film.py` cuts it.
   Spells and grenades are refused to a unit held in melee, by the game's own rule. `tools/ability_film.py` cuts film and stills.
8. Run the simulator (`dow4-balance`, `sim/battle.py pack <id>`) and set prices for the abilities that work unasked.

## 5. The stock abilities

Made by `tools/ability_list.py` from game Patch 2. Last Stand and single-mission abilities are left out. "Computer player" is the
stock `AutoAbilityInfo`; "-" means the computer player does not use it by itself. "Needs" says what a unit must have besides.

### Adeptus Mechanicus (31)

| Ability | Kind | Does | Numbers | Computer player | Needs |
|---|---|---|---|---|---|
| `abi_adm_datasmith_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_adm_datasmith_protocol_switch` | MultiStep | switches the attached Kastelans between their two protocols | - | - | nothing |
| `abi_adm_datasmith_repair` | Aid | heals 30 per 0.5 s | reach 0.5 | general_repair | nothing |
| `abi_adm_general_hero_reinforcement` | Aid | heals 1 per 10 s | - | general_reinforce | has it |
| `abi_adm_general_unit_reinforcement` | Aid | brings lost members back, one per 9 s | - | general_reinforce | has it |
| `abi_adm_general_unit_reinforcement_slow` | Aid | brings lost members back, one per 15 s | - | general_reinforce | has it |
| `abi_adm_kastelan_protocol_aegis` | Buff, passive | -20 % damage taken | - | - | nothing |
| `abi_adm_kastelan_protocol_protector` | Buff, passive | +30 % damage dealt | - | - | nothing |
| `abi_adm_knightcastellan_plasmadecimator_supercharged_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 25 | ranged_damage_armor_prio | its weapon |
| `abi_adm_knightcastellan_shieldbreakermissile` | TriggerWeapon | fires a special weapon of its unit once | cd 90 | ranged_damage_armor_prio | its weapon |
| `abi_adm_res_selfrepair_vehicle` | Aid, passive | heals 15 per 1.5 s | - | - | nothing |
| `abi_adm_sicarian_reduce_incoming_meleedmg` | Buff, passive | -10 % melee damage taken | - | - | nothing |
| `abi_adm_skimarshaluniq_attach_buff` | Buff, passive | +25 % damage dealt, -15 % damage taken, armour penetration +2 | - | - | an attached squad |
| `abi_adm_skimarshaluniq_attach_buff_ap` | Buff, passive | armour penetration +1 | - | - | nothing |
| `abi_adm_skimarshaluniq_attach_buff_xp` | Buff, passive | +33 % experience, -15 % damage taken | - | - | an attached squad |
| `abi_adm_skimarshaluniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_adm_skimarshaluniq_aurabuff` | Buff, passive | +25 % damage dealt, -15 % damage taken | reach 20 | - | nothing |
| `abi_adm_skimarshaluniq_hero_reinforcement` | Aid | heals the leader and brings members back | - | general_reinforce | has it |
| `abi_adm_skimarshaluniq_modelincrease` | Buff, passive | +30 % damage dealt, -10 % damage taken | - | - | an attached squad |
| `abi_adm_skimarshaluniq_statboost` | MultiStep | own units 30 s: armour penetration +3, armour +3, +30 % attack rate | cd 2, reach 40 | allied_target_buff | nothing |
| `abi_adm_skimarshaluniq_statboost_addcharges` | Buff, passive | ability charges +2 | - | - | nothing |
| `abi_adm_skorpius_disruptormissile_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 20 | ranged_damage_model_count_prio | its weapon |
| `abi_adm_tchnoarchuniq_attach_buff` | Buff, passive | +30 % attack range, +30 % weapon range | - | - | an attached squad |
| `abi_adm_tchnoarchuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_adm_tchnoarchuniq_electricity` | MultiStep | area damage 1, radius 20, vehicles stopped 4 s | cd 80, reach 20 | aoe_damage_owner_center | nothing |
| `abi_adm_tchnoarchuniq_infoslaveskull` | MultiStep | sends a skull that uncovers the fog and hidden units | cd 70, reach 400, lasts 45 | - | nothing |
| `abi_adm_tchnoarchuniq_overload` | Buff | +30 % damage taken, +40 % damage dealt | - | - | nothing |
| `abi_adm_tchnoarchuniq_repairarm` | Aid | heals 100 per 0.5 s | reach 0.5 | general_repair | nothing |
| `abi_adm_tchnoarchuniq_selfrepair` | Aid, passive | heals 5 per 0.1 s | cd 100 | - | nothing |
| `abi_adm_tchnoarchuniq_servoclaw` | Buff, passive | +30 % damage dealt | - | - | nothing |
| `abi_adm_tchpriestuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |

### Shared (8)

| Ability | Kind | Does | Numbers | Computer player | Needs |
|---|---|---|---|---|---|
| `abi_com_general_hero_reinforcement` | Aid | heals 1 per 10 s | - | general_reinforce | has it |
| `abi_com_general_unit_heal` | Aid, passive | heals 1 per 0.1 s | - | - | nothing |
| `abi_com_general_unit_reinforcement` | Aid | brings lost members back, one per 9 s | - | general_reinforce | has it |
| `abi_com_general_unit_reinforcement_slow` | Aid | brings lost members back, one per 15 s | - | general_reinforce | has it |
| `abi_com_general_vehicle_heal` | Aid, passive | heals 1 per 0.1 s | - | - | nothing |
| `abi_com_general_vehicle_reinforcement` | Aid, passive | heals by itself out of combat | - | - | has it |
| `abi_com_retreat` | Retreat | runs back to a production building | - | - | has it |
| `abi_com_retreat_further` | Retreat | runs back to a production building | - | - | has it |

### Astra Militarum (campaign) (6)

| Ability | Kind | Does | Numbers | Computer player | Needs |
|---|---|---|---|---|---|
| `abi_imp_commander_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_imp_commander_battlecry_multistep` | MultiStep | own units 20 s: -20 % damage taken, +100 % damage dealt | cd 40, reach 40, lasts 20 | general_buff | nothing |
| `abi_imp_commander_global_antiork_buff_new` | Buff, passive | bonus against Orks (campaign) | cd 10, reach 50 | - | nothing |
| `abi_imp_commander_plasma_overcharge` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_armor_prio | its weapon |
| `abi_imp_guardsman_grenadelauncher_special_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 30 | ranged_damage_model_count_prio | its weapon |
| `abi_imp_rogaldorntank_cannon_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 20 | ranged_damage_armor_prio | its weapon |

### Necrons (47)

| Ability | Kind | Does | Numbers | Computer player | Needs |
|---|---|---|---|---|---|
| `abi_nec_chronomancuniq_attach_buff` | Buff, passive | invulnerable save +0.1 | - | - | nothing |
| `abi_nec_chronomancuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_nec_chronomancuniq_boost_cp` | Buff, passive | invulnerable save +0.15; own units: +30 % command points | - | - | nothing |
| `abi_nec_chronomancuniq_emergencyholo` | Aid, passive | invulnerable for a time instead of falling | cd 180 | - | nothing |
| `abi_nec_chronomancuniq_gateway` | MultiStep | invulnerable meanwhile; moves there | cd 75, reach 70 | - | nothing |
| `abi_nec_chronomancuniq_invaderbonus` | Buff, passive | +30 % damage dealt | - | - | nothing |
| `abi_nec_chronomancuniq_lightning` | MultiStep | area damage 70, radius 15, vehicles stopped 4 s | cd 45, reach 15 | aoe_damage_owner_center | nothing |
| `abi_nec_chronomancuniq_restorationbuff` | Buff, passive | -30 % build time | - | - | nothing |
| `abi_nec_chronomancuniq_spawn_canoptek` | MultiStep | makes a Canoptek unit, a better one at a higher level | cd 90, reach 30 | unit_spawning | nothing |
| `abi_nec_chronomancuniq_timefreeze_bubble` | MultiStep | 15 s: -95 % animation speed, -95 % speed, -95 % attack rate; own units 15 s: +100 % invulnerable save; dome that stops ranged fire | cd 100, lasts 15 | chronomancer_bubble | nothing |
| `abi_nec_chronomancuniq_timefreeze_single` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_armor_prio | its weapon |
| `abi_nec_deathmark_teleportjump` | MultiStep | teleports | cd 45, reach 70 | - | nothing |
| `abi_nec_general_hero_reinforcement` | Aid, passive | heals 0 per 12 s | - | - | has it |
| `abi_nec_general_hero_reinforcement_lord` | Aid, passive | heals 0 per 5 s | - | - | has it |
| `abi_nec_general_unit_reinforcement` | Aid, passive | brings lost members back, one per 14 s | - | - | has it |
| `abi_nec_general_unit_reinforcement_slow` | Aid, passive | brings lost members back, one per 20 s | - | - | has it |
| `abi_nec_general_vehicle_reinforcement` | Aid, passive | heals 20 per 1 s | - | - | has it |
| `abi_nec_general_vehicle_reinforcement_slow` | Aid, passive | heals 11 per 1 s | - | - | has it |
| `abi_nec_monolith_stand_still` | MultiStep | holds the Monolith in place | - | - | nothing |
| `abi_nec_monolith_teleportjump` | MultiStep | teleports | cd 60, reach 100 | - | nothing |
| `abi_nec_res_selfrepair_destroyermelee` | Aid, passive | heals 1 per 1 s | - | - | nothing |
| `abi_nec_res_selfrepair_vehicle` | Aid, passive | heals 30 per 5 s | - | - | nothing |
| `abi_nec_skorpekhlduniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_nec_skorpekhlduniq_auradot_burst` | MultiStep, passive | 1.6 damage; enemies 5 s: armour -2 | cd 5, reach 15 | - | nothing |
| `abi_nec_skorpekhlduniq_emergencytp` | MultiStep, passive | teleports home at low health | cd 30 | - | nothing |
| `abi_nec_skorpekhlduniq_explosivecharge` | MultiStep | moves there; throws enemies back; area damage 20, radius 10 | cd 60, reach 60 | general_charge | nothing |
| `abi_nec_skorpekhlduniq_madness` | MultiStep | not controllable meanwhile; own units 30 s: +100 % damage dealt | cd 60, reach 50, lasts 30 | skorpekh_lord_madness | nothing |
| `abi_nec_skorpekhlduniq_retreat` | Retreat, passive | runs back to a production building | - | - | has it |
| `abi_nec_skorpekhlduniq_spawn_skorpekh` | MultiStep | makes unit_nec_destroyerskorpekh_blades_default | cd 120 | unit_spawning | nothing |
| `abi_nec_skorpekhlduniq_stunattack` | MultiStep | throws enemies back; 300 damage | cd 35, reach 8.5 | melee_damage | nothing |
| `abi_nec_spyder_buoy_construction` | MultiStep | builds a pylon, the unit is used up | - | - | nothing |
| `abi_nec_spyder_spawn_scarab` | MultiStep | makes unit_nec_scarabs_standard_default | cd 90 | unit_spawning | nothing |
| `abi_nec_tristalker_weapon_mode_toggle` | MultiStep | switches between two weapon profiles | cd 1 | - | nothing |
| `abi_nec_voiddragon_aggroreduction` | Buff, passive | -75 % how much enemies aim at it | - | - | nothing |
| `abi_nec_voiddragon_matterabsorption_active` | MultiStep | drains vehicles nearby and heals by it | cd 120, reach 30, lasts 10 | void_dragon_matterabsorption_active | nothing |
| `abi_nec_voiddragon_matterabsorption_passive` | MultiStep, passive | drains vehicles nearby and heals by it | cd 5, reach 40 | - | nothing |
| `abi_nec_voiddragon_reserve` | MultiStep | invulnerable meanwhile | cd 180 | - | nothing |
| `abi_nec_voiddragon_spear` | MultiStep | projectile: 500 on the target, 50 around it | cd 50, reach 50 | ranged_damage_health_prio | nothing |
| `abi_nec_voiddragonmax_matterabsorption_active` | MultiStep | drains vehicles nearby and heals by it | cd 60, reach 40, lasts 5 | void_dragon_matterabsorption_active | nothing |
| `abi_nec_voiddragonmax_matterabsorption_passive` | MultiStep, passive | drains vehicles nearby and heals by it | cd 5, reach 40 | - | nothing |
| `abi_nec_voiddragonmax_reinforcement` | Aid, passive | heals 20 per 1 s | - | - | has it |
| `abi_nec_voiddragonmax_reserve` | MultiStep | invulnerable meanwhile | cd 30 | general_retreat | nothing |
| `abi_nec_voiddragonmax_spear_throw` | MultiStep | projectile: 9999 on the target, 9999 around it | cd 35, reach 80 | ranged_damage_armor_prio | nothing |
| `abi_nec_voiddragonmax_spear_throw_staged` | MultiStep | projectile: 9999 on the target, 9999 around it | cd 15, reach 100 | - | nothing |
| `abi_nec_voiddragonmax_weakened` | Buff | +175 % damage taken; not controllable meanwhile | - | - | nothing |
| `abi_nec_voiddragonmax_weakened_passive` | MultiStep, passive | part of the Void Dragon | cd 1 | - | nothing |
| `abi_nec_wraith_teleportjump` | MultiStep | invulnerable meanwhile; moves there | cd 60, reach 70 | general_charge | nothing |

### Orks (38)

| Ability | Kind | Does | Numbers | Computer player | Needs |
|---|---|---|---|---|---|
| `abi_ork_bbosssquiguniq_attach_buff_hpregen` | Buff, passive | +25 % damage dealt, +15 % experience, +40 % healing | - | - | nothing |
| `abi_ork_bbosssquiguniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_ork_bbosssquiguniq_damagereduction` | Buff, passive | less damage from vehicles for Beast Snaggas, Squighogs and Bomb Squigs | - | - | an attached squad |
| `abi_ork_bbosssquiguniq_generatewaaagh` | MultiStep | enemies 20 s: -40 % damage dealt | cd 90, reach 70 | melee_combat_debuff | nothing |
| `abi_ork_bbosssquiguniq_rage_buff` | Buff | +100 % Waaagh! income, +50 % damage dealt | cd 40, reach 30, lasts 10 | melee_combat_aoe_buff | nothing |
| `abi_ork_bbosssquiguniq_spawn_bombsquig` | MultiStep | makes unit_ork_bombsquig_standard_default | cd 50 | unit_spawning | nothing |
| `abi_ork_bbosssquiguniq_squigbite` | MultiStep | heals 800; 100 damage; 400 damage; moves there | cd 45, reach 6 | melee_damage | nothing |
| `abi_ork_bbossuniq_attach_buff` | Buff, passive | +25 % damage dealt, +15 % experience, +40 % healing | - | - | nothing |
| `abi_ork_bbossuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_ork_bbossuniq_battlecry` | Buff | +100 % Waaagh! income, +50 % damage dealt | cd 40, reach 30, lasts 10 | melee_combat_aoe_buff | nothing |
| `abi_ork_bbossuniq_bombsquig_spawn` | MultiStep | makes unit_ork_bombsquig_standard_default | cd 50 | unit_spawning | nothing |
| `abi_ork_bbossuniq_combat_specialist` | Buff, passive | +30 % experience, +25 % damage dealt, +50 % healing | - | - | nothing |
| `abi_ork_bbossuniq_heavy_melee_attack` | MultiStep | moves there; throws enemies back; area damage 50, radius 12 | cd 25, reach 8 | melee_damage | nothing |
| `abi_ork_bbossuniq_meleeaoe_attack` | MultiStep | throws enemies back | cd 35, reach 10 | melee_damage | nothing |
| `abi_ork_bombsquig_selfdestruct` | Charge | runs at the target and blows up | - | - | nothing |
| `abi_ork_general_grenade_throw` | MultiStep | projectile: 0 on the target, 35 around it | cd 20, reach 30 | ranged_damage_model_count_prio | nothing |
| `abi_ork_general_unit_reinforcement` | Aid | brings lost members back, one per 9 s | - | general_reinforce | has it |
| `abi_ork_general_unit_reinforcement_slow` | Aid | brings lost members back, one per 15 s | - | general_reinforce | has it |
| `abi_ork_gorkanaut_charge` | MultiStep | moves there; throws enemies back | cd 20, reach 52, lasts 3 | general_charge | nothing |
| `abi_ork_gorkanaut_fire_rate_buff` | Buff | +200 % attack rate; 1000 damage to itself | cd 20, lasts 10 | gorkanaut_selfDmgBuff | nothing |
| `abi_ork_gretchin_repair` | Aid | heals 30 per 0.5 s | reach 0.5 | general_repair | nothing |
| `abi_ork_mekboy_repair` | Aid | heals 60 per 0.5 s | reach 0.5 | general_repair | nothing |
| `abi_ork_res_selfrepair_vehicle` | Aid, passive | heals 15 per 1.5 s | - | - | nothing |
| `abi_ork_squighogboy_stikka_throw` | MultiStep | projectile: 0 on the target, 20 around it | cd 30, reach 50 | ranged_damage_armor_prio | nothing |
| `abi_ork_stormboy_rocketjump` | MultiStep | moves there; throws enemies back; area damage 3, radius 12 | cd 25, reach 50 | general_charge | nothing |
| `abi_ork_warbossuniq_accuracy_buff` | Buff, passive | accuracy +0.15 | - | - | nothing |
| `abi_ork_warbossuniq_attach_buff` | Buff, passive | +15 % Waaagh! income, +20 % experience, +15 % damage dealt, +20 % health, armour penetration +2 | - | - | nothing |
| `abi_ork_warbossuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_ork_warbossuniq_bomb_teleport` | MultiStep | projectile: 0 on the target, 30 around it | cd 120 | general_retreat | nothing |
| `abi_ork_warbossuniq_bombthrow_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 30 | ranged_damage_model_count_prio | its weapon |
| `abi_ork_warbossuniq_bulletstorm_attack_new` | TriggerWeapon | fires a special weapon of its unit once | cd 30 | ranged_damage_model_count_prio | its weapon |
| `abi_ork_warbossuniq_deflectdamage_buff` | Buff, passive | share of damage passed to the attached squad +0.2, +15 % health | - | - | nothing |
| `abi_ork_warbossuniq_meleeaoe_attack` | MultiStep | area damage 63, radius 20; throws enemies back | cd 35, reach 10 | melee_damage | nothing |
| `abi_ork_warbossuniq_retreat_damage_buff` | Buff, passive | +80 % damage to retreating enemies | - | - | nothing |
| `abi_ork_wurrboybase_spawn_jaw` | MultiStep | makes unit_ork_wurrboyjaw_default | cd 30, reach 50 | ranged_damage_armor_prio | nothing |
| `abi_ork_wurrboyjaw_charge` | Charge | runs at the target and blows up | - | - | nothing |
| `abi_ork_wurrboyuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_ork_wurrboyuniq_spawn_jaw` | MultiStep | makes unit_ork_wurrboyjaw_uniq | cd 30, reach 50 | ranged_damage_armor_prio | nothing |

### Space Marines (62)

| Ability | Kind | Does | Numbers | Computer player | Needs |
|---|---|---|---|---|---|
| `abi_spm_asintercessor_rocketjump` | MultiStep | moves there; throws enemies back; area damage 3, radius 12 | cd 25, reach 50 | general_charge | nothing |
| `abi_spm_asintercessorsgt_plasma_overcharge` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_armor_prio | its weapon |
| `abi_spm_chaplainuniq_attach_buff` | Buff, passive | +30 % damage dealt | reach 10 | - | an attached squad |
| `abi_spm_chaplainuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_spm_chaplainuniq_attackers_debuff` | MultiStep, passive | enemies 5 s: -20 % damage dealt, once only | - | - | nothing |
| `abi_spm_chaplainuniq_aura_aoc` | Buff, passive | +20 % damage dealt, +50 % Armour of Contempt per model, +50 % Armour of Contempt per kill | reach 25 | - | nothing |
| `abi_spm_chaplainuniq_boost_defense` | MultiStep | own units 10 s: -40 % damage taken; refills Armour of Contempt | cd 50, reach 20, lasts 10 | combat_aoe_buff | nothing |
| `abi_spm_chaplainuniq_boost_delaydeath` | Aid, passive | invulnerable for a time before falling | - | - | nothing |
| `abi_spm_chaplainuniq_boost_melee` | Buff, passive | +20 % damage dealt | reach 10 | - | nothing |
| `abi_spm_chaplainuniq_boost_offence` | MultiStep | own units 10 s: +40 % damage dealt; refills Armour of Contempt | cd 50, reach 20, lasts 10 | ranged_combat_aoe_buff | nothing |
| `abi_spm_chaplainuniq_charge` | MultiStep | moves there; throws enemies back | cd 30, reach 50 | - | nothing |
| `abi_spm_chaplainuniq_lowhpbonus` | Buff, passive | health below which it hits harder +0.3, +50 % damage to weak targets | reach 10 | - | nothing |
| `abi_spm_chflibruniq_aoe_attack` | MultiStep | projectile: 0 on the target, 120 around it | cd 50, reach 50 | ranged_damage_health_prio | nothing |
| `abi_spm_chflibruniq_attach_buff` | Buff, passive | resists psychic attacks and status effects | - | - | an attached squad |
| `abi_spm_chflibruniq_attach_buff_boost` | Buff, passive | armour penetration +3, armour +2, +100 % attack rate | - | - | nothing |
| `abi_spm_chflibruniq_attach_buff_defensive` | Buff, passive | part of the Librarian, not read further | - | - | nothing |
| `abi_spm_chflibruniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_spm_chflibruniq_nullzone` | MultiStep | enemies 30 s: +130 % damage taken, armour -2, -20 % health | cd 60, reach 30, lasts 30 | jonah_nullzone | nothing |
| `abi_spm_chflibruniq_rapid` | Buff, passive | +50 % attack rate, +30 % cooldown speed | - | - | nothing |
| `abi_spm_chflibruniq_shield` | MultiStep | throws enemies back; dome that stops ranged fire | cd 100, lasts 20 | jonah_shield | nothing |
| `abi_spm_chflibruniq_smite` | MultiStep | projectile: 900 on the target, 50 around it | cd 25, reach 50 | ranged_damage_armor_prio | nothing |
| `abi_spm_chflibruniq_smite_lightning` | MultiStep | projectile: 0 on the target, 80 around it | cd 25, reach 50 | aoe_damage_owner_center | nothing |
| `abi_spm_chflibruniq_smite_stun` | MultiStep | area damage 22, radius 15 | cd 25, reach 15 | ranged_damage_armor_prio | nothing |
| `abi_spm_dreadnought_fragstorm_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_model_count_prio | its weapon |
| `abi_spm_dreadnought_rocketlauncher_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_model_count_prio | its weapon |
| `abi_spm_dreadnoughtrdm_macroplasma_overcharge` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_armor_prio | its weapon |
| `abi_spm_general_grenade_throw` | MultiStep | throws a grenade, frag or krak by target | cd 20, reach 25 | ranged_damage_model_count_prio | nothing |
| `abi_spm_general_unit_reinforcement` | Aid | brings lost members back, one per 15 s | - | general_reinforce | has it |
| `abi_spm_general_unit_reinforcement_slow` | Aid | brings lost members back, one per 22 s | - | general_reinforce | has it |
| `abi_spm_general_vehicle_reinforcement` | Aid | heals 8 per 0.1 s | - | - | has it |
| `abi_spm_gladiator_rocketlauncher_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_model_count_prio | its weapon |
| `abi_spm_infiltrat_cp_buff` | Buff, passive | +8 % command points | reach 500 | - | nothing |
| `abi_spm_infiltrator_restore_model` | Aid, passive | brings lost members back, one per 9 s | - | - | nothing |
| `abi_spm_intercessorsgt_plasma_overcharge` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_armor_prio | its weapon |
| `abi_spm_invictor_fragstorm_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 20 | ranged_damage_model_count_prio | its weapon |
| `abi_spm_lion_battlecry` | Buff | +75 % damage dealt, -80 % damage taken | cd 45, reach 30, lasts 15 | ranged_combat_aoe_buff | nothing |
| `abi_spm_lion_charge` | MultiStep | moves there; throws enemies back | cd 2, reach 52 | general_charge | nothing |
| `abi_spm_phoboscptuniq_attach_buff` | Buff, passive | +40 % damage dealt | - | - | an attached squad |
| `abi_spm_phoboscptuniq_attach_buff_stealth` | Buff, passive | stealth (unseen beyond) +40, stealth (concealed beyond) +15 | - | - | an attached squad |
| `abi_spm_phoboscptuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_spm_phoboscptuniq_bomb_plant` | MultiStep | plants a hidden mine | cd 60, reach 4 | cyrus_bomb_plant | nothing |
| `abi_spm_phoboscptuniq_global_offense_cp_buff` | Buff, passive | +25 % damage dealt, +20 % command points | reach 500 | - | nothing |
| `abi_spm_phoboscptuniq_snipershot` | TriggerWeapon | fires a special weapon of its unit once | cd 15 | ranged_damage_armor_prio | its weapon |
| `abi_spm_phoboscptuniq_solo_sniper_buff` | Buff, passive | +30 % damage dealt | reach 40, lasts 20 | - | nothing |
| `abi_spm_phoboscptuniq_vision` | Buff, passive | +50 % sight, +50 % weapon range | - | - | nothing |
| `abi_spm_phoboscptuniq_vision_destealth` | Buff, passive | stealth (unseen beyond) -1000, stealth (concealed beyond) -1000 | reach 70 | - | nothing |
| `abi_spm_primarch_aggroreduction` | Buff, passive | -75 % how much enemies aim at it; own units: +30 % command points | - | - | nothing |
| `abi_spm_repulsorexec_fragstorm_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 20 | ranged_damage_model_count_prio | its weapon |
| `abi_spm_repulsorexec_plasmainci_overcharge` | TriggerWeapon | fires a special weapon of its unit once | cd 25 | ranged_damage_armor_prio | its weapon |
| `abi_spm_repulsorexec_rocketlauncher_attack` | TriggerWeapon | fires a special weapon of its unit once | cd 40 | ranged_damage_model_count_prio | its weapon |
| `abi_spm_termcptuniq_aoc_hiddenactive` | MultiStep | part of the Captain, not read further | - | - | nothing |
| `abi_spm_termcptuniq_aoc_onhit_new` | Buff, passive | Armour of Contempt for melee hits | - | - | nothing |
| `abi_spm_termcptuniq_attach_buff` | Buff, passive | +20 % damage dealt, -10 % damage taken | - | - | an attached squad |
| `abi_spm_termcptuniq_attach_buff_toughness` | Buff, passive | invulnerable save +0.15 | - | - | nothing |
| `abi_spm_termcptuniq_attach_character` | MultiStep | joins a squad | cd 10, reach 10 | - | an attached squad |
| `abi_spm_termcptuniq_battlecry` | Buff | +75 % damage dealt | cd 30, reach 30, lasts 10 | melee_combat_aoe_buff | nothing |
| `abi_spm_termcptuniq_boost_defense` | Buff, passive | +20 % health, -10 % damage taken | - | - | nothing |
| `abi_spm_termcptuniq_boost_offense` | Buff, passive | +25 % damage dealt, +10 % save penetration | - | - | nothing |
| `abi_spm_termcptuniq_cannon_attack_switch` | Buff | +40 % damage dealt | - | ranged_damage_model_count_prio | nothing |
| `abi_spm_termcptuniq_cannon_attack_switch_toggle` | MultiStep | stands still, more ranged damage, until switched off | cd 40 | ranged_damage_model_count_prio | nothing |
| `abi_spm_termcptuniq_emergencyreserve` | MultiStep | teleports to the reserve after a time | cd 180 | general_retreat | nothing |
| `abi_spm_termcptuniq_offense_debuff` | Buff | -35 % damage dealt | cd 40, reach 45, lasts 20 | aoe_debuff | nothing |
