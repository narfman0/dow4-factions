#!/usr/bin/env python3
"""What a player still reads in English, or about the donor, in another language: out of the texts a test run has written.

    tools/lang_left.py <run dir>... [--list]        the runs of tools/lang_test.sh (factions/texts_<code>.tsv, in "battle" also texts_en.tsv)

Each text the plugin gave out in the game is held against what the pack's files say (tools/lang_check.py) and against the game's own dump of that language:
    English   the English text, though there are words in it and the game's own text in that language is another one
    donor     the donor's text of that language, though the pack's English differs from the donor's English
    other     not the translation that stands in the pack's file (a file changed since the run, or a fault)
The pack of a row is named in it; its repo is looked for in $PACKS and beside this checkout.
"""
import collections
import glob
import os
import re
import sys

import lang_check
import text_check

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows(f):
    for line in open(f, encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) == 3:
            yield c[0], c[1], c[2]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    dump = text_check.default_texts()
    if not dump:
        sys.exit("no text dump of the game beside this checkout (dow4-mods tools/textdump.sh)")
    en = text_check.read_texts(dump)
    repos = {}
    for r in (os.environ.get("PACKS") or "").split() + sorted(glob.glob(os.path.join(ROOT, "..", "dow4-*"))):
        if os.path.isfile(os.path.join(r, "pack", "pack.json")):
            repos.setdefault(text_check.Pack(r).id, r)
    bad = 0
    for run in args:
        for f in sorted(glob.glob(os.path.join(run, "factions", "texts_??-??.tsv"))):
            lang = os.path.basename(f)[6:11]
            game = text_check.read_texts(dump.replace("texts.tsv", f"texts-{lang}.tsv"))
            n, said, packs = collections.Counter(), [], {}
            f_en = os.path.join(run, "factions", "texts_en.tsv")
            english_shown = {k: t for _, k, t in rows(f_en)} if os.path.isfile(f_en) else {}
            for pid, key, text in rows(f):
                if pid not in packs:
                    s = lang_check.Source(os.path.abspath(repos[pid]), en)
                    have = s.read(lang)
                    packs[pid] = (s, have.get("own", {}), {k.lower(): v[1] for k, v in have.get("borrowed", {}).items()}, {k.lower(): (k, v) for k, v in s.pack.names.items()})
                s, own, borrowed, names = packs[pid]
                if not text or text_check.OUT.search(key.lower()):
                    continue
                n["read"] += 1
                if key.startswith("own|"):
                    want = {lang_check.flat(k): lang_check.flat(v) for k, v in own.items()}.get(key[4:])
                    if want != text:
                        n["English" if text == key[4:] else "other"] += 1
                        said.append(f"    own {pid} {key} | {text[:150]}")
                    continue
                donor = key.replace(f"_{pid}_", f"_{s.pack.word}_")
                flat = lang_check.flat
                if key == donor and key in en and english_shown.get(key) == flat(en[key]).replace("\\t", " ") and (key in s.borrowed or key.lower() in names):
                    n["stock"] += 1   # a stock slot of the donor's is in the match: its units keep the game's texts, in English too
                    continue
                want = None
                if key.lower() in names:
                    want = own.get(names[key.lower()][1])
                elif donor.lower() in borrowed:
                    want = borrowed[donor.lower()]
                english = s.borrowed.get(donor) or (names[key.lower()][1] if key.lower() in names else None) or en.get(donor)
                theirs = game.get(donor)
                what = None
                if english and flat(english).replace("\\t", " ") == text and len(re.findall("[a-z]{3,}", english)) > 1 and theirs and flat(theirs) != text and (want is None or flat(want) != text):
                    what = "English"
                elif donor in s.borrowed and theirs and flat(theirs) == text and (want is None or flat(want) != text):
                    what = "donor"
                elif want and flat(want).replace("\\t", " ") != text:
                    what = "other"
                if what == "other" and text == flat(own.get(english_shown.get(key)) or "").replace("\\t", " "):
                    what = None   # a name by prefix goes before a borrowed text, in every language
                if what:
                    n[what] += 1
                    said.append(f"    {what} {pid} {key} | {text[:150]}")
            bad += n["English"] + n["donor"]
            print(f"{os.path.basename(run)} {lang}: {n['read']} texts of {', '.join(packs)}; English {n['English']}, donor {n['donor']}, other {n['other']} (left out: {n['stock']} of a stock slot)")
            if "--list" in sys.argv:
                print("\n".join(said))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
