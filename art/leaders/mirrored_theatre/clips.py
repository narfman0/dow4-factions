# (anim.py makes the clips by rule; this list only tells build.sh their names)
CLIPS = {}
CLIPS["idle_1"] = 240       # the masks nod, hardly
CLIPS["idle_toll"] = 96     # full: the masks rock in time, the pipes blow, the mirrors flash one after the other
CLIPS["build_1"] = 150      # shown by how far the building is, not by the clock
CLIPS["fill_1"] = 60        # only the light: shown by how full the meter is (places only, Stages.cs)
CLIPS["die_1"] = 170        # masks and pipes come down, the walls break and go over; worked out by Blender's rigid bodies
