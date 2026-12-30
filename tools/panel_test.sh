#!/usr/bin/env bash
# The unit panel with more than five places in its WARGEAR row (docs/unit-panel.md): Tyranids on slot 1 with a scripted player, each squad selected
# and photographed, before and after its upgrades, with the wargear menu open and with a commander in it.
#   tools/panel_test.sh <out dir> [key=value...]      env: PICTURE ("1920x1080 medium"), PACKS (the Tyranid pack), TRIAL=1 (a copy of the pack whose
#                                                     Tyranid Warrior Brood has four more abilities: seven places, two of them behind Ctrl keys)
# Read: grep -a "unit panel" <out>/factions/factions.log      Pictures: <out>/factions/{order,select}_*.png, all panels on <out>/panels.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 1 ] || { sed -n '2,7p' "$0"; exit 2; }
OUT=$(realpath -m "$1"); shift
PY=/usr/bin/python3
PACKS=$(realpath "${PACKS:-../dow4-tyranids}")
if [ "${TRIAL:-0}" = 1 ]; then
  rm -rf "$OUT.packs"; mkdir -p "$OUT.packs/dow4-tyranids"; cp -r "$PACKS/pack" "$OUT.packs/dow4-tyranids/"; ln -s "$PACKS/out" "$OUT.packs/dow4-tyranids/out"
  "$PY" - "$OUT.packs/dow4-tyranids/pack/units.json" <<'EOF'
import json, re, sys
d = json.loads(re.sub(r"^\s*//.*$", "", open(sys.argv[1]).read(), flags=re.M))
for i, like in enumerate(("abi_ork_gorkanaut_fire_rate_buff", "abi_spm_infiltrator_restore_model", "abi_ork_gorkanaut_charge", "abi_ork_gorkanaut_fire_rate_buff")):
    d["abilities"][f"abi_tyr_trial{i}"] = {"like": like, "give": ["unit_ork_flashgitz"]}
json.dump(d, open(sys.argv[1], "w"), indent=1)
EOF
  PACKS=$OUT.packs/dow4-tyranids
fi
T=unit_tyr_termagant W=unit_tyr_meganob_kustomshoota_default B=unit_tyr_warrior H=unit_tyr_hormagaunt C=unit_tyr_hivetyrant N=1000 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + ${S:-6})); }
pic() { S=20 o select "$1"; S=6 o shot "$2"; }
o grant 6000 3000 300; o veteran $T
pic $T 1_termagant; pic $W 1_warriors; pic $B 1_brood
o upgrade $T upg_tyr_boy_nob; o upgrade $T upg_tyr_shootaboy_bigshoota; o upgrade $T upg_tyr_shootaboy_moremodels
o upgrade $W upg_tyr_meganob_kombiskorcha; o upgrade $W upg_tyr_meganob_moremodels
S=30 o select $T; o shot 2_termagant_buying; S=400 o select $W
pic $T 3_termagant; pic $W 3_warriors; pic $H 3_hormagaunt; pic $C 3_tyrant; pic $T 3_termagant_again; pic $B 3_brood
S=130 o menu $T; S=130 o menu $W
S=60 o attach $C#1 $T; pic $T 4_termagant_led; S=60 o attach $C#2 $B; pic $B 4_brood_led; S=60 o attach $C#3 $W; pic $W 4_warriors_led
S=60 o attach $C#4 $H; pic $H 5_hormagaunt_led; pic $W 5_warriors_led; pic $T 5_termagant_led; pic $B 5_brood_led
S=20 o select $W; S=${TIPS:-500} o tips warriors PRIMARY_UpgradeSlotsSection
UNITS=$T,$W,$B,$H,$C,$C,$C,$C
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 SLOW="${SLOW:-8-$((N / 16 + 4))}" SECS=${SECS:-$((N / 16 + 15))} MAXREAL=${MAXREAL:-800} SHOT=60 PACKS=$PACKS \
  tools/box_away.sh tyr "$OUT" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" SpawnSlot=1 SpawnAt=20 "SpawnUnits=$UNITS" \
  "UnitPositions=90;-284|103;-284|116;-284|129;-284|142;-284|155;-284|103;-299|116;-299" SelectMoney=true "$@"
"$PY" - "$OUT" <<'EOF'
import glob, os, sys
from PIL import Image, ImageDraw
d = sys.argv[1]
files = sorted(f for f in glob.glob(d + "/factions/order_*.png") + glob.glob(d + "/factions/select_*.png") if os.path.getsize(f))
ims = []
for f in files:
    im = Image.open(f).convert("RGB")
    k = im.height / 1080
    # the panel hangs in the lower right corner and grows with the height of the screen
    ims.append((os.path.basename(f)[:-4], im.crop((im.width - int(370 * k), int(640 * k), im.width, im.height))))
if ims:
    w, h = ims[0][1].size
    n = 5
    page = Image.new("RGB", (n * (w + 8) + 8, -(-len(ims) // n) * (h + 26) + 8), (24, 25, 29))
    for i, (name, im) in enumerate(ims):
        x, y = 8 + i % n * (w + 8), 8 + i // n * (h + 26)
        page.paste(im, (x, y + 18))
        ImageDraw.Draw(page).text((x, y), name, (230, 230, 230))
    page.save(d + "/panels.png")
EOF
