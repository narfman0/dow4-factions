# Donor words left in the packs: findings and plan (all steps done)

Written 2026-12-29. Asked for because the Daemons still say WAAAGH! and other Ork words here and there. Marks: **[seen]** in a
picture or log of a match, **[checked]** worked out by `tools/text_check.py`, **[code]** read in the source, not seen.

**State:** all five steps are done; `text_check.py` finds nothing in the 15 packs. Results under "Steps 1 and 2: result" and "Steps 3 to 5: result".
The table and the list below are how it was before.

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

The names proposed for steps 3 and 4, pack by pack, for approval: [donor-names.md](donor-names.md).

**Step 3. Tau and Guard**, then **step 4. the ten Space Marine packs**. 53 of the names are the same keys in all ten, so they are one
list with ten columns; Sisters needs 86.

**Step 5. Proof.** `text_check.py` reports only names we chose to keep, listed in a small `keep` file per pack, and
`package_pack.py` runs it so a new pack cannot ship with the gap. In the game: one Daemons match with stock Orks as the enemy
(meter, tooltips, enemy names, result screen), one short run each on Space Marine and Mechanicus rules for the shared code.
Then a release when the owner asks.

## Steps 1 and 2: result

2026-12-29. `text_check.py` finds nothing in the three packs (names, descriptions, grammar, two names for one resource). It was made
stricter on the way: it also reads the commanders' names and tooltips in `pack.json`, wrong plurals and articles, and texts the game does not
have at all (the Gorkanaut building's role showed as the bare key `bdg_ork_gorkanaut_s1_role`).

**In the game** (skirmish against stock Orks, run folders in `out/runs/`; the new test order `tips` rests the mouse on everything
that has a tooltip and logs and photographs each one):

| Run | What it shows |
|---|---|
| `words-04-dae` | Daemons: meter FAVOURS in the pack's red; 125 tooltips (stratagems, build menus, research, equipment, commander), the only one with an Ork word belongs to an enemy Ork; the enemy squad reads "Shoota Boyz" and shows its own portrait; result screen with the Bloodthirster and the pack's badge; 159 of 159 logged texts as predicted |
| `words-04-tyr` | Tyranids: the same, 140 tooltips, 145 of 145 texts; BIOMASS on the meter |
| `words-05-dke` | Dark Eldar: the same, 126 tooltips, 167 of 167 texts, meter ESSENCE, result screen with the Archon |
| `words-02-eld`, `words-03-eld` | Eldar, Space Marine rules, for the shared code: an allied stock Space Marine slot keeps its names; result screen with the Farseer |

Tested in the game: plugin build `a295adf4...` (`build.txt` of the `words-04` runs), made from commit `b60a408`, which is the one pushed;
`words-05-dke` on build `6bfd5a44...`, made from `8e15c53`, the same code with this page added. The tooltip numbers are those that opened: one to
four more places per run showed nothing (the card of a selected building, some equipment slots). An earlier Dark Eldar run, `words-02-dke`,
opened only 34 of 128 and does not count as proof for the tooltips.

**Changed:**

- Plugin: whole-word swaps with plurals and the lost full stop (`Names.cs`); a stock slot's units keep names and cards while one of the
  donor faction is in the battle; the chosen commander's picture and the badge on the result screen, for every pack (`Cards.cs`); the
  meter's first letter took the pack's colour only when the meter was full and was Ork green before (`Hud.cs`).
- Tools: `make_hud.py` (word and badge pictures), `donor_names.json` with units, buildings and weapons of all three donors, `pack_words.py`
  with `weapons`; `boxmatch.sh`, `box_away.sh` and `testrun.sh` install `out/hud/<id>/`.
- Packs: names for everything listed; the hints state the pack's own income rule. The commanders' lobby tooltips no longer say "(Warboss
  rules)"; the pack's README has the donor commander in its table.

**Not proven or left as it is:**

- The research "more Waaagh! from damage" does nothing for the three packs, because they do not earn from damage. Its text now says so; the
  research itself is still offered.
