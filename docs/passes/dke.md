# Dark Eldar: abilities and icons

**Approved and built 2026-12-30**, not in a release yet; it needs a shared plugin newer than 0.4.7. Pack `dke`, Ork rules. What came out of
it, and what differs from the plan: [Result](#result). Below that stands the proposal as approved.
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Everything is worked out from the
pack's tables and the game's data (Patch 2), no match was run for it.

## Result

**As approved, except where it says so here.** The Kabalite with the splinter cannon (decision 4) is in the pack too, since the owner's yes to
the picture (2026-12-30). "Today" is the look before that. His walk clip is the rifleman's, `moveSpeed` 9, measured with `tools/leg_speed.py`.

![Kabalite with the heavy weapon, before and after](dke-cannon.jpg)

| | |
|---|---|
| Abilities | all 7 new, 8 swapped and 3 changed ones are in, with own names and texts |
| Computer player | uses every one of them |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`; every picture is the pack's own |
| Names | the table "Names left over" is in; no Ork word left (`tools/text_check.py`) |
| Research *Soul Thirst* | off the menu |
| Prices | unchanged. Simulator, against all four stock factions: -2 % (±1) before and after, stock Orks +3 %. It counts neither abilities on a button nor called squads, so it only shows that nothing else moved |

**Different from the plan:**

- **Reap reaches 12 m instead of 6 m.** A Talos that shoots hardly ever stands 6 m from its enemy, so the computer player never used it (run
  `dkepass-ai1`). The Talos still walks up to its victim.
- **Soul Trap, Savage Bite, Shardnet:** another rule for the computer player, nothing changes for the player. The stock rule `melee_damage` looks
  at half the reach of an ability, here 3 to 4 m, and it never used the three (`dkepass-ai2`); now it does (`dkepass-ai3`).
- **Razor Pass** deals a fifth of the stock charge: 30 for the hit and 20 around it, for each bike.
- **Two more shared signs were drawn:** `abi_dash` and `abi_screen`. The sculpts of a pack now have a file of their own
  (`tools/icons/subjects_<pack>.py`).
- **Plugin fix, for all packs:** the Slaves' repair was called "Repair" on its button, whatever the pack said, because the game takes that name
  from an entry shared by several abilities. A name of the pack's own now wins (`Names.OwnTooltip`). The Rippers' Knit Flesh has the same source.

**Seen in the game** (runs in `out/runs/`, pictures and film in `out/passes/dke/`):

- `dkepass-film1`: each new, swapped and changed ability once, by a player's order. All 17 started, the passive one worked by itself. In the log: the
  Talos kills and heals, Soul Trap heals the Archon to full, Loose the Pack brings a Khymerae Pack. Film `film1/film.mp4`.
- `dkepass-panels1` to `3`: every unit and commander with its buttons, the wargear menus, the research of four buildings, and the tooltips.
- `dkepass-merged`: **the state on `main` with everything in it**, the cannon, the walking speeds (#51) and the shared changes of the Daemons, Tau and
  Guard passes: `05810eb` here (plugin `7464aba6`), `11fe749` in the pack. A computer player's match, won, no plugin fault. Slot 1 was given one of
  each unit and the commanders' equipment; it used all 18 abilities by itself. One squad got the cannon by order, its member is drawn with it,
  standing, walking and in the fight (`factions/cannon_*.png`); three more squads bought it on their own.
- `dkepass-final`: the state before the cannon, `2b69b17` here (plugin `39c7451f`) and `a9126db` in the pack: the other three stratagems, the upgrades of the
  points, the shortened descriptions; no plugin fault. The earlier runs had the same tables but for the changes named above.
- `dkepass-show`: every model once; no dark patch on cloth, wings or whips as on the Broodlord's horn.
- `dkepass-ai1`, `ai3`: the computer player. In `ai3` the commanders' equipment was bought for it by order, the use was its own.

**Weak spots:** self buffs (Perfect Stroke, Lance Volley, Night Veil, Hit and Run, Splinter Racks) show no effect on the unit. Paralysing Vapours is a red
burst and Crucible a red blast: stock effects, their colour cannot be changed. The Wrack still has the small tool sign beside its
armour, which the game gives that unit. The Hekatrix is drawn as a Sybarite.

## Summary

- **New (7):** Incubi *Perfect Stroke*, Trueborn *Lance Volley*, Khymerae *Pounce*, Talos *Reap*, Hellions *Hit and Run*, Raider *Night Veil*,
  Haemonculus *Dulled Nerves* (passive).
- **Swapped (8):** Wyches *Combat Drugs*, Reavers *Razor Pass*, Wracks *Paralysing Vapours*, Mandrakes *Shadow Step*, Archon *Soul Trap*,
  Succubus *Arena Leap*, Haemonculus *Crucible of Malediction*, Beastmaster *Loose the Pack*.
- **Changed (3):** Dais *Splinter Racks*, Succubus *Cult Fury*, Beastmaster *Blood Frenzy*.
- **Kept:** Slaves, Kabalites, Scourges, Shredder Drones, Alpha Khymera, the Dais' charge, all other commander abilities; some get a better name.
- **Gone:** the Ork jaw creature that Haemonculus and Mandrakes still send out, the Reavers' exploding spears.
- **The player loses:** the Wyches' grenades, the Wracks' fast repair, the Archon's bombs, the Succubus' and Beastmaster's drones.
- **Icons:** 80 pictures. 38 upgrades and 6 stratagems drawn for this pack, 18 research signs that exist already, 18 for abilities (15 of
  them shared by all packs). No Ork picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Wracks repair vehicles like an Ork Mek. Swap that for a poison cloud? Only the Tormented Slaves repair then, at half the speed. | **Yes.** Welding is not a Wrack's work, and vehicles also heal by themselves out of combat. Tyranids made the same swap. |
| 2 | The Beastmaster makes Shredder Drones. Let him call a free Khymerae Pack instead, every 120 s? | **Yes.** Needs a small plugin addition (which unit an ability makes), useful for other packs too. Without it he keeps the drones. |
| 3 | The research *Soul Thirst* does nothing: this pack earns nothing from damage dealt. Take it out of the menu? | **Yes, in all three Ork packs** (Daemons *Gathering Storm*, Tyranids *Greater Hunger*). Needs a small plugin addition. Until then it stays, with its honest text. |
| 4 | Is a model with the heavy weapon worth making? | **Kabalites: yes.** The source model has the splinter cannon and its own idle and firing clips, so it is a conversion, no new art. The gun does four times a rifle's damage and nobody can see who has it. **Wyches: no.** Their model has only pistol and trident; it would mean new art for one figure per squad. |
| 5 | Ability icons: one set of flat signs for all packs, or sculpts per pack? | **Shared signs**, coloured per pack, plus a few sculpts for abilities only one faction has (here 3). Abilities repeat from pack to pack. The two plans had not settled this. |
| 6 | Raise prices for the new abilities? | **No.** The simulator has Dark Eldar at -1 % (stock Orks +2 %), real fights at -6 % (±6): rather too weak. It gets rerun after the build. |

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Tormented Slaves | "Repairs": heals vehicles and buildings | yes | Keep, renamed Forced Labour. |
| Kabalite Warriors | "Plasma Grenades" with the Sybarite upgrade | yes | Keep. |
| Wyches | the same grenades, from the same upgrade | half | **Swap: Combat Drugs.** 10 s of +25 % speed and +25 % attack rate, cd 40. Comes with their leader, who is then called Hekatrix. |
| Scourges | "Skyleap", 50 m, cd 25 | yes | Keep. |
| Incubi | nothing | - | **New: Perfect Stroke.** 8 s of +25 % damage and +4 armour penetration, cd 40. |
| Kabalite Trueborn | nothing | - | **New: Lance Volley.** 8 s of +35 % attack rate, cd 40. |
| Khymerae Pack | nothing | - | **New: Pounce.** Jump onto the enemy, 25 m, cd 35. |
| Reaver Jetbikes | "Hunting Spears", exploding spears | no | **Swap: Razor Pass.** Charge up to 40 m, hits and knocks down who is there, cd 30. |
| Shredder Drone | runs at the target and blows up | yes | Keep. |
| Wracks | "Field Repairs": heals vehicles and buildings fast | no | **Swap: Paralysing Vapours.** Enemies within 25 m: -30 % speed, -15 % damage for 8 s, cd 45 (decision 1). |
| Mandrakes | "Devouring Shadow": the Ork jaw runs at the enemy | no | **Swap: Shadow Step.** Gone, and there again within 45 m, cd 40. Their ranged attack stays. |
| Talos | nothing | - | **New: Reap.** Kills one member of a living squad within 6 m and heals itself by up to 800; 400 damage to anything not alive. cd 50. |
| Hellions | nothing | - | **New: Hit and Run.** 6 s of +40 % speed and -25 % damage taken, cd 35. |
| Raider | nothing | - | **New: Night Veil.** 8 s of -35 % damage taken, cd 45. |
| Dais of Destruction | "Shock Prow": charge, 52 m, cd 20 | yes | Keep. |
| | "Splinter Racks": +200 % attack rate for 10 s, costs itself 1000 health | half | **Changed:** +100 % for 8 s, cd 30, no damage to itself. |
| Alpha Khymera | nothing | - | Leave: the unit has no upgrade slots, so it would get no button. |

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Archon | "Webway Strike": bombs around him, then home, cd 120 | yes | Keep: striking and vanishing is what he does. |
| | "Soul Trap": throws bombs | no | **Swap, name kept:** kills one member of a living squad within 6 m and heals him by up to 800; a commander loses 100 health instead, anything not alive 400. cd 45. Half the price (now 230 requisition, 20 power). |
| | "Clone Field": his squad takes part of his damage and gets +15 % health | the effect fits, the name does not | Keep, renamed Expendable Retinue. |
| | "Shadow Field", "Huskblade Sweep", "Parting Cruelty", "Splinter Storm", "Kabal Overlord" | yes | Keep. |
| Succubus | "Cult Fury" (its upgrade says "Blood Frenzy"): +50 % damage around her, more Waaagh! | yes | **Changed:** Waaagh! part out. Cult Fury in both places. |
| | "Shredder Drone": makes a group of drones | no | **Swap: Arena Leap.** Jump onto the enemy, 30 m, cd 35. |
| | "Agoniser Strike" (its upgrade says "Shardnet"): area damage and stun | yes | Keep. Shardnet in both places. |
| | "Lightning Dodge": Khymerae, Reavers and drones take less damage from vehicles | the effect fits, the name does not | Keep, renamed Arena Beasts. |
| | "Whirling Blades", "Blade Dancer", "Arena Champion" | yes | Keep. |
| Haemonculus | "Crucible of Malediction": the Ork jaw runs at the enemy | no | **Swap, name kept:** a burst of screaming souls, area damage 80 at up to 50 m, cd 25. |
| | nothing passive | - | **New: Dulled Nerves.** Dark Eldar within 20 m take 10 % less damage. Several count once. |
| Beastmaster | "Blood Frenzy": +50 % damage around him, more Waaagh! | yes | **Changed:** Waaagh! part out. |
| | "Shredder Drone": makes two groups of drones | no | **Swap: Loose the Pack.** Calls one Khymerae Pack, cd 120 (decision 2). |
| | "Feast of Pain": enemies within 70 m deal 40 % less damage for 20 s | the effect fits, the name does not | Keep, renamed Howl of the Pack. |
| | "Savage Bite", "Toughened Hide", "Beast Charge", "Stolen Vitality", "Pack Leader" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit. That the jaw creature still looks like the
Orks' is concluded from the pack's `mapping.json`, which has no model for it; no picture was checked.

### Names left over

`tools/text_check.py` finds no Ork word any more. These are not Ork words, but wrong for what they stand on:

| Where | Now | New | Why |
|---|---|---|---|
| Stratagem, +ranged damage and XP | Combat Drugs | Envenomed Volley | it only helps shooting; the name goes to the Wyches |
| Stratagem, several drones | Shredder Mine | Drone Swarm | it is no mine |
| Stratagems, reinforcements | Khymerae Pack Reinforcements, Reaver Jetbikes Reinforcements | Khymerae Hunt, Reaver Raid | clumsy |
| Wyches' heavy weapon | Hydra Gauntlets | Shredder | it hits a cone 14 m deep; the Incubi's weapon of that kind has the name already |
| Units of one figure | Wracks, Mandrakes | Wrack, Mandrake | |
| Unit of five | Shredder Drone | Shredder Drones | |
| Role of Mandrakes, Haemonculus | Psyker Infantry | Shadow Infantry, Flesh-Sculptor | Dark Eldar use no psykers |
| Role of the drones | Explosive Beasts | Explosive Drones | |
| Role of the Talos (all weapons), Dais | ... Walker | ... Pain Engine, Super-Heavy Skimmer | neither walks |

Description lines that go with a lost ability change too: Reavers "Can throw explosives", Wracks "Can perform rapid repairs", Mandrakes and
Haemonculus "Powerful psychic attacks".

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Combat Drugs, Perfect Stroke, Lance Volley, Pounce, Shadow Step, Paralysing
  Vapours, Crucible of Malediction, Dulled Nerves.
- **Not tried on such a unit yet:** Soul Trap and Reap (so far only on the squigosaur commander and his copies), Arena Leap (so far only
  squads), Hit and Run and Night Veil (speed and protection on vehicles), Loose the Pack.
- **Razor Pass:** each bike may land its own hit of 150, and the table cannot scale that number yet. If a full squad hits too hard, it gets the
  numbers of the Scourges' leap instead.
- **Looks:** the buffs on oneself show no effect of their own, and leaping squads glide in their pose. Both as with the Tyranids.
- The Hekatrix is still drawn as a Sybarite: both squads get the same figure from the game.
- **Considered, left out:** stealth for Mandrakes. The stock ability works only for a commander's squad.

## Icons

From `tools/icon_check.py`: 62 open pictures (30 show a unit card in place of the upgrade or research, 2 a card as stratagem, 30 are the Orks'),
and the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" = drawn once for all packs, coloured per pack.

**Look:** near-black blue armour, steel edges, bone trim, and the teal of the pack's HUD as glow. Stratagem sky: teal to violet.

### Upgrades: 38 pictures, own, from 30 sculpts

| Group | Pictures |
|---|---|
| Squads (3) | leader: crested helmet; squad larger I and II: Kabalite helmet with one or two marks |
| Points (6) | Dark Tower I to III: one tower with stage marks; Plasma Generator I to III: one generator with stage marks |
| Archon (8) | weapons: splinter pistol, blast pistol, blaster, twin splinter rifle; bonuses: Shadow Field, Expendable Retinue, Parting Cruelty, Kabal Overlord |
| Succubus (5) | weapons: agoniser, impaler, razorflails; bonuses: Blade Dancer, Arena Beasts |
| Beastmaster (5) | weapons: whip, agoniser (the Succubus' sculpt), hellglaive, splinter pods; bonus: Beast Charge |
| Squad weapons (5) | Kabalites: splinter cannon; Wyches and Incubi: shredder, one sculpt; Incubi: blaster (the Archon's sculpt); Khymerae: razorwing flock |
| Talos (4) | haywire blaster, macro-scalpels, heat lance, liquifier gun |
| Raider (2) | disintegrator cannon, dark lance |

### Research: 18 pictures, all shared, all drawn already

The signs of the Tyranid set with this pack's colours: `armour` `armour_heavy` `guard` `health` `melee` `ranged` `turret` `pierce`
`price_building` `price_squad` `price_elite` `speed_squad` `speed_all` `capture` `xp` `veteran` `repair` `resource`.
`resource` (*Soul Thirst*) falls away with decision 3.

### Stratagems: 6 pictures, own

| Stratagem | Subject |
|---|---|
| Drone Swarm | three drones diving |
| Dark Lance Barrage | black beams coming down |
| Soul Harvest | soul cage with rising souls |
| Envenomed Volley | flight of splinters, green sky |
| Khymerae Hunt | Khymera head |
| Reaver Raid | jetbike, nose on |

### Abilities: 18 pictures

15 shared signs. The name on the left is meant for all packs, so that the same kind of ability has the same sign everywhere:

| Sign | Shows | Here on |
|---|---|---|
| `abi_leap` | arc with landing mark | Skyleap, Pounce, Arena Leap |
| `abi_charge` | wedge breaking a line | Shock Prow, Razor Pass |
| `abi_blink` | figure, faded and solid | Shadow Step, Webway Strike |
| `abi_grenade` | grenade | Plasma Grenades |
| `abi_frenzy` | three quick strokes | Combat Drugs, Lance Volley, Splinter Racks |
| `abi_strike` | blade through a plate | Perfect Stroke |
| `abi_dash` | runner with speed lines | Hit and Run |
| `abi_screen` | shield in a haze | Night Veil, Dulled Nerves |
| `abi_weaken` | broken blade in a ring | Paralysing Vapours, Howl of the Pack |
| `abi_rally` | raised blade with rays | Cult Fury, Blood Frenzy, the Soul Cage's Soul Harvest |
| `abi_sweep` | blade in a circle | Huskblade Sweep, Whirling Blades |
| `abi_devour` | jaws around a drop | Savage Bite, Reap |
| `abi_summon` | figure stepping out of a gate | Loose the Pack, the Beast Pens' Release Drones |
| `abi_repair` | the research sign's tool | Forced Labour |
| `abi_volley` | fan of shots | Splinter Storm |

3 own sculpts: Soul Trap, Crucible of Malediction, Shardnet.

**Ground for all ability icons** (a sixth kind, new): the sign in light colour on a dark disc with a glowing rim in the pack's colour. Research
has a flat worn plate, so the two cannot be mixed up. I would show you the first three before drawing the rest.

### Keep

- **Buildings:** all ten show the pack's own cards already, in the menu too.
- **Nothing of the Orks'.** The small white symbols and the order buttons are the same for every faction of the game and stay.

## Alpha Khymera on sale

Listed among the units, sold by no building in any version: he stood on the Orks' Squigosaur, a campaign boss no building of the game sells. The ones in old test runs were put on the map by the test. Same story: Old One Eye in [tyr.md](tyr.md).

- **A unit of his own,** `unit_dke_alpha_khymera`, on the Squighog Boyz as a squad of one (`"squad": 0.34`), not on the Deff Dread like Old One Eye: a hound has to be fast, turn at once, be alive and not end in a walker's fireball.
  The run clip is made for 10 to 11 m/s and the donor walks 10. `unit_dke_alphasquiguniq_*` stays known for saved games.
- **Numbers:** Wych Cult Arena, 400 requisition and 40 power, 25 s, 7 population, 32 requisition a minute, `"limit": 1`. 4,200 health, armour 5, damage x3.2, armour piercing +3. Ability: Pounce, as the Khymerae Pack. The donor's upgrades are off.
- **Strength** (simulator, late, armies of nothing but him): +10 %, between the Khymerae Pack (-4) and the walker (+24). Whole faction: no change beyond chance.
- **Computer player:** list `alpha` in `pack/ai.json`, mostly in the late army "coven".
- **Not run in the game yet.** Unseen: the button in the Wych Cult Arena's menu, one hound coming out instead of three, the refusal of a second one, Pounce, his fall, a computer player buying him.
