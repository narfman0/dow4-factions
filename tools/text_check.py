#!/usr/bin/env python3
"""Every text of a pack that still speaks the donor's language, without the game.

    tools/text_check.py [<texts.tsv>] <pack repo>... [--list] [--all] [--census <lockeys.tsv>]

texts.tsv: all texts of the game (dow4-mods tools/textdump.sh; game data, never publish it or this tool's --list output
in bulk); left out, the newest dumps/build-*/texts.tsv of a dow4-mods checkout beside this one is taken. For every text about the donor's units, buildings, upgrades, research, abilities, stratagems, resource and
hints this works out what a player of the pack reads (the rules of plugin/Names.cs and Resource.Text) and reports

    name   a name or title that is still the donor's own
    body   a description or hint with a donor word in it, or the bare key of a text the game does not have
    slip   grammar broken by the word swap (a wrong or doubled plural, "a Evolution Chamber", "a Fire Dragons", a sentence that lost its end)
    split  the resource has one name in pack.json and another in names.json "words"

A donor word in a body is one of the list below, a unit, building or weapon of tools/donor_names.json, or a name in bold print
or in a list ("Grants ability: <b>Smite</b>", "Unlocks research: ...") that the pack calls something else. A donor's name that suits the pack as it is goes on the
"keep" list of its names.json and is no finding any more. package_pack.py runs this check.

--list prints them, --all every name the swaps made (to read once), --census compares the prediction with the texts a Census run logged. Exit 1 when something is found.
Texts of the campaign, Last Stand, the tutorial and achievements are left out. Keep the rules in step with Names.cs.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INFIX = {"Ork": "ork", "SpaceMarine": "spm", "AdeptusMechanicus": "adm"}
OUT = re.compile(r"_c0\d|c0\dm\d|(^|_)tls_|campaign|crusade|scenario_|achievement|tutorial|onboarding|dialog|^speaker|^quote")
FAMILY = re.compile(r"^(context_menu_)?(tooltip_)?(unit|bdg|upg|res|abi|strat|con|buff|vet)_")
# shared orders and plain words that are right for everybody
ORDERS = {"Reinforce"}
PLAIN = re.compile(r"noosphere_network_\w+_level_\d+_title$|^tooltip_vet_|buff_\w+_attach_buff_title$|targetdummy|wurrboyuniq_attach_character")
WORDS = {
    "Ork": r"waaagh|\borks?\b|orky|boyz?\b|\bnobz?\b|gretchin|\bgrots?\b|squig|dakka|\bmek|shoota|slugga|choppa|\bgit[sz]?\b|warboss|"
           r"beastboss|w[ue]i?rr?d?boy|snagga|kopta|\bdeff|zzap|rokk|\brok\b|stikk|\bgork|\bmork|killa|kustom|skorcha|\bburna|\bdat?\b|"
           r"\bdem\b|\bteef|loota|\bklaw|bosspole|'eap|mobbin|'ard\b|\bgunz|snazz|kannon|blasta|bossbunka|cuvva|\byouz|\bladz|jawz|"
           r"'ere\b|kunnin|generata|scrap|listenin|skarboyz|gubbinz|beastgob|mekaniak",
    "SpaceMarine": r"space marine|astartes|\bchapter\b|codex|primaris|intercessor|\bbolt(er|s)?\b|eradicator|infernus|infiltrator|"
                   r"outrider|invictor|gladiator|repulsor|thunderhawk|drop pod|chaplain|librarian|techmarine|emperor's|storm bolter|"
                   r"company master|apothecar|primarch|phobos|bladeguard|onslaught gatling|machine spirit|blood raven|dark angel|"
                   r"calibanite|first legion|helix gauntlet",
    "AdeptusMechanicus": r"mechanicus|omnissiah|skitarii|\bmagos|tech-?priest|kastelan|ironstrider|sydonian|skorpius|onager|dunecrawler|"
                         r"sicarian|ruststalker|electro-?priest|corpuscarii|servitor|kataphron|dominus|cognis|galvanic|radium|"
                         r"\barc claw|phosphor|\btaser|war cohort|maniple|protector protocol|knight castellan|servo-|canticle|binharic|"
                         r"omniscanner|ballistari",
}


def jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def default_texts():
    """the newest text dump of a dow4-mods checkout beside this one, or None"""
    return max(glob.glob(os.path.join(HERE, "..", "..", "dow4-mods", "dumps", "build-*", "texts.tsv")), default=None, key=os.path.getmtime)


def read_texts(path):
    texts = {}
    for line in open(path, encoding="utf-8"):
        k, _, v = line.rstrip("\n").partition("\t")
        texts[k] = v.replace("\\n", "\n").replace("\\t", "\t")
    return texts


def plain(s):
    return s.replace("\xa0", " ").replace("\u2019", "'").strip()


def ends_sentence(s, start, end):
    """The "!" of "Waaagh!" before s[end] ended a sentence too: three words or more lead up to it, then a capital or nothing."""
    after = s[end:].lstrip(" ")
    if after and after[0] != "\n" and (after == s[end:] or not after[0].isupper()):
        return False
    return len(re.split(r"[.!?\n>]", s[:start])[-1].split()) >= 3


def reword(words, s):
    """Names.Reword: whole words, a plural s or z allowed; no doubled s; a full stop for a "!" that ended a sentence."""
    out, i = [], 0
    while i < len(s):
        for f, t in words:
            if f and s.startswith(f, i):
                end, plural = i + len(f), False
                if f[0].isalnum() and i and s[i - 1].isalnum():
                    continue
                if f[-1].isalnum() and s[end:end + 1].isalnum():
                    if s[end] not in "sz" or s[end + 1:end + 2].isalnum():
                        continue
                    end, plural = end + 1, True
                out.append(t)
                if plural and t[-1:].isalnum() and t[-1] not in "sSz":
                    out.append("s")
                if f[-1] == "!" and t[-1:].isalnum() and ends_sentence(s, i, end):
                    out.append(".")
                i = end
                break
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


class Pack:
    def __init__(self, repo):
        p, n = jsonc(os.path.join(repo, "pack", "pack.json")), jsonc(os.path.join(repo, "pack", "names.json"))
        self.id, self.donor, self.word = p["id"], p["donor"], INFIX[p["donor"]]
        self.names = n.get("names", {})
        self.prefixes = sorted(n.get("prefixes", {}).items(), key=lambda x: -len(x[0]))
        words = [tuple(w) for w in n.get("words", [])]
        self.res, self.blurb = ((p.get("resource") or {}).get(x) for x in ("name", "blurb"))
        donor_res = ["WAAAGH!", "Waaagh!", "WAAAGH", "Waaagh"] if self.word == "ork" else \
            ["Command Points", "Command Point", "COMMAND POINTS", "command points"]
        self.split = sorted({t for f, t in words if f in donor_res and self.res and t.lower() != self.res.lower()})
        if self.res:
            have = {f for f, _ in words}
            words += [(f, self.res.upper() if f.isupper() else self.res) for f in donor_res if f not in have]
        self.words = sorted(words, key=lambda w: -len(w[0]))
        self.lobby = [(h["id"], x) for h in p.get("heroes", []) for x in (h.get("name"), h.get("blurb")) if x]
        self.keep = {plain(k) for k in n.get("keep", [])}
        mine = [v for _, v in self.prefixes] + list(self.names.values()) + [t for _, t in self.words] + list(self.keep)
        self.own = " ".join(mine).lower()
        self.mine = re.compile("|".join(re.escape(v) + "s?" for v in sorted(set(mine), key=len, reverse=True) if v) or "$^")
        known = jsonc(os.path.join(HERE, "donor_names.json")).get(self.donor, {})
        known = {w for kind in ("unit", "bdg", "weapon") for v in known.get(kind, {}).values() for w in ([v] if isinstance(v, str) else v)}
        known |= {w[:-1] + "ies" for w in known if re.search("[^aeiou]y$", w)}
        self.theirs = re.compile(r"\b(" + "|".join(re.escape(w) for w in sorted(known, key=len, reverse=True)) + r")s?\b") if known else None

    def shown(self, key, text, twin=True):
        """What the pack's player reads for a donor key: (text, rule), or None when the text is not about his faction.
        twin: the game asks with the pack's own id, as it does for everything the pack's slot owns; else with the donor's key."""
        k, w = key.lower(), self.word
        head = "tooltip_resource_waaagh" if w == "ork" else "tooltip_command_point_counter"
        if twin and f"_{w}_" in key and FAMILY.match(key):
            twin = key.replace(f"_{w}_", f"_{self.id}_")
            if twin in self.names:
                return self.names[twin], "name"
            ident = twin if twin.endswith("_name") else twin[8:] if twin.startswith("tooltip_") and twin.endswith("_title") else None
            for pre, name in self.prefixes if ident else ():
                if ident.lower().startswith(pre.lower()):
                    return name, "prefix"
            return reword(self.words, text), "words"
        if key in self.names:
            return self.names[key], "name"
        if self.res and k.startswith(head):
            if twin:  # the name and the sentence of pack.json; the check has nothing to say about them
                return None
            if k.endswith("_title") or (k.endswith("_content") and self.blurb):
                return (self.res if k.endswith("_title") else self.blurb), "name"
        if not twin and re.search(f"(strat|vet|resource|abi|upg|res|buff|unit|bdg)_{w}", k):
            return reword(self.words, text), "words"
        if w == "adm" and "noosphere" in k or k.startswith("condition_") and f"_{w}_" in k:
            return reword(self.words, text), "words"
        if k.startswith(f"rec_{w}_") or f"{w}_stratagem" in k or ("waaagh" if w == "ork" else "command_point") in k:
            return reword(self.words, text), "words"
        if k.startswith("context_menu_tooltip_") and k.endswith("_label"):   # "Thunderhawk Redeployment Time": no faction in the key, never reworded
            return text, "words"
        return None


