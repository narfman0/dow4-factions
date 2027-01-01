#!/usr/bin/env bash
# Puts the game on the game host back the way the player has it after a test run that was cut off (the host went
# away, the run was killed): no DoW4Factions test plugin and config, BepInEx preloading on, no pending AutoPlay
# request (a pending one would drive the game by itself at the next start). A finished tools/testrun.sh, showcase.sh or matchrun.sh does all this itself; this is for when it
# could not. The player's own factions stay: folders of release zips (DoW4Eldar, DoW4Tau ...), and DoW4Factions when it bears his VERSION.txt or lies beside
# such folders (testrun.sh installs nothing then). It never stops a running game: it waits for it to end.
#   tools/host_restore.sh            try now
#   WAIT=1440 tools/host_restore.sh  wait up to that many minutes for the host to answer first
# DOW4_HOST (default mars).
H=${DOW4_HOST:-mars}
G=.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4/BepInEx
for i in $(seq 1 ${WAIT:-0}); do
  if timeout 10 ssh -o BatchMode=yes -o ConnectTimeout=6 $H true 2>/dev/null; then break; fi
  sleep 60
done
timeout 10 ssh -o BatchMode=yes -o ConnectTimeout=6 $H true 2>/dev/null || { echo "$H does not answer: nothing cleaned"; exit 1; }
echo "$H answers at $(date '+%F %T'); up since: $(ssh -o BatchMode=yes $H 'uptime -s')"
for i in $(seq 1 120); do
  ssh -o BatchMode=yes $H "ps -eo args | grep -qE '[D]awnOfWar4\.exe'" || break
  [ "$i" = 1 ] && echo "the game is running there: waiting for it to end before touching anything"
  sleep 30
done
if ssh -o BatchMode=yes $H "ps -eo args | grep -qE '[D]awnOfWar4\.exe'"; then echo "the game still runs after an hour: nothing cleaned"; exit 2; fi
ssh -o BatchMode=yes $H "cd ~/$G && rm -f autoplay/request.json; if [ -e plugins/DoW4Factions/VERSION.txt ] || ls plugins/*/DoW4Factions.dll 2>/dev/null | grep -qv '^plugins/DoW4Factions/'; then echo the factions installed there are his own: left alone; else rm -rf plugins/DoW4Factions config/narfman0.dow4.factions.cfg; fi; sed -i -E 's/^(PreloadIL2CPPInteropAssemblies = )[a-z]+/\1true/' config/BepInEx.cfg; [ -e plugins/DoW4Tyranids/DoW4Tyranids.dll ] && echo the dropped standalone Tyranid plugin is still installed, it clashes with the pack: delete plugins/DoW4Tyranids; echo plugins: \$(ls plugins | tr '\n' ' '); grep -m1 '^PreloadIL2CPPInteropAssemblies' config/BepInEx.cfg; ls -d *.aside 2>/dev/null; ls ~/.config/dow4-test/next 2>/dev/null"
echo "cleaned"
