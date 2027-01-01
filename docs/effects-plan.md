# Weapon effects and other visual effects of the packs

Tasks #63 and #82. Looks only: range, damage, timing and the simulation stay as they are. State (2027-01-01): **all 15 packs have
their own effects on `main`, each measured inside the frame-time limit and seen on film. The Eldar, approved by the owner on 2026-12-31, are out with 0.7.0; the 14 others and the
Eldar's later changes come with 0.8.0.** What is not proven, the borrowed shot sounds above all, stands at the end of section 6. Without a file `pack/effects.json` a pack looks as before.

## What was decided (owner, 2026-12-31: "yes to all")

- Change what is plainly wrong, leave what fits. The colour belongs to the faction, not to the paint scheme a player picks.
- Besides the shots four things, in this order: abilities, damage, deaths, engines. When it gets crowded the last goes first.
- At most 1 ms more a frame on average in a large battle, 2 ms in the busiest seconds.
- Only effects the game ships; recoloured where that works. A changed shot takes the sound of the weapon it borrows.
- Sample: Eldar. The other packs become a task of their own after his yes, for 0.7.0 only if they do not delay it.
- After the film (2026-12-31, "Yes to all"): the Eldar look goes in as filmed, with two changes: the blue burst where a lance hits about half as big, and the fire on
  damaged tanks on the hull with denser smoke. Both are done, section 5.

## 1. What is missing

Read from the game's data and our mapping tables (which model carries which gun, which look that gun has), for all 15 packs. The rows below the shots are the same for
every pack, because they have one cause: the overlay hides everything that hangs under the donor.

| What a player sees, most seen first | Today | Verdict |
|---|---|---|
| Shots, muzzle flashes, hits | the donor's | by pack, next table |
| Deaths of vehicles | the donor's explosion | fits machines; wrong for Tyranids and Daemons (burning scrap) |
| Damaged vehicles and buildings | the game's smoke and fire hang under the donor and are hidden | missing |
| Abilities that run | most show nothing | missing |
| Engines, hover, exhaust, dust | hidden with the donor | missing |
| Melee hits | the game's sparks and blood, by what is hit | fits |
| Buildings at work (vents, generators) | hidden with the donor | missing, left out by decision |
| Glow painted onto models | none | left out by decision |

| Pack | Built on | Wrong today | Fits | What it is to become |
|---|---|---|---|---|
| Eldar | Space Marines | bolters, gatling guns, stubbers, autocannon (orange tracers, muzzle fire); las-talon and melta of the Fire Prism | melta of the Fire Dragons, plasma, flamers | pale blue darts without muzzle fire, blue lances: **done, section 5** |
| Dark Eldar | Orks | sluggas, shootas, big shootas, rokkits, kannons | the green beams | thin green darts, green (violet) lances |
| Tau | Mechanicus | stubbers, radium and galvanic guns, eradication beam | phosphor, plasma | blue pulse shots, a blue rail beam, light blue ion |
| Tyranids | Orks | all guns, rokkits, kannons | the green beams of Hive Tyrant and Zoanthrope | green spit, no muzzle fire, no rockets |
| Chaos Daemons | Orks | shootas of the Horrors, rokkits and sluggas of the Blight Drones | Soul Grinder | blue and pink fire, green spit |
| Thousand Sons | Space Marines | bolter tracers, orange flames | plasma, tanks | blue bolts, blue-white flames, pink for the Pink Horrors |
| Emperor's Children | Space Marines | melta, las fusil and snipers of the sonic weapons | bolters | pink sound waves |
| Death Guard | Space Marines | flames and snipers of Plague Spewers and Blight Launchers | bolters | green |
| Leagues of Votann | Space Marines | flames of the blasters, melta of the beamers, las fusil of the rail rifles | bolters | blue |
| Custodes | Space Marines | las-talon and melta of the Caladius, snipers of the Sagittarum | bolters, melta of the Wardens | blue beams |
| Inquisition | Space Marines | flames of the incinerators | the rest | white flames |
| Chaos Space Marines, World Eaters, Sisters of Battle, Imperial Guard | | nothing | all | stay |

## 2. What the game has

129 looks of guns are carried by at least one weapon of the game (one of them is empty). The other 128 were photographed firing side by side, with the hit at the end, by
`tools/effect_sheet.py`, and so were 291 other effects (explosions, fire, smoke, sparks, buffs, engine flames). The pictures show the game's own art, so they are not in the
repository: run `vfx-cat2`, or run the tool again.

What the pictures settled:

- **Blue:** arc weapons, neutron laser, plasma, the lascannon's hit. **Light blue:** phosphor and gamma. **Green:** every Necron beam, the Eye of Mork. **Orange and yellow:** everything
  that fires bullets, the melta. **Red:** the time freeze and Aeon stave. Violet and pink do not exist.
