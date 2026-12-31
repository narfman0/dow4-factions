"""The pictures of the Ork meter that a pack with a word of its own has to replace. No packages needed: retribution.py runs without them."""
SLOTS = ("W", "A1", "A2", "A3", "G", "H", "Exclamation")
EMBLEMS = ("ORK_HUD_RESOURCE_HEADER", "ORK_HUD_STRATAGEMS_HEADICON", "ORK_HUD_TLS_LOGO")
NEEDED = {"WAAAGH_BG", "WAAAGH_Overlay", *EMBLEMS,
          *(n.format(s) for s in SLOTS for n in ("WAAAGH_LetterFill_{}", "WAAAGH!_LetterFill_{}_BG", "WAAAGH!_LetterFill_{}_Overlay"))}
