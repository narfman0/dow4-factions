"""A figure file. {"like": "chaos_marine", ...}: another man of the same squad, everything as in that file but the lines given here; "coat" only adds to that file's."""
import json, os


def read(path):
    d = json.load(open(path)); base = d.pop("like", None)
    if not base: return d
    b = read(os.path.join(os.path.dirname(os.path.abspath(path)), base + ".json")); return {**b, **d, "coat": {**b.get("coat", {}), **d.get("coat", {})}}
