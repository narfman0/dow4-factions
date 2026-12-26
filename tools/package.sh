#!/usr/bin/env bash
# Make the release zip dist/DoW4Factions-<version>.zip. It unpacks into the game folder (next to DawnOfWar4.exe) and
# holds BepInEx/plugins/DoW4Factions/: the plugin, NVorbis.dll and, under packs/<id>/, the data tables of every
# sibling pack repo (../dow4-*/pack/*.json) but the Tyranids, which have a plugin and a download of their own.
# Code and data tables only: models, pictures and audio are never packed.
# NOBUILD=1 packs the DLL already in build/ (a rebuild gives a different file, so a release is packed around the
# DLL that was tested); DLL=<path> packs that exact file. PACKS="repo repo" overrides the pack list.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
VERSION=$(sed -n 's:.*<Version>\(.*\)</Version>.*:\1:p' "$ROOT/plugin/DoW4Factions.csproj")
if ! grep -q "Version = \"$VERSION\"" "$ROOT/plugin/Plugin.cs"; then
  echo "DoW4Factions.csproj says $VERSION but Plugin.Version in Plugin.cs does not: bump both." >&2
  exit 1
fi
if [ "${NOBUILD:-0}" != 1 ] && [ -z "${DLL:-}" ]; then "$ROOT/tools/build.sh"; fi
DLL=${DLL:-$ROOT/build/DoW4Factions/DoW4Factions.dll}
PACKS=${PACKS:-$(for d in "$ROOT"/../dow4-*/pack/pack.json; do
  r=$(dirname "$(dirname "$d")")
  case "$r" in */dow4-tyranids) continue ;; esac   # its own plugin and download; both at once make the same identifiers
  if [ -d "$r/.git" ]; then printf '%s ' "$r"; fi   # not a git worktree of a pack
done)}
STAGE=$(mktemp -d)
T="$STAGE/BepInEx/plugins/DoW4Factions"
mkdir -p "$T/packs" "$ROOT/dist"
cp "$DLL" "$T/DoW4Factions.dll"; cp "$ROOT/build/DoW4Factions/NVorbis.dll" "$T/"
cp "$ROOT/README.md" "$ROOT/LICENSE" "$ROOT/CREDITS.md" "$T/"
for repo in $PACKS; do
  id=$(python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M))['id'])" "$repo/pack/pack.json")
  mkdir -p "$T/packs/$id"
  cp "$repo"/pack/*.json "$T/packs/$id/"
done
# nothing but code, text and JSON may leave this machine in a release
BAD=$(cd "$STAGE" && find . -type f ! -name '*.dll' ! -name '*.json' ! -name '*.md' ! -name 'LICENSE' | head -5)
if [ -n "$BAD" ]; then echo "refusing to pack non-code files:" >&2; echo "$BAD" >&2; rm -rf "$STAGE"; exit 1; fi
OUT="$ROOT/dist/DoW4Factions-$VERSION.zip"
rm -f "$OUT"
(cd "$STAGE" && zip -qr -9 "$OUT" BepInEx)
rm -rf "$STAGE"
echo "$OUT: $(du -h "$OUT" | cut -f1), $(unzip -l "$OUT" | tail -1 | awk '{print $2}') files"
echo "DLL sha256 $(sha256sum "$DLL" | cut -c1-16)"