- **Recolouring works** (seen: plasma in violet and pink, a green Necron beam in pink, a flamer's sparks in blue). It does not reach a hue that is
  painted into a picture: the tracer of a bolt rifle stays orange, and so do the red cores of the plasma hit and the green flash of the big particle beamer. For those another effect
  has to be taken.
- **Flames take a colour** (seen in blue, green, pink and white). Their hue is neither in the picture nor in the start colour but in a stream of numbers the particles hand to the
  shader (`CustomDataModule`), which is recoloured too.
- The bright red burst that can fill the screen is one of two: `Ability_TermCpt_FearMadeManifest_Base` (sits on the Terminator Captain's models only) or
  `Debuff_AnglesOfDeath_Large`. No Eldar unit showed either in these runs; the packs that do get the smaller one with their own tables.

<details><summary>All looks with their colours, read from the effects' own settings</summary>

| Look (`weapon_` left out) | Kind | Shot or beam | Muzzle |
|---|---|---|---|
| `aeonstaff_base` | shot, 75 m/s | red | red |
| `autocannon_base` | shot, 200 m/s | orange | yellow, orange, white |
| `autocannon_cognis` | shot, 200 m/s | orange | yellow, orange, white |
| `autocannon_ironhail` | shot, 200 m/s | orange | yellow, orange, white |
| `beam_deathray` | beam or flame | white, green | green, white |
| `beam_electrostaticgauntlets` | beam or flame | white, cyan | - |
| `beam_eradication` | beam or flame | white, yellow | yellow, white |
| `beam_eradication_small` | beam or flame | white, yellow | yellow, white |
| `beam_eyezofmork` | beam or flame | white, green | - |
| `beam_fluxarc` | beam or flame | white, green | green |
| `beam_gaussannihilator` | beam or flame | white, green | green |
| `beam_gaussblaster` | beam or flame | white, green | green |
| `beam_gausscannon` | beam or flame | white, green | green, white, light white |
| `beam_gausscannon_twin_linked` | beam or flame | white, green | green |
| `beam_gaussdestructor` | beam or flame | white, green | green |
| `beam_gaussflayer` | beam or flame | white, green | green |
| `beam_gaussreaper` | beam or flame | white, green | green |
| `beam_heatray` | beam or flame | - | green |
| `beam_heavyarcpistol` | beam or flame | white, cyan | white, cyan |
| `beam_heavygravcannon` | beam or flame | white, green, blue | green |
| `beam_heavylaserdestroyer` | beam or flame | blue, white | orange, red, yellow |
| `beam_heavymelta` | beam or flame | white, orange | white, blue, orange |
| `beam_lascannon` | beam or flame | blue | blue |
| `beam_lastalon` | beam or flame | blue, white | orange, white, light white |
| `beam_melta` | beam or flame | white, orange | white, blue, orange |
| `beam_melta_small` | beam or flame | white, orange | white, blue, orange |
| `beam_melta_twin` | beam or flame | white, orange | white, blue, orange |
| `beam_neutron` | beam or flame | cyan, white | cyan, dark |
| `beam_particlebeamer` | beam or flame | white, green | green, white, light white |
| `beam_particlecaster` | beam or flame | white, green | green, white, light white |
| `beam_particlewhip` | beam or flame | white, green | green, dark |
| `beam_shokkrifle` | beam or flame | white, cyan | light orange, orange, cyan |
| `beam_teslacannon` | beam or flame | white, green | green |
| `beam_teslacarbine` | beam or flame | white, green | green |
| `beam_timefreeze` | beam or flame | white, red | red, pink, light white |
| `beam_torsioncannon` | beam or flame | white, green | cyan |
| `beam_transdimensional` | beam or flame | white, green | green, white |
| `beam_volcanolance` | beam or flame | yellow, orange, blue | red, white, light orange |
| `beam_zzapgun` | beam or flame | white, cyan | light orange, orange, cyan |
| `bolter_carbine` | shot, 125 m/s | yellow, white | orange, red, white |
| `bolter_carbine_debuff` | shot, 125 m/s | - | orange, red, white |
| `bolter_heavy` | shot, 100 m/s | - | orange, red, white |
| `bolter_heavy_vehicle` | shot, 100 m/s | yellow, white | orange, red, white |
| `bolter_heavypistol` | shot, 100 m/s | yellow, white | orange, white, light white |
| `bolter_rifle` | shot, 125 m/s | yellow, white | orange, red, white |
| `bolter_rifle_auto` | shot, 125 m/s | yellow, white | orange, red, white |
| `bolter_sniper` | shot, 150 m/s | yellow, white | orange, red, white |
| `bolter_sniper_ability` | shot, 200 m/s | - | orange, red, white |
| `bolter_sniper_stalker` | shot, 150 m/s | - | orange, red, white |
| `bolter_storm` | shot, 100 m/s | yellow, white | orange, red, white |
| `bolter_tempest` | shot, 100 m/s | yellow, white | orange, red, white |
| `cannon_base` | shot, 60 m/s | - | white |
| `cannon_belleros` | shot, 60 m/s | - | white, cyan, blue |
| `cannon_daedalus` | shot, 60 m/s | - | white |
| `cannon_disruptor` | shot, 60 m/s | - | white |
| `cannon_ferrumite` | shot, 60 m/s | - | white, orange, blue |
| `cannon_kannon` | shot, 60 m/s | - | white, red, orange |
| `cannon_killkannon` | shot, 60 m/s | - | white, red, orange |
| `cannon_lobba` | shot, 60 m/s | - | white, orange, red |
| `cannon_opressor` | shot, 60 m/s | - | white, red, orange |
| `cannon_ordnance` | shot, 60 m/s | - | white, red, orange |
| `cannon_siegebreaker` | shot, 150 m/s | - | white, red |
| `empty` | shot, 150 m/s | - | - |
| `flamethrower_flamer` | beam or flame | - | white |
| `flamethrower_flamer_cognis` | beam or flame | white | - |
| `flamethrower_heatray` | beam or flame | white, green | - |
| `flamethrower_heavyflamer` | beam or flame | - | white, orange |
| `flamethrower_heavyflamer_dreadnought` | beam or flame | white | - |
| `flamethrower_incendinecombustor` | beam or flame | white | - |
| `flamethrower_incendiumcannon` | beam or flame | white, orange | - |
| `flamethrower_pyreblaster` | beam or flame | - | white |
| `flamethrower_pyreblaster_small` | beam or flame | - | white |
| `flamethrower_skorcha` | beam or flame | - | white, red |
| `flamethrower_skorcha_deffdread` | beam or flame | white, red | - |
| `gatling_assaultcannon` | shot, 100 m/s | - | orange, red, white |
| `gatling_assaultcannon_beam` | beam or flame | - | orange, red, white |
| `gatling_assaultcannon_termcpt` | shot, 100 m/s | - | orange, red, white |
| `gatling_bulletstorm` | beam or flame | - | orange, red, white |
| `gatling_castigator` | shot, 100 m/s | - | orange, red, white |
| `gatling_heavyonslaught` | shot, 100 m/s | orange | orange, red, white |
| `gatling_onslaught` | shot, 150 m/s | - | orange, red, white |
| `grenade_autolauncher` | shot, 150 m/s | - | white |
| `grenade_auxgrenade` | shot, 150 m/s | - | white |
| `grenade_fragstorm` | shot, 150 m/s | - | white |
| `grenade_lobba` | shot, 150 m/s | - | white |
| `grenade_rokkitlauncha` | shot, 150 m/s | - | white |
| `grenade_thumpgun` | shot, 150 m/s | - | white |
| `heavystubber_base` | shot, 75 m/s | - | orange, red, white |
| `heavystubber_cognis` | shot, 75 m/s | - | orange, red, white |
| `heavystubber_icarusironhail` | shot, 75 m/s | - | orange, red, white |
| `heavystubber_ironhail` | shot, 75 m/s | - | orange, red, white |
| `phosphor_blaster` | shot, 75 m/s | cyan, white | - |
| `phosphor_heavyblaster` | shot, 100 m/s | cyan, white | - |
| `pistol_base` | shot, 150 m/s | orange | orange, red, white |
| `pistol_bigslugga` | shot, 80 m/s | orange | - |
| `pistol_gamma` | shot, 85 m/s | cyan | light cyan, orange, cyan |
| `pistol_grotpistol` | shot, 75 m/s | - | - |
| `pistol_kustommegablasta` | shot, 80 m/s | cyan, white | white, cyan, blue |
| `pistol_kustommegacannon` | shot, 80 m/s | - | white, cyan, blue |
| `pistol_slugga` | shot, 80 m/s | - | - |
| `pistol_snazzgun` | shot, 150 m/s | - | orange, red, white |
| `plasma_caliver` | shot, 100 m/s | - | - |
| `plasma_cannon` | shot, 90 m/s | blue, white | white, blue |
| `plasma_culverin` | shot, 100 m/s | cyan, white | white, blue |
| `plasma_decimator` | shot, 90 m/s | - | - |
| `plasma_decimator_supercharged` | shot, 100 m/s | - | blue, white |
| `plasma_doomsdayblaster` | shot, 120 m/s | - | white, green |
| `plasma_gun` | shot, 100 m/s | - | - |
| `plasma_gun_Imp` | shot, 100 m/s | blue | white, blue |
| `plasma_macroplasmaincinerator` | shot, 90 m/s | - | - |
| `plasma_macroplasmaincinerator_abi` | shot, 100 m/s | - | blue, white |
| `plasma_shot_abi` | shot, 100 m/s | - | blue, white |
| `plasma_voiddragon` | shot, 120 m/s | - | white, green |
| `radium_serpenta` | shot, 150 m/s | cyan | light cyan, orange, cyan |
| `rifle_bigshoota` | shot, 100 m/s | orange | orange, red, white |
| `rifle_deffstormmegashoota` | shot, 100 m/s | red | - |
| `rifle_enmiticexterminator` | shot, 100 m/s | green | cyan, green, white |
| `rifle_galvanic` | shot, 150 m/s | - | - |
| `rifle_heavylaserdestroyer` | shot, 250 m/s | - | orange, red, yellow |
| `rifle_kustomshoota` | shot, 85 m/s | orange | orange, red, white |
| `rifle_lasfusil` | shot, 150 m/s | orange | orange, white, light white |
| `rifle_lasgun` | shot, 150 m/s | orange | - |
| `rifle_lastalon` | shot, 150 m/s | orange | orange, white, light white |
| `rifle_multilas` | shot, 150 m/s | orange | white |
| `rifle_shoota` | shot, 85 m/s | - | - |
| `rifle_synapticdisintegrator` | shot, 300 m/s | green | cyan, green, white |
| `rifle_transuranicarquebus` | shot, 175 m/s | - | orange, red, white |
| `rifle_twinbigshoota` | shot, 100 m/s | orange | orange, red, white |
| `wurrjaw_aoe` | beam or flame | - | - |

</details>

## 3. How it works

**Shots** (`plugin/Shots.cs`). The game draws a gun through a `VisualPuppetWeapon`, made for every model from the `WeaponData` of its unit. For a model of a pack it is handed
a copy of that `WeaponData` that names another weapon's look (flash, shot, beam, hit). The simulation keeps its own object, made earlier from the same data, so nothing it
reads changes, and an ability finds its gun as before. The sound is asked for by the gun's number (`CombatSoundModule.TryGetWeaponData`) and gets the same copy. Stock
factions keep the game's objects.

- A gun that fires single shots can look like a beam: it stands for `beam` seconds at each shot.
- A gun that fires without a break (flamers) can only look like another beam or flame.
- Rockets, grenades, psychic bolts and other things that fly as objects of their own (`ProjectileData`) are not changed by this but by `plugin/Blasts.cs` (keys `flying` and `blasts`): the
  drawing code is handed a copy of the game's object with another picture, the simulation keeps its own numbers and never sees the copy.

**Colours** (`plugin/EffectColour.cs`). The game keeps one pool of effects per asset id. A colour gets an id of its own that Unity's asset system is told to answer with the
same effect, so the coloured ones fill a pool of their own and are coloured once, when the pool makes them, not at every shot. Start colours, colours over the life of a particle,
lights, material and graph colours take the new hue and keep their brightness; white cores and black smoke stay. **It works**, violet and pink included.

**Glow, damage, engines** (`plugin/Extras.cs`). Four times a second a list is made of what could be shown; the first `MostEffects` (40) of it are: near before far, nothing off the
screen or beyond 130 m, auras before glow before damage before engines. Taken from the game's pool and given back. At effects quality "low" there are none. An aura is also made off the screen (last in line),
so that it is there when the camera jumps to its owner. It goes beside him instead of hanging on him, and when he falls it only stops making new particles: the game's own stop takes an effect off the screen in one picture.

**Switches** in the config file: `OwnEffects = false` turns everything off (the look of 0.6.0), `MostEffects` is the limit. In the sample as filmed first the switch only
turned off the shots; glow, damage and engines went on. Repaired since, and seen in the replay below: not one effect started.

**Sizes.** An effect in another size is made the same way as one in another colour: a pool of its own, each one changed once when the pool makes it (size and speed of the
particles, the place they come from). The scale of the object is no use, the game sets it at every start.

**Forms** (`form`, for `glow`, `damage`, `engine`, `flying` and `blasts`): `"size=0.42 speed=1.8 life=1.6 rate=0.6 grey=3 alpha=1 light=0.5 trail gather"`, each a factor on what the game's effect has: size and speed of
the particles, how long they live, how many come, how bright and how thick they are. `trail` = they stay in the air where they were made while the vehicle drives on; without it a
cloud moves with the vehicle as if glued to it. `gather` = it comes up from nothing; some of the game's smokes start as if they had been there all along.

### `pack/effects.json`

| Key | Meaning |
|---|---|
| `shots` | a list; the first line whose `gun` fits is taken |
| `gun` | the game's weapon ids or names of looks (`weapon_bolter_rifle`), `*` and `?` allowed |
| `like` | the weapon or look it takes; without it only the colour changes |
| `colour` | `"#rrggbb"`, then `whites=0..1` (colours the white parts too), `greys=0..1` (colours everything, grey too: **smoke, steam and fog need it**, the game draws them in grey and they stay pale without it) and `light=` (brighter or darker). With `greys` several layers take the colour one over the other: name a paler one than you want |
| `flash` | `false` = no muzzle fire and no shells; or another weapon's |
| `hit`, `sound` | another weapon's; `false` = the gun's own |
| `hitSize` | the hit so many times as large: `0.5` = half |
| `light` | the light that its bolts, beams, flashes and hits throw, so many times the game's: `0` = none, without the key as in the game. **Each light costs time and a squad fires many bolts** (section 6), so every changed gun has `0`, except the Eldar's, which keep their light and are inside the limit with it. Not the `light=` inside `colour`, which makes the colour itself brighter |
| `speed` | how fast the drawn bolt flies, a whole number that takes the place of the look's own (not a factor). The simulation keeps its own, so the moment of the hit does not change. No pack uses it yet |
| `beam` | `[shortest, longest]` seconds a beam stands |
| `flying` | rockets, shells, psychic bolts on their way: `what` (the game's projectile ids), then `like` (another projectile) or `effect` (asset id), `colour`, `size` or `form` |
| `blasts` | what bursts where they land, and where a vehicle dies: the same keys, `what` = ids of explosions and areas (`*aoe_prjctl_...`, `expl_..._destruction`) |
| `bursts` | an effect on the donor's own list of a model (a burst of an ability) in another `colour` or `size`, by its asset id `effect` |
| `aura` | what a unit always has about him, from its first moment to its death: the keys of the next row without `below` and `seconds`. First in line when `MostEffects` is reached. `filled` (0 to 1, for an altar, `bdg_` id): only once it stands and its meter is so full, so that its fire can grow. `joint`: a joint of our model carries it, `at` then counts in metres from there |
| `fall` | `colour` and `form` of the vapour over the ground a fallen avatar spoils (`"fall"` in `units.json`); `effect` = another effect (asset id) for it, `rings` = from how many places it comes, from the middle outwards: `[1, 5, 9]`. **Large soft smoke is dear**: its price is the number of layers over each other, so few thick ones (`rate=0.036 alpha=2.9`), not many thin ones |
| `marks` | the sign the game hangs on those an ability hits, and on him who uses it: `for` (ability ids), `status` (the game's name of the sign: `Debuff` = red flames, `IngrainedSuperiority` = thin red arrows over the head), `colour`, `form`, `by` (model name of `mapping.json` that wears the sign himself), `radius` (45 m) and `seconds` (11) in which a sign counts as his |
| `glow`, `damage`, `engine` | lists of lines with `for` (ability ids, else model names of `mapping.json` or `bdg_` ids), `effect` (asset id), `colour`, `size`, `at` (`[[right, share of the height, forward], ...]`), `below` (damage: share of health), `seconds` (glow), `form`. The height counts from the model's ground, for `damage` from its lowest point: the hull of a skimmer hangs 2 m in the air |
| `work` | what a building shows while it is built, makes a unit, is upgraded or opens its gate: as above with `when`, `"at": "set"`, `count` and `lamp`; [building-doors.md](building-doors.md), "Construction and work". Last of all when it gets crowded |

## 4. The budget

**With the two changes of 2026-12-31** (plugin `52cf99977c8911b9`, 1080p medium, normal speed, this time on `ai`, a Radeon RX 5600/5700, because the player's machine was in use;
no other game ran beside it). The same battle, but six kinds of vehicles are set to 50 % or 28 % of their health three times in every window, with the effects off as well as on, so that the denser
smoke and the fire are really in the picture. Two launches with five windows of 25 s for each state:

| | Average, launch 1 / 2 | 95 of 100 frames under, 1 / 2 |
|---|---|---|
| Off (as in 0.6.0) | 33.96 / 33.78 ms | 43.9 / 44.9 ms |
| Everything | 34.59 / 33.34 ms | 44.8 / 42.6 ms |
| On against off, five pairs each | +0.63 / -0.44 ms | +0.9 / -2.3 ms |

- **All ten pairs: 0.1 ms more on average, 0.7 ms less in the busiest frames.** Inside the limit of 1 and 2 ms, so the smoke did not have to be thinned out.
- Nine of the ten pairs lie between 1.4 ms less and 0.9 ms more. The tenth is 3.8 ms more: that window had one frame of half a second, which came in no other window with or
  without effects. Its cause is not known.
- All 40 places for extras were taken in this battle.

**Before the two changes**, on the player's machine (RTX 5070 Ti, no window, 1080p medium, normal speed, another test running beside it): 25 Eldar units against 24 Ork units, more Orks coming in
twice, saved as the fight begins and loaded nine times in one launch, with the effects off, with the shots only, and with everything, in turn. 25 s are measured each time
(`tools/effect_cost.py`). Two launches, three windows for each state in each. In launch 1 the smoke and fire on damaged vehicles did not work yet, so only launch 2 has
everything.

| | Average, launch 1 | Average, launch 2 | 95 of 100 frames under, 1 / 2 |
|---|---|---|---|
| Off (as in 0.6.0) | 24.6 ms | 27.0 ms | 31.2 / 34.3 ms |
| Shots only | 22.8 ms | 26.3 ms | 28.0 / 32.6 ms |
| Everything | 23.8 ms | 25.1 ms | 29.6 / 32.0 ms |

- **Everything against off, window by window: 1.4 ms less on average** (from 5.0 less to 0.5 more), 2.0 ms less in the busiest frames. The allowed 1 and 2 ms are not used. The
  likely reason: the darts have no muzzle fire and no shells, which cost more than what is added.
- **How sure that is:** the same state differed by up to 5 ms from window to window, because each fight goes its own way and another test ran beside it. Six pairs show no rise; they
  cannot rule out a small one of about half a millisecond. It was one battle with one pack.
- The limits: 40 extras at once on the whole screen (reached in this battle, 1050 wishes left out), nothing beyond 130 m or off the screen, engines dropped first, then damage, then
  glow. One glow for each man, one or two fires for each vehicle or building. The list costs 0.25 ms four times a second.
- The thinner smoke launchers for more than two units, which he agreed to: done with the other packs, section 6.

## 5. The sample: Eldar

Table: `pack/effects.json` of dow4-eldar.

| What | Before | Now |
|---|---|---|
| Shuriken weapons (guardians, rangers, jetbikes, Falcon, turrets, ...) | yellow tracers, muzzle fire, bolter noise | pale blue darts without muzzle fire, plasma sound |
| Reaper launchers, long rifles | yellow tracers | a pale blue streak, las fusil sound |
| Fire Prism, Wave Serpent's lance, War Walker's bright lance | orange flash, yellow tracers, melta | a blue beam of 0.25 to 0.45 s with a small blue burst (half the lascannon's), laser sound |
| Fire Dragons | melta beam | unchanged, by decision |
| Flamers (Storm Guardians, Wraithlord, one War Walker), grenades | stock | unchanged |
| A unit whose ability runs | nothing | a soft blue glow at the feet, 8 s at most |
| Vehicle under 60 % and under 30 % health | nothing | a dense black cloud over the back of the hull, then fire on the hull as well |
| Building under half its health | nothing | two fires |
| Falcon, Fire Prism, Wave Serpent, jetbike | nothing | a faint blue light under the hull, dust |
| Death of a vehicle | the game's explosion | unchanged, it fits a machine |

**Film:** `out/runs/vfx-film7/film/both_small.mp4` (40 s, before above, after below; not in the repository; plugin `52cf99977c8911b9`). The same saved battle is loaded twice, but the two
fights then go their own way, so it is not the same shot side by side. The test script holds one tank at 55 %, one at 28 % and a War Walker at 50 % of their health and the headquarters at 40 %,
and it blows up the Fire Prism at the end. The first film, which the owner approved, is `out/runs/vfx-film5/film/both_small.mp4`.

![Before (left) and after (right) in the first film, every 3 seconds](img/effects-eldar.jpg)

**The two changes he asked for:**

![Above: the hit of a lance in the first film, and the same hit at full size, half and a third side by side. Below: damaged tanks in the first film and now](img/effects-eldar-2.jpg)

- **The lances' hit** is half as large (`"hitSize": 0.5`), in every direction. It is no longer the brightest thing in the picture.
- **Fire and smoke** sat too low because the height was counted from the ground under the hovering hull. It is now counted from the hull. The smoke is another of the game's
  effects (`Smoke_Damage_Building`, made smaller), chosen from twelve that were tried on the tanks. On a War Walker or Wraithlord, which are narrower, it hides part of the
  upper body. **Replaced the same day, below.**

**The smoke, once more (2026-12-31, evening).** The dense smoke read as a round dark ball standing still over the vehicle. It is now two smaller ones out of step with each
other: a pale cloud (`Smoke_Damage_Vehicle`, three times as bright) and a small dark one (`Smoke_Damage_Building`). Both rise faster, have a ragged edge and stay behind when the
vehicle drives. The pale one shows on dark ground, the dark one on sand. On walkers they are half as large and start behind the shoulders, so the body stays visible. The jetbike (not filmed) has the pale one
only.

![Left before, right now: Falcon and Fire Prism with a War Walker beside them on dark ground, the same vehicles on sand](img/effects-eldar-smoke.jpg)

- About 20 other variants were filmed on tanks and walkers in five launches (chimney, exhaust and building smoke of the game, thinner, stretched, brighter): the chimney smoke breaks into
  beads when the vehicle drives, the dark ones vanish on dark ground, the pale ones alone are weak on sand.
- Frame times (`fx2-smokecost`, plugin `cf3ea51e64a8074b`, on `ai`, five windows of 25 s each, six vehicles kept smoking): off 34.48 ms, everything 34.56 ms on average (**+0.08 ms**); 95 of
  100 frames under 44.59 and 43.94 ms (**-0.65 ms**). Inside the limits of 1 and 2 ms.
- Same battle with the old and the new smoke: `fx2-smokefilm/film/both.mp4`; on sand: `fx2-smoke5/film/desert.mp4`. The simulation is not touched by this, so no new replay was made for it.

**Replay:** recorded with the effects on, played again with `OwnEffects = false`: 3841 ticks (240 s) with equal checksums (`vfx-det5`, plugin `52cf99977c8911b9`). While it was recorded 34 guns were
drawn as others, 3405 sounds were asked for, and glow, hull lights, smoke and fire were playing; in the replay nothing of ours was started. The script damages the vehicles at the
same ticks in both. Two corrections to what stood here before: in `vfx-det3` only the shots were off in the replay (the switch did not reach the rest), and `vfx-det4` diverged
because the test script itself wrote the health at different ticks (2806 and 2812), exactly where the first difference is.

### Not proven

- The sound was never heard: the test machines have none. The log says which sound each gun was given and that the game asked for it.
- One whole match with the merged build was played (`vfx-match1`, plugin `d5ea6f4d04e562e5`, plugin code as in 6f0ad40): Eldar against the computer on six slots, won, 408 guns drawn as others, 84 effects
  started, no fault. A match between two packs with effects of their own was not: only the Eldar have a table.
- Shots of abilities that throw an object of their own (the Autarch's charged shot, the Wave Serpent's salvo) stay stock.

## 6. The other packs (#82)

Tables: `pack/effects.json` in each pack's repository, for **0.8.0**; 0.7.0 has only the Eldar with the repaired smoke.

| Pack | Its own look | Unchanged |
|---|---|---|
| Dark Eldar | splinter weapons: thin green darts without muzzle fire; lances violet; what the vehicles throw: violet balls; green liquifier flames | - |
| Tau | pulse weapons: blue bolts; Hammerhead: a blue beam with a small blue hit in place of the fireball; ion and fusion light blue | flamers, missiles |
| Tyranids | green spit, bile in place of flames, acid balls in place of rockets, a green burst in place of scrap when a big one dies | - |
| Chaos Daemons | Pink Horrors pink fire, Blue Horrors and towers blue, Blight Drones and Plaguebearers green | Soul Grinder |
| Thousand Sons | inferno bolts blue, flames blue and white, Pink Horrors pink | tanks |
| Emperor's Children | sonic weapons: a pink wave, the Dreadnought's Blastmaster too | bolters, tanks |
| Death Guard | Plague Spewers and Blight Launchers green | bolters, tanks |
| Leagues of Votann | blasters a blue stream; beamers, rail rifles and the tanks' big guns blue beams | bolters |
| Custodes | tanks, towers and Sagittarum Guard: blue beams | bolters, melta of the Wardens |
| Inquisition | incinerators: white flames | the rest |
| Chaos Space Marines, World Eaters, Sisters of Battle, Imperial Guard | no shots changed | all shots |

All 14, by the owner's list of extras: a glow while an ability runs, smoke and fire on damaged vehicles and buildings, light under what hovers. The rest of what changed:

- **Psychic powers** (review point 2). The Librarian's Smite and lightning, which nine packs borrow for their own casters, are objects that fly, not guns: red in the game, now in the pack's colour from
  the gathering to the hit. The Farseer's is blue. Seen on film for the Farseer, the Sorcerers and the Librarian of the Inquisition.
- **Walkers and Dreadnoughts** (review point 1) have the small smoke behind the shoulders, as the War Walker has now.
- **The bright burst of the heavy tanks** is half as large, and blue where the gun is. So is the red burst of the Terminator Captain.
- **Smoke launchers:** with more than two units in smoke each gets fewer puffs, down to a third (`plugin/Smoke.cs`). Seen with six tanks: 21 to 30 clouds, each at 0.95 to 0.67.

![Before and after for the ten packs with shots of their own, at the moment of the film where the pack's colour is strongest](img/effects-packs.jpg)

The films (`tools/effect_fights.py`) load the same saved battle with the effects off and on; the two fights then go their own way. They show the tables of `main`: `~/.cache/dow4-build/vfx2/films2/<pack>.mp4`, 14 s
each, before on the left, after on the right (Guard and Dark Eldar share a battle, so do Thousand Sons and Daemons). Counted over them the pack's colour is in no frame before, and after in 56 of 167 frames looked at
(Dark Eldar), 16 of 168 (Tau), 60 of 168 (Tyranids), 6 of 168 (Daemons, the pink fire alone), 9 of 168 (Thousand Sons), 11 of 168 (Emperor's Children), 18 of 167 (Death Guard), 6 of 167 (Votann), 7 of 168
(Custodes). White cannot be counted for the Inquisition, whose armour is white; the picture shows it. The large orange flash and the yellow columns are the game's own: both sides have them equally often.

**Frame times: inside the limit** (1 ms on average, 2 ms in the busiest seconds). About 26 squads and vehicles a side with their own models, half of the vehicles kept damaged; the same saved battle loaded
again and again in one launch, effects off and on in turn, 25 s each, 1080p medium, normal speed, on the player's machine without a window (`tools/effect_fights.py cost`). Tables as on `main`; plugin
`8b56cceceb6fb47a` for the runs `fx2-G`, `0daa6249cf068370` (`main` at `bab864f`) for the others. Where two packs fight each other the number holds the effects of both.

| Battle | Off | On against off, average | The single pairs | 95 of 100 frames | Run |
|---|---|---|---|---|---|
| Tyranids against the game's Space Marines | 33.1 ms | **-0.22 ms** | +0.4 -1.1 +0.4 -0.6 | -0.54 ms | `fx2-G-tyr` |
| Dark Eldar against the game's Space Marines | 23.1 ms | **+0.37 ms** | +1.2 -1.2 +0.1 +1.4 | +0.49 ms | `fx2-G-dke` |
| Imperial Guard against the game's Orks | 26.5 ms | **-0.71 ms** | -1.6 -0.7 -0.1 -0.4 | -1.09 ms | `fx2-G-gua` |
| Thousand Sons against Chaos Daemons | 29.3 ms | **-0.22 ms** | +0.6 -0.3 -1.0 | -0.12 ms | `fx2-M1` |
| Death Guard against Dark Eldar | 30.4 ms | **-0.57 ms** | -0.8 -0.2 -0.8 | -1.30 ms | `fx2-M1` |
| Leagues of Votann against the game's Orks | 26.6 ms | **+0.09 ms** | -0.0 +0.5 -0.2 | -0.52 ms | `fx2-M3` |
| Custodes against the game's Orks | 27.9 ms | **+0.30 ms** | +0.2 +0.6 +0.1 | +0.17 ms | `fx2-M3` |
| Inquisition against the game's Orks | 32.4 ms | **-0.20 ms** | -0.0 -0.4 -0.1 | -1.16 ms | `fx2-M4` |
| Sisters of Battle against the game's Orks | 33.0 ms | **+0.54 ms** | +1.3 -0.6 +0.9 | -0.75 ms | `fx2-M4` |
| Emperor's Children against the game's Orks | 26.9 ms | **-0.12 ms** | +0.3 -0.4 -0.3 | -0.51 ms | `fx2-M5` |
| Tau against the game's Orks | 26.2 ms | **+0.14 ms** | +0.0 -0.6 +1.0 | +0.27 ms | `fx2-M5` |
| Eldar against the game's Orks | 21.7 ms | **-0.70 ms** | -1.3 -0.5 -0.3 | -1.58 ms | `fx2-M5` |
| Chaos Space Marines against the game's Orks | 22.2 ms | **+0.39 ms** | +0.0 +0.9 +0.2 | -0.37 ms | `fx2-M6` |
| World Eaters against the game's Orks | 23.4 ms | **-0.10 ms** | -0.5 -0.2 +0.4 | -0.01 ms | `fx2-M6` |

One pair swings by about 1 ms either way, so a mean of three or four says "no cost that shows", not which pack is cheaper. The numbers hold for that machine (RTX 5070 Ti); a slower one was not measured with these tables.

The first tables were over the limit by 5 to 7 ms. What cost the time was found without a battle (`tools/effect_price.py`: a dozen of one effect, or ten to fourteen guns with one look, over empty ground, on `ai`, where an
empty window differs by 0.1 ms and a battle by several):

| What | Cost a frame | Now |
|---|---|---|
| the light a fire on a damaged vehicle throws | 0.2 ms **each** | none: the flames are the same, the ground beside them is no longer lit; the Eldar's too |
| the same fire 1.4 to 2.8 times as large, in the World Eaters' arena (five or six of them) | 3.0 ms with their light, 0.44 ms without, all together | no light |
| the lascannon's blue burst as the hit of a beam | about 2 ms for 14 guns | the small burst of the Eye of Mork in the pack's colour, 0.1 ms; the Eldar's lances keep the blue one |
| the Kustom Mega-Blasta's spit | 0.6 ms for ten guns over empty ground, +5 ms in a Tyranid army | the slugga's shot in the pack's colour without muzzle fire, 0.1 ms |
| the light of bolts and hits | about half of the first tables' cost in battle | none; the Eldar's four kinds of shot keep it |
| smoke of a damaged vehicle | 0.05 ms each | unchanged |
| glow, light under the hull, flames without light, bursts | 0.02 ms each or less | unchanged |
| for comparison, the game's own ten zzap guns | 10 ms | Dark Eldar and Tyranids, who replace them, save that |

- What stood here before, that glow, smoke and fire cost nothing, was wrong as far as the fire goes: it had been measured with few burning vehicles, and the Guard went to `main` with it. Repaired there.
- Measure on a quiet machine. On `ai` Blender and ffmpeg moved the same battle by 5 ms and more from one window to the next; one such run (`fx2-M2`, Chaos and World Eaters: 63 ms a frame with the effects off) was
  thrown away and repeated as `fx2-M6`.

**Match and replay** (plugin `1a0814ecea713ac1`, commit `6a890ff`, tables as on `main`). A whole match of computer players with Tyranids, Guard and Emperor's Children against Daemons, a stock army and Dark Eldar: won after
4.8 minutes, no fault (`fx2-H-match`). A battle recorded with the effects on and played again with them off: 3841 ticks (240 s) the same (`fx2-H-det`). The one scripted move order in it was not carried out, because
its unit was dead by then; an earlier recording with the order was the same too (`fx2-i-det2`, older tables). What came to the plugin since then is from other tasks (fog of an avatar, altars).

### Not proven

- Nobody has heard the borrowed shot sounds: the test machines have none (review point 4).
- The psychic powers of the Tyranids, Dark Eldar and Daemons are in the tables but no film shows one: only slot 1 can be told to cast, and it takes Space Marine packs on this map.
- When the effects are switched off and on inside one launch, as the films do, a caster's first gathering stays red. In a battle that starts with them on it is right (`fx2-probe`). A player cannot
  switch them inside a battle.
- The white flame of the Inquisition's Dreadknight is very bright for a quarter of a second.

## 7. What is left

1. The owner's look at the films of the other packs (above). For trying out effects in one launch: the orders `own table <x>` (reads `effects_<x>.json`) and `fx <asset id>~x0.5` (another size), both in
   `plugin/PlayerOrders.cs`. `tools/effect_guns.py` says without the game what each gun of a pack becomes, and what is wrong with a table.
2. Flamer squads, Krieg and Genestealer Cults use the same keys.
