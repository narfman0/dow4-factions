# (anim.py makes the clips by rule; this list only tells build.sh their names)
CLIPS = {}
CLIPS["idle_1"] = 240       # the crown hangs over the altar and turns a little, its fire flickers
CLIPS["idle_toll"] = 96     # full: the crown rises and turns, the fire stands high
CLIPS["build_1"] = 150      # shown by how far the building is, not by the clock
CLIPS["fill_1"] = 64        # only the streams and pillars of light: shown by how full the meter is (places only, Stages.cs)
CLIPS["die_1"] = 170        # the crown falls, the altar bursts, the towers topple; worked out by Blender's rigid bodies
