"""Local integration check: python3 -B tools/test_dow2_cards.py REPO (writes only in a temporary directory)."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
HEADS = {"broodlord", "hive_tyrant", "swarmlord", "zoanthrope"}


def check(repo, tmp):
    names = json.loads((HERE / "dow2.json").read_text())["tyr"]["models"].keys()
    assert len(names) == 31
    models = tmp / "out/override/models"
    models.mkdir(parents=True)
    (tmp / "out/dow2").symlink_to(repo / "out/dow2", target_is_directory=True)
    for name in names:
        shutil.copyfile(repo / f"out/override/models/{name}.json", models / f"{name}.json")
    (models / "unrelated.json").write_text("not an input")
    cmd = [sys.executable, "-B", str(HERE / "dow2_cards.py"), str(tmp)]
    cards = tmp / "out/override/cards"
    # A partial conversion should not leave a mixture of old and new pictures.
    late = models / f"{list(names)[-1]}.json"
    spec = late.read_bytes()
    late.unlink()
    failure = subprocess.run(cmd, capture_output=True, text=True)
    assert failure.returncode and late.name in failure.stderr, failure.stderr
    assert not list(cards.rglob("*.png")), "partial output on missing model"
    late.write_bytes(spec)
    subprocess.run(cmd, check=True)
    want = {f"{prefix}{name}.png" for prefix in ("", "cut/") for name in names}
    want.update(f"lobby/{name}.png" for name in HEADS)
    want.add("faction.png")
    assert {p.relative_to(cards).as_posix() for p in cards.rglob("*.png")} == want
    for path in sorted(want):
        with Image.open(cards / path) as im:
            cut = path.startswith("cut/")
            assert im.size == ((384, 384) if cut else (256, 256)), path
            assert im.mode == ("RGBA" if cut or path == "faction.png" else "RGB"), path
            if im.mode == "RGBA":
                assert im.getchannel("A").getextrema() == (0, 255), path
                x, y, r, b = im.getbbox()
                assert x > 0 and y > 0 and r < im.width and b < im.height, path
                assert max(r - x, b - y) > im.width * .85, path
            assert im.convert("L").getextrema()[1] > 100, path
            if path.startswith("lobby/"):
                # The lobby crops the sides. The small central square needs the
                # face (light bone), not just the crest and plum backdrop.
                hist = im.convert("L").crop((96, 96, 160, 160)).histogram()
                assert sum(hist[165:]) > .12 * sum(hist), f"face outside lobby crop: {path}"
            if cut:
                mask = im.getchannel("A").point(lambda a: 255 if a > 128 else 0)
                hist = im.convert("L").histogram(mask)
                assert sum(hist[:48]) < .5 * sum(hist), f"too dark: {path}"
                assert sum(hist[250:]) < .04 * sum(hist), f"highlights clipped: {path}"
    original = {path: (cards / path).read_bytes() for path in want}
    assert len(set(original.values())) == len(want), "duplicate images"
    (cards / "faction.png").write_bytes(b"stale")
    subprocess.run(cmd, check=True)
    for path, png in original.items():
        assert (cards / path).read_bytes() == png, f"non-reproducible: {path}"
    print("All 67 Retribution pictures checked, byte-identical on rebuild")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        check(Path(sys.argv[1]).resolve(), Path(folder))
