def coat(rgb, orm, ao, k):
    """Generated pictures (colour sRGB 0..1; roughness in G, metal in B) and the baked shade -> (colour, orm, share of the army's primary, secondary, trim colour). The near-black plates come out navy and too dark for the game:
    their colour is taken back to neutral and the dark lifted; cold edge lines, bone and lenses stay as painted, gold is made brighter: from the player's camera the trim is what one sees of him.
    Plates are paint and not metal, else they mirror the sky and turn blue-grey."""
    import numpy as np
    if k.get("style") == "miner": return miner(rgb, orm, ao, k)
    if k.get("style") == "trench": return trench(rgb, orm, ao, k)
    if k.get("style") == "traitor": return traitor(rgb, orm, ao, k)
    if k.get("style") == "iron": return iron(rgb, orm, ao, k)
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); hi, lo = rgb.max(-1), rgb.min(-1); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; warm = r - b
    gold = s(.10, .20, warm) * s(.14, .26, r) * s(1.02, 1.12, r / np.maximum(g, .01)) * s(1.9, 1.5, r / np.maximum(g, .01)) * s(1.25, 1.55, r / np.maximum(b, .01)); dark = s(.05, .0, warm); plate = dark * s(.62, .40, hi)
    grey = (rgb * (.3, .59, .11)).sum(-1, keepdims=True); flat = (grey + (rgb - grey) * k["keep"]) * np.array(k.get("tint", (1, 1, 1)), np.float32); lifted = k["floor"] + flat * k["lift"] * (1 - .35 * s(.25, .6, grey)); edge = s(.26, .46, grey); lifted = lifted * (1 - edge) + (grey + (rgb - grey) * .7) * edge; out = rgb + (np.clip(lifted, 0, 1) - rgb) * dark[..., None]
    out = out * (1 - gold[..., None]) + np.clip(rgb * k["gold"], 0, 1) * gold[..., None]
    o = np.empty_like(orm); o[..., 0] = .35 + .65 * ao ** .8; o[..., 1] = np.clip(orm[..., 1], .42, 1) * (1 - dark) + dark * .62; o[..., 1] = o[..., 1] * (1 - gold) + .40 * gold; o[..., 2] = np.clip(orm[..., 2], 0, .7) * (1 - dark) * (1 - gold) + .55 * gold
    empty = hi < .004; plate = plate * ~empty; zone = np.stack([plate, np.zeros_like(plate), gold * ~empty], -1); return np.clip(np.where(empty[..., None], .02, out), 0, 1), o, zone


def miner(rgb, orm, ao, k):
    """The Cult's miners: orange-brown plates = primary, off-white suit = secondary, yellow of the hazard stripes = trim; skin, chitin, claws, leather and steel are nobody's colour.
    The generator makes skin and plates more garish than the picture it was given: k["skin"], k["plate"], k["chitin"], k["suit"] = (share of the colour kept, brightness). "army": 0 = a creature that wears nobody's colours (bone claws pass for suit)"""
    import numpy as np
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); band = lambda h, a, b, w: s(a - w, a + w, h) * s(b + w, b - w, h); hi, lo = rgb.max(-1), rgb.min(-1); d = np.maximum(hi - lo, 1e-4); r, g, b = (rgb[..., i] for i in range(3))
    h = np.where(hi == r, ((g - b) / d) % 6, np.where(hi == g, (b - r) / d + 2, (r - g) / d + 4)) * 60; sat = d / np.maximum(hi, 1e-3); h_ = np.where(h > 340, h - 360, h)
    plate = band(h_, 4, 33, 4) * s(*k.get("plate_sat", (.50, .66)), sat) * s(.22, .36, hi); stripe = band(h, 37, 62, 3) * s(.52, .68, sat) * s(.35, .5, hi); suit = band(h, 22, 75, 8) * s(.46, .32, sat) * s(.34, .5, hi); skin = band(h, 272, 338, 6) * s(.12, .22, sat); chitin = band(h, 215, 268, 5) * s(.28, .42, sat); out = rgb.copy()
    for m, n in ((plate, "plate"), (suit, "suit"), (skin, "skin"), (chitin, "chitin")):
        keep, light = k.get(n, (1, 1))[:2]; tint = np.array(k.get(n + "_tint", (1, 1, 1)), np.float32); grey = (out * (.3, .59, .11)).sum(-1, keepdims=True); out = out + (np.clip((grey + (out - grey) * keep) * light * tint, 0, 1) - out) * m[..., None]
    out = out * (.72 + .28 * ao[..., None] ** .7); paint = np.clip(plate + stripe + suit, 0, 1); soft = np.clip(skin + chitin, 0, 1); o = np.empty_like(orm); o[..., 0] = .35 + .65 * ao ** .8; o[..., 1] = np.clip(orm[..., 1], .45, 1) * (1 - soft) + .55 * soft; o[..., 2] = np.clip(orm[..., 2], 0, .7) * (1 - paint) * (1 - soft)
    empty = hi < .004; zone = np.stack([plate, suit, stripe], -1) * ~empty[..., None] * k.get("army", 1.); return np.clip(np.where(empty[..., None], .02, out), 0, 1), o, zone


