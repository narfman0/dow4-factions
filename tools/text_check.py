#!/usr/bin/env python3
"""Every text of a pack that still speaks the donor's language, without the game.

    tools/text_check.py <texts.tsv> <pack repo>... [--list] [--census <lockeys.tsv>]

texts.tsv: all texts of the game (dow4-mods tools/textdump.sh; game data, never publish it or this tool's --list output
in bulk). For every text about the donor's units, buildings, upgrades, research, abilities, stratagems, resource and
hints this works out what a player of the pack reads (the rules of plugin/Names.cs and Resource.Text) and reports

    name   a name or title that is still the donor's own
    body   a description or hint with a donor word in it
    slip   grammar broken by the word swap (a doubled plural, a sentence that lost its end)
    split  the resource has one name in pack.json and another in names.json "words"

--list prints them, --census compares the prediction with the texts a Census run logged. Exit 1 when something is found.
Texts of the campaign, Last Stand, the tutorial and achievements are left out. Keep the rules in step with Names.cs.
"""
import json
import os
import re
import sys

INFIX = {"Ork": "ork", "SpaceMarine": "spm", "AdeptusMechanicus": "adm"}
OUT = re.compile(r"_c0\d|c0\dm\d|(^|_)tls_|campaign|crusade|scenario_|achievement|tutorial|onboarding|dialog|^speaker|^quote")
FAMILY = re.compile(r"^(context_menu_)?(tooltip_)?(unit|bdg|upg|res|abi|strat|con|buff|vet)_")
# shared orders and plain words that are right for everybody
PLAIN = re.compile(r"reinforcement(_slow)?_title$|^tooltip_vet_|buff_\w+_attach_buff_title$|repair_title$|targetdummy|wurrboyuniq_attach_character")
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
                         r"omniscanner",
}


def jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def reword(words, s):
    out, i = [], 0
    while i < len(s):
        for f, t in words:
            if f and s.startswith(f, i):
                out.append(t)
                i += len(f)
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
        self.res = (p.get("resource") or {}).get("name")
        donor_res = ["WAAAGH!", "Waaagh!", "WAAAGH", "Waaagh"] if self.word == "ork" else \
            ["Command Points", "Command Point", "COMMAND POINTS", "command points"]
        self.split = sorted({t for f, t in words if f in donor_res and self.res and t.lower() != self.res.lower()})
        if self.res:
            have = {f for f, _ in words}
            words += [(f, self.res.upper() if f.isupper() else self.res) for f in donor_res if f not in have]
        self.words = sorted(words, key=lambda w: -len(w[0]))
        self.own = " ".join([v for _, v in self.prefixes] + list(self.names.values())).lower()

    def shown(self, key, text):
        """What the pack's player reads for a donor key: (text, rule), or None when the text is not about his faction."""
        k, w = key.lower(), self.word
        head = "tooltip_resource_waaagh" if w == "ork" else "tooltip_command_point_counter"
        if f"_{w}_" in key and FAMILY.match(key):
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
            return None
        if k.startswith(f"rec_{w}_") or f"{w}_stratagem" in k or ("waaagh" if w == "ork" else "command_point") in k:
            return reword(self.words, text), "words"
        return None


def check(p, texts):
    pat, found = re.compile(WORDS[p.donor], re.I), []
    for key, text in texts.items():
        if not text or OUT.search(key.lower()) or PLAIN.search(key):
            continue
        got = p.shown(key, text)
        if got is None or got[1] != "words":
            continue
        t, name = got[0], key.endswith(("_name", "_title"))
        hits = {m.group(0).lower() for m in pat.finditer(t)}
        hits = sorted(h for h in hits if not re.search(r"\b" + re.escape(h) + r"\b", p.own))
        if name and t == text:
            found.append(("name", key, t, hits))
        elif hits:
            found.append(("body", key, t, hits))
        if t != text and (any(re.search(re.escape(v) + r"(s|z)\b", t) for f, v in p.words if v[-1:] in "sz" and f in text) or
                          any(re.search(re.escape(f) + r" [A-Z]\w+ [A-Z]", text) for f, v in p.words if f.endswith("!") and v[-1:].isalnum())):
            found.append(("slip", key, t, []))
    return found


def main():
    args, census, lst = [], None, False
    it = iter(sys.argv[1:])
    for a in it:
        if a == "--census":
            census = next(it)
        elif a == "--list":
            lst = True
        else:
            args.append(a)
    if len(args) < 2:
        sys.exit(__doc__)
    texts = {}
    for line in open(args[0], encoding="utf-8"):
        k, _, v = line.rstrip("\n").partition("\t")
        texts[k] = v.replace("\\n", "\n").replace("\\t", "\t")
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
        if census:
            same = other = 0
            for line in open(census, encoding="utf-8", errors="replace"):
                c = line.rstrip("\n").split("\t")
                dk = c[0].replace(f"_{p.id}_", f"_{p.word}_")
                if len(c) < 3 or f"_{p.id}_" not in c[0] or dk not in texts:
                    continue
                want = (p.shown(dk, texts[dk]) or ("",))[0].replace("\n", "\\n")
                if want == c[1]:
                    same += 1
                else:
                    other += 1
                    print(f"    census differs: {c[0]} | {c[1][:80]!r} | predicted {want[:80]!r}")
            print(f"    census: {same} texts as predicted, {other} not")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
