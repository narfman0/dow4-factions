#!/usr/bin/env bash
# playtest.sh: the newest plugin and packs as a play version for the owner's own game, before any release. Prepares it on his machine beside the
# game (~/.local/share/dow4-playtest/next) and changes nothing in the game; ~/.local/share/dow4-playtest/install.sh there puts it in, undo.sh takes it out again.
#
#   tools/playtest.sh [pack repo or worktree ...]      default: the main checkouts' packs as they are on origin/main
#   PLUGIN=<checkout> tools/playtest.sh ...            the plugin built there instead of this checkout's
#   INSTALL=1 tools/playtest.sh ...                    install it right away (only with the owner's word; refuses while the game runs)
#
# A worktree given by name replaces the pack with the same id. The plugin has to be built first (tools/build.sh).
# What he has and we do not send (settings, local stand-in models under models/override and cards/override) stays.
set -euo pipefail
ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd); HOST=${DOW4_HOST:-$(cat ~/.config/dow4/game-host)}; SSH="ssh -o BatchMode=yes -o ConnectTimeout=5 $HOST"
PB=${PLUGIN:-$ROOT}
S=$(mktemp -d "${TMPDIR:-/tmp}/playtest.XXXX"); trap 'rm -rf "$S"' EXIT
id_of() { /usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',sys.stdin.read(),flags=re.M))['id'])"; }
[ -f "$PB/build/DoW4Factions/DoW4Factions.dll" ] || { echo "build the plugin first (tools/build.sh)"; exit 2; }
declare -A FROM
for d in "$ROOT"/../dow4-*/pack/pack.json; do r=$(cd "$(dirname "$d")/.." && pwd); [ -d "$r/.git" ] && FROM[$(id_of < "$d")]=$r; done
for r in "$@"; do r=$(cd "$r" && pwd); FROM[$(id_of < "$r/pack/pack.json")]=$r; done
mkdir -p "$S/packs"; note=$S/VERSION.txt
echo "play version of $(date '+%F %H:%M'), plugin $(git -C "$PB" describe --always --dirty) sha256 $(sha256sum "$PB/build/DoW4Factions/DoW4Factions.dll" | cut -c1-16)" > "$note"
for id in $(printf '%s\n' "${!FROM[@]}" | sort); do
  r=${FROM[$id]}; p=$S/packs/$id; mkdir -p "$p"
  if [ -d "$r/.git" ]; then git -C "$r" archive origin/main pack | tar -x -C "$p" --strip-components=1; v="$(git -C "$r" rev-parse --short origin/main) main"
  else cp -r "$r/pack/." "$p/"; v="$(git -C "$r" rev-parse --short HEAD) $(git -C "$r" branch --show-current), not on main"; fi
  for k in models cards audio; do [ ! -d "$r/out/$k" ] || ln -s "$(readlink -f "$r/out/$k")" "$p/$k"; done
  [ ! -d "$r/out/hud/$id" ] || ln -s "$(readlink -f "$r/out/hud/$id")" "$p/hud"
  echo "$id $v" >> "$note"
done
cat > "$S/install.sh" <<'EOF'
#!/usr/bin/env bash
# puts ~/.local/share/dow4-playtest/next into the game; the old state goes to ~/.local/share/dow4-playtest/before-<time>
set -euo pipefail
D=~/.local/share/dow4-playtest; P=~/.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4/BepInEx/plugins; T=$(date +%m%d-%H%M%S)
[ -f "$D/next/VERSION.txt" ] || { echo "nothing prepared"; exit 2; }
if ps -eo args | grep -qE '^[A-Z]:.*[D]awnOfWar4\.exe'; then echo "the game runs: close it first"; exit 3; fi
mkdir -p "$D/before-$T"; mv "$P/DoW4Factions" "$D/before-$T/"; mv "$D/next" "$P/DoW4Factions"
cat "$P/DoW4Factions/VERSION.txt"; echo "installed. Back to the old state: bash ~/.local/share/dow4-playtest/undo.sh"
ls -d "$D"/before-* | sort | head -n -3 | xargs -r rm -rf      # the last three are kept
EOF
cat > "$S/undo.sh" <<'EOF'
#!/usr/bin/env bash
# back to the state before the last install.sh
set -euo pipefail
D=~/.local/share/dow4-playtest; P=~/.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4/BepInEx/plugins; B=$(ls -d "$D"/before-* | sort | tail -1)
if ps -eo args | grep -qE '^[A-Z]:.*[D]awnOfWar4\.exe'; then echo "the game runs: close it first"; exit 3; fi
rm -rf "$D/next"; mv "$P/DoW4Factions" "$D/next"; mv "$B/DoW4Factions" "$P/"; rmdir "$B"; echo "back to the state of $(basename "$B")"
EOF
G=.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4/BepInEx/plugins/DoW4Factions
$SSH "set -e; mkdir -p .local/share/dow4-playtest; rm -rf .local/share/dow4-playtest/next; cp -a --reflink=auto '$G' .local/share/dow4-playtest/next; rm -rf .local/share/dow4-playtest/next/debug"
rsync -aL --delete --exclude=override/ "$S/packs/" "$HOST:.local/share/dow4-playtest/next/packs/"
rsync -a "$PB/build/DoW4Factions/DoW4Factions.dll" "$PB/build/DoW4Factions/NVorbis.dll" "$note" "$HOST:.local/share/dow4-playtest/next/"
rsync -a --chmod=755 "$S/install.sh" "$S/undo.sh" "$HOST:.local/share/dow4-playtest/"
cat "$note"; echo "prepared on $HOST: ~/.local/share/dow4-playtest/next"
[ "${INSTALL:-0}" != 1 ] || $SSH "bash .local/share/dow4-playtest/install.sh"
