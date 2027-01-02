# Plan: Abbess Sanctorum and Paragon Warsuits for the Sisters of Battle

Written 2027-01-02. Nothing is built: no model, no line in the pack, no credits spent. Marks: **[game]** seen in the trial match, **[sim]** from the simulator, **[code]**, **[data]** read, **[guess]**.
Tabletop profiles: 40k 11th edition data. General rules for our own models: [own-art-plan.md](own-art-plan.md).

## 1. In short

- **Both units work today, without a plugin change** [game]: one match with the published plugin 0.9.1, old models standing in.
- **Abbess Sanctorum**, fifth commander in the lobby, rules of the Terminator Captain with the assault cannon. The Canoness stays the default.
- **Paragon Warsuits**, a squad of three heavy infantry from the Holy Reliquary, rules of the Eradicators with heavy melta rifles: the Sisters' answer to tanks. She can join them.
- **Cost of the two alone:** 1 to 1.5 % of a week's Claude allowance, about 350 to 450 Tripo credits plus textures, two approvals.
- **Cost of the whole faction in own models, these two included:** 4 to 6 % of a week, about 2,500 to 2,900 credits plus textures, five approvals. The first guess of 8 % was too high.
- **Recommended:** the whole faction, changed over in one release, right after the Chaos Space Marines and before the four legions.

**Decided by the owner, 2027-01-02:** the whole faction in own models, after Chaos (way B in section 7). Nothing is built before the Chaos Space Marines have changed over; the design pictures come to him first.

## 2. What the trial showed

![Lobby with five commanders, the Holy Reliquary with five units, the Abbess with three Paragons; all in old models as stand-ins](img/sisters-abbess-trial.jpg)

Run `out/runs/sob-abbess1`, plugin `af861fc2...` (the DLL of the 0.9.1 zip), a throwaway copy of the pack, 0 plugin faults. Penitent Engine and Celestians stood in for the two.

| Question | Answer |
|---|---|
| Does the lobby take a fifth commander? | Yes, the list shows five and the click picks her, for the player and for a computer player [game] |
| Do two commanders on one donor work? | Not on the very same donor unit [code]. But the game has the Captain three times (sword, cannon, hammer) and only the first is the Palatine's. An `extra` on the cannon one is a unit of her own [game] |
| Can she be bought at the Ecclesiarchal Chapel? | Yes, when she is the chosen commander. The other four stay grey, as always [game] |
| Does the Palatine turn into her by buying a weapon? | No. With the hammer she stays the Palatine, and the Abbess beside her does not change [game]. The cannon was not bought; it works the same way [code] |
| Can she join the Paragons? | Yes: one squad, 4 of 4 members, health added up [game] |
| Is there room in the menu? | The Reliquary shows five in a row; the Paragons take the fifth place, the row is then full [game]. The Chapel offers seven with her [game, log]; its picture came out black, so how the second row looks is not seen |
| Does a computer player use her? | Yes, a Hard one with her as commander bought her by itself after 3.5 minutes [game] |
| Does a computer player buy Paragons? | **Not seen.** The list was read in, but in this match it drew others; by my count the chance of that was about one in five. Krieg's Engineers and the Devilfish, made the same way, are bought |

Also not seen: a fight of either unit, their abilities used, saving, an online match.

## 3. Paragon Warsuits: rules

| Donor | Squad | For | Against |
|---|---|---|---|
| **Eradicators, heavy melta** (`unit_spm_eradic_heavymeltarifle`) | 3 on foot | exactly three, best against vehicles, commanders can join | weak hands: the blow needs numbers of its own. Melta Retributors who buy the multi-melta become this same donor unit: same gun, a good third of the health, no blow worth the name |
| Terminators (`unit_spm_terminator_stormbolter_default`) | 5, cut to 3 | strong hands | a second squad of Legatines; weak against vehicles |
| Invictor (`unit_spm_invictor_twinautocannon`) | 1 walker | a walker, as on the tabletop | one, not three; no commander can join; the Vanguard Penitent Engine again |
| Kastelans (`unit_adm_kastelan_*`) | 2 walkers | cannot be held in melee, as the Tau battlesuits | two, not three; only the Mechanicus' own commander can join |
| Kataphron Breachers (`unit_adm_katabreach_*`) | 3 on foot | three | marks of the Mechanicus' commanders, nothing better than the first |

