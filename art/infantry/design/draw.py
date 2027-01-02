"""Design pictures from words: draw.py [--edit <our own picture.png>] <x.txt> ... -> x.png beside each text (Gemini API, 0.14 dollars each, counted in the
concept app's monthly limit). Skips what is there. No picture of a miniature, another game or a present model goes in."""
import sys
from pathlib import Path
H = Path.home(); sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/concepts"))
from gemini import Gemini
a = sys.argv[1:]; src = Path(a.pop(1)).read_bytes() if a[0] == "--edit" else None; a = a[1:] if a[0] == "--edit" else a
for f in map(Path, a):
    out = f.with_suffix(".png")
    if out.exists(): print(out, "there already"); continue
    g = Gemini(H / ".config/dow4-concepts/gemini.key", 20.0, H / ".cache/dow4-build/concepts/gemini-spend.json")
    try: out.write_bytes(g.draw(f.parent, f.read_text(), src)); print(out, "spent this month", g.spent(), flush=True)
    except Exception as e: print(out, "FAILED", repr(e)[:300], flush=True)
