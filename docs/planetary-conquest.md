# Planetary Conquest (Nexus 49) together with these factions

Tested 2027-01-02 on request of a player. Planetary Conquest 0.23.0 by Cathildro is closed source; what is said about its
inside was read from the decompiled DLL. Marked below: **seen** = in a sandbox run, **read** = from the code only.

## Result

- The two mods run side by side, but **none of our factions is offered** in a conquest campaign (seen).
- With a test bridge (below) the Sisters of Battle could be picked, started a campaign and fought a conquest battle, once as the
  player's army and once as the computer's (seen). So no rewrite is needed on either side.
- **Four of our factions at a time** is the limit without a change by the author.
- Not proven: that a finished battle is recorded on the map (see "Open").

![Sisters as the player's army](img/planetary-conquest-sisters.jpg)

## The runs

All without a window, 1600x900 low, no Steam, a test plugin pressing the mod's own buttons. Only the Sisters pack was installed.

| Run | Setup | What happened |
|---|---|---|
| pc-a | Both mods as released (plugin 0.9.1, Sisters 0.9.0) | Both load, the mod reports 24 of 24 hooks. Offered: the four stock armies. A Space Marine campaign and battle ran |
| pc-b | Bridge, player = Sisters | Offered as fifth army, 11 of 11 squads found. Battle against Space Marines: Sisters headquarters, HUD, cards and Canoness; the bought honour guard squad arrived with rank 2 |
| pc-c | Bridge, enemy = Sisters | The Sisters computer player built and recruited from its own list; 2 of 2 conquest squads arrived |

No `FAULT` line of our plugin and no BepInEx error in any of the three. In pc-c the test set the attacked region's enemy to the Sisters by hand.

The bridge, for tests only:

1. a `*.modkit.json` file that describes the faction (number 7, commander, 11 squads with prices made up for the test);
2. an empty file named `DoW4.ModKit.dll`, because the mod looks for faction files only when that name exists;
3. our plugin built with faction numbers allowed from 6 instead of 10, and the pack set to 7;
4. the pack's units made in the main menu (`Hive.Prepare`) instead of at battle start.

## Problems

| # | Problem | Basis | Who can fix it |
|---|---|---|---|
| 1 | It finds factions only through ModKit's files, and only with ModKit installed. We have neither | seen | us or the author |
| 2 | It takes added factions with the numbers 6 to 9 only. Ours are 10 to 30. Its second armies are "number + 10", so 16 would be read as 6: raising the limit alone is not enough | read | the author, beyond four |
| 3 | It drops a faction whose units are not loaded when its screen opens. Ours are made at battle start | read; worked when made earlier | us |
| 4 | Making them early stops the menu for 4.7 s per faction (4.76 and 4.67 s, Sisters) | seen | us |
| 5 | Saved campaigns keep the number. The pack's name is stored but not compared on loading, so another faction on that number would take its place | read | us (fixed numbers), better the author |
| 6 | The map shows the donor: the Canoness is a red Space Marine captain. Squads have generic icons, the capital has no building or icon | seen | us, by hooks into the mod; better with the author |
| 7 | One commander only, called "Commander" in the list; our other heroes are not found | seen | us or the author |
| 8 | No wargear and no army upgrades (0 of 0) | seen | the author; the file format has no place for them |
| 9 | Regions held by our factions get no turrets in battle | read | the author |
| 10 | In battle our slot carries the donor's faction, the mod looks for the campaign's. With one enemy it falls back to that one. With a third army, and for remembered enemy bases and some rival bonuses, it can miss | read | us or the author |

## Proposals

**A. Bridge in our plugin, up to four factions (recommended).** Active only when Planetary Conquest is installed.
The player picks up to four packs in our settings; they get the numbers 6 to 9, stored so that they never change. The plugin hands the
mod each faction's description, written from the pack's own names and prices, and makes the units when the Conquest screen opens.
Solves 1, 3 and 5, and 7 in part; 2 stays at four, 4 becomes a wait of about 19 s for four factions (reckoned) behind a notice.

- Do not ship an empty `DoW4.ModKit.dll`: it would get in the way of the real one. The mod has a public method that takes a description
  (`Factions.Add`). It has to be called before the mod reads its settings and saves, so the load order is the first thing to try.
- ModKit packs use the same four numbers; taken ones must be left alone.
- Online play has not been looked at. Making units early must not change their order between players.

**B. Our looks on the map, after A.** Cards, commander figure and capital (6). It hooks into the mod's private code, so an update of the mod can break it;
each hook has to switch itself off when it does not fit.

**C. Ask the author.** Small changes there are worth more than hooks here:

1. a call for other mods to register a faction, without ModKit;
2. faction ids as text, or a bigger step than 10 for second armies, so that more than four fit;
3. compare the pack's name when a campaign is loaded;
4. let a faction bring its commanders, icons, capital, turrets, wargear and upgrades.

An earlier idea, one of our factions wearing a stock army's place, is no longer needed: A gives real extra armies for similar work.

## Open

- **Result of a battle.** The test gave up after about 75 s of fighting. The game counted the loss, but its result screen never opened within 60 s, and the
  mod records the battle from that screen. Our runs without Steam are known to miss that screen now and then, with no conquest mod installed, so this says nothing about
  either mod yet. To check: play one battle to its end in the normal game.
- Three-way battles, saving in battle, reloading a campaign, co-op, a second commander, other packs than the Sisters, several packs at once.
- The real ModKit beside both mods.
