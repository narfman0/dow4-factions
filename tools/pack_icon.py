#!/usr/bin/env python3
"""Make a pack's lobby faction icon from one of the unit pictures YOU built (tools/pack_cards.sh).

    pack_icon.py <pack repo> [card] [--rim r,g,b] [--force]

Writes <repo>/out/cards/faction.png: the picture out/cards/<card>.png cut to a round badge with a coloured rim.
<card> defaults to the first commander's "card" in pack/pack.json. An existing faction.png is left alone unless
--force, so a picture you supplied yourself is never replaced. Without a faction.png the plugin shows the donor
faction's icon in the lobby. The result stays under out/ (git-ignored); it is never part of a repository or release.
Needs Pillow.
"""
import argparse
import json
import os
import re
import sys

from PIL import Image, ImageDraw

S = 256


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("card", nargs="?")
    ap.add_argument("--rim", default="170,150,90")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    dst = os.path.join(repo, "out", "cards", "faction.png")
    if os.path.exists(dst) and not a.force:
        print(f"{dst} exists: kept (--force replaces it)")
        return
    card = a.card
    if not card:
        pack = json.loads(re.sub(r"^\s*//.*$", "", open(os.path.join(repo, "pack", "pack.json")).read(), flags=re.M))
        card = next((h.get("card") for h in pack.get("heroes", []) if h.get("card")), None)
        if not card:
            sys.exit("no commander with a \"card\" in pack.json: name a card")
    src = os.path.join(repo, "out", "cards", card + ".png")
    if not os.path.exists(src):
        sys.exit(f"no {src}: build the unit pictures first (tools/pack_cards.sh) or name another card")
    rim = tuple(int(x) for x in a.rim.split(",")) + (255,)
    im = Image.open(src).convert("RGBA").resize((S, S), Image.LANCZOS)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((8, 8, S - 8, S - 8), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    ImageDraw.Draw(out).ellipse((6, 6, S - 6, S - 6), outline=rim, width=10)
    out.save(dst)
    print(f"{dst} from {card}.png")


if __name__ == "__main__":
    main()
