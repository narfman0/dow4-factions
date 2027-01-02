#!/usr/bin/env python3
"""How much room a line of text has in the unit panel before it runs behind the unit's picture (docs/languages.md, "The unit panel").

    tools/panel_lines.py <pack repo>... [--lang de-DE,ru-RU] [--all]       the lines that are too long: how far, in which unit; --all: every unit's longest line
    tools/panel_lines.py <pack repo>... --picks                            per pack and language the unit whose line comes nearest to its picture (for a test in the game)

The panel writes a unit's name, its role and its lines at the left and draws the picture over them, 158 pixels wide from x = 1724 on (of 1920; measured in
pictures of the game, the same to a pixel with all three donors' panels). Text as wide as the panel is broken, text behind the picture is not. So the room of a line ends where
the picture (out/cards/cut/<model>.png) has its first pixel at that height: 140 pixels with a tank, 250 with a slim soldier. tools/lang_check.py warns of lines that need more.
Buildings have no picture there. Widths of letters: tools/panel_font.json, thousandths of the letter size, read off the fonts the game uses.
"""
import functools
import json
import os
import re
import subprocess
import sys
import unicodedata

try:
    from PIL import Image
except ImportError:      # then nothing is measured, which lang_check.py says
    Image = None
import text_check

HERE = os.path.dirname(os.path.abspath(__file__))
LEFT, PICTURE, SIZE, BOX = 1581.5, 1724, 158, 262      # where a line begins (after its bullet), where the picture does, how wide that is, where a line is broken
HEAD = {"name": (1570, 8, 14, 1.37), "role": (1596, 37, 12, 1.0)}      # the two lines above: where they begin, top and height of their letters, size against the other lines
NAME = {"ja": 1.284, "zh": 1.284, "ko": 1.077}         # East Asian names
SMALLEST = 0.55                                        # a name too long for its room is drawn smaller, down to this (plugin/PanelName.cs)
TOUCHED = 1.5                                          # columns of a letter the picture may cover
# top of the first line from the picture's top, its height, distance to the next, pixels per em (the game's letters, those it takes from another font, East Asian ones)
LATIN, CYRILLIC, ASIAN, KOREAN = (53, 14, 16.4, 14.74), (55, 13, 16.8, 14.74), (55, 13, 20.2, 14.1), (57, 16, 24, 14.74)
OTHER, HANGUL = 14.7, 16.75


@functools.lru_cache(None)
def font():
    return json.load(open(os.path.join(HERE, "panel_font.json"), encoding="utf-8"))


def rows(lang):
    return {"ru-RU": CYRILLIC, "ko-KR": KOREAN}.get(lang, ASIAN if lang[:2] in ("ja", "zh") else LATIN)


def width(text, lang="de-DE", row=0):
    """pixels of a line on a screen of 1920x1080; row: "name" (as small as it may get) and "role" for the two above"""
    f, size, w = font(), rows(lang)[3], 0
    for c in unicodedata.normalize("NFC", text):
        if "\uac00" <= c <= "\ud7a3":
            w += .92 * HANGUL
        elif unicodedata.east_asian_width(c) in "WF":
            w += size
        elif lang == "ko-KR" and c == " ":
            w += .224 * HANGUL
        elif row == "name" and c in f["title"] and lang != "ru-RU":
            w += f["title"][c] * size / 1000
        elif c in f["text"] and not (lang == "ru-RU" and c in f["other"]):
            w += f["text"][c] * size / 1000
        else:
            w += f["other"].get(c, 600) * OTHER / 1000
    return w * NAME.get(lang[:2], HEAD["name"][3]) * SMALLEST if row == "name" else w


def lines(text):
    return [re.sub("^•\\s*", "", re.sub("<[^>]*>", "", x)).strip() for x in text.split("\n")]


def breaks(line, lang):
    """a line as the panel breaks it at its right edge"""
    out, now = [], ""
    for w in re.findall(r"\S+\s*", line) if lang[:2] not in ("ja", "zh") else list(line):
        if now and width((now + w).rstrip(), lang) > BOX:
            out.append(now.rstrip())
            now = ""
        now += w
    return out + [now.rstrip()]


@functools.lru_cache(None)
def room(picture, row, lang, left=LEFT):
    """pixels from the start of a line to where the picture begins to cover it, in the panel's n-th row (0 = the first under the role). What a sword's point
    or a few hairs cover does not count, nor the edge of the last letter."""
    if row in HEAD:
        left, y, high, _ = HEAD[row]
    else:
        top, high, step, _ = rows(lang)
        y = int(top + row * step)
    a, covered = shape(picture), 0
    for x in range(SIZE):
        covered += sum(a[x, j] > 110 for j in range(min(SIZE - 1, y), min(SIZE, y + high))) / high
        if covered > TOUCHED:
            return PICTURE - left + x - TOUCHED
    return PICTURE - left + SIZE


@functools.lru_cache(None)
def shape(picture):
    return Image.open(picture).convert("RGBA").getchannel("A").resize((SIZE, SIZE), Image.LANCZOS).load()


