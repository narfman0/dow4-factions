# Donor words left in the packs: findings and plan (not started)

Written 2026-12-29. Asked for because the Daemons still say WAAAGH! and other Ork words here and there. Marks: **[seen]** in a
picture or log of a match, **[checked]** worked out by `tools/text_check.py`, **[code]** read in the source, not seen.

## How it was measured

`tools/text_check.py` applies the plugin's own text rules (`Names.cs`, `Resource.Text`) to all 31,238 English texts of the game
(Game Patch 2, dumped by `dow4-mods` `tools/textdump.sh`) and lists what a player of a pack reads that is still the donor's.
Checked against what five matches logged (Daemons, Dark Eldar, Tyranids, Eldar, Tau): 279 of 279 texts came out as predicted.
Campaign, Last Stand, tutorials and achievements are left out.

| Pack | Rules of | Names still the donor's | Descriptions with a donor word | Broken grammar | Meter picture |
|---|---|---|---|---|---|
| Tyranids | Ork | **130** | 41 | 1 | BIOMASS, done |
| Chaos Daemons | Ork | 42 | 39 | 1 | **WAAAGH!** |
| Dark Eldar | Ork | 11 | 39 | 1 | **WAAAGH!** |
| Tau | Adeptus Mechanicus | 18 | 34 | 0 | none in this HUD |
| Imperial Guard | Adeptus Mechanicus | 18 | 6 | 5 | none |
| Sisters of Battle | Space Marine | 86 | 9 | 3 | none |
| Inquisition | Space Marine | 67 | 7 | 6 | none |
| Leagues of Votann | Space Marine | 67 | 9 | 2 | none |
| Chaos Space Marines | Space Marine | 61 | 12 | 3 | none |
| World Eaters, Death Guard, Thousand Sons | Space Marine | 61 each | 10 each | 3 each | none |
| Emperor's Children | Space Marine | 61 | 9 | 3 | none |
| Eldar | Space Marine | 59 | 12 | 1 | none |
| Custodes | Space Marine | 57 | 7 | 6 | none |

A few of these belong to items no player reaches, and some Space Marine names suit a Chaos legion or the Custodes as they are
("Iron Resolve"). Those are judged one by one in the tables, not renamed on principle.

## What the Daemons show, and why

1. **The meter spells WAAAGH!** [seen]. It is 7 letter pictures, not a text. The plugin already takes a pack's own pictures from
   `hud/` (that is how Tyranids show BIOMASS); Daemons and Dark Eldar have none. The Ork skulls on the resource bar and
   the stratagem bar are pictures of the same kind.
2. **The resource has two names** [checked]. The meter's tooltip says "Warp Favour" (`pack.json`), every other text "Warp Storm"
   (`names.json` `words`). Dark Eldar: "Soul Essence" and "Power from Pain".
3. **42 names nobody wrote** [checked]. Commander abilities ("Youz Fight For Me Now!", "Bosspole", "Da Old Ways", "Kunnin' but
   Brutal"), commander weapons ("Kustom Mega-Blasta"), "Throw Stikkbomb", "Extra Teef". Dark Eldar has most of them, which is
   why it looks cleaner.
4. **39 descriptions with Ork unit and weapon names** [seen in logs]. "Armed with a Big Shoota" on 6 buildings, "Squighog Boyz",
   "Meganobz", "Deffkoptas", "Bomb Squigs". Cause: `tools/donor_names.json`, from which the word swaps are made, holds 9 Ork
   units, 9 Ork buildings and no weapon. For the Adeptus Mechanicus it is empty: hence Tau's 34.
5. **The swap itself trips** [checked]. "Waaagh!" carries its own full stop: "...by gaining enough Warp Storm Build Eye of
   Terrors...". Names ending in s double up: "Chaos Terminatorss", "Leman Russs". Parts of words are swapped: "Orky" gives
   "Tyranidy Outriderz".
6. **Some texts state a wrong rule** [checked]. "Damage enemies to increase Warp Storm": the Daemons earn it from deaths on both
   sides, not from damage. True for every pack whose `donorIncome` is off.
7. **Real Orks get Daemon names** [code; the match log shows the game asks for these texts]. A Daemons player who fights stock
   Orks reads "Pink Horrors" on their Shoota Boyz: `Names.FactionText` rewords every `unit_ork` / `bdg_ork` text. The same goes for
   Space Marine and Mechanicus packs against their donor.
8. **The result screen shows an Ork portrait and Ork level badge** [seen]. Picture, not text; packs on the other rules get
   their donor's [code].

## Plan

**Step 1. Ork packs: Daemons, Dark Eldar, Tyranids** (tables and pictures)

- `tools/make_hud.py`, made general from the Tyranid one: word, colour and faction badge per pack; writes `out/hud/<id>/`, which
  `package_pack.py` already packs. `boxmatch.sh` must install that folder too: it does not today.
- One resource name: drop the `Waaagh!` pairs from `words`, so the name in `pack.json` is used everywhere.
- Write the missing names (42 / 11 / 130), and own texts for the hints that state the Ork income rule.
- Fill `donor_names.json` from the full text dump (units, buildings, weapons, all three donors) and let `pack_words.py` add the
  pairs. That clears most of the descriptions in all 15 packs at once.

**Step 2. Plugin**

- `Reword`: whole words only (a plural s allowed), no doubled s, and a full stop where a swallowed "!" ended a sentence.
- `FactionText`: leave `unit_` and `bdg_` texts alone when a stock slot of the donor is in the match.
- Result screen: the pack's commander picture and faction badge in place of the donor's portrait, for all packs.

**Step 3. Tau and Guard**, then **step 4. the ten Space Marine packs**. 53 of the names are the same keys in all ten, so they are one
list with ten columns; Sisters needs 86.

**Step 5. Proof.** `text_check.py` reports only names we chose to keep, listed in a small `keep` file per pack, and
`package_pack.py` runs it so a new pack cannot ship with the gap. In the game: one Daemons match with stock Orks as the enemy
(meter, tooltips, enemy names, result screen), one short run each on Space Marine and Mechanicus rules for the shared code.
Then a release when the owner asks.

## Open choices (the proposal is used unless the owner says otherwise)

| Question | Proposal |
|---|---|
| Daemons' resource and meter word | "Warp Favour", meter FAVOURS (seven letters fit the seven steps) |
| Dark Eldar's | "Soul Essence", meter ESSENCE |

Not in this plan: other languages than English (pack names are English everywhere), and the Ork upgrade icons, which are
recoloured but still show Ork subjects.
