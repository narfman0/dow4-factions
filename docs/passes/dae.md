# Chaos Daemons: abilities and icons

Pack `dae`, Ork rules. Proposal and approval ("yes" to every recommendation) 2026-12-30. **Built and tested in matches on 2026-12-30**,
not in a release yet; it needs a shared plugin newer than 0.4.7. What came out of it: [Result](#result).
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Everything is worked out from the
pack's tables, its models and the game's data (Patch 2), no match was run for the proposal. Shared things have the names of the
[Dark Eldar proposal](dke.md), which rides the same Ork units.

## Result

**As approved, except where it says so here.** Three models came last: the Bloodletters' and the Pink Horrors' own leaders (decision 2) and the
Obelisk Wall (decision 4). The owner said yes to all of them on 2026-12-30 ([picture sheet](models.md), numbers 6 to 8), and they are in the pack since `46bd563`; none was refused.
Daemonettes no longer appear in the game.

| | |
|---|---|
| Abilities | all 8 new, 6 swapped and 2 changed ones are in, with own names and texts, and each was seen working |
| Computer player | uses every one of them |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the match showed (`--census`); 80 pictures, each the pack's own |
| Names | the table "Names left over" is in, since the models also the two leaders; `tools/text_check.py` is clean and now also reads titles ending in "repair" |
| Research *Gathering Storm* | off the menu |
| Prices | Pink Horrors 1.0 times the Shoota Boyz' price (was 0.9), Plaguebearers 1.1 times the Meganobz' (was 1.0) |

**Prices, by the simulator** (mean of the four stock opponents, 4 x 200 fights with each of 5 seeds, ±0.3): +2.8 % before the pass; +3.8 % with Splitting Flesh at
the old price; +3.0 % with the Pink Horrors at 1.0; +1.4 % with the Plaguebearers at 1.1 as well. It does not know Creeping Rot, which that last
step pays for, and counts neither abilities on a button nor called squads.

**Different from the plan:**

- **Grind Souls reaches 12 m instead of 6 m**, as the Talos' Reap had to: at 6 m the computer player never used it.
- **Rending Strike and Brass Trample** get the Dark Eldar's rule for the computer player, for the same reason. Nothing changes for the player.
- **The Obelisk Wall is a row of eleven obelisks**, not the Obelisk Rows at a smaller size: those stand in two rows with a lane between them. The
  new row follows the line of the Orks' wall, so the squad finds its cover where it did.
- **80 pictures instead of 81:** the sign for *Gathering Storm* falls away with the research. The cover wall's menu picture is drawn.
- **One new shared sign:** `abi_corrode`. `abi_regrow` existed already.
- **Found in the test and repaired, for all packs:** the cover wall still showed the Orks' picture in the build menu, because the plugin gave buildings
  only their own card. `icons.json` can now name a picture for one without a card, by its construction option's id (`5b7542a`).

**Seen in the game** (runs in `out/runs/`, pictures and film in `out/passes/dae/`; no plugin fault in any of them):

- `daepass-film1` (plugin `d4897585`, on the trial copy with the three models): 17 scenes, each new, swapped and changed ability and the Screamer once, by a
  player's order. All 14 active ones started. By the log: the Soul Grinder heals to full while its target squad loses 79
  health (one Ork, not told apart from the shots around it), one pack of Flesh Hounds appears beside the
  Juggernaut, Creeping Rot works once every 5 s for a whole squad and not once per member, Splitting Flesh gives members back during the fight.
  Film: `film1/film.mp4`.
- `daepass-panels1` (same plugin): every unit and commander with its buttons, the research of four buildings, the tooltips of the abilities. The longest texts
  fit, and so do the two rows of six places (Plaguebearers, Pink Horrors).
- `daepass-ai1` (same plugin): the computer player, won. Slot 1 was given one of each unit, and the commanders' equipment by order; the use was
  its own: Pounce 15 times, Rage of Khorne 12, Hunger for Skulls 11, Chaos Cry 10, Descent of Wrath 8, Bolt of Change 6, Stupefying Musk 5, Grind Souls 5, Corroding Fog 4, Loose the Hounds 3,
  Blind Rage 2, Wards of Blood 2, Fires of Spite 1.
- `daepass-final`: **the final build**, `5b7542a` here (plugin `947ade95`) and the pack's `pass/dae` with all pictures. Descent of Wrath: on landing one squad
  lost 340 health and another 240 within the same second. Blind Rage: a move order 3 s after it was ignored, one 14 s after it was obeyed. The
  wargear menus, the other three stratagems, the upgrades of the power node, the cover wall's own picture.
- 78 of the 80 pictures were shown in these runs; not seen: the first stage of the Warp Beacon and Lord of Slaughter.
- No dark patches on wings, feathers or cloth as on the Broodlord's horn. No dead copies of vehicles were looked for (task #52).

**Weak spots:** buffs on oneself (Hunger for Skulls, Fires of Spite, Wards of Blood, Blind Rage) show no effect on the unit. Stupefying Musk and Corroding Fog
are a bright red burst on every enemy in reach, white for a moment when thirty Orks stand close together: a stock effect, its colour cannot
be changed. Veil of Fate's 10 % are set by the log, but were not measured. That several
squads of Plaguebearers count once is set (`"stack": false`), not measured; within one squad it does: three entries of *Creeping Rot* on a Gunwagon took 2 armour (7 to 5), not 6.

**Corroding Fog did nothing in the runs above** and works since the plugin's repair (`7515fbc`). Measured in `models56-dae` with single blows of 100 on a Gunwagon near the Blight
Drones: before it armour 7 and 44 health lost; under it armour 6, damage taken x1.15 and 59.8 lost; ten seconds later 7 and 44 again. Nobody clicked a button with a mouse.

## Summary

- **New (8):** Pink Horrors *Splitting Flesh* (passive), Plaguebearers *Creeping Rot* (passive), Blue Horrors *Fires of Spite*, Flesh Hounds
  *Pounce*, Soul Grinder *Grind Souls*, Blight Drones *Corroding Fog*, Blood Slaughterer *Wards of Blood*, Lord of Change *Veil of Fate* (passive).
- **Swapped (6):** Bloodletters *Hunger for Skulls*, Fiends *Stupefying Musk*, Bloodthirster *Descent of Wrath* and *Blind Rage*, Lord of Change
  *Bolt of Change*, Herald on Juggernaut *Loose the Hounds*.
- **Changed (2):** Herald *Chaos Cry*, Herald on Juggernaut *Rage of Khorne* (the hidden Waaagh! part goes).
- **Kept:** Nurglings, Furies, Brimstone Horrors, Lost Soul, Herald of Tzeentch, Brass Scorpion, Alpha Flesh Hound, all other commander abilities.
- **The player loses:** the Bloodletters' bombs, the Fiends' exploding spears, the Bloodthirster's escape and his bombs, the Lord of Change's
  Screamer, the Juggernaut's Brimstone Horrors.
- **Icons:** 81 pictures. 38 upgrades and 6 stratagems drawn for this pack, 18 research signs that exist already, 18 for abilities (15 of
  them shared by all packs), 1 building card. No Ork picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | The Bloodthirster drops bombs and teleports home when hurt. Let him dive onto the enemy instead? He loses his escape. | **Yes.** He has wings and does not run. The Tyranids' Hive Tyrant lost the same escape. |
| 2 | A Daemonette leads both the Bloodletters and the Pink Horrors. Slaanesh leading Khorne's own is wrong. Give each squad a leader of its kind, a larger Bloodletter and a larger Horror? | **Yes.** No new art, the same models at a larger size. Needs a small plugin addition (the leader upgrade of a squad names its own figure), useful for Dark Eldar and Tyranids too. Daemonettes then no longer appear. Without it the Daemonette and her name stay. |
| 3 | The Herald on Juggernaut, a rider of Khorne, calls Tzeentch's Brimstone Horrors. Let him call a free pack of Flesh Hounds instead, every 120 s? | **Yes.** Same plugin addition as the Dark Eldar's decision 2. Without it he keeps the Brimstone Horrors. |
| 4 | The cover wall is still the Orks' scrap wall, in the menu and on the field: the source has no barricade. Use the pack's own obelisks, at wall height? | **Yes**, renamed Obelisk Wall. No new art, but nobody has seen it as cover: you get a picture first. Else only its icon is drawn. |
| 5 | Raise prices for what the new passive abilities add? | **Yes, by the simulator:** the Pink Horrors' price goes up until the pack is back at +3 % (stock Orks +2 %). It does not count what weakens enemies, so Plaguebearers get 1.1 times the price by judgement. |

Two recommendations of the Dark Eldar proposal cover this pack too: taking out the research that does nothing (*Gathering Storm*), and one set of
flat ability signs for all packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Nurglings | "Repair": heals vehicles and buildings | yes | Keep. The button gets the name its upgrade has, Soul Mending. |
| Pink Horrors | "Brimstone Bomb" with the leader upgrade | yes | Keep. |
| | nothing passive | - | **New, passive: Splitting Flesh.** Lost members come back one by one, free (one per 9 s). |
| Bloodletters | the same bomb, from the same upgrade | no | **Swap: Hunger for Skulls.** 8 s of +25 % damage and +3 armour penetration, cd 40. Comes with their leader. |
| Furies | "Swoop", 50 m, cd 25 | yes | Keep. |
| Plaguebearers | nothing | - | **New, passive: Creeping Rot.** Every 5 s enemies within 15 m take a little damage and lose 2 armour for 5 s. Several squads count once. |
| Blue Horrors | nothing | - | **New: Fires of Spite.** 8 s of +35 % attack rate, cd 40. |
| Flesh Hounds | nothing | - | **New: Pounce.** Jump onto the enemy, 25 m, cd 35. |
| Fiends | "Barbed Lash", exploding spears | no | **Swap: Stupefying Musk.** Enemies within 25 m: -30 % speed, -15 % damage for 8 s, cd 45. |
| Brimstone Horrors | run at the target and blow up | yes | Keep. |
| Lost Soul | "Mekaniak Repair": heals vehicles and buildings fast | yes | Keep: daemon engines run on bound souls. The button still has its Ork name; it becomes Soul Mending. |
| Herald of Tzeentch | "Gateway": a Screamer flies at the enemy and bursts, 50 m, cd 30 | the effect fits, the name does not | Keep, renamed Loose a Screamer. |
| Soul Grinder | nothing | - | **New: Grind Souls.** Kills one member of a living squad within 6 m and heals itself by up to 800; 400 damage to anything not alive. cd 50. |
| Blight Drone | nothing | - | **New: Corroding Fog.** Enemies within 50 m take 15 % more damage and lose 1 armour for 8 s, cd 50. Several count once. |
| Blood Slaughterer | nothing | - | **New: Wards of Blood.** 8 s of -35 % damage taken, cd 45. No charge: on Ork rules it only shoots. |
| Brass Scorpion | "Scorpion Charge": charge, 52 m, cd 20 | yes | Keep. |
| | "Engine Fury": +200 % attack rate for 10 s, costs itself 1000 health | yes | Keep: Khorne does not care whose blood it is. |
| Alpha Flesh Hound | nothing | - | Leave: the unit has no upgrade slots, so it would get no button. |

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Bloodthirster | "Burning Rift": bombs around him, then home, cd 120 | no | **Swap: Descent of Wrath.** Dives onto the enemy, 40 m, area damage 45 on landing, cd 35 (decision 1). |
| | "Hellfire": throws bombs, bought for 230 requisition, 20 power | no | **Swap: Blind Rage.** +50 % damage for 30 s, but for the first 12 s he fights on his own and takes no orders. cd 60. |
| | "Blood Rage": +20 % health, +4 armour | the effect fits, the name does not | Keep, renamed Brass Armour. |
| | "Brass Armour": his squad takes part of his damage and gets +15 % health | the effect fits, the name does not | Keep, renamed Shed in His Name. |
| | "Lash of Khorne": a burst over a short cone, with one of his weapons | the effect fits, the name does not | Keep, renamed Cinder Storm (he carries no whip, see Names). |
| | "Axe of Khorne", "No Escape", "Lord of Slaughter" | yes | Keep. |
| Herald | "Chaos Cry" (its upgrade says "Frenzy"): +50 % damage around her, more Waaagh! | yes | **Changed:** Waaagh! part out. Chaos Cry in both places. |
| | "Summon Brimstone Horror": one group | yes | Keep, renamed Summon Brimstone Horrors. |
| | "Rending Strike" (its upgrade says "Stunning Strike"): area damage and stun | yes | Keep. Rending Strike in both places. |
| | "Locus of Slaughter": more damage, experience and healing for her and her squad | the effect fits, the name does not | Keep, renamed Locus of Excess: her model is a Herald of Slaanesh. |
| | "Sweeping Claws", "Daemonic Hide", "Herald's Presence" | yes | Keep. |
| Lord of Change | "Gateway": sends one Screamer, 50 m, cd 30 | half | **Swap: Bolt of Change.** Warp lightning, area damage 80 at up to 50 m, cd 25. The lesser Herald keeps the Screamer. |
| | nothing passive | - | **New: Veil of Fate.** Daemons within 20 m take 10 % less damage. Several count once. |
| Herald on Juggernaut | "Rage of Khorne": +50 % damage around him, more Waaagh! | yes | **Changed:** Waaagh! part out. |
| | "Summon Brimstone Horror": two groups | no | **Swap: Loose the Hounds.** Calls one pack of Flesh Hounds, cd 120 (decision 3). |
| | "Brass Trample", "Daunting Roar", "Blood Feast", "Brass Hide", "Juggernaut Charge", "Herald's Presence" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

| Where | Now | New | Why |
|---|---|---|---|
| Commander | Herald | Herald of Slaanesh | that is her model, and there are two other Heralds |
| Leader of Bloodletters, of Pink Horrors | Daemonette Champion | Bloodreaper, Iridescent Horror | with decision 2 only |
| Stratagem, several Brimstone Horrors | Warp Rift | Brimstone Tide | the headquarters is called Warp Rift |
| Stratagem, +ranged damage and XP | Blood Frenzy | Rain of Warpfire | it only helps shooting |
| Stratagems, reinforcements | Flesh Hounds Reinforcements, Fiends Reinforcements | Flesh Hound Hunt, Fiend Revel | clumsy |
| Juggernaut's weapons | Brass Axe; Hellblade; Great Axe; Axe and Warpflame | Hellblade; Reaping Hellblade; Great Hellblade; Hellblade and Warpflame | the rider carries a hellblade |
| Bloodthirster's weapons | Bloodflail; Barbed Whip | Molten Breath; Cinder Breath | both shoot far, and he carries nothing but the axe |
| Unit of three | Blight Drone | Blight Drones | |
| Role of the Brimstone Horrors | Explosive Beasts | Explosive Daemons | |
| Role of the Herald of Tzeentch, the Lord of Change | Psyker Infantry | Daemon Sorcerer, Commander | |
| Role of the Blood Slaughterer (all weapons) | ... Vehicle | ... Daemon Engine | it walks |

Description lines that go with a lost ability change too: Fiends "Can throw explosives", Bloodthirster "Can teleport to safety".
`tools/text_check.py` calls the pack clean although "Mekaniak Repair" is left: it skips every title that ends in "repair". That gets fixed with it.

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Splitting Flesh, Hunger for Skulls, Fires of Spite, Pounce, Stupefying Musk,
  Bolt of Change, Veil of Fate.
- **Not tried on such a unit yet:** Creeping Rot and Blind Rage (so far only on the Necrons' Skorpekh Lord), Grind Souls (so far only on the
  squigosaur commander and his copies), Descent of Wrath (so far only squads), Corroding Fog, Wards of Blood, Loose the Hounds.
- **Descent of Wrath:** in a squad each jumper brings his own 3 damage. One jumper alone needs the multiplier, or he lands for nothing.
- **Grind Souls and the computer player:** the stock setting waits until the unit is held in melee, which never happens to a Soul Grinder. It
  gets the setting for ranged abilities. The Talos in the Dark Eldar proposal needs the same.
- **Screamer:** the model was seen on the creature itself (run `ov-dae`), not yet while the ability is used.
- **Looks:** the buffs on oneself show no effect of their own, and leaping squads glide in their pose. Both as with the Tyranids.

## Icons

From `tools/icon_check.py`: 63 open pictures (30 show a unit card in place of the upgrade or research, 2 a card as stratagem, 31 are the
Orks'), and the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" = drawn once for all packs, coloured
per pack.

**Look:** ash-grey stone and dark red flesh, copper edges, bone, and a burning red-orange glow. Stratagem sky: black to red with violet lightning.

### Upgrades: 38 pictures, own, from 30 sculpts

| Group | Pictures |
|---|---|
| Squads (3) | leader: crowned horned skull; squad larger I and II: horned daemon head with one or two marks |
| Points (6) | Warp Beacon I to III: one obelisk with stage marks; Warp Conduit I to III: one spiked shrine with stage marks |
| Bloodthirster (8) | weapons: burning maw in three versions (Hellfire, Molten and Cinder Breath), great axe; bonuses: Brass Armour, Shed in His Name, No Escape, Lord of Slaughter |
| Herald (5) | weapons: claws with flame, hurling claw, claw in an arc; bonuses: Locus of Excess (also the Juggernaut's Blood Feast), Daemonic Hide (also Brass Hide) |
| Herald on Juggernaut (5) | weapons: hellblade, reaping hellblade, great hellblade, hellblade with flame; bonus: Juggernaut Charge |
| Squad weapons (5) | Bloodletters: warpfire brand; Pink Horrors: greater warpflame; Flesh Hounds: spitting hound's jaw; Plaguebearers: blight launcher, plague breath |
| Soul Grinder (4) | warp blaster, bile mortar, flame torrent, iron claws |
| Blood Slaughterer (2) | skull shot, hellfire lance |

### Research: 18 pictures, all shared, all drawn already

The signs of the Tyranid set with this pack's colours: `armour` `armour_heavy` `guard` `health` `melee` `ranged` `turret` `pierce`
`price_building` `price_squad` `price_elite` `speed_squad` `speed_all` `capture` `xp` `veteran` `repair` `resource`.
`resource` (*Gathering Storm*) falls away with the Dark Eldar's decision 3.

### Stratagems: 6 pictures, own

| Stratagem | Subject |
|---|---|
| Brimstone Tide | three burning imps running |
| Daemonic Meteor | burning rock with a face |
| Gaze of Terror | the floating eye |
| Rain of Warpfire | flames falling from a violet sky |
| Flesh Hound Hunt | hound's head with its brass collar |
| Fiend Revel | Fiend, claws raised |

### Abilities: 18 pictures

15 shared signs. 13 have the names and subjects of the Dark Eldar proposal, two are new:

| Sign | Shows | Here on |
|---|---|---|
| `abi_leap` | arc with landing mark | Swoop, Pounce, Descent of Wrath |
| `abi_charge` | wedge breaking a line | Scorpion Charge |
| `abi_grenade` | grenade | Brimstone Bomb |
| `abi_frenzy` | three quick strokes | Fires of Spite, Engine Fury |
| `abi_strike` | blade through a plate | Hunger for Skulls, Rending Strike |
| `abi_screen` | shield in a haze | Wards of Blood, Veil of Fate |
| `abi_weaken` | broken blade in a ring | Stupefying Musk, Daunting Roar |
| `abi_rally` | raised blade with rays | Chaos Cry, Rage of Khorne, the Eye of Terror's Gaze of Terror |
| `abi_sweep` | blade in a circle | Axe of Khorne, Sweeping Claws |
| `abi_devour` | jaws around a drop | Grind Souls, Brass Trample |
| `abi_summon` | figure stepping out of a gate | Summon Brimstone Horrors, Loose the Hounds, the Obelisk Rows' Release Brimstones |
| `abi_repair` | the research sign's tool | Soul Mending |
| `abi_volley` | fan of shots | Cinder Storm |
| **`abi_regrow`** (new) | figure rising out of a broken one | Splitting Flesh; fits every pack whose squads regrow members |
| **`abi_corrode`** (new) | cracked, dripping shield | Creeping Rot, Corroding Fog; fits abilities that take armour away |

3 own sculpts: Loose a Screamer, Bolt of Change, Blind Rage. Ground: the dark disc with a glowing rim from the Dark Eldar proposal.

### Buildings: 1 picture

Nine show the pack's own cards already. The tenth, the cover wall, gets the card of its new model, or a drawn icon (decision 4).

### Keep

**Nothing of the Orks'.** The small white symbols and the order buttons are the same for every faction of the game and stay.

## Alpha Flesh Hound on sale

Listed among the units, sold by no building in any version: he stood on the Orks' Squigosaur, a campaign boss no building of the game sells. The ones in old test runs were put on the map by the test. Same story: Old One Eye in [tyr.md](tyr.md).

- **A unit of his own,** `unit_dae_alpha_hound`, on the Squighog Boyz as a squad of one (`"squad": 0.34`), not on the Deff Dread like Old One Eye: a hound has to be fast, turn at once, be alive and not end in a walker's fireball.
  The run clip is made for 10 to 11 m/s and the donor walks 10. `unit_dae_alphasquiguniq_*` stays known for saved games.
- **Numbers:** Blood Pit, 400 requisition and 40 power, 25 s, 7 population, 32 requisition a minute, `"limit": 1`. 4,200 health, armour 5, damage x3.2, armour piercing +3. Ability: Pounce, as the Flesh Hounds. The donor's upgrades are off.
- **Strength** (simulator, late, armies of nothing but him): +10 %, between the Flesh Hounds (-7) and the walker (+24). Whole faction: no change beyond chance.
- **Computer player:** list `alpha` in `pack/ai.json`, mostly in the late army "khorne".
- **Not run in the game yet.** Unseen: the button in the Blood Pit's menu, one hound coming out instead of three, the refusal of a second one, Pounce, his fall, a computer player buying him.
