# Jump packs for the Chaos assault squads: the squad stays itself

Written 2027-01-01. The owner, after Khorne Berzerkers had turned into Raptors: "i dont like that"; to the proposal below: "yes".
On `main` since 2027-01-01 for 0.9.0: the owner saw the figures and the three films and said "Yes to all" (computer players stay as they are, the jump that
breaks off in a melee is a task of its own).
Marks: **[game]** seen in a match, **[data]** worked out from tables or files, **[sim]** the simulator of `dow4-balance`.

## What changed

The stock upgrade replaces the whole squad with another unit. Our tables gave that second unit to the Raptors. Now it is the same squad:

| Pack | Squad | Leader in the upgrades | Health of a trooper, on foot -> with packs | Before this change |
|---|---|---|---|---|
| Chaos Space Marines | Khorne Berzerkers | Skull Champion | 408 -> 456 | 323 |
| World Eaters | Khorne Berzerkers | Skull Champion | 425 -> 475 | 323 |
| Emperor's Children | Flawless Blades | Blade Champion | 340 -> 380 | 323 |
| Death Guard | Plague Cleavers | Cleaver Champion | 476 -> 532 | 323 |

- Figure, card, voice, damage factor and the squad's own ability (Blood Rage, Perfect Stroke, Filth-Caked Blades) stay; the jump comes beside it.
- Name "Khorne Berzerkers (Jump Packs)" and so on, upgrade "Jump Packs", as the Votann have it. Price unchanged: 30 requisition, 10 power.
- A leader's weapon bought on foot is kept **[game]**, and the other one can still be bought afterwards.
- **Raptors are a squad of their own in Chaos Space Marines**: `unit_csm_raptor`, 430 requisition and 10 power, 20 s, in the Chaos Temple, with the numbers
  they had. The building shows seven squads in two rows **[game]**. The other three packs have no Raptors any more.

## How it is made

- **Figures:** `"graft"` in `sources.json`, done by `tools/pack_graft.py` inside `pack_convert.sh`: the squad's converted model without its backpack, with the
  Raptor's `chaos_jump_pack` and its four `fly_*` clips. The pack needed no moving: `bip01 spine2` stands in the same place in all of them **[data]**. The Berzerker's
  backpack is one mesh with his body; `"cut"` takes the separate pieces behind a plane (360 triangles). `"lender": true` marks a model that only lends.
- **Raptor leaders:** an extra squad shares its donor's upgrades, and with them the figure and numbers of the donor's leader. `"bought"` in `units.json` `extra` gives it copies
  of its own; `mapping.json` draws the man by the copy's id (`docs/pack-authoring.md`).
- **Space Marine 2 stand-ins:** `berzerker_jump` in `tools/sm2.json` for both packs with Berzerkers: the same kit with `ch_berserk_backpack_01`. The Raptor's entries of the three
  packs without Raptors are gone.

## Balance [sim]

| Pack | This squad alone against the four stock factions: on foot / with packs until now / with packs now | Whole pack before -> after |
|---|---|---|
| Chaos Space Marines | +53 / +4 / +29 % | +4 -> +5 % (with Raptors for sale) |
| World Eaters | +38 / -4 / +28 % | +2 -> +2 % |
| Emperor's Children | +39 / +7 / +25 % | +5 -> +5 % |
| Death Guard | +61 / +4 / +31 % | +4 -> +4 % |

For its money the squad with packs is still weaker in a straight fight than on foot (the simulator does not value the jump), so the upgrade's price stays. Raptors at 400
requisition put the pack at +7 %, at 430 at +5 %, at 450 and 480 at +4 %; 430 is taken. Error +-1 to 2 points. The simulator does not buy upgrades in "whole pack".

## Tested

Runs of 2027-01-01, folders `out/runs/jpk-*`, on plugin build `fa53578d`; `jpk-swap2-csm` and `jpk-fight3-*` on the build after the rebase on `639cb1c`.

- `tools/swap_test.sh` in all four packs (`PANEL=1` shows the unit's panel): name, card, voice and figure stay, no body is left behind, both leader weapons can be bought before and after **[game]**.
- Health read from the log in all four packs, the numbers above **[game]**.
- Jump: Berzerkers and Flawless Blades 15 of 15 each, 1.9 s, landing at 0.00 m **[game]**. Cleavers and the World Eaters' Berzerkers use the same clips; their jump was not watched.
- Ordered to jump while Choppa Boyz were already upon them, four of five Berzerkers were on the ground again after 0.2 to 0.6 s, the Flawless Blades after 0.9 to 1.5 s (`jpk-fight3-*`).
  The game's own Assault Intercessors do the same: a knock-back in the fight ends the jump ([Sisters feedback](sisters-feedback.md), "A jump that breaks off in a fight"). Nothing to repair.
- Raptors: bought for 430 + 10, walked, fought, jumped; the leader with power maul and plasma pistol is a Raptor with the Raptors' health, with sword and hand flamer too **[game]**.
- **Computer player:** in a test copy whose `ai.json` puts the upgrade first he bought it, and the squad jumped and fought **[game]**. With the real tables he practically never does, before this change as well as
  after: none of the 38 logged matches with these packs' unit upgrades has it. The stock lists hold it at the lowest priority (0, the leader's weapons 1) **[data]**. Not changed here. He does not buy Raptors either.
- Space Marine 2 stand-in `berzerker_jump` converts for both packs; not seen in a match. It gets no card of its own: the stand-in of the
  Berzerkers on foot has none either, so both show the pack's usual pictures.

## Left

- Own art 4 and 5 replace Berzerkers and Raptors: the jump variants have to be made there too.
- "Khorne Berzerkers (Jump Packs)" reaches under the picture on the unit panel; it can be read.
