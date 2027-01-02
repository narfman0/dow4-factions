#!/usr/bin/env python3
"""The packs' texts in the game's other languages: checks them, hands out what is missing, puts translations in.

    tools/lang_check.py <pack repo | plugin>... [--lang de-DE,ru-RU] [--list]       check (package_pack.py runs this for the packs it packs)
    tools/lang_check.py <pack repo | plugin>... --lang de-DE --todo todo.tsv        every line and phrase without a translation, each once
    tools/lang_check.py <pack repo | plugin>... --lang de-DE --put done.tsv [--of todo.tsv]   puts "<number or code><tab><translation>" in; what is no longer used goes
    tools/lang_check.py <pack repo | plugin>... --lang de-DE --all all.tsv          the same with what is translated, to read it through
    tools/lang_check.py --terms de-DE terms.tsv                                     the game's own words: names, roles, short phrases, English -> that language

Files: pack/lang/<code>.json, and plugin/lang/<code>.json ("plugin" in place of a repo) for the plugin's own messages. Codes are the game's.

    "own"       {English: translation}: names, descriptions, commanders, resource, colour schemes, names in the Army Painter. The English text is the key: when it
                changes, the old translation is not shown any more and is reported as missing.
    "borrowed"  {donor's text key: [code, translation]}: a text of the game's whose words the pack exchanges (names.json "words"). The code is made from the
                English that comes out of the exchange: another code = the English has changed since, "stale". Needs the text dump of the game (dow4-mods
                tools/textdump.sh); without it these are not looked at, which is said. A unit's lines that the pack takes unchanged may stand here too: where the
                game's own translation runs behind the unit's picture (tools/panel_lines.py), --put writes them with our shorter lines.

Errors (exit code 1, nothing is packed): a file that is no JSON, a translation whose numbers, {...}, $...$, <...> or line breaks are not those of the English.
Warnings: missing, stale and unused texts, one English text with two translations, a term of the glossary (tools/lang/<code>.json) that is not used, a name longer
than the game's own ones, a sentence left in English, a line of the unit panel that runs behind the unit's picture (needs the pictures, out/cards).
Of the English (en-GB) only that last thing is looked at.

Glossary: {"terms": {English term: translation, or [translation, other words that are right too]}}. One per language, for all packs; inflected words are
recognised. --glossary adds the names that come up inside other texts, with the translation they have by themselves.
"""
import collections
import functools
import glob
import hashlib
import json
import os
import re
import sys
import unicodedata

import panel_lines
import text_check

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENGLISH = "en-GB"      # the texts themselves: of these only the unit panel's lines are looked at
LANGS = ["de-DE", "es-ES", "fr-FR", "it-IT", "ja-JP", "ko-KR", "pl-PL", "pt-BR", "ru-RU", "tr-TR", "zh-CN", "zh-TW"]
ASIAN = {"ja-JP", "ko-KR", "zh-CN", "zh-TW"}
# A name may be as wide as the widest the game itself has in that place and language (East Asian letters count double): unit or building, other names, role.
WIDEST = {"pack": 22, "thing": 42, "name": 52, "role": 33}


def code(english):
    return hashlib.sha1(english.encode("utf-8")).hexdigest()[:8]


def title(model):
    """Painter.Title: a model's name in the Army Painter when mapping.json gives none"""
    words = [w for w in re.sub("^bld_", "", model, flags=re.I).split("_") if w]
    return " ".join("Headquarters" if w == "hq" else w[0].upper() + w[1:] for w in words)


