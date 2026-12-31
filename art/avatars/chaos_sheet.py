#!/usr/bin/python3
"""The four sheets with all drafts of chaos_drafts.py:  chaos_sheet.py <picture folder> <out folder> [pack...]
Heights and widths are the ones chaos_drafts.py prints (BUILT lines); labels sit where its line pictures put the models."""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; W = 2400; BG, FG, DIM = (20, 21, 23), (238, 236, 230), (178, 178, 172)
FONT = {b: next(f for p in (["*Sans-Bold.ttf", "*Sans*Bold*.ttf"] if b else ["*Sans-Regular.ttf", "*Sans*Regular*.ttf"]) for f in sorted(glob.glob("/usr/share/fonts/**/" + p, recursive=True)) if "Mono" not in f and "Italic" not in f and "Condensed" not in f) for b in (False, True)}
def font(s, bold=False): return ImageFont.truetype(FONT[bold], s)
DIST, LENS = 105.0, 48.5                                         # camera of the line pictures

# pack: title, colour, avatar, building, primarch, troops, (letter, name, size, two lines) x 3, the same for the buildings, suggestion and why
PACKS = dict(
    we=("World Eaters", (255, 120, 50), "The Unquenched", "Furnace Arena", "Angron 10.5 m", "Berzerkers 3 m",
        [("The Stoker", "11 m wide", "A walking boiler. The round gate fills his", "chest, chimneys burn on his back."),
         ("The Walking Gate", "12 m wide", "Tall and lean. The chest is one tall gate, a", "fire burns in place of a head. Long sickles."),
         ("The Crucible", "12 m wide", "Shoulders and head are one bowl of molten", "iron. It runs over, down past the gate.")],
        [("The Ring of Chimneys", "10.5 m high", "Round floor, a wall set with skulls,", "eight chimneys. From above close to the pit."),
         ("The Iron Maw", "13 m high", "A furnace with its mouth open to the sky,", "a tongue of fire runs onto the floor."),
         ("The Closed Fist", "10.5 m high", "Nine great blades bend over the floor,", "fire hangs in the middle.")],
        "C", "the burning bowl is what you see first, and it looks the same from every side.", "2", "no other building of the pack has this shape, and the fire can grow with every squad."),
    ts=("Thousand Sons", (90, 175, 255), "The Unblinking", "Ring of Obelisks", "Magnus 8 m", "Rubric Marines 3 m",
        [("The Hollow Pilgrim", "14.5 m wide", "A tall open robe with only light inside,", "the splinters circle its hips."),
         ("The Risen Sun", "14.5 m wide", "The splinters stand behind it like rays.", "Six hands of light."),
         ("The Open Eye", "15.5 m wide", "The splinters lie round its shoulders: from", "above ring and hood are one great eye.")],
        [("The Nine", "11 m high", "Nine equal stones float round", "a pillar of light."),
         ("The Broken Needle", "17 m high", "One huge stone in floating pieces,", "six small ones lean away from it."),
         ("The Winding Stair", "15 m high", "The stones climb in a spiral,", "each larger than the last.")],
        "C", "the name is the shape. Seen from above it is an eye, and the ring shows from every side.", "1", "it is the plain ring of the plan, and the stones can light up one after another."),
    ec=("Emperor's Children", (255, 110, 185), "The Final Encore", "Mirrored Theatre", "Fulgrim 10.8 m", "Noise Marines 3 m",
        [("The Soprano", "18 m wide", "Rears up like a cobra, two wide wings,", "one great smiling mask."),
         ("The Trio", "13 m wide", "One body, three necks, three masks: one", "weeps, one screams, one smiles."),
         ("The Last Bow", "14.5 m wide", "The wings make one great fan of mirrors,", "masks sit in it like a peacock's eyes.")],
        [("The Shell", "12 m high", "Half a shell of long mirrors", "leans over the stage."),
         ("The Hall of Mirrors", "11.5 m high", "Seven tall mirrors with masks stand round", "the stage and look at it."),
         ("The Grand Proscenium", "13.5 m high", "Gilded arch, drawn curtains, a broken", "round mirror hangs over the stage.")],
        "C", "fan and masks are the clearest from above. The wings of A would stick in walls: narrow passages are 14 m.", "2", "the mirrors face the camera, and one after another can light up."),
    bl=("Chaos Space Marines (Black Legion)", (255, 205, 80), "The Fourfold", "Altar of the Four", "Abaddon 5.6 m", "Chaos Marines 3 m",
        [("The Pillar King", "11.5 m wide", "One great head with four faces under a", "crown. Black cloak, sceptre and blade."),
         ("The Hollow Crown", "13 m wide", "No head: the crown rides on the shoulders,", "each side of the body is a huge face."),
         ("The Quartered Lord", "15.5 m wide", "Four arms with four weapons, each arm", "in the colour of one god.")],
        [("The Four Stairs", "11 m high", "A stepped altar. On each side the light of", "one god runs down the stairs."),
         ("The Crossing", "9 m high", "Four arms, at the end of each stands", "a small shrine of one god."),
         ("The Four Horns", "14 m high", "Four black horns lean together,", "the crown is chained between them.")],
        "B", "the faces are large enough to read, and the four fires in the crown show from every side.", "1", "all four gods are clear from above, and each squad can light one stair."))


