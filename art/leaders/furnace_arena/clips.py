# (anim.py makes the clips by rule; this list only tells build.sh their names)
CLIPS = {}
CLIPS["idle_1"] = 240       # the maw breathes, the banners sway
CLIPS["idle_toll"] = 96     # full: it chews, lava slops over
CLIPS["build_1"] = 150      # shown by how far the building is, not by the clock
CLIPS["fill_1"] = 30        # only the fire: shown by how full the meter is (places only, Stages.cs)
CLIPS["die_1"] = 170        # the furnace bursts, the tower breaks in two; worked out by Blender's rigid bodies