First numbers:

| | Paragons | Legatines today |
|---|---|---|
| Price, time | 550 / 50, 30 s | 550 / 40, 30 s |
| Squad, health | 3 x 1,200 | 4 x 600 + 700 |
| Armour, invulnerable | 8, 15 % | 8, 15 % |
| Shot | multi-melta 299, AP 8, range 38 | none |
| Blow | mace 1,950 a minute, AP 6 | 2,200 a minute, AP 8 |
| Population, upkeep | 8, 44 | 8, 44 |

Same money against all stock squads, share of itself a squad keeps minus the enemy's (+1 = wins unhurt) [sim]:

| | infantry | heavy infantry | vehicles | all |
|---|---|---|---|---|
| **Paragons** | +0.44 | +0.40 | **+0.53** | +0.46 |
| Legatines | +0.70 | +0.58 | +0.31 | +0.53 |
| Celestians | +0.64 | +0.58 | +0.17 | +0.49 |
| Melta Retributors | -0.34 | -0.31 | +0.03 | -0.21 |
| Penitent Engine | +0.72 | +0.67 | +0.53 | +0.64 |

- **The pack as a whole:** +7 % before, +8 % with them, chance +-1. It is already strong, so they start on the weaker side. Do not raise these numbers without cause.
- **Ability, Righteous Paragons:** 8 s with +20 % damage and +3 armour penetration, every 40 s. Made from parts the pack uses already; the button shows [game]. Purging Heat, which the donor's squads get, is taken off them.
- **Who can join:** Abbess, Palatine, Canoness and Living Saint, not the Confessor. On the tabletop only the Abbess leads them. Entries in the pack can only add such marks, so narrowing it would need a plugin change; not worth one, since a player has one commander.
- **Transport:** `"boards": false`, they are too big for a Rhino.
- **Computer player** (`pack/ai.json`): a list `"paragons": {"tier": 1, "units": {"unit_sob_paragon": 1}}`, weight 0.4 in phase 3 and 0.15 from phase 4 on, 1.2 in the late army `order`, 0.5 in `penance`. To be seen in a match.

## 4. Abbess Sanctorum: rules

Donor `unit_spm_termcptuniq_assaultcannon`, as `extra`, sold at the Chapel, last in `heroes`. She loses the three weapon choices and keeps the Captain's battle cry and two free choices of equipment.

First numbers, **not simulated** (the simulator leaves commanders out):

| | Abbess | Palatine today |
|---|---|---|
| Price, time | 550 / 60, 45 s | 450 / 50, 40 s |
| Health, armour, invulnerable | 3,600, 8, 25 % | 3,000, 7, 15 % |
| Speed | 5.2 | 4.5 |
| Shot | heavy gun 15 a round, AP 8, range 55 | bolter 2,000 a minute, AP 4, range 45 |
| Blow | lance 4,600 a minute, AP 8 | sword 5,000 a minute, AP 4 |

- The dearest commander today is the Confessor with 550 / 40.
- **Abilities:** Righteous Repugnance (8 s, +30 % damage, every 45 s) and Missile Salvo, as the Exorcist has it: a spell of faster fire, no extra weapon. With a squad: her own version of the Captain's bonus for the squad he joins, as damage.
- She can join what the Palatine can (Battle Sisters, Repentia, Celestians, Melta Retributors, Legatines), not Dominions, heavy bolter Retributors, Seraphim or Arco-flagellants [data].
- `"boards": false`.
- **Computer player:** takes her when she is chosen in the lobby for its slot; otherwise it has the Canoness. No line needed.
- **Name:** Abbess Sanctorum. Alternative: Morvenn Vahl; the pack's other commanders have titles too.

