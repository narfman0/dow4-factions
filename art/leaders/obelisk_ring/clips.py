# (anim.py makes the clips by rule; this list only tells build.sh their names)
CLIPS = {}
CLIPS["idle_1"] = 240       # the rings turn round the crystal, the flames flicker
CLIPS["idle_full"] = 192    # full: nine lines of light meet in the crystal, the stones turn in the air
CLIPS["build_1"] = 180      # shown by how far the building is, not by the clock: platform, rocks, crystal, then one stone after another comes down on its socket
CLIPS["fill_1"] = 90        # only stones and lights: shown by how full the meter is; one after another they light up and rise
CLIPS["die_1"] = 170        # the crystal bursts, the stones break and fall, the platform comes apart; stones worked out by Blender's rigid bodies