def swapped(p, texts):
    """Every name made by the word swaps: worth one reading, since a swap can be right word by word and still be nonsense."""
    return [(k, texts[k], got[0]) for k in texts if texts[k] and k.endswith(("_name", "_title")) and not OUT.search(k.lower()) and not PLAIN.search(k)
            for got in [p.shown(k, texts[k])] if got and got[1] == "words" and got[0] != texts[k]]


def check(p, texts):
    pat, found = re.compile(WORDS[p.donor], re.I), []
    # every name of the donor and what the pack makes of them, for the names bodies quote in bold print
    named = {k: v for k, v in texts.items() if v and k.endswith(("_name", "_title")) and f"_{p.word}_" in k and not OUT.search(k.lower())}
    donors = {plain(v) for v in named.values()}
    ours = {plain(got[0]) for k, v in named.items() for got in [p.shown(k, v)] if got} | p.keep
    for hero, text in p.lobby:   # pack.json: the commander list's names and tooltips
        hits = sorted({m.group(0).lower() for m in pat.finditer(p.mine.sub("", text))})
        if hits:
            found.append(("body", "pack.json " + hero, text, hits))
    for key in texts:            # the game has a name but no role for a few things: their tooltip shows the bare key
        role = key[:-5] + "_role"
        if re.match(f"(unit|bdg)_{p.word}_.*_name$", key) and role not in texts and not OUT.search(key.lower()) and not PLAIN.search(key) and \
                role.replace(f"_{p.word}_", f"_{p.id}_") not in p.names:
            found.append(("body", role, "no text in the game", [role]))
    for key, text in texts.items():
        if not text or OUT.search(key.lower()) or PLAIN.search(key):
            continue
        got = p.shown(key, text)
        if got is None or got[1] != "words":
            continue
        t, name = got[0], key.endswith(("_name", "_title"))
        hits = {m.group(0).lower() for m in pat.finditer(t)}
        hits = sorted(h for h in hits if not re.search(r"\b" + re.escape(h) + r"\b", p.own))
        if not name:
            quoted = [plain(b or i) for b, i in re.findall(r"<b>(.*?)</b>|<indent=3%>([^<]*)</indent>", t)]
            hits += [q for q in quoted if q in donors - ours]
            hits += sorted({m.group(1) for m in p.theirs.finditer(p.mine.sub("", t))} - set(hits)) if p.theirs else []
        if name and (plain(t) in p.keep or plain(t) in ORDERS):
            continue
        if name and t == text:
            found.append(("name", key, t, hits))
        elif hits:
            found.append(("body", key, t, hits))
        slip = [v for f, v in p.words if f in text and v and (re.search(r"\b[Aa] " + re.escape(v), t) and v[0] in "AEIO" or
                re.search(r"\b[Aa]n " + re.escape(v), t) and v[0] not in "AEIOUaeiou" or
                re.search(r"\b[Aa]n? " + re.escape(v) + "(?! unit)", t) and re.search("[^su]s$", v) and not re.search(" of |(Barracks|Headquarters)$", v) or
                re.search(re.escape(v) + r"s\b", t) and (" of " in v or re.search("([^aeiou]y|[Gg]uard|men|kin)$", v)) or
                re.search(re.escape(v) + r"'s\b", t) and v[-1] == "s")]
        if t != text and (slip or any(re.search(re.escape(v) + r"(s|z)\b", t) for f, v in p.words if v[-1:] in "sz" and f in text) or
                          any(re.search(re.escape(v) + r" [A-Z]\w+ [A-Z]", t) for f, v in p.words if f.endswith("!") and v[-1:].isalnum() and f in text)):
            found.append(("slip", key, t, []))
    return found