class Source:
    """The English texts of one pack, or of the plugin. own: {English: [where it is used]}; borrowed: {donor key: English}"""

    def __init__(self, repo, texts=None):
        self.own, self.borrowed, self.texts = collections.OrderedDict(), collections.OrderedDict(), texts
        self.same, self.units = {}, None      # {donor key: English} of the units' lines the pack takes as they are
        if repo == "plugin":
            self.id, self.name, self.dir = "plugin", "the plugin", os.path.join(ROOT, "plugin", "lang")
            for f in sorted(glob.glob(os.path.join(ROOT, "plugin", "*.cs"))):
                for english in literals(open(f, encoding="utf-8").read()):
                    self.add(english, "message " + os.path.basename(f))
            return
        self.pack = p = text_check.Pack(repo)
        raw = {f: text_check.jsonc(os.path.join(repo, "pack", f)) for f in ("pack.json", "names.json", "schemes.json", "mapping.json") if os.path.isfile(os.path.join(repo, "pack", f))}
        self.id, self.name, self.dir = p.id, raw["pack.json"]["name"], os.path.join(repo, "pack", "lang")
        self.add(self.name, "pack name")
        for h in raw["pack.json"].get("heroes", []):
            self.add(h.get("name"), h["id"] + "_name")
            self.add(h.get("blurb"), h["id"] + " lobby tooltip")
        self.add(p.res, "resource name")
        self.add(p.blurb, "resource description")
        for k, v in p.names.items():
            self.add(v, k)
        for k, v in p.prefixes:
            self.add(v, k + "_name")
        for s in raw.get("schemes.json", []):
            self.add(s.get("name"), "colour scheme_name")
        for k, v in raw["mapping.json"].get("models", {}).items():
            self.add((v.get("title") if isinstance(v, dict) else None) or title(k), "model in the painter_name")
        for k, v in (texts or {}).items():
            if not v or text_check.OUT.search(k.lower()):
                continue
            for got in (p.shown(k, v), p.shown(k, v, twin=False)):
                if got and got[1] == "words" and got[0] != v:
                    self.borrowed[k] = got[0]
            if k not in self.borrowed and re.match(f"unit_{p.word}_.*_(description|role)$", k) and p.shown(k, v)[1] == "words":
                self.same[k] = v
        self.units = panel_lines.Units(repo, texts) if texts else None

    def add(self, english, where):
        if english and re.search("[A-Za-z]", english):
            self.own.setdefault(english, []).append(where)

    def read(self, lang):
        f = os.path.join(self.dir, lang + ".json")
        return text_check.jsonc(f) if os.path.isfile(f) else {}

    def write(self, lang, own, borrowed):
        os.makedirs(self.dir, exist_ok=True)
        d = {"_comment": "Translation into %s, made by machine; corrections are welcome. See docs/pack-authoring.md of dow4-factions, \"Other languages\"." % lang,
             "own": {e: own[e] for e in self.own if e in own}}
        if self.id != "plugin":
            d["borrowed"] = {k: borrowed[k] for k in sorted(borrowed)}
        with open(os.path.join(self.dir, lang + ".json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")


def literals(cs):
    """the first argument of Say.T(...) and Say.Word(...), and the texts that Lang.Own and Names.Compose take from the code"""
    lit = r'"(?:[^"\\]|\\.)*"(?:\s*\+\s*"(?:[^"\\]|\\.)*")*'
    at = [r"Say\.(?:T|Word)\(\s*(%s)" % lit, r'\? Say\.T\((%s)' % lit, r'Names\.Compose\([^";]*?(%s)' % lit, r'Names\.Compose\([^";]*?%s, [^";]*?(%s)' % (lit, lit),
          r'Key\("\w+", (%s)' % lit, r'Key\("\w+", %s, [^"]*?(%s)' % (lit, lit), r'const string NoRoom = (%s)' % lit, r'Names\.TryAdd\((?:[^()]|\([^()]*\))*, (%s)\);' % lit]
    found = []
    for m in sorted((m for a in at for m in re.finditer(a, cs)), key=lambda m: m.start(1)):
        s = "".join(json.loads(x) for x in re.findall(r'"(?:[^"\\]|\\.)*"', m.group(1)))
        if s not in found:
            found.append(s)
    return found


def marks(s):
    """what a translation has to have exactly like the English: (placeholders and tags, numbers, line breaks)"""
    body = re.sub(r"\{[^}]*\}|\$\w+\$|<[^>]*>", " ", s)
    return (collections.Counter(re.findall(r"\{[^}]*\}|\$\w+\$|<[^>]*>", s)),
            collections.Counter(re.findall(r"\d+", unicodedata.normalize("NFKC", body))), s.count("\n"))


def wrong(english, text):
    """why a translation must not be used, or None"""
    if not text.strip():
        return "empty"
    a, b = marks(english), marks(text)
    for what, x, y in zip(("placeholders or tags", "numbers", "line breaks"), a, b):
        if x != y:
            return f"{what}: {show(x)} in English, {show(y)} here"
    for tag in {t for t in re.findall(r"<(\w+)", english)}:  # every one opened is closed again, in that order
        if [t for t in re.findall(rf"</?{tag}\b", text)] != [t for t in re.findall(rf"</?{tag}\b", english)]:
            return f"<{tag}> opened and closed in another order"
    return None


def show(x):
    return x if isinstance(x, int) else " ".join(sorted(x.elements())) or "none"


def wide(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 0 if unicodedata.combining(c) else 1 for c in s)


def kind(where):
    if where == "pack name":   # the closed faction box in the lobby cuts off what is longer
        return "pack"
    if re.match("(unit|bdg)_.*_name$", where):
        return "thing"
    return "name" if where.endswith(("_name", "_title", "resource name")) else "role" if where.endswith("_role") else "text"


def glossary(lang):
    f = os.path.join(HERE, "lang", lang + ".json")
    return {e: [t] if isinstance(t, str) else t for e, t in text_check.jsonc(f).get("terms", {}).items()} if os.path.isfile(f) else {}


def says(term, text):
    """does a text use the term, its words inflected or not? Of each word the first half and a bit counts."""
    low = text.lower()
    if re.search("[\u3040-\u30ff\u4e00-\u9fff]", term):
        return term in text
    return all(w[:max(3, len(w) * 11 // 20 + 1)] in low for w in re.findall(r"\w{3,}", term.lower())) if re.search(r"\w{3,}", term) else term.lower() in low


def make_glossary(sources, lang):
    """tools/lang/<code>.json: names that come up inside other texts, with the translation they have by themselves. What stands there already stays."""
    memory, rows = remember(sources, lang), everything(sources, lang)
    have, inside = glossary(lang), collections.Counter()
    texts = [r["en"] for r in rows]
    for t in {r["en"] for r in rows if kind(r["where"]) in ("pack", "thing", "name") and len(r["en"]) > 3}:
        pat = re.compile(r"(?<!\w)" + re.escape(t) + r"s?(?!\w)")
        inside[t] = sum(1 for e in texts if t in e and e != t and pat.search(e))
    for t, n in inside.most_common():
        if n >= 3 and memory.get(t) and t not in have:
            have[t] = [memory[t]]
    os.makedirs(os.path.join(HERE, "lang"), exist_ok=True)
    with open(os.path.join(HERE, "lang", lang + ".json"), "w", encoding="utf-8") as f:
        f.write(json.dumps({"_comment": "Words every pack uses alike in %s. A list = other spellings that count too. tools/lang_check.py --glossary adds to it, never changes it." % lang,
                            "terms": {k: v[0] if len(v) == 1 else v for k, v in sorted(have.items())}}, ensure_ascii=False, indent=1) + "\n")
    print(f"tools/lang/{lang}.json: {len(have)} terms")


def behind(s, lang, have):
    """the lines, names and roles of a pack's units that run behind the unit's picture, as check() gives them: each once, where it is worst"""
    over = {}
    for heads in (False, True) if s.units and s.units.art and panel_lines.Image else ():
        for px, uid, row, _, line, _, _ in panel_lines.measure(s.units, lang, have, game_texts(lang), heads):
            if px > 0 and px > over.get(line, (0,))[0]:
                over[line] = (px, uid, row if heads else f"line {row + 1}")
    return [(False, s.id, "behind the picture", f"{uid} {row}, {px:.0f} pixels", line) for line, (px, uid, row) in over.items()]


def check(sources, lang, memory=None):
    """-> [(error?, pack, what, where, text)]. memory: {English: {translation: [pack]}}, filled"""
    if lang == ENGLISH:
        return [f for s in sources for f in behind(s, lang, {})]
    found, terms, memory = [], glossary(lang), {} if memory is None else memory
    pats = [(t, re.compile(r"(?<!\w)" + re.escape(t) + r"s?(?!\w)"), vs) for t, vs in sorted(terms.items(), key=lambda x: -len(x[0]))]
    for s in sources:
        try:
            have = s.read(lang)
            own, borrowed = have.get("own", {}), have.get("borrowed", {})
            known = {**s.same, **s.borrowed}
            pairs = [(e, e, own[e], s.own.get(e, ["?"])[0]) for e in own] + [(k, known.get(k), v[1], k) for k, v in borrowed.items() for _ in [v[0]]]
        except (ValueError, AttributeError, IndexError, TypeError, KeyError) as e:
            found.append((True, s.id, "not readable", lang, str(e)))
            continue
        for e, where in s.own.items():
            if e not in own:
                found.append((False, s.id, "missing", where[0], e))
        found += [(False, s.id, "unused", "own", e) for e in own if e not in s.own]
        if s.texts:
            found += [(False, s.id, "missing", k, e) for k, e in s.borrowed.items() if k not in borrowed]
            found += [(False, s.id, "unused", "borrowed", k) for k in borrowed if k not in known]
            found += [(False, s.id, "stale", k, known[k]) for k, v in borrowed.items() if k in known and v[0] != code(known[k])]
        if have:
            found += behind(s, lang, have)
        for _, english, text, where in pairs:
            if english is None or where == "?" or (where in borrowed and borrowed[where][0] != code(english)):
                continue
            bad = wrong(english, text)
            if bad:
                found.append((True, s.id, bad, where, text))
                continue
            k = kind(where)
            if k != "pack":   # a faction's name in the lobby may be shorter than its soldiers' ("Marines del Caos")
                memory.setdefault(english, {}).setdefault(text, []).append(s.id)
            if k != "text" and "\n" not in english and wide(text) > max(WIDEST[k] + 2 * (k == "pack" and lang in ASIAN), wide(english)):
                found.append((False, s.id, "long", where, text))
            plain = re.sub(r"\{[^}]*\}|\$\w+\$|<[^>]*>", " ", english)
            if k == "text" and text == english and len(re.findall("[a-z]{3,}", plain)) > 3:
                found.append((False, s.id, "still English", where, text))
            rest = plain
            for t, pat, forms in pats:  # longest term first; what it covers is not looked at again ("Heavy Bolter" before "Bolter")
                rest, n = pat.subn(" ", rest)
                if n and not any(says(v, text) for v in forms):
                    found.append((False, s.id, f"term \"{t}\" is not \"{terms[t][0]}\"", where, text))
    for english, ways in memory.items():
        if len(ways) > 1:
            found.append((False, "+".join(sorted({i for l in ways.values() for i in l})), "two translations", english, " | ".join(ways)))
    return found


def pieces(english, whole=False):
    """A text taken apart into what is translated by itself: its lines without bullets and tags around them, and "Exarch: Power Blade" as "Exarch:" and
    "Power Blade". -> [literal str or (piece,)] that put together again give the text. So a phrase is translated once, and the same way everywhere."""
    out = []
    for n, line in enumerate([english] if whole else english.split("\n")):
        out += ["\n"] if n else []
        end = []
        while True:
            m = re.match(r"•\s*", line) or (re.match(r"<(\w+)[^>]*>", line))
            if not m or m.end() == len(line):
                break
            if m.re.groups:
                close = f"</{m.group(1)}>"
                if not line.endswith(close) or len(re.findall(rf"<{m.group(1)}\b", line)) != 1:
                    break
                line, end = line[:-len(close)], [close] + end
            out.append(m.group(0))
            line = line[m.end():]
        m = None if whole else re.match(r"((?:[\w'’+-]+ ){0,5}[\w'’+-]+:) (?=[A-Z0-9])", line)
        if m:
            out += [(m.group(1),), " "]
            line = line[m.end():]
        m = None if whole else re.match("(.*[A-Za-z’')]) ((?:I{1,3}|IV|VI{0,3})(?: to (?:I{1,3}|IV|V))?)$", line)   # "Hardened Armour III"
        if m and " to " not in m.group(2):
            out += [(m.group(1),), " " + m.group(2)]
        elif re.search("[A-Za-z]", line):
            out.append((line,))
        elif line:
            out.append(line)
        out += end
    return out


def join(parts, memory, lang):
    """the translation made of pieces' translations, or None when one is missing"""
    s = ""
    for p in parts:
        if isinstance(p, str):
            s += "" if p == " " and lang in ("ja-JP", "zh-CN", "zh-TW") and s.endswith("：") else p
        elif not memory.get(p[0]):
            return None
        else:
            s += memory[p[0]]
    return s


def learn(english, text, whole=False):
    """{piece: translation} out of a translated text, when it is built like the English"""
    e, t = pieces(english, whole), text
    at, got = 0, {}
    for n, p in enumerate(e):
        if isinstance(p, str):
            if p == " " and not t.startswith(" ", at):
                continue
            if not t.startswith(p, at):
                return {}
            at += len(p)
            continue
        if p[0].endswith(":") and n + 1 < len(e) and e[n + 1] == " ":
            m = re.compile("[^:：\n]*[:：]").match(t, at)
            stop = m.end() if m else -1
        else:
            after = next((x for x in e[n + 1:] if isinstance(x, str)), None)
            stop = t.find(after, at) if after else len(t)
        if stop < at:
            return {}
        got[p[0]] = t[at:stop]
        at = stop
    return got if at == len(t) else {}


def remember(sources, lang):
    """{piece: translation} out of the files that are there; also {whole text: translation} where that is not what its pieces would give"""
    ways, whole = collections.defaultdict(collections.Counter), {}
    for s in sources:
        have = s.read(lang)
        rows = [(e, t) for e, t in have.get("own", {}).items()]
        known = {**s.same, **s.borrowed}
        rows += [(known[k], v[1]) for k, v in have.get("borrowed", {}).items() if k in known and v[0] == code(known[k])]
        for e, t in rows:
            whole[e] = (t, s.id == "plugin")
            for k, v in learn(e, t, s.id == "plugin").items():
                ways[k][v] += 1
    memory = {k: v.most_common(1)[0][0] for k, v in ways.items()}
    memory.update({e: t for e, (t, one) in whole.items() if len(pieces(e, one)) > 1 and join(pieces(e, one), memory, lang) != t})
    return memory


def everything(sources, lang, same=False):
    """every piece of English once: [{"id", "en", "where", "packs", "of": a whole text it is in, "t": the translation it has}]. same: also the lines of units that
    the packs take from the game as they are"""
    out, at, memory = [], {}, remember(sources, lang)
    for s in sources:
        for english, where in [(e, w[0]) for e, w in s.own.items()] + [(e, k) for k, e in (list(s.borrowed.items()) + (list(s.same.items()) if same else []))]:
            for p in pieces(english, s.id == "plugin"):
                if isinstance(p, str):
                    continue
                if p[0] not in at:
                    at[p[0]] = {"id": code(p[0]), "en": p[0], "where": where, "packs": [], "of": "" if p[0] == english else english, "t": memory.get(p[0])}
                    out.append(at[p[0]])
                if s.id not in at[p[0]]["packs"]:
                    at[p[0]]["packs"].append(s.id)
    return out


def put(sources, lang, done):
    """done: {code of a piece: translation}. Every text that can be made of translated pieces is written. Returns what was refused."""
    memory, refused, new, game = remember(sources, lang), [], {}, game_texts(lang)
    before = {e: memory[e] for s in sources for e in list(s.own) + list(s.borrowed.values()) if e in memory and len(pieces(e, s.id == "plugin")) > 1}
    for r in everything(sources, lang, True):
        t = done.get(r["id"])
        if t:
            bad = wrong(r["en"], t)
            if bad:
                refused.append((r["id"], bad, t))
            else:
                memory[r["en"]] = new[r["en"]] = t.strip()
    for e, t in before.items():      # a whole text with words of its own ("Эффективны" beside "Эффективен") gets the new lines too
        if any(p[0] in new for p in pieces(e) if not isinstance(p, str)):
            memory[e] = join(pieces(e), {**memory, **learn(e, t), **new}, lang) or t
    for e in {e for s in sources for e in list(s.own) + list(s.borrowed.values()) if code(e) in done and len(pieces(e, s.id == "plugin")) > 1}:
        bad = wrong(e, done[code(e)])   # a whole text by its code, where its pieces do not fit together
        if bad:
            refused.append((code(e), bad, done[code(e)]))
        else:
            memory[e] = done[code(e)]
    for s in sources:
        own = {e: t for e in s.own for t in [memory.get(e) or join(pieces(e, s.id == "plugin"), memory, lang)] if t}
        borrowed = {k: [code(e), t] for k, e in s.borrowed.items() for t in [memory.get(e) or join(pieces(e), memory, lang)] if t} if s.texts else s.read(lang).get("borrowed", {})
        for k, e in s.same.items():      # the game's own text, where we say one of its lines in other words
            text = game.get(k) or ""
            parts = learn(e, text)
            if not parts and text.count("\n") == e.count("\n"):      # a bullet or a tag missing in the game's own translation
                parts = dict(zip(panel_lines.lines(e), panel_lines.lines(text)))
            if parts and any(memory.get(x, y) != y for x, y in parts.items()):
                borrowed[k] = [code(e), join(pieces(e), {**parts, **{x: memory[x] for x in parts if x in memory}}, lang)]
        if own or borrowed:
            s.write(lang, own, borrowed)
    return refused


@functools.lru_cache(None)
def game_texts(lang):
    return panel_lines.game_texts(lang)


def terms(lang):
    """the game's names, roles and short phrases: {English: in that language}. Game data: not for the repository."""
    dump = text_check.default_texts()
    other = dump and dump.replace("texts.tsv", f"texts-{lang}.tsv")
    if not other or not os.path.isfile(other):
        return {}
    a, b = text_check.read_texts(dump), text_check.read_texts(other)
    pairs = collections.OrderedDict()
    for k, v in a.items():
        low = k.lower()
        if k not in b or text_check.OUT.search(low) or not (text_check.FAMILY.match(k) or re.match("(tooltip|faction|resource|condition|rec|hud|ability|status|keyword|weapon|painter|lobby|context_menu|noosphere)_", k)):
            continue
        y = b[k]
        for m, n in learn(v, y).items():
            if len(m.split()) <= 7 and not wrong(m, n):
                pairs.setdefault(m.strip(), collections.Counter())[n.strip()] += 1
    return {x: y.most_common(1)[0][0] for x, y in pairs.items()}


def flat(s):
    return s.replace("\n", "\\n").replace("\t", "\\t")


def main():
    args, opt = [], {}
    it = iter(sys.argv[1:])
    for a in it:
        if a in ("--list", "--glossary"):
            opt[a] = True
        elif a == "--terms":
            lang, f = next(it), next(it)
            got = terms(lang)
            with open(f, "w", encoding="utf-8") as out:
                out.writelines(f"{e}\t{t}\n" for e, t in got.items())
            print(f"{f}: {len(got)} names and phrases of the game")
            return 0
        elif a.startswith("--"):
            opt[a] = next(it)
        else:
            args.append(a)
    if not args:
        sys.exit(__doc__)
    dump = text_check.default_texts()
    texts = text_check.read_texts(dump) if dump else None
    if not texts:
        print("no text dump of the game beside this checkout: borrowed texts are not looked at")
    sources = [Source(r if r == "plugin" else os.path.abspath(r), texts) for r in args]
    blind = [s.id for s in sources if s.units and not (s.units.art and panel_lines.Image)]
    if blind:
        print(f"no pictures of the units here (out/cards/cut, and Pillow to read them): whether lines run behind them is not looked at: {' '.join(blind)}")
    langs = opt["--lang"].split(",") if "--lang" in opt else LANGS if {"--todo", "--all", "--put", "--glossary"} & set(opt) else [ENGLISH] + LANGS
    if ENGLISH in langs and {"--todo", "--all", "--put", "--glossary"} & set(opt):
        sys.exit("English is what the packs are written in: names.json, not a language file")
    bad = 0
    for lang in langs:
        rows = everything(sources, lang, "--put" in opt) if {"--todo", "--all", "--put"} & set(opt) else []
        if "--todo" in opt or "--all" in opt:
            f, game = opt.get("--todo") or opt["--all"], terms(lang)
            rows = [r for r in rows if "--all" in opt or not r["t"]]
            with open(f, "w", encoding="utf-8") as out:
                out.write("number\tcode\twhere\tpacks\tEnglish\ttranslation\tthe game's own for that English\ta whole text it is part of\n")
                for n, r in enumerate(rows, 1):
                    out.write("\t".join([str(n), r["id"], r["where"], ",".join(r["packs"])] + [flat(x) for x in (r["en"], r["t"] or "", game.get(r["en"], ""), r["of"])]) + "\n")
            print(f"{f}: {len(rows)} lines and phrases, {sum(len(r['en'].split()) for r in rows)} English words, {sum(r['en'] in game for r in rows)} of them known from the game")
            continue
        if "--put" in opt:
            # the number in the --todo or --all file the work was done from; without that file: the code
            number = {x.split("\t")[0]: x.split("\t")[1] for x in open(opt["--of"], encoding="utf-8")} if "--of" in opt else {}
            known, done = {r["id"] for r in rows} | {code(e) for s in sources for e in list(s.own) + list(s.borrowed.values())}, {}
            for x in open(opt["--put"], encoding="utf-8"):
                i, _, t = x.rstrip("\n").partition("\t")
                if t.strip():
                    done[number.get(i.strip(), i.strip())] = t.replace("\\n", "\n").replace("\\t", "\t")
            for i, why, t in put(sources, lang, done):
                print(f"refused {i}: {why} | {t[:160]!r}")
                bad += 1
            for i in done:
                if i not in known:
                    print(f"no such text: {i}")
        if "--glossary" in opt:
            make_glossary(sources, lang)
        found = check(sources, lang)
        n = collections.Counter("error" if f[0] else re.sub(' ".*', "", f[2]) for f in found)
        have = sum(len(s.read(lang).get("own", {})) + len(s.read(lang).get("borrowed", {})) for s in sources)
        print((f"{lang}: the units' lines of {sum(s.id not in blind and s.id != 'plugin' for s in sources)} packs" if lang == ENGLISH else
               f"{lang}: {have} translations in {len(sources)} files") + "".join(f", {v} {k}" for k, v in sorted(n.items())) + ("" if found else ", nothing to say"))
        bad += n["error"]
        for err, who, what, where, text in found:
            if err or "--list" in opt:
                print(f"    {'ERROR ' if err else ''}{who} {what}: {where[:110]} | {text[:200]!r}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