## 5. The look

In words only; pictures are the first step after the yes. Your no to the clean Chaos Marine counts here: outline and surface have to say "Sisters" with the colour switched off.

**The idea: every Sister carries a piece of a church into the fire.** The higher her rank, the more of it.

- **Shapes:** pointed arches, lattice, folding altar wings, iron thorns, hanging chains. No smooth round armour plate anywhere.
- **Surface:** verses cut into the plates, wax run down and gone hard, soot, hems burnt away, parchment strips, prayer beads, old blood in the joints, chipped edges.
- **Colours:** plate = army colour 1, heavy cloth = army colour 2, lining and seals = army colour 3. Always the same: bone, wax, tarnished brass, parchment, black iron.
- **Sign of our own:** a lily of three blades over a flame.
- **From the player's camera:** one point, two wings, or a ring. Everything that tells them apart stands above the shoulders.

| | Battle Sister | Paragon Warsuit | Abbess Sanctorum |
|---|---|---|---|
| Height, width | 2.0 m, arch to 2.35 m | 3.3 m, 2.4 m | 4.0 m, ring to 4.6 m |
| Outline | **one point:** a narrow pointed arch on the back, two candle stubs on it | **two wings:** altar wings stand open at the shoulders, a broken gable between them | **ring and lance:** an iron ring of thorns and blades behind her head, a lance longer than she is tall |
| Body | lean, bent forward against the recoil. Ribbed breastplate, a long heavy skirt torn into strips, greaves with lattice | a walking side chapel: the Sister stands from the knees up in an open pointed niche, a low iron grille before her. Short, massive legs on broad feet like column bases | the same suit, the niche grown into a high altar with canopy. A burnt train of cloth drags behind it |
| Head | three kinds: weeping iron mask; shorn head with bandaged brow; mail hood | the pilot's bare face under the gable, small against the iron | old, grey cropped hair, one blind eye, no helmet |
| Weapons | short heavy bolter with a beaded chain | left arm: melta with two bell-shaped mouths. Right arm: mace, its head a cage with a skull in it | right arm: lance with a flame-shaped blade. Left arm: three-barrelled gun under a shield like a closed book. Two short organ pipes at the back fire the missiles |
| Detail | chained prayer book at the hip | smoking censer under the melta, chains, votive plates. Leader: a bell in the gable | reliquary with bones in the breast of the suit, seals of fallen Sisters along the train |

- Paragon and Abbess share skeleton, legs and lower niche. Everything above the grille, the weapons and most clips are made separately, or she is only a big Paragon.
- Different heads in one squad need `"oneEach"`, which 0.9.1 does not have; it is on `main` for the next version. Wanted for the Battle Sisters, not needed for the two new units.
- New clips: stand, heavy run at 5.5 m/s, melta shot, mace blows, two falls; for her lance blows, charge, gun, two falls. Suits may not be wider than about 2.6 m: the donor's men stand 2.8 m apart.

## 6. The whole faction, sized

**Buildings:** all 13 are remade, but they follow the old shapes, so by our own rules **their old credit stays**. So do the credits for the voices. The unit models' credits go.

**Units:** 28 entries from 14 figures and 5 machines, nine of them only other weapons on the same body. With the two new ones 21 models.

Measured on finished cards, reviews included, in share of a week (worker sessions only; the chats beside them add up to 30 %):

| Card | Models | Share | Each | Tripo credits, without textures |
|---|---|---|---|---|
| Cult, two pilots | 2 | 0.43 % | 0.21 % | 310 |
| Cult, infantry (one of them without new credits) | 12 | 1.01 % | 0.08 % | 1,060 |
| Cult, commanders | 5 | 0.48 % | 0.10 % | 580 |
| Cult, vehicles | 6 | 0.47 % | 0.08 % | 670 |
| Krieg, two pilots | 2 | 0.36 % | 0.18 % | 230 |
| Chaos squad, two designs, still open | 3 men | 1.06 % | | 560 |

