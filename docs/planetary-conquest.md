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
| 4 | Making them early stops the menu: 4.76 and 4.67 s for one faction (Sisters). In our battle logs each further faction adds about 0.3 s; not measured in the menu | seen | us |
| 5 | Saved campaigns keep the number. The pack's name is stored but not compared on loading, so another faction on that number would take its place | read | us (fixed numbers), better the author |
| 6 | The map shows the donor: the Canoness is a red Space Marine captain. Squads have generic icons, the capital has no building or icon | seen | us, by hooks into the mod; better with the author |
| 7 | One commander only, called "Commander" in the list; our other heroes are not found | seen | us or the author |
| 8 | No wargear and no army upgrades (0 of 0) | seen | the author; the file format has no place for them |
| 9 | Regions held by our factions get no turrets in battle | read | the author |
| 10 | In battle our slot carries the donor's faction, the mod looks for the campaign's. With one enemy it falls back to that one. With a third army, and for remembered enemy bases and some rival bonuses, it can miss | read | us or the author |

## Direction

Changed on 2027-01-02, after a closer look. The first version of this page recommended a bridge that feeds the mod ModKit descriptions. **That is dropped**: it
stays at four factions and ties us to another mod's file format. Planned instead, not built:

- Our plugin lists its factions in memory, in plain .NET types, for any campaign mod to read. No ModKit file, no DLL to share.
- A faction is known by a text id that never changes. The lobby number is asked for when a battle starts and is never saved.
- Units are made only for the factions in a campaign.
- Planetary Conquest needs changes of its own for this (2, 3, 5 and 10), so it depends on its author.
- Co-op campaigns come later. Units made in the menu can put online matches out of sync until a restart; that has to be solved first.

## Open

- **Result of a battle.** The test gave up after about 75 s of fighting. The game counted the loss, but its result screen never opened within 60 s, and the
  mod records the battle from that screen. Our runs without Steam are known to miss that screen now and then, with no conquest mod installed, so this says nothing about
  either mod yet. To check: play one battle to its end in the normal game.
- Three-way battles, saving in battle, reloading a campaign, co-op, a second commander, other packs than the Sisters, several packs at once.
- The real ModKit beside both mods.