def main():
    args, census, lst, every = [], None, False, False
    it = iter(sys.argv[1:])
    for a in it:
        if a == "--census":
            census = next(it)
        elif a == "--list":
            lst = True
        elif a == "--all":
            every = True
        else:
            args.append(a)
    if args and not args[0].endswith(".tsv") and default_texts():
        args.insert(0, default_texts())
    if len(args) < 2:
        sys.exit(__doc__)
    texts = read_texts(args[0])
    bad = 0
    for repo in args[1:]:
        p = Pack(os.path.abspath(repo))
        found = check(p, texts)
        bad += len(found) + len(p.split)
        n = {k: sum(f[0] == k for f in found) for k in ("name", "body", "slip")}
        print(f"{p.id:4} {p.donor:18} names {n['name']:3}  bodies {n['body']:3}  slips {n['slip']:2}" +
              (f"  resource \"{p.res}\" is called \"{', '.join(p.split)}\" in borrowed texts" if p.split else ""))
        if lst:
            for kind, k, t, hits in sorted(found):
                print(f"    {kind} {k} | {t[:200]!r} {', '.join(hits)}")
        if every:
            for k, was, now in swapped(p, texts):
                print(f"    swap {k} | {was!r} -> {now!r}")
        if census:
            same = other = 0
            for line in open(census, encoding="utf-8", errors="replace"):
                c = line.rstrip("\n").split("\t")
                dk = c[0].replace(f"_{p.id}_", f"_{p.word}_")
                ours = f"_{p.id}_" in c[0]
                # donor keys: only those a rule of ours answered ("stock" = a stock slot's own unit, whose text has to stay the game's)
                if len(c) < 3 or dk not in texts or not (ours or c[2] in ("pack", "resource", "words", "stock")):
                    continue
                want = texts[dk] if c[2] == "stock" else (p.shown(dk, texts[dk], ours) or (texts[dk],))[0]
                want = want.replace("\n", "\\n").replace("\t", " ")
                if want == c[1]:
                    same += 1
                else:
                    other += 1
                    print(f"    census differs: {c[0]} | {c[1][:80]!r} | predicted {want[:80]!r}")
            print(f"    census: {same} texts as predicted, {other} not")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