def art(repo):
    """the folder with the pictures: in the repo's out/, or in that of the main checkout when this is a worktree"""
    where = [repo]
    try:
        where.append(os.path.dirname(subprocess.run(["git", "-C", repo, "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()))
    except (OSError, subprocess.CalledProcessError):
        pass
    for r in where:
        for d in ("out/cards/cut", "out/override/cards/cut"):      # the second: the Tyranids, whose pictures are made at the player's
            if os.path.isdir(os.path.join(r, d)):
                return os.path.join(r, d)
    return None


class Units:
    """The units of a pack with a text of their own in the panel: [(id, donor's id, picture or None)]. The rules are those of Hive.FixUp and Mapping.ModelForText."""

    def __init__(self, repo, texts):
        load = lambda f: text_check.jsonc(os.path.join(repo, "pack", f)) if os.path.isfile(os.path.join(repo, "pack", f)) else {}
        self.pack, self.texts, units, mapping, pk = text_check.Pack(repo), texts, load("units.json"), load("mapping.json"), load("pack.json")
        w, me, self.art = self.pack.word, self.pack.id, art(repo)
        self.words = sorted(((k.lower(), v) for k, v in mapping.get("cards", {}).items()), key=lambda x: -len(x[0]))
        self.words += [(re.sub(f"^{w}_", "", k), v) for k, v in sorted(((k.rstrip("*"), v) for k, v in mapping.get("units", {}).items() if k.endswith("*")), key=lambda x: -len(x[0]))
                       if len(re.sub(f"^{w}_", "", k)) >= 4]
        own = {u["donor"]: u for u in units.get("units", [])}
        heroes = {h["donor"]: h for h in pk.get("heroes", []) if h.get("donor")}
        gone = set(units.get("dropUnits", []))
        donors = sorted({k[:-12] for k in texts if re.match(f"unit_{w}_.*_description$", k)} | set(own) | set(heroes))
        self.all, seen = [], set()
        for d in donors:
            if d in gone or text_check.OUT.search(d.lower() + "_") or "targetdummy" in d:
                continue
            u, h = own.get(d, {}), heroes.get(d, {})
            self.add(u.get("id") or h.get("id") or d.replace(f"_{w}_", f"_{me}_"), d, u.get("card") or h.get("card"), seen)
        for i, u in units.get("extra", {}).items():
            self.add(i, u["donor"], None if u.get("cardFrom") else u.get("card"), seen, not u.get("cardFrom"))

    def add(self, uid, donor, card, seen, guess=True):
        if uid in seen:
            return
        seen.add(uid)
        if not card and guess:
            low = donor.lower()
            card = next((m for k, m in self.words if k in low), None)
        f = card and self.art and os.path.join(self.art, card + ".png")
        self.all.append((uid, donor, f if f and os.path.isfile(f) else None))

    def text(self, uid, donor, what, have, game):
        """(English, in the language, the donor's key it is borrowed from or None) of "description", "role" or "name\""""
        key, names = f"{uid}_{what}", self.pack.names
        english = names.get(key) or (what == "name" and next((v for k, v in self.pack.prefixes if key.lower().startswith(k.lower())), None))
        if english:
            return english, have.get("own", {}).get(english, english), None
        k = f"{donor}_{what}"
        if not self.texts.get(k):
            return None
        mine, was = have.get("borrowed", {}).get(k), self.texts[k]
        english = text_check.reword(self.pack.words, was)
        # without a translation: English where the pack has other words in it than the game (Lang.Borrowed)
        return english, mine[1] if mine else english if english != was else game.get(k, was), k


def game_texts(lang):
    """the game's own texts in that language, or nothing"""
    dump = text_check.default_texts()
    f = dump and dump.replace("texts.tsv", f"texts-{lang}.tsv")
    return text_check.read_texts(f) if f and os.path.isfile(f) else {}


def measure(units, lang, have, game, heads=False):
    """every line of every unit: [(pixels over, unit, row, English line, line, donor's key or None, room)]; over > 0 = behind the picture. heads: its name and role instead"""
    found = []
    for uid, donor, picture in units.all:
        for what in ("name", "role") if heads and picture else ():
            t = units.text(uid, donor, what, have, game)
            if t:
                r = room(picture, what, lang)
                found.append((width(t[1], lang, what) - r - TOUCHED, uid, what, t[0], t[1], t[2], r))
        if heads:
            continue
        t = picture and units.text(uid, donor, "description", have, game)
        if not t:
            continue
        english, row = lines(t[0]), 0
        for n, line in enumerate(lines(t[1])):
            for part in breaks(line, lang):
                r = room(picture, row, lang)
                found.append((width(part, lang) - r - TOUCHED, uid, row, english[n] if n < len(english) else "", line, t[2], r))
                row += 1
    return found


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not re.fullmatch(r"(\w\w-\w\w,?)+", a)]
    langs = next((a.split(",") for a in sys.argv[1:] if re.fullmatch(r"(\w\w-\w\w,?)+", a)), None)
    if not args:
        sys.exit(__doc__)
    import lang_check
    dump = text_check.default_texts()
    texts = text_check.read_texts(dump) if dump else {}
    packs = [(r, Units(os.path.abspath(r), texts)) for r in args]
    for lang in langs or [lang_check.ENGLISH] + lang_check.LANGS:
        game, n = game_texts(lang), 0
        for repo, u in packs:
            f = os.path.join(repo, "pack", "lang", lang + ".json")
            got = measure(u, lang, text_check.jsonc(f) if os.path.isfile(f) else {}, game)
            bad = sorted((x for x in got if x[0] > 0), reverse=True)
            n += len(bad)
            if "--picks" in sys.argv:
                if got:
                    x = max(got)
                    print(f"{lang}\t{u.pack.id}\t{x[1]}\t{x[0]:+.0f}\t{x[4]}")
                continue
            for x in bad if "--all" not in sys.argv else sorted(got, reverse=True):
                print(f"{lang} {u.pack.id} {x[0]:+4.0f} of {x[6]:.0f}  {x[1]} row {x[2] + 1}: {x[4]!r} ({x[3]}){' [game]' if x[5] and x[5] not in (text_check.jsonc(f).get('borrowed', {}) if os.path.isfile(f) else {}) else ''}")
        print(f"{lang}: {n} lines behind a picture")


if __name__ == "__main__":
    main()