def trench(rgb, orm, ao, k):
    """Death Korps: coat, trousers and blanket = primary, steel plates and helmet = secondary, brass = trim; leather, mask, puttees, boots, skin of a horse and the weapon are nobody's colour. Cloth and plates are told apart
    by the cut part they belong to: k["cloth"], k["steel"] = [part numbers]; leather and brass on them by their colour. k["hide"] = bare skin of a beast, k["leather"] = a black leather coat: nobody's colour. k["steel_rough"] = how dull the plates are at least. k["cloth_look"], k["steel_look"], k["hide_look"] = (share of the colour kept, brightness, tint)."""
    import numpy as np
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); hi, lo = rgb.max(-1), rgb.min(-1); d = np.maximum(hi - lo, 1e-4); r, g, b = (rgb[..., i] for i in range(3)); sat = d / np.maximum(hi, 1e-3)
    h = np.where(hi == r, ((g - b) / d) % 6, np.where(hi == g, (b - r) / d + 2, (r - g) / d + 4)) * 60; h = np.where(h > 340, h - 360, h); own = k["_part"] if k.get("_part") is not None else np.zeros(hi.shape, np.uint8); of = lambda n: np.isin(own, [x + 1 for x in k.get(n, [])]).astype(np.float32)
    brass = s(23, 28, h) * s(56, 49, h) * s(.25, .35, sat) * s(.20, .30, hi) * s(.18, .32, orm[..., 2] + k.get("brass_any", 0)); leather = s(34, 24, h) * s(.28, .42, sat); mud = s(18, 26, h) * s(46, 40, h) * s(.30, .45, sat); cloth = of("cloth") * (1 - brass) * (1 - leather) * (1 - .6 * mud); steel = of("steel") * (1 - brass) * (1 - leather); out = rgb.copy()
    hide = of("hide") * s(.14, .30, hi); black = of("leather") * (1 - brass) * s(34, 24, np.where(sat > .30, h, 0)) * (1 - s(.45, .60, sat))
    for m, n in ((cloth, "cloth_look"), (steel, "steel_look"), (hide, "hide_look"), (black, "leather_look")):
        keep, light, tint = (*k.get(n, (1, 1)), (1, 1, 1))[:3]; grey = (out * (.3, .59, .11)).sum(-1, keepdims=True); out = out + (np.clip((grey + (out - grey) * keep) * light * np.array(tint, np.float32), 0, 1) - out) * m[..., None]
    out = out * (1 - brass[..., None]) + np.clip(out * k.get("brass", 1.25), 0, 1) * brass[..., None]; out = out * (.70 + .30 * ao[..., None] ** .7); o = np.empty_like(orm); o[..., 0] = .35 + .65 * ao ** .8; o[..., 1] = np.clip(orm[..., 1], .45, 1) * (1 - cloth) + .88 * cloth; o[..., 2] = np.clip(orm[..., 2], 0, .75) * (1 - cloth); o[..., 2] = np.minimum(o[..., 2], 1 - steel * (1 - k.get("steel_metal", .35))); o[..., 1] = np.maximum(o[..., 1], steel * k.get("steel_rough", 0.))
    empty = hi < .004; zone = np.stack([cloth, steel, brass], -1) * ~empty[..., None]; return np.clip(np.where(empty[..., None], .02, out), 0, 1), o, zone


