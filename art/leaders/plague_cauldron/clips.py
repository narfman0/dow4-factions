# (anim.py makes the clips by rule; this list only tells build.sh their names)
CLIPS = {}
CLIPS["idle_1"] = 240       # the bells sway, bubbles rise and burst, the fires on the stairs flicker
CLIPS["idle_toll"] = 96     # full: the great bell tolls, the slime boils
CLIPS["build_1"] = 180      # shown by how far the building is, not by the clock: vat piece by piece, ribs, clasp, bells, chains, slime
CLIPS["fill_1"] = 60        # only the slime and what runs out of the pipes: shown by how full the meter is
CLIPS["die_1"] = 170        # the ribs break, the bell falls into the vat, the vat bursts and runs out; worked out by Blender's rigid bodies
