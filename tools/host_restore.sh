#!/usr/bin/env bash
# Puts the game on the game host back the way the player has it after a test run that was cut off (the host went
# away, the run was killed): no DoW4Factions test plugin and config, BepInEx preloading on, no pending AutoPlay
# request (a pending one would drive the game by itself at the next start), a Tyranid plugin that was set aside
# moved back. A finished tools/testrun.sh, showcase.sh or matchrun.sh does all this itself; this is for when it
# could not. It never stops a running game: it waits for it to end.
#   tools/host_restore.sh            try now
#   WAIT=1440 tools/host_restore.sh  wait up to that many minutes for the host to answer first
# DOW4_HOST (default 9900x).
H=${DOW4_HOST:-9900x}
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
ssh -o BatchMode=yes $H "cd ~/$G && rm -rf plugins/DoW4Factions config/narfman0.dow4.factions.cfg autoplay/request.json; sed -i -E 's/^(PreloadIL2CPPInteropAssemblies = )[a-z]+/\1true/' config/BepInEx.cfg; if [ -d DoW4Tyranids.aside ] && [ ! -d plugins/DoW4Tyranids ]; then mv DoW4Tyranids.aside plugins/DoW4Tyranids; fi; echo plugins: \$(ls plugins | tr '\n' ' '); grep -m1 '^PreloadIL2CPPInteropAssemblies' config/BepInEx.cfg; ls -d *.aside 2>/dev/null; ls ~/.config/dow4-test/next 2>/dev/null"
echo "cleaned"
