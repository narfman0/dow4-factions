"""A figure file. {"like": "chaos_marine", ...}: another man of the same squad, everything as in that file but the lines given here."""
import json, os


def read(path):
    d = json.load(open(path)); base = d.pop("like", None)
    return {**read(os.path.join(os.path.dirname(os.path.abspath(path)), base + ".json")), **d} if base else d
