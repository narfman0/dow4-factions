# (anim.py makes the clips by rule; this list only tells build.sh their names)
CLIPS = {}
CLIPS["idle_1"] = 240       # bells sway, water slops, drops fall
CLIPS["idle_toll"] = 96     # full: the bells ring
CLIPS["build_1"] = 150      # shown by how far the building is, not by the clock
CLIPS["fill_1"] = 30        # only the water: shown by how full the meter is
CLIPS["die_1"] = 170        # it breaks over the pit; worked out by Blender's rigid bodies