def traitor(rgb, orm, ao, k):
    """Old armour, black worn to steel with rust on it: everything dark is plate = the army's primary colour, less so where it has rusted; tarnished gold = trim; hide, flesh, bone, cloth, blood and bright
    steel keep their own colours. "rust": share of the brown that stays, "lift": brightness of the plates, "gold", "flesh", "red": factors, "shade": how deep the folds are painted;
    "wear": how bright the raised edges are scratched (from the baked curvature);
    "raw": [dark, middle, light], colours for living flesh that came out candy pink (magenta, apart from the cloth's red): bruised by its own light and shade, dirt and old blood in its folds"""
    import numpy as np
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); hi, lo = rgb.max(-1), rgb.min(-1); r, g, b = (rgb[..., i] for i in range(3)); rg, rb = r / np.maximum(g, .012), r / np.maximum(b, .012); F = lambda n: np.array(k.get(n, (1, 1, 1)), np.float32)
    gold = s(.27, .38, r) * s(1.06, 1.14, rg) * s(1.62, 1.46, rg) * s(1.50, 1.72, rb); red = s(1.75, 2.15, rg) * s(.12, .2, r); flesh = s(.42, .56, r) * s(1.15, 1.25, rg) * s(1.75, 1.55, rg) * (1 - gold) * (1 - red)
    d = np.maximum(hi - lo, 1e-4); sat = d / np.maximum(hi, 1e-3); hue = np.where(hi == r, (g - b) / d * 60, 99); raw = np.maximum(s(-30, -24, hue) * s(-4, -10, hue) * s(.30, .44, sat) * s(.03, .06, hi), s(-20, -14, hue) * s(7, 3, hue) * s(.28, .38, sat) * s(.66, .56, sat) * s(.40, .48, hi)) if "raw" in k else np.zeros_like(hi); red = red * (1 - raw)
    plate = s(.44, .30, hi) * (1 - gold) * (1 - red) * (1 - raw); brown = s(.03, .09, r - b); grey = (rgb * (.3, .59, .11)).sum(-1, keepdims=True); own = grey + (rgb - grey) * (k["keep"] + (k["rust"] - k["keep"]) * brown[..., None]); dark = (k["floor"] + own * k["lift"]) * F("tint")
    out = rgb + (dark - rgb) * plate[..., None]; steel = s(.34, .5, hi) * s(.10, .04, r - b); out = out * (1 + (k.get("steel", 1) - 1) * steel[..., None])
    if k.get("edge") is not None and k.get("wear"):
        e = k["edge"]; on = hi > .004; a, z = np.percentile(e[on], (55, 97)); e = s(.25, 1.1, (e - a) / max(z - a, 1e-4)) * np.clip(plate + .5 * gold, 0, 1); e = e * np.clip(.45 + 2.2 * (grey[..., 0] - .08), .35, 1); out = out + (np.array((.56, .54, .51), np.float32) - out) * (e * k["wear"] * (1 - .6 * gold))[..., None]; steel = np.maximum(steel, e * k["wear"])
    for m, n in ((gold, "gold"), (flesh, "flesh"), (red, "red")): out = out * (1 - m[..., None]) + rgb * F(n) * m[..., None]
    if "raw" in k:
        C = [np.array(c, np.float32) for c in k["raw"]]; v = grey[..., 0]; on = raw > .5; p = np.percentile(v[on], (5, 50, 97)) if on.any() else (0, .3, .6); t = lambda a, b: s(a, b, v)[..., None]; c = C[0] + (C[1] - C[0]) * t(p[0], p[1]); c = c + (C[2] - c) * t(p[1], p[2])
        fold = .7 * s(.75, .25, ao); e = k.get("edge")
        if e is not None and on.any(): a, z = np.percentile(e[on], (4, 45)); fold = np.maximum(fold, s(z, a, e))
        c = c + (np.array((.095, .045, .036), np.float32) - c) * (.6 * fold)[..., None]; out = out + (c - out) * raw[..., None]
    out = out * (1 - k["shade"] + k["shade"] * ao[..., None] ** .8); metal = np.clip(orm[..., 2], 0, .6) * (1 - plate) * (1 - flesh) * (1 - red) * (1 - raw) * (1 - gold) + .5 * gold + .25 * steel
    o = np.empty_like(orm); o[..., 0] = .35 + .65 * ao ** .8; o[..., 1] = np.clip(orm[..., 1], .42, 1) * (1 - plate) + np.clip(.56 + .25 * brown, 0, 1) * plate; o[..., 1] = o[..., 1] * (1 - gold) + .42 * gold; o[..., 2] = np.clip(metal, 0, .7); o[..., 1] = np.maximum(o[..., 1], .8 * red); o[..., 1] = o[..., 1] * (1 - raw) + .50 * raw
    empty = (hi < .004)[..., None]; zone = np.stack([plate * (1 - .45 * brown), np.zeros_like(plate), gold], -1); return np.clip(np.where(empty, .02, out), 0, 1), o, zone * ~empty