- The horned frame around VICTORY and the faint emblem behind the commander on the result screen are still the donor's.
- Ork upgrade icons in Daemons and Dark Eldar, and the twelve other packs' words (steps 3 and 4): not touched. They do have the plugin changes.
- No run on Adeptus Mechanicus rules. No online battle.
- One Eldar match (`words-02-eld`) ended without a result screen, as single matches did before this change (`x05-tyr`); the cause is not known.
- The pictures lie in `out/hud/` of the two pack checkouts (not in git); `package_pack.py` takes them into the next release zip.

## Steps 3 to 5: result

2026-12-30. `text_check.py` finds nothing in any of the 15 packs: names, descriptions, lobby lines, grammar. Names that stay are on each pack's
`keep` list (`names.json`). `package_pack.py` runs the check first and packs nothing while it finds something; without the text dump of a
dow4-mods checkout it says that it did not check.

**In the game** (the first three are whole AI matches, won, no plugin fault; run folders in `out/runs/`, tooltips read by the test order `tips`):

| Run | What it shows |
|---|---|
| `w2-02-tau` | Tau on Mechanicus rules, local slot: 217 tooltips (network, stratagems, build menu, research, both commanders, three squads), no Mechanicus name; 249 of 249 logged texts as predicted |
| `w2-04-sob` | Sisters on Space Marine rules, local slot: 204 tooltips, the equipment of all four commanders and eight squads; the only names of the donor are on the `keep` list; 315 of 315 texts |
| `w2-03-sob` | the same: 147 tooltips, build menu, research of the Convent and the Sanctuary; 177 of 177 texts |
| `w2-01-tau`, `w2-01-sob`, `w2-02-sob` | the first tries, not counted as proof. The two `w2-01` ran before the correction below; `w2-02-sob` ended after two minutes because the test squads were put into an enemy base |

The first round showed two gaps the check could not see: the tooltips of the Mechanicus network ("Unlocks units: Corpuscarii Electro-priests", keys
without a faction in them) and "Requires upgraded structure: Sanctum". The plugin now rewords both (`Names.FactionText`), the check covers
them, and it also reads names in lists and the labels of numbers ("Thunderhawk Redeployment Time").

Tested in the game: plugin build `39d95539...` (`build.txt` of the runs), made from `0501ef0` with this step's change to `Names.cs`. Pushed on top of
`fecd811` (dying vehicles, other plugin files), that combination has had no match.

**Changed:** `names.json` and lobby lines of the twelve packs; `pack_words.py` adds plurals and articles ("Holy Reliquaries", "an Einhyr Armoury");
`pack_check.py` no longer calls a rule dead that names a buff's tooltip. Weapon names that follow the model: [donor-names.md](donor-names.md).

**Not proven or left as it is:**

- Not run in the game: Imperial Guard, Inquisition, Votann, Eldar, Custodes and the five Chaos packs. They have the offline check only; in the runs
  above that check was right for every logged text.
- Not opened by the mouse: research of the Sisters' second and third barracks, and the equipment of most Tau squads. Checked offline.
- "Requires upgraded structure: Holy Reliquary" is in the text log of the two last Sisters runs (`lockeys.tsv`), but not in a picture.
- Older pack names that were no donor words were not compared with the models again: "Champion's Bolter" on champions who hold a pistol, for example.
- The network tooltips of the game list three researches that do not exist (Consecrated Shielding, Purified Datasphere, Analytical Divination); Tau
  and Guard leave them out.
- Names the four legions share with the Chaos Space Marines and that do not fit all of them stay for their faction passes ("Noise Champion: Sonic Carbine",
  "Blastmasters" on World Eaters, Death Guard and Thousand Sons).
- A Mechanicus pack can sit on the local slot only on the test map `HiveCity_Manufactorum_Custom_AdmTest_6P` (OrkTest with other factions on slots 1 and 2;
  local in `dow4-mods/packs`, game data, not in git).
- No release was made.

## Choices (both proposals approved by the owner on 2026-12-29)

| Question | Proposal |
|---|---|
| Daemons' resource and meter word | "Warp Favour", meter FAVOURS (seven letters fit the seven steps) |
| Dark Eldar's | "Soul Essence", meter ESSENCE |

Not in this plan: other languages than English (pack names are English everywhere), and the Ork upgrade icons, which are
recoloured but still show Ork subjects.
