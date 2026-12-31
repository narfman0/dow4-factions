# Leagues of Votann: abilities and icons

Pack `vot`, Space Marine rules. Proposed and approved 2026-12-30, built and tested in four matches the same day. The section
"Result" says what was built and seen; everything below it is the proposal as approved.
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Everything is worked out from the
pack's tables, its models and the game's data (Patch 2), no match was run for it. Shared things have the names of the
[Chaos Space Marines](csm.md) (same donor), [Inquisition](inq.md), [Sisters](sob.md), [Tau](tau.md), [Guard](gua.md) and [Eldar](eld.md) proposals.

## Result

**As approved, except where it says so here. Everything works in a match but for one limit: Field Repair does nothing while the Iron-master has joined a squad.** Decision 3, the
bought weapons, was a task of its own (#43): approved by the owner after sheet and film on 2026-12-30 ("yes to all") and in the pack, section
"The bought weapons" below. Its names (marked "3") came in with the models.

| | |
|---|---|
| Abilities | all 13 new ones, the swapped one and the changed ones are in, with own names and texts, and each was seen in a match; the Iron-master has lost his Stealth |
| Computer player | used every new, swapped and changed one that has to be used |
| Pioneers, Beserks | Pioneers start as shooters, damage 1.3 times as before; both kinds of Beserks have their pistols switched off; *Pioneers' Momentum* is out of the menu |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the four matches showed (`--census`); 95 pictures from 57 sculpts of this pack and 34 shared signs; 88 of the 95 were shown in the matches |
| Names | the table "Names left over" is in, without the rows marked "3"; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem (one key it cannot see, below); `tools/selftest.py`: 323 of 323 |
| Prices | axe Beserks 500 to 540 requisition, as approved |
| Simulator | run again on the finished pack: +0.9 % (±0.6) against all four stock factions, before +1.6 %; early +3.6 % (before +4.9), late -1.6 % (unchanged). Axe Beserks at the old price: +1.9 % |

![Wargear of Einhyr Champion, Grimnyr, Iron-master and Trailmaster; Hearthkyn Warriors, Steeljack, Hekaton, research](https://raw.githubusercontent.com/narfman0/dow4-votann/main/docs/panels.jpg)

The simulator counts the shooting Pioneers, the silent pistols and Rolling Bastion on the Hekaton itself. It leaves out what Rolling Bastion does for others,
Shattering Blows, abilities somebody has to use, and commanders.

**Different from the plan:**

- **Field Repair works only while the Iron-master walks alone.** Alone he mends about 110 health a second on a Steeljack once he is at full speed. With a squad he has joined it heals nothing, tried
  twice: with the ability's own reach of 0.5 m the squad never gets close enough to begin; with 6 m it begins while still walking up, walks on past the vehicle and is out of reach
  when the first healing is due, which ends it [read in the code]. The 6 m were taken out again; the ability's text now says "Not while he has joined a squad".
- **Steady Aim has another rule for the computer player** (`allied_target_buff`, the Eldar's for the same squad): the stock one wants an enemy within 52 m, and Rail Rifles shoot from farther away.
- **Shattering Blows reaches 15 m, not 12.** The stock ability has its reach in two places no table entry gets at; the Inquisition's Purifying Fire, which it
  follows, has 15 m too. The Necron glow on those hit is taken out from the start.
- **95 pictures instead of 101:** the autocannon, the twin beamer, the forge flamer and the disintegrator each serve two weapons.
- **The hammer's picture shows the shield** already, though the Champion carried none before #43; the upgrade protected him already. The Theyn's picture showed
  the hammer, as its name did; since #43 both say gauntlet.
- **The Rail Rifles' leader** gets the Salvagers' rifle with his carbine, as planned. `pack_check.py` calls that table key dead: its list does not know models that
  only an upgrade brings. The game's own data names it.
- **Hearthkyn Warriors have six places in the panel**, as the same squad of the Chaos Space Marines, where the sixth was tried with mouse and key.

**Seen in the game** (runs in `out/runs/`, film and pictures in `out/passes/vot/` on `ai`; no `SimulationException` in any). The first three ran on plugin `8a8d0338`, `deaf523` of `main`, and the pack's
`499c8d3`; the last on plugin `55cb7d61`, `cb36ce7`, and the pack with the 6 m. **The pack as pushed is `499c8d3` plus the sentence in Field Repair's text**, which was not on screen.

- `votpass-ai`: the computer player, won. It was given the units and the commanders' equipment by order; the use was its own: Judged Wanting, Stimm Surge, Steady Aim, Braced Fire,
  Teleport Strike, Breaching Charge, Hit and Run on both Sagitaurs, Forge-tuned Guns, Coil Surge and Outrun and Outgun.
- `votpass-panels`: every unit and commander with its buttons, the ability tooltips, the wargear menus, research and buildings, and each effect measured. Damage taken: Stimm Surge 0.75, Hit and Run
  0.75, Redline 1.2, beside the High Kâhl or the Hekaton 0.9. Sagitaur 12.1 m/s with Hit and Run instead of 8.6, Thunderkyn about 2.3 m/s with Braced Fire instead of 5.1. Hearthguard 20 m away within
  a second. The Iron-master has no Stealth, Rail Rifles have theirs. Beserks' pistols are off. Prospect Barrage and Mining Laser from Orbit by order.
- **Pan-spectral Scanner:** Space Marine Infiltrators far from the Pioneers are hidden (40 m, 20 m up close); a squad of them beside the Pioneers has no Stealth.
- `votpass-film`: 16 scenes, the active abilities by a player's order; all started. Film: `film1/film.mp4`.
- `votpass-final` (Votann on slot 1 by order and on slot 3 by the computer player): the computer player used Redline and Field Repair, the two missing before. Pioneers stop about 27 m from the Orks
  and shoot, and move on when these are dead. Hearthguard by Teleport Crest and Eye of the Ancestors by order.
- **Several gauntlet Beserk squads count once:** the same blow of 300 on three Ork walkers with 5 armour. Without Beserks 60 % of it gets through, beside one squad 76 %, beside three squads 76 % as
  well. After Judged Wanting the blow does 1.15 times as much.

**Not proven:**

- How much the bonuses to damage, attack rate and armour penetration add: only that they are on.
- Ancestors' Reckoning and Seismic Survey were not used (the slot takes two stratagems at a time). Seven pictures were not on screen: Seismic Survey, four squad bonuses (`crew`, `riders`, `ward`, `oathguard`), and `abi_corrode` and `abi_missile`, whose abilities have no button or no unit.
- How the computer player fares when its Iron-master joins a squad and wants to repair: he was only seen repairing alone. That he does it **by himself with the pushed reach of 0.5 m** was seen
  later (`votwep-repair1`: the computer player's Iron-master started Field Repair on a damaged Sagitaur; the game counted two uses in the match). How much it healed there could not be told apart:
  the car was under fire.
- Balance: a match against an easy opponent says nothing about it.

### The bought weapons (decision 3, #43)

Eleven new models from the print kits the pack already uses; buying the weapon puts them on the unit.

| Upgrade | What changes |
|---|---|
| Rapid-fire Bolters, Ion Blasters | the guns of all Hearthkyn Warriors |
| Missile Launcher | one Warrior; the launcher is up to a quarter larger than printed, else it looks like the bolter from the game's camera. It still fires the game's grenade |
| Theyn: Concussion Gauntlet, on foot and with jump pack | the fist in place of the axe |
| Beserk Leader: Concussion Maul | the maul in place of the axe, both hands on it; no pistol to see |
| Thunderkyn: Heavy Graviton Blast Cannons | the guns of the whole squad |
| Einhyr Champion | starts with axe and gun gauntlet, on his card and in the lobby too; Mass Hammer and Shield; the gun upgrade shows him as he was before |
| Steeljack: Heavy Volkanite Disintegrator | the Hearthguard's gun, enlarged, in place of the autocannon |
| Hekaton: Heavy Magna-rail Cannon | the long gun in the turret |

Still not shown: the leaders' hand flamers (the kits have none) and what Grimnyr, Iron-master, Trailmaster and the Steeljack with gauntlets buy.

Seen in a match (`votwep-film3`): each of the eleven upgrades bought as a player buys it, the model before and after, then a walk and a fight against Orks, no `SimulationException`.
Champion and missile launcher were bought again in `votwep-rebased` (plugin `d167bbc7`), after the swap of weapon models had changed on `main`. The finished pack, art included,
as it lies in the main checkout: `votwep-readme`, `votwep-readme2` (plugin `8654d731`, `9e49373` of `main`, pack `aefaf06`), nine of the eleven photographed. Where the shots of
Steeljack and Hekaton leave the new, longer barrels is not corrected yet: that goes with the muzzle positions of all vehicles (#61).
Film, sheet and pictures from the game's camera: `out/passes/votwep/` on `ai`. How to film a purchase: [abilities-plan.md](../abilities-plan.md) section 6, step 7.

**A matter of taste:** Coil Surge takes the Trailmaster alone, the Pioneers he has joined stay where they are. Judged Wanting is a bright red flash. Forge-tuned Guns and the High Kâhl's bonus light the Kin up in yellow for a
moment and leave a yellow ring. Shattering Blows shows nothing, so nothing Necron either.

## Summary

- **The idea behind it:** the Kin come for the ground and stay on it. They judge an enemy, then shoot him down together, and what breaks gets repaired.
- **New (13):** Hearthkyn Warriors *Judged Wanting*, Rail Rifles *Steady Aim*, axe Beserks *Stimm Surge*, gauntlet Beserks *Shattering Blows*
  (passive), Thunderkyn *Braced Fire*, Hearthguard *Teleport Strike*, Pioneers *Pan-spectral Scanner* (passive), Steeljacks *Redline* and *Breaching
  Charge*, both Sagitaurs *Hit and Run*, Hekaton *Rolling Bastion* (passive), High Kâhl *High Kâhl's Example* (passive), Iron-master *Field Repair*.
- **Swapped (1):** the Iron-master buys *Forge-tuned Guns* for all Kin near him in place of Stealth for his squad.
- **Changed (4):** Pioneers shoot instead of ramming; the Trailmaster's bonus for them counts for guns too; the computer player uses his charge, and his
  *Outrun and Outgun* in melee too.
- **Kept:** both Salvagers, everything of Einhyr Champion and Grimnyr, all other commander abilities; some get a better name.
- **The player loses:** Stealth on the Iron-master and his squad, the Pioneers' ramming, the Beserks' pistols, one research.
- **Icons:** 101 pictures. 49 upgrades and 6 stratagems drawn for this pack, 18 shared ones for research, 28 for abilities (18 shared signs). No
  Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | Hernkyn Pioneers ride into the enemy and fight hand to hand, like the donor's bikes, although they are scouts with guns on their trikes. Make them keep their distance and shoot? And silence the pistols that both kinds of Beserks fire without carrying any? | **Yes, both.** The Pioneers' damage goes up 1.3 times; the simulator then has them as strong as now. The research *Pioneers' Momentum*, which only helps in melee, leaves the menu. Needs the plugin additions of the Death Guard (their decision 1) and the Dark Eldar (their decision 3). Without them all stays; you can already switch a squad to shooting yourself. |
| 2 | The Brôkhyr Iron-master is invisible from a distance, like the donor's sniper captain. Take that away and make him the army's smith, who repairs vehicles and buildings? | **Yes.** He loses protection; if he dies too fast in the test, he gets more health. Same plugin addition as the Chaos Space Marines' decision 1; without it he stays hidden and repairs all the same. Salvagers and Rail Rifles keep Stealth. |
| 3 | Show the bought weapon? Today only the Hearthguard's heavy weapon is. | **Yes.** The print kits we already use have the parts: axe, and hammer with shield, for the Champion; the Hekaton's magna-rail cannon; a heavier gun for the Thunderkyn; a missile launcher for one Hearthkyn; a concussion gauntlet for the Theyn, on foot and with jump pack; a maul for the Beserks' leader; and the Steeljack gets the Hearthguard's disintegrator, enlarged. Nine models. This is more work than the conversions in other packs, because each part has to be fitted, coloured and animated; it can also wait for a task of its own. You get pictures first. Without it the names marked "3" below stay as they are. |
| 4 | Raise prices? | **Only the axe Beserks, 8 % (500 to 540 requisition).** They were too strong for their price early in a match before, and now get *Stimm Surge*. The simulator has the pack at +2 % (stock Space Marines +4 %), with everything here at +1 %; real fights had it 1 % stronger early and 5 % late (±5). It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. The **Hearthkyn Warriors with Blasters** have model, numbers
and name, but no building makes them: that is the Chaos Space Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Hearthkyn Salvagers | "Weavefield Shroud": unseen from a distance | yes | Keep. |
| | bought, one of two: "Hearthkyn Salvagers Comms Array" (+8 % Yield) or "Medipack" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Salvage Rights. |
| Hearthkyn Warriors | "Gravitic Grenades"; "Overcharged Plasma" with one of the Theyn's weapons | yes | Keep. |
| | nothing of their own | - | **New: Judged Wanting.** Enemies within 50 m take 15 % more damage for 10 s, cd 45. Several count once. The numbers of the Tau's Markerlights. |
| Cthonian Beserks (Axes) | only the leader's "Overcharged Plasma" | - | **New: Stimm Surge.** 8 s of +20 % damage and -25 % damage taken, cd 45: they feel nothing. Beserks traded for Salvagers with jump packs swap it for the jump. |
| Hearthkyn Salvagers (Jump Packs) | "Jump Packs", 50 m, cd 25 | yes | Keep. |
| Cthonian Beserks (Gauntlets) | nothing | - | **New, passive: Shattering Blows.** Every 5 s enemies within 12 m take a little damage and lose 2 armour for 5 s. Several squads count once. As the Inquisition's Purifying Fire. |
| Hearthkyn Rail Rifles | "Weavefield Shroud" | yes | Keep. |
| | nothing else | - | **New: Steady Aim.** 8 s of +30 % damage and +3 armour penetration, cd 40. As the Inquisition's Marksmen. |
| Brôkhyr Thunderkyn | nothing | - | **New: Braced Fire.** 10 s of +35 % attack rate and +3 armour penetration, but 60 % slower. cd 40. As the Chaos Havocs; here the exo-frame digs in. |
| Einhyr Hearthguard | nothing | - | **New: Teleport Strike.** Gone, and there again within 45 m, cd 60. As the Inquisition's Terminators; the Hearthguard do it with their teleport crests. |
| Hernkyn Pioneers | fight hand to hand | no | **Changed:** they shoot (decision 1). |
| | nothing to use | - | **New, passive: Pan-spectral Scanner.** Uncovers hidden enemies within 45 m. |
| Ironkin Steeljack (Guns) | "Grenade Launchers", or "Volkanite Overcharge" with the disintegrator | yes | Keep. |
| | nothing else | - | **New: Redline.** 8 s of +50 % attack rate, but it takes 20 % more damage. cd 45. The numbers of the Chaos Dreadnought's Fire Frenzy; here a core runs hot. |
| Ironkin Steeljack (Gauntlets) | "Grenade Launchers" | yes | Keep. |
| | nothing else | - | **New: Breaching Charge.** Charge up to 35 m, knocks enemies down, cd 35. The numbers of the Defiler's Claw Rush. |
| Sagitaur (Autocannon), Sagitaur (Beamer) | nothing | - | **New: Hit and Run.** 6 s of +40 % speed and -25 % damage taken, cd 35. As the Tau's Piranha. |
| Hekaton Land Fortress | "Grenade Launchers", "Ion Overcharge" | yes | Keep. |
| | nothing else | - | **New, passive: Rolling Bastion.** Kin within 20 m take 10 % less damage. Several count once. The numbers of the Sisters' Sacred Guardians. |
| Hearthkyn Warriors (Blasters) | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Judged Wanting: [flamer-squads.md](flamer-squads.md). |

Gauntlet Beserks and Pioneers have no upgrade slots, so their passive abilities have no button. The units' descriptions will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| High Kâhl | "Kindred's Command": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. |
| | "Luck Has, Need Keeps, Toil Earns": a charge, 52 m, three charges | the effect fits, the name does not: a proverb that says nothing about a charge | Keep, renamed Lead from the Front. |
| | nothing passive | - | **New, passive: High Kâhl's Example.** Kin within 25 m deal 10 % more and take 10 % less damage. The name was approved with the donor words, but the bonus it belongs to works only in a campaign mission. The numbers of Abaddon's Warmaster's Will. |
| Einhyr Champion | "Exemplar of the Einhyr", "Weight of Grudges", "Champion's Oathguard", "Oathguard: Unyielding", "Einhyr Grit", "Weavefield Crest", "Weight of Vengeance", "Emergency Teleport Crest", "Fire Overwatch" | yes | Keep. |
| Grimnyr | "Ancestral Wrath", "Storm of the Fane", "Fortify" (stands still under a dome that stops shots), "Interface Echo", "Grimnyr's Ward", "Ward: Ancestors' Fury" | yes | Keep. |
| | "Ancestral Wrath: Piercing": hits an area, bought | the effect fits, the name says the opposite | Keep, renamed Ancestral Wrath: Lightning, in its tooltip too, which now says only Ancestral Wrath. |
| Brôkhyr Iron-master | "Weavefield Shroud" | no | **Removed** (decision 2). |
| | nothing else from the start | - | **New: Field Repair.** Heals a vehicle or building beside him, 60 health a second, faster the longer he works. The Tau's Builder Drone has it under that name. |
| | "Crew: Hidden": his squad is unseen from a distance, bought | no | **Swap: Forge-tuned Guns.** Kin within 30 m attack 25 % faster for 10 s, cd 50, for the same price (decision 2). The numbers of the Farseer's Guide. |
| | "Graviton Shot", "Improved Graviton Shot", "Plasma Conversion: Overcharge", "Mining Charge", "Spectral Scan", "Iron-master's Crew", "Guild Foresight", "Weak Point Found" | yes | Keep. |
| Hernkyn Trailmaster | "Trailmaster's Crew": he and the Pioneers with him deal 30 % more melee damage | not once they shoot | **Changed:** it counts for every weapon (with decision 1). |
| | "Coil Surge": a charge, 50 m, cd 30, bought | yes | **Changed:** the computer player may use it; in the stock game it never does. As the World Eaters. |
| | "Outrun and Outgun": +40 % damage within 30 m for 10 s, bought | yes | **Changed:** the computer player uses it in melee too, not only in a firefight. As the World Eaters. |
| | "Trail Kinship", "Hold the Trail", "Coil Overdrive", "Close the Claim", "Too Stubborn to Fall", "Grudge Kept", "Dust in Their Eyes" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. "3" = only with decision 3.

| Where | Now | New | Why |
|---|---|---|---|
| All vehicles, the button for fast repair | Power of the Machine Spirit | Ironkin Repairs | the donor's word; the check skips it, as the CSM proposal says |
| Upgrade that trades axe Beserks for Salvagers | Plasma Knives | Call the Salvagers | that is what it does; "Can equip Jump Packs" becomes "Can be traded for Salvagers" |
| Leader of the axe Beserks, both weapons | Berserk Leader: ... | Beserk Leader: ... | spelled as the unit |
| The same, against armour | Maul and Plasma Pistol | Concussion Maul and Plasma Pistol | 3; the pistol itself cannot be shown, both his hands are on the maul |
| Theyn of Warriors and Salvagers, against armour | Theyn: Concussion Hammer and Plasma Pistol | Theyn: Concussion Gauntlet and Plasma Pistol | 3 |
| Hearthkyn Warriors, one member's upgrade against vehicles | Underslung Grenade Launcher | Missile Launcher | 3 |
| Steeljack (Gauntlets), gun against armour, long range | Twin Autocannon | Magna-coil Autocannon | the model has one gun on its shoulder |
| Champion, weapon against vehicles that also protects him | Mass Hammer | Mass Hammer and Shield | 3 |
| Champion, text of Exemplar of the Einhyr | "Increase melee damage" | "Increases damage" | by the game's data it counts for every weapon |
| Champion, text of Weight of Vengeance | "Reduces all damage taken" | "Increases damage dealt" | a mistake of the stock game |
| Trailmaster, text of Outrun and Outgun | "Increases ranged damage" | "Increases damage" | by the game's data it counts for every weapon |
| Iron-master, description | Invisible at a distance | Repairs vehicles | with decision 2 |
| Pioneers' role | Melee Infantry | Fast Skimmers | with decision 1. As the Inquisition |
| Research, more HP for Salvagers, Rail Rifles, Steeljack (Gauntlets) | Salvager Plate I | Hardened Plate | a Steeljack is no Salvager, and there is no II |
| Research with a I but no II | Brôkhyr-tuned Arms I, Swift Claim I | Brôkhyr-tuned Arms, Swift Claim | |
| Research, tanks start with experience | Brôkhyr Forge Veterancy | Veteran Crews | clumsy. As the Inquisition |
| Stratagem, reinforcements | Hearthguard Reinforcements | Hearthguard by Teleport Crest | clumsy |

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Steady Aim, Braced Fire, Teleport Strike, Breaching Charge, Rolling Bastion, High Kâhl's
  Example, Forge-tuned Guns.
- **Not tried yet:** Judged Wanting (more damage taken, laid on enemies), Stimm Surge (less damage taken), Redline (more damage taken as the price), Hit
  and Run on a car, Pan-spectral Scanner on a squad, Field Repair on a commander, silent pistols, squads that start as shooters, taking Stealth away,
  and Shattering Blows (so far
  only on the Necrons' Skorpekh Lord; its effect may look Necron, then it goes without one).
- **Decision 1:** nobody knows yet how the computer player copes with Pioneers that shoot. The test will show it. The Trailmaster himself still rides into
  the enemy, so he leaves the Pioneers' side when he fights; the player can switch him to shooting.
- **Silent pistols:** what the Beserks' leader buys, plasma pistol or hand flamer, goes on firing, though he carries neither.
- **Field Repair** works on Steeljacks, Sagitaurs, Hekaton and buildings, by the game's data also on High Kâhl and Trailmaster, not on Pioneers. He
  has to stand beside them and must not be held in melee. There
  is no welding to see: the model has no clip for it.
- **When Hearthguard teleport, a commander who has joined them stays behind.** That is how the stock ability works; the text will say so.
- **Too much protection at once:** Rolling Bastion, High Kâhl's Example, Kindred's Command and Hold the Trail can come together on squads that are tough
  already. If nothing dies any more, Rolling Bastion goes down first.
- **Decision 4:** the simulator counted Rolling Bastion, the shooting Pioneers and the silent pistols. It cannot count abilities somebody has to use,
  Shattering Blows, or commanders.
- **Decision 3:** the parts were looked at one by one, not fitted. The hand flamers of the leaders cannot be shown: the kits have none. The leader of the
  Rail Rifles gets the Salvagers' rifle once his carbine is bought; that is only a table entry and comes in any case.
- **Looks:** the buffs on oneself show no effect of their own, and teleporting units are simply gone and there again.
- **Considered, left out:** drones for the Iron-master (a print kit for them exists, but they would be a new unit); a dome for the Hekaton (it would have to
  stand still); taking Stealth off the Rail Rifles (the simulator says the pack would fall by 2 points).

## Icons

From `tools/icon_check.py`: 75 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 31 are the Space Marines'), and
the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" = drawn once for all packs, coloured per pack.

**Look:** dark steel in heavy bevelled blocks, warm orange plates, bone trim with knotwork, and a pale cyan glow. Stratagem sky: black to copper with
forge light.

### Upgrades: 49 pictures, own, from 40 sculpts

| Group | Pictures |
|---|---|
| Points (6) | Prospect Marker I to III: one drill tower with stage marks; Generator Output I to III: one core with stage marks |
| Buildings (3) | expanded building (one picture on all three that train units); twin beamer; forge flamer |
| Tanks (4) | Sagitaur: autocannon, beamer (the turret's sculpt); Hekaton: ion cannon, magna-rail cannon |
| Steeljacks (4) | rotary cannon, volkanite disintegrator; forge flamer (the turret's sculpt), autocannon (the Sagitaur's sculpt) |
| Hearthguard (2), Thunderkyn (1) | disintegrator (the Steeljack's sculpt), shoulder grenade launcher; heavy graviton cannon |
| Rail Rifles (2) | magna-rail rifle, ion carbine |
| Hearthkyn Warriors (3) | rapid-fire bolter, ion blaster, missile launcher (without decision 3: grenade launcher) |
| Squad leaders (3) | concussion gauntlet with plasma pistol (without decision 3: hammer); plasma axe with hand flamer; concussion maul |
| Einhyr Champion (6) | weapons: axe, hammer with shield, gun gauntlet; bonuses: Weavefield Crest, Weight of Vengeance, Einhyr Grit |
| Grimnyr (1) | ward stave |
| Trailmaster (6) | shotgun; bonuses: Coil Overdrive, Close the Claim, Too Stubborn to Fall, Grudge Kept, Dust in Their Eyes |
| Iron-master (8) | weapons: graviton rifle, plain and with tracer lamp (one sculpt), plasma conversion; bonuses: Iron-master's Crew, Improved Graviton Shot, Guild Foresight, Weak Point Found, Spectral Scan |

The other two open upgrades take the sign of their ability: *Weavefield Shroud* and *Forge-tuned Guns*. If you turn down decision 2, Crew: Hidden takes
`abi_stealth`. The maul is extra: in the stock game the Beserks' leader shares his pictures with the Theyn.

### Research: 18 pictures from 15 signs, all shared

The same as all ten Space Marine packs, explained in the [CSM proposal](csm.md), without `melee` (*Pioneers' Momentum*), which falls away with decision 1.

| Sign | Research | Sign | Research |
|---|---|---|---|
| `armour` | Prospect Armour | `attack_all` | Brôkhyr-tuned Arms |
| `armour_heavy` | Void Shields | `stealth` | Weavefield Cloaks |
| `health` | Hardened Plate, Reinforced Bulwarks | `contempt` | Long Grudges |
| `health_heavy` | Ironkin Fortitude | `reserve` | Expanded Reserves |
| `guard` | Braced Stance | `gate` | Wider Crest Array |
| `speed_squad` | Rapid Muster, Swift Hearthguard Muster | `reserve_speed` | Lightning Deployment |
| `capture` | Swift Claim | `xp` | Einhyr Drill |
| `veteran` | Names in the Ledger, Veteran Crews | | |

### Stratagems: 6 pictures, own

| Stratagem | Subject |
|---|---|
| Prospect Barrage | blocky gunship, bombs falling |
| Mining Laser from Orbit | beam boring into rock, sparks |
| Ancestors' Reckoning | bearded stone face in a ray of light |
| Eye of the Ancestors | eye in a ring of runes |
| Seismic Survey | waves running through layers of rock |
| Hearthguard by Teleport Crest | round Hearthguard helmet under a crest, lightning around it |

### Abilities: 28 pictures

18 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Weavefield Shroud |
| `abi_regrow` | figure rising out of a broken one | Medipack |
| `abi_income` | the research sign's drop | Salvage Rights |
| `abi_grenade` | grenade | Gravitic Grenades, Grenade Launchers |
| `abi_shot` | muzzle flash | all overcharged shots, Graviton Shot |
| `abi_missile` | missile, nose up | Skyfire Missile Pod (in the tables, no unit has it now) |
| `abi_mark` | figure in a target ring | Judged Wanting |
| `abi_frenzy` | three quick strokes | Stimm Surge, Braced Fire, Redline, Forge-tuned Guns |
| `abi_dash` | runner with speed lines | Hit and Run |
| `abi_leap` | arc with landing mark | Jump Packs, Call the Salvagers |
| `abi_blink` | figure, faded and solid | Teleport Strike, Emergency Teleport Crest |
| `abi_charge` | wedge breaking a line | Breaching Charge, Coil Surge, Lead from the Front |
| `abi_screen` | shield in a haze | Rolling Bastion, Hold the Trail, Fortify |
| `abi_weaken` | broken blade in a ring | Weight of Grudges |
| `abi_rally` | raised blade with rays | Kindred's Command, Exemplar of the Einhyr, Outrun and Outgun |
| `abi_aim` | crosshair | Steady Aim, Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Mining Charge |
| `abi_repair` | the research sign's tool | Field Repair |

10 own: Ancestral Wrath (a fist of light over a stave), Ancestral Wrath: Lightning, Storm of the Fane, and in a hexagon as lasting bonuses: Interface
Echo, Grimnyr's Ward, Ward: Ancestors' Fury, Champion's Oathguard, Oathguard: Unyielding, Trail Kinship, Trailmaster's Crew. If the panel shows the
abilities without a button, Shattering Blows takes `abi_corrode`, Pan-spectral Scanner the picture of Spectral Scan, and High Kâhl's Example that of Trail
Kinship. Ground for the signs: the dark disc with a glowing rim from the Dark Eldar proposal.

### Keep

- **Buildings:** all eight in the build menu show the pack's own cards already.
- **Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
