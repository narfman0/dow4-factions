# Adeptus Custodes: abilities and icons

Proposal of 2026-12-30, approved the same day with every recommendation; built and tested in matches the same day. In no release yet. Pack
`cus`, Space Marine rules. The proposal below is unchanged; what came out is in "Result".
Method, limits and icon style: [abilities-plan.md](../abilities-plan.md), [icons-plan.md](../icons-plan.md). Everything is worked out from the
pack's tables, its models and the game's data (Patch 2), no match was run for it. Shared things have the names of the
[Chaos Space Marines](csm.md) (same donor), [Sisters](sob.md), [Inquisition](inq.md), [Eldar](eld.md) and [World Eaters](wea.md) proposals.

## Result

**As approved, except where it says so here. The matches showed one fault that mattered, in the plugin: the Shield-Captain's double health was never there.
It is repaired, for the commanders of other packs too.** The figures with their bought weapons (decision 5) came last:
The owner said yes to all of them on 2026-12-30 ([picture sheet](models.md), numbers 1 to 5), and they are in the pack since `b59a0b7`; none was refused.

| | |
|---|---|
| Abilities | all 10 new, 8 swapped and 2 changed ones are in, with own names and texts, and each was seen in a match; Sagittarum and Shield-Captain have lost their Stealth |
| Computer player | used every one of them; the commanders' equipment was bought for it by order |
| Shield-Captain | 1760 health in the match with the first weapon and with the Pyrithite one, before the repair 880; with the third the copy with double health stood on the field, its number was not read; 400 requisition |
| Silent guns | Knight-Centura and Vigilators; both start in melee |
| Icons | `tools/icon_check.py`: 0 open, nothing on `keep`, also against what the matches showed (`--census`); 100 pictures, 65 of them sculpted for this pack; the game asked for 93 of the 100 in the matches |
| Building cards | the 8 missing ones and 3 more for points, generator and power node; the build menu shows its 8 |
| Names | the table "Names left over" is in, since the models also the entries marked 5; `tools/text_check.py`: 0 names, 0 texts open |
| Tables | `tools/pack_check.py`: no problem; `tools/selftest.py`: 323 of 323 |
| Prices | Vigilators to Venatari four times dearer, Trajann 700 and 60, as approved |
| Simulator | +2 % (±1) against all four stock factions, before +4 %; early +2 % (before +4 %), late +2 % (before +3 %) |