def iron(rgb, orm, ao, k):
    """A daemon engine: everything that is neither fire nor gold becomes neutral black iron with bare worn edges, dark grooves and rust; pale bronze becomes old gold; red to yellow becomes flesh of embers that glows (k["_glow"], the brighter
    the more). k["_edge"] = curvature (0.5 flat, more = ridge). k["iron"] = (floor, share of the painted light kept), "ridge" how bright an edge, "rust" 0..1, "gold" its colour, "glow" its strength. Army: iron = primary, gold = trim, fire nobody's; k["_part"] (piece of each dot) with k["army"] = {piece name: share}: limbs, blades and gun can stay black iron under any army."""
    import numpy as np
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); hi, lo = rgb.max(-1), rgb.min(-1); d = np.maximum(hi - lo, 1e-4); r, g, b = (rgb[..., i] for i in range(3)); sat = d / np.maximum(hi, 1e-3); empty = hi < .004
    def soft(a, n):          # a mean over n pixels, empty ones left out
        def box(x):
            for ax in (0, 1): c = np.cumsum(np.concatenate([np.zeros_like(np.take(x, [0], ax)), np.pad(x, [(n // 2, n - n // 2 - 1) if i == ax else (0, 0) for i in (0, 1)], "edge")], ax), ax, np.float64); x = (np.take(c, range(n, c.shape[ax]), ax) - np.take(c, range(c.shape[ax] - n), ax)) / n
            return x
        return box(a * ~empty) / np.maximum(box((~empty).astype(float)), 1e-3)
    fire = s(.42, .58, sat) * s(.22, .34, r) * s(1.45, 1.9, r / np.maximum(b, .01)) * s(1.3, 1.5, r / np.maximum(g, .01) + .45 * s(.7, .9, r)); gold = s(.05, .10, r - b) * s(.28, .42, r) * s(1.0, 1.06, r / np.maximum(g, .01)) * s(1.55, 1.38, r / np.maximum(g, .01)) * (1 - fire)
    grey = (rgb * (.3, .59, .11)).sum(-1); near = soft(grey, 9); line = np.clip((grey / np.maximum(near, .02) - 1) * 1.2, -.5, .6); e = k["_edge"] if k.get("_edge") is not None else np.full(grey.shape, .5); ridge = s(.535, .60, e); groove = s(.485, .42, e); shade = .45 + .55 * ao ** .8
    # worn metal and rust in patches: two sizes of noise, the same every time
    R = np.random.default_rng(110); n = grey.shape[0]
    def noise(c): q = R.random((c + 1, c + 1)); x = np.linspace(0, c, n, endpoint=False); i = x.astype(int); t = x - i; t = t * t * (3 - 2 * t); a = q[i] * (1 - t[:, None]) + q[i + 1] * t[:, None]; return a[:, i] * (1 - t) + a[:, i + 1] * t
    patch = .5 * noise(24) + .3 * noise(70) + .2 * noise(190); f0, keep = k["iron"]; L = (f0 + keep * np.minimum(grey, .62)) * (1 + line) * (1 - .55 * groove) * shade * (.82 + .36 * patch); wear = ridge * (.45 + .55 * s(.38, .6, patch)); L = L + k["ridge"] * wear
    steel = L[..., None] * np.array((1.0, .975, .95), np.float32); rust = k["rust"] * s(.50, .68, patch) * (1 - ridge) * (.5 + .5 * groove); steel = steel + (L[..., None] * np.array((1.75, .92, .55), np.float32) - steel) * rust[..., None]
    lit = np.clip(.55 + (grey - soft(grey, 25)) * 2.2, .25, 1.1) * (1 - .6 * groove) * (.55 + .45 * shade) + .35 * ridge; brass = lit[..., None] * np.array(k["gold"], np.float32); dull = (.15 + .6 * s(.45, .62, 1 - patch)) * (1 - .8 * s(.38, .5, sat)); brass = brass + (lit[..., None] * np.array((.36, .30, .20), np.float32) - brass) * dull[..., None]
    heat = np.clip(.75 * s(.1, .75, g) + .35 * s(.35, .95, r) + .40 * groove + .30 * s(.75, .2, ao) - .16 * ridge - .22 * s(.52, .68, patch), 0, 1); stops = np.array([(.26, .03, .015), (.78, .11, .03), (1, .40, .06), (1, .78, .30)], np.float32); i = np.clip(heat * 3, 0, 2.999); j = i.astype(int); t = (i - j)[..., None]; ember = (stops[j] * (1 - t) + stops[j + 1] * t) * (.62 + .38 * shade[..., None]) * (1 + .8 * line[..., None])
    out = steel + (brass - steel) * gold[..., None]; out = out + (ember - out) * fire[..., None]; k["_glow"] = np.clip(fire * (.22 + .9 * heat ** 1.5) * k.get("glow", 1), 0, 1) * ~empty
    o = np.empty_like(orm); o[..., 0] = .35 + .65 * ao ** .8; o[..., 1] = np.clip(.80 - .22 * wear + .12 * rust - .30 * gold * (1 - dull) + .1 * fire, .42, .95); o[..., 2] = np.clip(.30 * wear + .55 * gold, 0, .7) * (1 - fire)          # paint, not metal: black metal mirrors the sky and is grey in the game
    army = k["_army"] if k.get("_army") is not None else 1.; zone = np.stack([army * (1 - gold) * (1 - fire) * (1 - .8 * wear) * (1 - .7 * rust) * s(.15, .45, patch + .25 * (1 - groove)), np.zeros_like(gold), gold], -1) * ~empty[..., None]; return np.clip(np.where(empty[..., None], .02, out), 0, 1).astype(np.float32), o, zone.astype(np.float32)
