def coat(rgb, orm, ao, k):
    """Generated pictures (colour sRGB 0..1; roughness in G, metal in B) and the baked shade -> (colour, orm, share of the army's primary, secondary, trim colour). The near-black plates come out navy and too dark for the game:
    their colour is taken back to neutral and the dark lifted; cold edge lines, bone and lenses stay as painted, gold is made brighter: from the player's camera the trim is what one sees of him.
    Plates are paint and not metal, else they mirror the sky and turn blue-grey."""
    import numpy as np
    s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); hi, lo = rgb.max(-1), rgb.min(-1); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; warm = r - b
    gold = s(.10, .20, warm) * s(.14, .26, r) * s(1.02, 1.12, r / np.maximum(g, .01)) * s(1.9, 1.5, r / np.maximum(g, .01)) * s(1.25, 1.55, r / np.maximum(b, .01)); dark = s(.05, .0, warm); plate = dark * s(.62, .40, hi)
    grey = (rgb * (.3, .59, .11)).sum(-1, keepdims=True); flat = (grey + (rgb - grey) * k["keep"]) * np.array(k.get("tint", (1, 1, 1)), np.float32); lifted = k["floor"] + flat * k["lift"] * (1 - .35 * s(.25, .6, grey)); edge = s(.26, .46, grey); lifted = lifted * (1 - edge) + (grey + (rgb - grey) * .7) * edge; out = rgb + (np.clip(lifted, 0, 1) - rgb) * dark[..., None]
    out = out * (1 - gold[..., None]) + np.clip(rgb * k["gold"], 0, 1) * gold[..., None]
    o = np.empty_like(orm); o[..., 0] = .35 + .65 * ao ** .8; o[..., 1] = np.clip(orm[..., 1], .42, 1) * (1 - dark) + dark * .62; o[..., 1] = o[..., 1] * (1 - gold) + .40 * gold; o[..., 2] = np.clip(orm[..., 2], 0, .7) * (1 - dark) * (1 - gold) + .55 * gold
    empty = hi < .004; plate = plate * ~empty; zone = np.stack([plate, np.zeros_like(plate), gold * ~empty], -1); return np.clip(np.where(empty[..., None], .02, out), 0, 1), o, zone