So pilots are dear and the figures after them cheap. That is why 0.4 % a figure gave too much.

| Batch | What | Share | Waits for |
|---|---|---|---|
| 1. Design | Battle Sister, Paragon, Abbess side by side, as pictures and bare outlines; **approval** | 0.2 % | nothing |
| 2. Pilots | these three as models, filmed; **approval** | 0.7 % | 1 |
| 3. Line | Superior, Dominion, Celestian, Seraphim and their Superior; flamer, heavy bolter, meltas | 0.6 % | 2 |
| 4. Zealots | Repentia, Mistress, Arco-flagellant, Legatine; with 3 **one approval** | 0.4 % | 2 |
| 5. Leaders | Canoness, Palatine, Confessor, Living Saint, Archangel; **approval** | 0.5 % | 2 |
| 6. Machines | Penitent Engine; Rhino, Immolator, Exorcist on one hull; Incarcerator; **approval** | 0.45 % | 1 |
| 7. Change over | rules of the two units, cards, texts in 12 languages, dirt, computer player, balance, zip | 0.6 % | 3 to 6 |
| **Sum** | | **3.5 %, with steering about 4.5 %** | |

- **Range 4 to 6 %:** a design turned down costs about half a per cent.
- **Credits:** figures about 70 each, a weapon 30, a motion 20, machines about 560 together, a fifth on top for second tries: 2,500 to 2,900, plus about 45 textures, which the price list does not name.
- **Real money:** about 45 pictures on the picture service's key, some 6 dollars; its limit is 20 a month for all sessions together (since 2027-01-02).
- **Time:** the Cult's cards took 4 to 10 hours each, waiting for the test machines and reviews included. That makes about 28 hours here one after the other, two to three nights with two batches side by side.
- **From the Chaos squad (#96):** the way of making infantry is settled since the yes of 2027-01-02, different men in one squad and the dirt pass too. Nothing here has to wait for more of it.

## 7. Ways and order

| | **A. Two units first** | **B. All in one release** (recommended) | **C. Only the two units** |
|---|---|---|---|
| Share of a week | 4.5 to 6.5 % (one more release pass, about 0.3 %) | 4 to 6 % | 1 to 1.5 % |
| Credits | 2,500 to 2,900 | 2,500 to 2,900 | 350 to 450 |
| First in players' hands | after about a night of work | after two to three nights | after about a night of work |
| For | new units soonest | one look, one release; keeps the rule that a faction changes over whole | cheapest |
| Against | new suits beside old Sisters for a while; needs your yes, although they replace nothing | the units wait for 19 others | the break in looks stays |

**When.** By the overview task the other factions come after the five Chaos packs. Recommended is an exception: after the Chaos Space Marines have changed over, before the legions. The legions then wait for two to three nights. The design sheet (batch 1) could come earlier; it holds nobody up.

## 8. Work and risks

- **Plugin:** no change for the two units; they run on the published 0.9.1. Different heads in one squad need the version after it.
- **Simulator first:** it does not read `"own"` weapon numbers. For this plan they were put in by hand in a throwaway script; the Paragons need it as a proper feature (`dow4-balance`, small).
- **Paired moves are the biggest risk:** the donor's are made for a man in armour, the suits are half as tall again. Try them on the Paragon pilot before the Abbess is built; if they look wrong, leave them out for these two.
- **Too much at once on a small figure:** arch, candles and strips can turn to noise at 60 pixels. Hence the outline sheet before any model.
- **Likeness:** a pilot in an open suit is close to the official idea by nature. Niche, altar wings and ring are ours; no official picture goes into the generator.
- **Crowding:** three suits of 2.4 m and a commander of 4 m in one squad; look at it in doorways of the hive map.
- **Balance of the Abbess** is a guess until matches are played.

Print kits of such suits lie on the file server; they were not opened and are not part of this plan.
