# The online test evening

Two PCs, two accounts, one private lobby, about an hour. It answers what no offline test can: does the game's server pass on our factions and our
line, and do two PCs compute the same battle. Background: [multiplayer.md](multiplayer.md).

You are the host. The other player gets the zip; his page is `READ ME FIRST.txt` in it.

## Before

1. `tools/online_zip.py` makes the zip (plugin, Death Guard, Dark Eldar, Tau, Eldar, instructions). Both players use the same file. It is sent by you.
2. Your PC, game closed. This puts all your plugins (map plugins too) and settings aside and the test version in:

   ```
   ssh 9900x mkdir -p dow4-evening && scp <zip> 9900x:dow4-evening/test.zip
   ssh 9900x 'bash -s' -- prepare < tools/online_evening.sh
   ssh 9900x 'bash -s' -- differ < tools/online_evening.sh
   ```

   `differ` makes your Death Guard another version on purpose, for part 1. If a command is cut off (network, a closed window), give the same one again;
   `status` says where things stand, `restore` always leads back.
3. The other player has started the game once with the zip installed and has seen the four factions in a skirmish.

## The evening

Both start the game fresh for every part. The first lobby after each start brings the popup "Faction packs online: experimental": both close it, any other
message comes after it.

**The log.** Every start of the game overwrites the plugin's log, and a lobby without a battle leaves nothing else. So after every part, and after a crash,
before the game is started again: he copies `factions.log` as his page says, and for you

```
ssh 9900x 'bash -s' -- collect < tools/online_evening.sh
```

**Part 1: a start that must not work (15 min).**

1. Multiplayer, make a lobby, switch it to **Private**, invite. Close the first popup. You take Death Guard, he takes Dark Eldar.
2. Look: does each of you see the other's faction and commander? That is the question of the dropped lobby test.
3. Within 10 seconds both get "Not the same for every player", naming the other player and Death Guard. Your start button is off.
4. Both close the game. He copies his log; for you `collect`, then `same` in place of `differ` in the command above.

What can happen instead:

| You see | It means | Do |
|---|---|---|
| "Compare the codes yourselves" | the server refuses our line; nothing is blocked | compare the codes behind the names, go on with part 2 |
| "... does not have the DoW4 Factions plugin ..." although he has it | the server keeps the line to itself | `warn` in place of `differ`, he does point 6 of his page, both open the lobby again, compare by eye |
| his faction shows as a number, or as another one | the server does not pass on our factions | stop here, that was the answer |

**Part 2: against each other (20 min).** Private lobby, Death Guard against Dark Eldar, no message after the first popup, start. Play at least ten
minutes, with fights, buildings, research and abilities on both sides. Both close the game, both logs.

**Part 3: together against the computer (20 min).** You two in one team, two computer players with Tau and Eldar in the other. Ten minutes at least.

**If there is time:** at the end of part 3 both take "return to lobby" instead of closing the game and start again (pick the factions anew if
the lobby shows others). The versions are compared anew in that lobby, so the start has to work. The popup "Restart the game first" comes there and is harmless, because both have played the same.

If the match ends with a connection or async error, note the minute. If a message "The match was ended" comes, it names the part of ours that failed.

## After

1. Your recordings, the last log and your normal install, game closed. It checks file by file (place and size) that everything is as before:

   ```
   ssh 9900x 'bash -s' -- restore < tools/online_evening.sh
   ```

   It can be given again at any time and deletes nothing but the test version. What came in during the evening (another plugin, changed settings) is kept in
   `~/dow4-evening/new-<time>`.

2. The other player sends his folder "DoW4 logs" as a zip: the logs and his folder `online`. The end of his page says how he gets rid of the test
   version; it records every online match as long as it is there.
3. `tools/online_compare.py <your recording zip> <his zip> --names Me,<name>` says SAME or DIFFERENT, with the first tick and the system.

Recordings hold the orders, checksums, the game's own replay (player names may be in there) and our log. Do not publish them.

**If it was different:** the cause is looked for in the recordings, repaired, and there is a second evening. If that fails too, packs are switched off
online in the next release that is ordered, with a setting to switch them on. **If it was the same:** the line "nobody has tested this" goes, online
play stays experimental, and `Check` can become `block` for everyone.
