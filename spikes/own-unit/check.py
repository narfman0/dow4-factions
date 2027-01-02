#!/usr/bin/env python3
"""Checks a unit file of spikes/own-unit against the class dump (Cpp2IL, ~/.cache/dow4-dump) without starting the game.

  python3 spikes/own-unit/check.py [file.json]      fields the classes do not have, unknown enum names, classes, tags; then how many values it has
"""
import collections, glob, json, os, re, sys

D = os.path.expanduser('~/.cache/dow4-dump/cpp2il/out-diffable-cs/DiffableCs/')
f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kabalite.json')
doc = json.loads(re.sub(r'^\s*//.*$', '', open(f).read(), flags=re.M))

places = collections.defaultdict(list)
for p in glob.glob(D + '*/**/*.cs', recursive=True):
    a = p[len(D):].split('/')[0]
    if a.startswith(('KingArt', 'Dow4', 'Assembly-CSharp', 'rotorz', 'Unity')):
        places[os.path.basename(p)[:-3].split('`')[0]].append(p)
memo, enums = {}, {}
for p in glob.glob(D + 'KingArt*/**/*.cs', recursive=True) + glob.glob(D + 'Dow4.Data*/**/*.cs', recursive=True) + glob.glob(D + 'Assembly-CSharp/KingArt/Data/*.cs'):
    for n, b in re.findall(r'^\t*(?:public|internal) enum (\w+) : \w+\n\t*\{(.*?)^\t*\}', open(p, encoding='utf-8', errors='replace').read(), re.M | re.S):
        enums.setdefault(n, re.findall(r'(\w+) = -?\d+,', b))


def cls(name):
    """(namespace, file, base, {field: type}) of the class, the KingArt one when there are several."""
    name, space = name.split('<')[0].split('`')[0].split('.')[-1], name.rpartition('.')[0]
    if name in memo:
        return memo[name]
    memo[name] = None
    ps = sorted(places.get(name, []), key=lambda p: ('/' + space.replace('.', '/') + '/' not in p, '/KingArt/' not in p))
    if not ps:
        return None
    t = open(ps[0], encoding='utf-8', errors='replace').read()
    ns = re.search(r'^namespace ([\w.]+);', t, re.M)
    m = re.search(r'^public (?:abstract |sealed |static |readonly )*(?:class|struct|enum) ' + name + r'\b[^\n:]*(?:: ([^\n]+))?', t, re.M)
    fields = {x[1]: x[0] for x in re.findall(r'^\t(?:public|private|protected|internal) (?!static|const)(?:readonly )?([^\n;]+?) (<?\w+>?\w*); //Field offset', t, re.M)}
    base = m and m[1] and m[1].split(',')[0].strip()
    for g in ps[1:]:                            # X.cs and X`1.cs: the generic one is taken together with its plain base
        if '`' in g or '`' in ps[0]:
            fields.update({x[1]: x[0] for x in re.findall(r'^\t(?:public|private|protected) (?!static|const)(?:readonly )?([^\n;]+?) (<?\w+>?\w*); //Field offset', open(g).read(), re.M)})
    memo[name] = (ns and ns[1], [p for p in ps if '`' not in p] or ps, None if base == name else base, fields)
    return memo[name]


def field(c, name):
    seen = c
    while c:
        x = cls(c)
        if not x:
            return None
        if name in x[3]:
            t = x[3][name]
            if t == 'TSimulationData' or re.fullmatch(r'T\w*', t):      # a generic base: its argument stands in the class below
                arg = re.search(r'<(\w+)', (cls(seen)[2] or ''))
                t = arg[1] if arg else t
            return t, x
        seen, c = c, (x[2] or '').split('<')[0]
    return None


bad, used, values = [], collections.Counter(), 0
tags = open(glob.glob(D + 'KingArt.BattleLib.Public/KingArt/BattleLib/Public/Tag.cs')[0]).read()


def value(v, t, at, owner):
    global values
    if isinstance(v, list):
        item = re.sub(r'^List<(.*)>$|^(.*)\[\]$', lambda m: m[1] or m[2], t)
        if item == t and t != 'IReadOnlyList' and not t.startswith('T'):
            bad.append(f'{at}: {t} is no list')
        for i, x in enumerate(v):
            value(x, item, f'{at}[{i}]', owner)
    elif isinstance(v, dict):
        if '$tag' in v:
            if not re.search(r'struct ' + v['$tag'] + r'\b', tags):
                bad.append(f'{at}: no tag ' + v['$tag'])
        elif '$ref' in v:
            used['ref ' + v['$ref'].split()[0]] += 1
            if not cls(v['$ref'].split()[0]):
                bad.append(f'{at}: no class ' + v['$ref'])
        elif not any(k in v for k in ('$card', '$cut', '$lookItem')):
            fields(v, v.get('$class', t), at)
    else:
        values += 1
        names = enums.get(t.split('.')[-1])
        if isinstance(v, str) and names:
            for n in v.split('|'):
                if n not in names:
                    bad.append(f'{at}: {t} has no {n}')
        elif isinstance(v, str) and t.lower() != 'string':
            bad.append(f'{at}: text in a {t}')


def fields(o, c, at):
    used[c] += 1
    if not cls(c):
        bad.append(f'{at}: no class {c}')
        return
    for k, v in o.items():
        if k[0] == '$':
            continue
        x = field(c, k)
        if not x:
            bad.append(f'{at}: {c} has no field {k}')
        else:
            value(v, x[0], f'{at}.{k}', x[1])


for o in doc['objects']:
    at = o['$class'] + ' ' + o['_identifier']
    fields(o, o['$class'], at)
    for k in o.get('$look', {}).get('fields', []):
        if not field(o['$class'], k):
            bad.append(f'{at}.$look: no field {k}')
for c in used:
    x = cls(c.split()[-1])
    if x and len(x[1]) > 1 and '.' not in c:
        print('several classes of this name:', c, [p[len(D):] for p in x[1]])
print('\n'.join(bad) or 'every field, enum name, class and tag exists')
print(f'{len(doc["objects"])} objects, {values} values, {len(used)} classes')
sys.exit(bool(bad))
