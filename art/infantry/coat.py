def coat(rgb, orm, ao, k):
    """Generated pictures (colour sRGB 0..1; roughness in G, metal in B) and the baked shade -> (colour, orm, share of the army's primary, secondary, trim colour). The near-black plates come out navy and too dark for the game:
    their colour is taken back to neutral and the dark lifted; cold edge lines, bone and lenses stay as painted, gold is made brighter: from the player's camera the trim is what one sees of him.
    Plates are paint and not metal, else they mirror the sky and turn blue-grey."""
    import numpy as np
    if k.get("style") == "miner": return miner(rgb, orm, ao, k)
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