![Wargear of Knight-Centura, Allarus Shield-Captain and Shield-Captain; Hall of Guardians; Trajann, Shield-Captain on Dawneagle, Sentinel Blades, Wardens](https://raw.githubusercontent.com/narfman0/dow4-custodes/main/docs/panels.jpg)

**Different from the plan, or worth knowing:**

- **A commander's own numbers were lost on the field.** To the game a commander is a vehicle, and each of his weapons, the first one too, is an upgrade that puts another
  vehicle in his place: the game's, with the game's health, speed and damage. Now it is a copy with the unit's numbers
  ([weapon-upgrades.md](../weapon-upgrades.md), "A commander's own numbers"). Commanders of other packs change their strength by it, to what their tables always said.
- **Three lines under the unit names** ran under the portrait and are shorter: Can become Venatari, Shields units nearby, Hunts fleeing units.
- **The simulator** knows neither squads that start in melee nor silent guns. Both, and the Sagittarum's lost Stealth, were put in by hand. No ability,
  bought weapon or commander is in the figure, so the repair does not change it.
- **Vigilators and Knight-Centura start in melee.** With silent pistols they would otherwise stand off and do nothing. The player can switch them back.
- **Decision 5, the figures:** Guard's leader with axe or pyrithite spear, Allarus with pyrithite spear, Allarus Shield-Captain with a guardian spear,
  Telemon firing from its fist. Not only table entries, as the page said: three needed a new model. The print kits are not on the build machine, so
  `art/swap_arm.py` in the pack's repository puts the arm and weapon of one finished figure on another. The leader keeps his white plume.
- **The Allarus Shield-Captain's first weapon** is called Guardian Spear, as the page provides, since his figure with the spear went in on 2026-12-30
  ([models.md](models.md#result)).
- **Teleport Strike and Interceptor Charge** say in their texts what happens to an attached commander.
- **100 pictures instead of 104:** some things share one. Run Them Down has the runner, as with the Chaos Bikers.
- **Walking speeds** set by hand were only in `mapping.json`; they are in `sources.json` too now, so a redraft keeps them. The same for the Tyranids' Carnifex.

**Seen in the game** (runs in `out/runs/`, scripts, film and pictures in `out/passes/cus/` on `ai`; no plugin fault and no `SimulationException` in any of them). The
first three on plugin `4ff3ad94` (built from `3174e6a` of `main`) and pack `281a427`, the film on the trial copy with the figures, whose abilities, prices and icons are the
same; the others on pack `055e4de` (the three shorter lines). `cuspass-final` had the repair without the Shield-Captain in it, from `cuspass-last` on he is:

| Run | What |
|---|---|
| `cuspass-film` | 20 scenes: each of the 18 active ones started once by a player's order, the two passive ones ran. After it the bought weapons on their figures. Film: `film1/film.mp4` |
| `cuspass-panels` | Every unit and commander with buttons and tooltips, wargear menus, research, the trade to Venatari, the Achillus with his other weapon |
| `cuspass-ai` | Computer player, won after 70 s: used all of the new, swapped and changed ones but Warden's Oath |
| `cuspass-final` | Computer player, won after 40 s: Warden's Oath. Building panels; *Word of the Emperor* and *Allarus from Terra* by order |
| `cuspass-last` | The Shield-Captain's health (first weapon in the log, Pyrithite on the panel), all three weapons in play, the build menu |
| `cuspass-shackle5` | Speed read from the game while Moment Shackle and Silent Advance ran |
| `cuspass-six` | The final build (plugin `214b6c4f`): six packs, all played by the computer, won after 105 s. Health and speed of 14 commanders on the field |

Measured in these runs:

- **Damage taken:** Praesidium Shields x0.90, Warden's Oath and both Flare Shields x0.65, Kaptaris Stance and Hit and Run x0.75, Creeping Dread x1.20 on the enemy.
- **Moment Shackle:** Orks, a dreadnought and enemy Custodian Guard go 1.1 m/s instead of 5.5, a tank 1.7 instead of 8.6, then as before. The area goes along with Trajann:
  a squad 21.6 m away when he used it was not slowed.
- **Speed:** Silent Advance 8.5 m/s instead of 6.05, Hit and Run 12 instead of 8.5.
- **Way:** Teleport Strike 34 m, Dreadspear Charge 20 m, Interceptor Charge 29 m.

**Not proven:** how much Golden Vigil, Adrastus Salvo, Run Them Down, Null Aegis, Dacatarai Stance and the lower attack rate of Moment Shackle change (the log says that
they run, nobody measured the effect); the balance: the opponents were weaker, and the pack stood there with a ready army. Not shown on screen: the pictures of the listening
post's first and third stage, of the stratagem that shows the map, and of what four commanders give the squad they join. Nobody clicked a button with a mouse.

**A matter of taste:** Moment Shackle, Null Aegis and Creeping Dread light up the whole place in red for about a second, Golden Vigil, Kaptaris and Dacatarai Stance in gold.
That is the look of the stock abilities they come from. The buffs on oneself (Warden's Oath, Flare Shield, Adrastus Salvo) show nothing on the unit.

**More runs than planned:** the repair needed runs of its own, and Moment Shackle several, because the first ones measured badly (Orks that slow down to fight anyway, a
Trajann who had walked out of reach). For that the test order `buffs` now also says how fast a unit is.

**The matches again:** `film.sh`, `panels.py`, `ai.sh`, `final.py`, `last.py`, `shackle.py`, `six.py` in `out/passes/cus/`.

## Summary

- **The idea behind it:** few golden giants who hold their ground in plain sight, and Silent Sisters who smother the enemy instead of casting spells.
- **New (10):** Prosecutors *Null Grenades*, Vigilators *Silent Advance*, Sagittarum *Adrastus Salvo*, Wardens *Warden's Oath*, Allarus *Teleport
  Strike*, Pallas *Hit and Run*, Caladius *Flare Shield*, Trajann *Moment Shackle*, Sentinel Blades *Praesidium Shields* (passive), Praetors *Run
  Them Down* (passive).
- **Swapped (8):** all four spells of the Knight-Centura, Custodian Guard *Golden Vigil*, Achillus *Dreadspear Charge*, Coronus *Flare Shield*,
  Shield-Captain *Kaptaris Stance*.
- **Changed (2):** the computer player uses the jetbike captain's charge, and his *Dacatarai Stance* in melee too.
- **Kept:** Venatari, Telemon, all other commander abilities; some get a better name.
- **The player loses:** Stealth on Sagittarum and Shield-Captain, the Centura's long-range spell and shield dome, grenades on Guard, Achillus and Coronus.
- **Found on the way:** Vigilators can be traded for Venatari far too cheaply (decision 6).
- **Icons:** 104 pictures: 52 upgrades and 6 stratagems drawn for this pack, 19 shared ones for research, 27 for abilities (19 shared signs). Plus
  the 8 missing building cards. No Space Marine picture stays.

## Decisions

"Yes to all" takes every recommendation.

| # | Question | Recommendation |
|---|---|---|
| 1 | The Knight-Centura is a Sister of Silence, a woman no spell can touch, and she throws psychic lightning. Make her an executioner whose presence weakens enemies? | **Yes.** It is the worst misfit in the pack. She loses its only strong single shot (900 damage at 50 m), so tanks become the job of Wardens, Caladius and Coronus. The pistols nobody sees on her and the Vigilators fall silent too, with the plugin addition of the Sisters' decision 1; without it they stay. |
| 2 | Sagittarum Guard and Shield-Captain are invisible from a distance, like the donor's snipers. Take that away? | **Yes.** Golden giants do not sneak. In exchange the Shield-Captain gets double health: he has 800 today, less than one of his own Wardens (840). His price goes from 350 to 400 requisition. Same plugin addition as the Chaos Space Marines' decision 1; without it both stay hidden, he keeps health and price, and the new abilities come all the same. The Prosecutors keep Stealth: people look past a Sister of Silence. |
| 3 | Move the *Null Grenades* from the Custodian Guard to the Prosecutors? The Guard then strengthen everybody around them instead. | **Yes.** They are a weapon of the Silent Sisterhood. The Guard can still buy the grenade launcher against vehicles. |
| 4 | Trajann's charge is called *Moment Shackle*, which in the lore is a device that stops time. Give him the real thing as a third ability, and the charge a name of its own? | **Yes,** in the place of the aura other packs' greatest leaders get. He then costs as much as Angron or Mortarion when he has to be bought again: 700 requisition, 60 power (now 560, 48). |
| 5 | Show the weapon that is really used? | **Yes.** Only table entries: the Guard's leader with castellan axe or pyrithite spear once bought (he then no longer carries the banner), and the Telemon firing from its fist too when it has the short-range gun. From the print kits we already use: a guardian spear for the Allarus Shield-Captain, a pyrithite spear for the Allarus. You get pictures first. Without it the names marked "5" below stay as they are. |
| 6 | Vigilators (280 requisition) become Venatari for 30 requisition and 10 power: five Sisters turn into five winged giants with more than twice the health. Raise that price? | **Yes, four times: 120 requisition, 40 power.** For the Space Marines the small price is right, their two squads are nearly equal. All other prices stay: the simulator has the pack at +3 % (stock Space Marines +4 %), real fights at +5 % (±6). With decisions 1 and 2 and *Praesidium Shields* it says +2 %. It gets rerun after the build. |

The Dark Eldar proposal's decision for one set of flat ability signs covers this pack too. The **Custodian Guard with Pyrithite Spears** have model,
numbers and name, but no building makes them: that is the Chaos Space Marines' decision 4, for all ten packs.

## Abilities

"Now" uses the names the player sees today. cd = cooldown in seconds, m = metres. All numbers are first guesses. Everything is a stock ability
of some faction with its own numbers, name and text; none needs an animation the model lacks.

### Units

| Unit | Now | Fits? | Proposal |
|---|---|---|---|
| Prosecutors | "Shrouding": unseen from a distance | yes | Keep. |
| | bought, one of two: "Prosecutors Comms Array" (+8 % Vigilance) or "Vigil Medicae" (lost members come back, free) | the effect fits, the first name does not | Keep. The first is renamed Thoughtmark Signals, after the Sisters' sign language. |
| | nothing else | - | **New: Null Grenades.** The Guard's throw, 25 m, area damage 35, an armour-piercing one against vehicles. cd 30 (decision 3). |
| Custodian Guard | "Null Grenades" | no | **Swap: Golden Vigil.** Custodes within 20 m deal 15 % more damage for 8 s, cd 45. Several squads count once (decision 3). |
| | "Overcharged Plasma" with one of the leader's weapons | the effect fits, the name does not | Keep, renamed Searing Shot, as the Sisters'. |
| Vigilators | only the leader's "Overcharged Plasma" | the same | Keep, renamed Searing Shot. |
| | nothing of their own | - | **New: Silent Advance.** 8 s of +40 % speed and +15 % damage, cd 40. The numbers of the World Eaters' Howling Rush. Those traded for Venatari swap it for the jump. |
| Venatari Custodians | "Venatari Harness": jump, 50 m, cd 25 | yes | Keep. |
| Custodian Guard (Sentinel Blades) | nothing | - | **New, passive: Praesidium Shields.** Custodes within 20 m take 10 % less damage. Several squads count once. The numbers of the Sisters' Sacred Guardians. |
| Sagittarum Guard | "Shrouding" | no | **Removed** (decision 2). |
| | nothing else | - | **New: Adrastus Salvo.** 8 s of +35 % attack rate, cd 40. The numbers of the Tau's Missile Salvo. |
| Custodian Wardens | nothing | - | **New: Warden's Oath.** 8 s of -35 % damage taken, cd 45. Their guns reach 45 m at most, so they have to get there alive. |
| Allarus Custodians | nothing | - | **New: Teleport Strike.** Gone, and there again within 45 m, cd 60. As the Inquisition's Terminators. |
| Vertus Praetors | nothing | - | **New, passive: Run Them Down.** +50 % damage to retreating enemies. As the Chaos Bikers. |
| Contemptor-Achillus | "Frag Launchers" with the first gun | no: it has a spear | **Swap: Dreadspear Charge.** Charge up to 35 m, knocks enemies down, cd 35. The numbers of the Defiler's Claw Rush. |
| | "Plasma Overcharge" with the second | the effect fits, the name does not | Keep, renamed Las-Pulser: Overcharge. |
| Telemon | "Frag Launchers" | the effect fits, the name does not: it carries a missile pod | Keep, renamed Spiculus Launcher. |
| Pallas | nothing | - | **New: Hit and Run.** 6 s of +40 % speed and -25 % damage taken, cd 35. As the Tau's Piranha. |
| Caladius | nothing | - | **New: Flare Shield.** 8 s of -35 % damage taken, cd 45. The other packs' Smoke Launchers. |
| Coronus | "Frag Launchers" | no: it has none | **Swap: Flare Shield**, the same. |
| | "Plasma Overcharge" with the plasma cannon | yes | Keep. |
| Custodian Guard (Pyrithite Spears) | cannot be built | - | Left as it was in this pass. **On sale since 2026-12-31**, with Purging Heat: [flamer-squads.md](flamer-squads.md). |

Sentinel Blades and Praetors have no upgrade slots, so their passive abilities have no button. The units' descriptions will name them.

### Commanders

| Commander | Now | Fits? | Proposal |
|---|---|---|---|
| Trajann Valoris | "Captain-General's Command": +75 % damage, -80 % damage taken within 30 m for 15 s, cd 45 | yes | Keep. |
| | "Moment Shackle": a charge, 52 m, three charges | the effect fits, the name does not | Keep, renamed Golden Onslaught. |
| | nothing else | - | **New: Moment Shackle.** Enemies within 20 m nearly stand still: -80 % speed, -80 % attack rate for 5 s, cd 90 (decision 4). |
| Knight-Centura | "Culling Stroke": 900 psychic damage to one target, 50 m, cd 25 | no | **Swap, name kept:** kills one member of a living squad within 6 m; a commander loses 100 health instead, anything not alive 400. cd 25 (decision 1). |
| | "Culling Stroke: Piercing": psychic lightning, bought, takes the place of the first | no | **Swap: Culling Stroke: Sweep.** Area damage 100 around her, knocks enemies down, cd 25. The numbers of the Daemon Prince's Reaping Blow. |
| | "Oath of Tranquillity": she stands still under a dome that stops shots, bought | no | **Swap: Null Aegis.** Enemies within 30 m deal 35 % less damage for 10 s, cd 50. The approved name; it sat on an ability nobody can get. |
| | "Creeping Dread": psychic area damage 120 at 50 m, bought | the name fits, the effect does not | **Swap, name kept:** enemies within 30 m take 20 % more damage for 10 s, cd 50. The numbers of the Daemon Prince's Boiling Blood. |
| | "Centura's Vigil": she and her squad resist psychic attacks; "Vigil: Witch Hunt"; "Swift Vigil" | yes, the first is exactly what she is | Keep. |
| Shield-Captain | "Shrouding" | no | **Removed** (decision 2). |
| | "Shield Host: Unseen": his squad is unseen from a distance, bought | no | **Swap: Kaptaris Stance.** Custodes within 30 m take 25 % less damage for 10 s, cd 50, for the same price (decision 2). |
| | "Combi-plasma: Overcharge" | the effect fits, the name does not | Keep, renamed Pyrithite Blast. |
| | "Executioner Shot", "Improved Executioner Shot", "Null Charge", "Auspex Scan", "Master Strategist", "Marked by the Emperor", "Captain's Shield Host" | yes | Keep. |
| Allarus Shield-Captain | "Vexilla Magnifica": +75 % damage within 30 m for 10 s, cd 30 | the effect fits, the name does not: he carries no banner | Keep, renamed Wrath of the Ten Thousand. |
| | "Emergency Teleport Reserve", "Emperor's Judgement", "Golden Bulwark", "Rites of Warding", "Rites of Wrath", "Allarus Conclave", "Conclave: Unyielding", "Fire Overwatch" | yes | Keep. |
| Shield-Captain on Dawneagle | "Interceptor Charge": 50 m, cd 30, bought | yes | **Changed:** the computer player may use it; in the stock game it never does. As the World Eaters. |
| | "Dacatarai Stance": +40 % damage within 30 m for 10 s, bought | yes | **Changed:** the computer player uses it in melee too, not only in a firefight. As the World Eaters. |
| | "Wrath of the Wounded": more damage to enemies low on health | the effect fits, the name does not: he is not the wounded one | Keep, renamed Swift Execution. |
| | "Golden Example", "Dawneagle Escort", "Rendax Stance", "Unwavering Sentinel", "Swift Charge", "Blinding Speed", "Refuse to Fall" | yes | Keep. |

Reinforce, healing out of combat, retreat and joining a squad stay as they are on every unit.

### Names left over

`tools/text_check.py` finds no Space Marine word any more. These are wrong for what they stand on. "5" = only with decision 5.

| Where | Now | New | Why |
|---|---|---|---|
| Upgrade that turns Vigilators into Venatari | Kinetic Destroyers | Call the Venatari | that is what it does; "Can equip Jump Packs" becomes "Can be traded for Venatari" |
| Leader of the Guard, both weapons | Sentinel Commander: Castellan Axe and Plasma Pistol; ... Sentinel Blade and Pyrithite Spear | Sentinel Commander: Castellan Axe; ... Pyrithite Spear | 5; that is what is shown then |
| Leader of the Venatari, both weapons | the same two | Sentinel Commander: Tempered Lance; ... Burning Lance | he carries a lance and nothing else |
| Leader of the Vigilators, both weapons | Vigilator Superior: Hammer and Plasma Pistol; ... Power Blade and Hand Flamer | Vigilator Superior: Tempered Greatblade; ... Burning Greatblade | she carries a greatblade and nothing else |
| Shield-Captain's guns | Master-crafted Bolter; Combi-plasma | Master-crafted Castellan Axe; Pyrithite Castellan Axe | the gun is built into his axe; same rule as the approved Adrathic Castellan Axe |
| Allarus Shield-Captain's first weapon | Sentinel Blade | Guardian Spear | 5; without it Auric Castellan Axe, because he carries an axe from the start |
| Sagittarum, upgrade against vehicles | Adrastus Long-las | Adrastus Disintegrators | they carry no las weapon |
| Telemon's guns: short range, flames; long range, against armour | Heavy Pyrithite Spear; Iliastus Accelerator Culverins | Twin Plasma Projector; Particle Lance | it has no spear. The first sits in its fist, the second is its other arm |
| Allarus Shield-Captain, text of Wrath of the Ten Thousand | "Increase melee damage" | "Increases damage" | by the game's data it counts for every weapon |
| Allarus Shield-Captain, text of Rites of Wrath | "Reduces all damage taken" | "Increases damage dealt" | a mistake of the stock game |
| Jetbike captain, text of Dacatarai Stance | "Increases ranged damage" | "Increases damage" | by the game's data it counts for every weapon |
| Knight-Centura, description | Powerful psyker, Effective at range | Weakens enemies, Excels in melee | with decision 1 |
| Shield-Captain, description | Invisible at a distance | Protects units near him | with decision 2 |
| Sagittarum, role and description | Sniper Infantry, Invisible at a distance | Fire Support Infantry, Fires in salvoes | with decision 2 |
| Achillus, Coronus, description | Can launch grenades | Can charge; Can raise a shield | |
| Custodian Guard, description | Can throw grenades | Strengthens units nearby | with decision 3; the Prosecutors get the old line |
| Praetors' role | Melee Infantry | Jetbike Cavalry | they ride |
| Research, more HP for Prosecutors, Sagittarum, Telemon | Carapace Armour I | Reinforced Wargear | nobody here wears a carapace, and there is no II. As the Inquisition |
| Research with a I but no II | Consecrated Armaments I, Swift Capture I | Consecrated Armaments, Swift Capture | |
| Research, Allarus sooner | Swift Terminator Muster | Swift Allarus Muster | |
| Research, tanks start with experience | Forge of the Ten Thousand Veterancy | Veteran Crews | clumsy. As the Inquisition |
| Stratagem, reinforcements | Allarus Custodians Reinforcements | Allarus from Terra | clumsy |

**Power of the Machine Spirit**, the vehicles' button for fast repair, stays, as in the Inquisition pack: these are Imperial tanks. It goes on the
pack's `keep` list.

### To watch when building

- **Same recipe as a Tyranid ability already seen in a match:** Silent Advance, Adrastus Salvo, Golden Vigil, Praesidium Shields, Teleport Strike,
  Dreadspear Charge, Null Aegis, Moment Shackle.
- **Not tried yet:** Warden's Oath and Flare Shield (less damage taken), Hit and Run on a tank, Run Them Down on a squad, Creeping Dread (more damage
  taken, laid on enemies), Culling Stroke and its Sweep on the Centura, silent pistols, taking Stealth away.
- **Culling Stroke** is the bite of the Ork on the squigosaur without its healing part. If that part cannot be left out, she heals by up to 800.
- **Moment Shackle:** units already locked in a paired fight may finish their blow. If 5 s are too strong, they get shorter first.
- **Too much protection at once:** Praesidium Shields, Kaptaris Stance, Unwavering Sentinel and Trajann's Command can come together on units that are
  hard to kill already. If nothing dies any more, Kaptaris Stance goes down first.
- **Decision 2:** nobody knows yet how the Shield-Captain fares in plain sight. He stays a marksman, only his gun is in his axe.
- **Dreadspear Charge** goes away when the Achillus swaps to the Las-Pulser, as the grenades do today. It then has the overcharged shot instead.
- **Decision 6:** the simulator does not count commanders, upgrades or abilities somebody has to use. The price of the trade is worked out from the
  prices of both squads.
- **The research Improved Concealment**, for units with Stealth, helps only the Prosecutors after decision 2. It stays, with its text.
- **Charge and teleport tear a commander from the squad he has joined,** or leave him behind when the squad jumps. That is how the stock abilities work;
  the texts will say so.
- **Looks:** the buffs on oneself show no effect of their own, there is no shimmer to see from the Flare Shield, and teleporting units are simply gone
  and there again.
- **The Knight-Centura** is still the Vigilators' sculpt in other colours. Not changed here.
- **Considered, left out:** the Necrons' time bubble for Moment Shackle (it would look Necron, and lasts 15 s); a banner ability for the Guard (the
  banner goes with decision 5); making the Shield-Captain a melee fighter (nearly every upgrade of his would have to go); a second ability for the
  Telemon.

## Icons

From `tools/icon_check.py`: 83 open pictures (44 show a unit card in place of the upgrade, research or stratagem, 39 are the Space Marines', eight of
them buildings), and the ability pictures, which the check does not count. "Own" = sculpted for this pack, "shared" = drawn once for all packs,
coloured per pack.

**Look:** polished gold, crimson cloth and plumes, black grips, bright steel blades, and a warm white-gold glow. Stratagem sky: deep crimson to gold.

### Upgrades: 52 pictures, own, from 36 sculpts

| Group | Pictures |
|---|---|
| Points (6) | Listening Post I to III: one golden post with stage marks; Generator Output I to III: one generator with stage marks |
| Buildings (3) | expanded building (one picture on all three that train units); twin lascannon; heavy flamers |
| Tanks (4) | Pallas' cannons, Caladius' cannon, twin blaze cannons, plasma cannon |
| Achillus (2), Telemon (2) | storm bolter, las-pulser; plasma fist, particle lance |
| Allarus (2), Wardens (1) | balistus launcher; pyrithite spear, plain and heavy (one sculpt) |
| Sagittarum (2) | adrastus caliver, disintegrator and carbine (one sculpt) |
| Custodian Guard (3) | spear bolter, rapid and marksman (one sculpt); grenade launcher |
| Squad leaders (6) | castellan axe and pyrithite spear; lance and greatblade, each tempered and burning |
| Shield-Captain (8) | weapons: castellan axe three times, by its glow; bonuses: Captain's Shield Host, Improved Executioner Shot, Master Strategist, Marked by the Emperor, Auspex Scan |
| Allarus Shield-Captain (6) | weapons: guardian spear, castellan axe, balistus launcher; bonuses: Golden Bulwark, Rites of Warding, Rites of Wrath |
| Shield-Captain on Dawneagle (6) | interceptor lance; bonuses: Swift Charge, Rendax Stance, Refuse to Fall, Swift Execution, Blinding Speed |
| Knight-Centura (1) | greatblade (the leaders' sculpt) |

Two more open upgrades take the sign of their ability: *Shrouding* and *Kaptaris Stance*. Four pictures of the squad leaders are extra: in the stock
game all leaders share two.

### Research: 19 pictures from 16 signs, all shared

The same 19 as all ten Space Marine packs, explained in the [CSM proposal](csm.md). Here on:

| Sign | Research | Sign | Research |
|---|---|---|---|
| `armour` | Strike Force Armour | `veteran` | Rites of Veterancy, Veteran Crews |
| `armour_heavy` | Warding Fields | `attack_all` | Consecrated Armaments |
| `health` | Reinforced Wargear, Reinforced Bulwarks | `stealth` | Improved Concealment |
| `health_heavy` | Walker Fortitude | `contempt` | Unbending Will |
| `guard` | Warded Plate | `reserve` | Expanded Reserves |
| `melee` | Honed Interceptor Lances | `gate` | Expanded Teleportarium |
| `speed_squad` | Rapid Muster, Swift Allarus Muster | `reserve_speed` | Lightning Deployment |
| `capture` | Swift Capture | `xp` | Trials of the Blood Games |

### Stratagems: 6 pictures, own

| Stratagem | Subject |
|---|---|
| Orion Gunship Strike | golden gunship, nose down, missiles away |
| Orbital Bombardment | lance of light from a ship in the clouds |
| Rites of the Ten Thousand | plumed helmet in a ray of light |
| Word of the Emperor | open book with rays |
| Eyes of the Emperor | golden eye in a sunburst |
| Allarus from Terra | Allarus helmet in a ring of golden light |

*Orbital Bombardment* and *Word of the Emperor* have the subjects of the Inquisition pack, which uses the same names; one sculpt each for both.

### Abilities: 27 pictures

19 shared signs, all of them in the other proposals already:

| Sign | Shows | Here on |
|---|---|---|
| `abi_stealth` | hooded figure, half drawn | Shrouding |
| `abi_regrow` | figure rising out of a broken one | Vigil Medicae |
| `abi_income` | the research sign's drop | Thoughtmark Signals |
| `abi_grenade` | grenade | Null Grenades |
| `abi_shot` | muzzle flash | all overcharged shots, Searing Shot, Executioner Shot, Pyrithite Blast |
| `abi_missile` | missile, nose up | Spiculus Launcher |
| `abi_strike` | blade through a plate | Culling Stroke |
| `abi_sweep` | blade in a circle | Culling Stroke: Sweep |
| `abi_frenzy` | three quick strokes | Adrastus Salvo |
| `abi_dash` | runner with speed lines | Silent Advance, Hit and Run |
| `abi_leap` | arc with landing mark | Venatari Harness, Call the Venatari |
| `abi_blink` | figure, faded and solid | Teleport Strike, Emergency Teleport Reserve |
| `abi_charge` | wedge breaking a line | Dreadspear Charge, Interceptor Charge, Golden Onslaught |
| `abi_screen` | shield in a haze | Warden's Oath, Flare Shield, Kaptaris Stance, Unwavering Sentinel |
| `abi_weaken` | broken blade in a ring | Null Aegis, Emperor's Judgement |
| `abi_corrode` | cracked, dripping shield | Creeping Dread |
| `abi_rally` | raised blade with rays | Captain-General's Command, Wrath of the Ten Thousand, Golden Vigil, Dacatarai Stance |
| `abi_aim` | crosshair | Fire Overwatch |
| `abi_mine` | spiked mine, half buried | Null Charge |

8 own: Moment Shackle (an hourglass in chains), and in a hexagon as lasting bonuses: Centura's Vigil, Vigil: Witch Hunt, Swift Vigil, Allarus Conclave,
Conclave: Unyielding, Golden Example, Dawneagle Escort. Ground for the others: the dark disc with a glowing rim from the Dark Eldar proposal.

### Buildings: 8 cards, no drawing

The build menu shows eight Space Marine buildings, because the pack has models for its own but no pictures of them. `tools/pack_cards.sh` renders
them; the golden models lie in `out/remake`, where the tool does not look yet, so they are copied to `out/glb` first. The build menu gets looked at in
the test match.

### Keep

**Nothing of the Space Marines'.** The small white symbols and the order buttons are the same for every faction of the game and stay.