def sheet(pack):
    title, hot, avatar, building, primarch, troops, As, Ts, sa, wa, st, wt = PACKS[pack]; im = Image.new("RGB", (W, 6000), BG); d = ImageDraw.Draw(im); y = 34
    d.text((40, y), f"{title}: drafts for the avatar and its building", FG, font(60, True)); y += 82; d.text((40, y), "Rough shapes to choose from, not finished models. Pick one letter and one number.", DIM, font(38)); y += 78
    for head, sub, names, items, line, X, cx, pick, why, ratio, px, tx in (
            (avatar, "12 m high, all three", "ABC", As, "line_avatars", (-29.6, -13.8, 1.8), 0, sa, wa, 0.98, (14.8, 0.02), (14.8, 0.93)),
            (building, "heights are proposals (headquarters 16.5 m, Daemon Pit 12 m)", "123", Ts, "line_towers", (-29, -10, 9), 0, st, wt, 1.30, (0.5, 0.955), (10, 0.955))):
        files = ("a", "b", "c") if names == "ABC" else ("t1", "t2", "t3"); d.text((40, y), head, hot, font(54, True)); d.text((40 + d.textlength(head, font(54, True)) + 30, y + 14), sub, DIM, font(38)); y += 84
        for i, (f, (name, size, *text)) in enumerate(zip(files, items)):
            w = W // 3 - 8; p = Image.open(f"{D}/{pack}/{f}_q.png").convert("RGB").resize((w, w), Image.LANCZOS); x = i * (W // 3) + 4; im.paste(p, (x, y))
            if names == "ABC":                                    # the same from behind, as the player sees his own
                q = Image.open(f"{D}/{pack}/{f}_behind.png").convert("RGB"); s = q.width; q = q.crop((int(s * .10), int(s * .06), int(s * .90), int(s * .86))).resize((236, 236), Image.LANCZOS); im.paste(q, (x + w - 246, y + 10)); d.rectangle((x + w - 247, y + 9, x + w - 10, y + 246), outline=DIM, width=2); d.text((x + w - 238, y + 212), "from behind", FG, font(25), stroke_width=3, stroke_fill=(0, 0, 0))
            if names[i] == pick: d.rectangle((x + 2, y + 2, x + w - 3, y + w - 3), outline=hot, width=8); t = "my suggestion"; tw = d.textlength(t, font(34, True)); d.rectangle((x + 2, y + 2, x + tw + 40, y + 58), fill=hot); d.text((x + 20, y + 8), t, (15, 15, 15), font(34, True))
            d.text((x + 16, y + w + 12), f"{names[i]}   {name}", hot if names[i] == pick else FG, font(44, True)); d.text((x + 16, y + w + 72), size, FG, font(33))
            for k, t in enumerate(text): assert d.textlength(t, font(33)) < w - 10, t; d.text((x + 16, y + w + 114 + 42 * k), t, DIM, font(33))
        y += w + 222; t = f"I suggest {pick}: {why}"; assert d.textlength(t, font(36, True)) < W - 60, t; d.text((40, y), t, hot, font(36, True)); y += 62
        d.text((40, y), "The same as the game's camera shows it, on dark ground, for size:", DIM, font(38)); y += 58; p = Image.open(f"{D}/{pack}/{line}.png").convert("RGB"); p = p.resize((W, int(W * p.height / p.width)), Image.LANCZOS); im.paste(p, (0, y))
        for n, xx, up in [(names[i], X[i], 0.02) for i in range(3)] + [("Daemon Pit 12 m", 29.3, 0.02), (primarch, *px), (troops, *tx)]:
            f = font(62 if len(n) == 1 else 34, True); k = W / 2 + (xx - cx) / (DIST * (1.05 if up < 0.5 else 0.92)) * LENS / 36 * W; tw = d.textlength(n, f); d.text((min(max(k - tw / 2, 10), W - tw - 10), y + p.height * up), n, hot if n == pick else FG, f, stroke_width=4, stroke_fill=(0, 0, 0))
        y += p.height + 54
    os.makedirs(OUT, exist_ok=True); path = f"{OUT}/avatars-drafts-{pack}.jpg"; im = im.crop((0, 0, W, y - 20)).resize((1800, int((y - 20) * 0.75)), Image.LANCZOS); im.save(path, quality=84); print(path, *im.size, os.path.getsize(path) // 1024, "kB")


for p in sys.argv[3:] or PACKS: sheet(p)
