import io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
race, model = sys.argv[1:3]
views = (sys.argv[3] if len(sys.argv) > 3 else "game,close,front,back").split(",")
base = os.environ.get("VIEWER", "http://127.0.0.1:8799")
out = f"{os.environ.get('DOW4_WS') or os.path.expanduser('~/workspace')}/dow4-{race}/out/remake/{model}"
os.makedirs(out, exist_ok=True)
W, H = 1500, 660
with sync_playwright() as p:
    exe = sorted(__import__("glob").glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))[-1]
    b = p.chromium.launch(executable_path=exe, headless=True, args=["--use-angle=gl-egl", "--ignore-gpu-blocklist", "--enable-gpu"])
    g = b.new_page(viewport={"width": W, "height": H})
    err = []
    g.on("pageerror", lambda e: err.append(str(e)))
    g.goto(f"{base}/viewer/compare.html?a=dow4-factions/{race}&b=dow4-factions/{race}-remake&shot=1#{model}.glb")
    try:
        g.wait_for_function("window.compareReady === true", timeout=120000)
    except Exception:
        sys.exit("viewer did not draw: " + "; ".join(err)[:600])
    P = []
    for v in views:
        g.evaluate(f"compareView('{v}')")
        P.append(Image.open(io.BytesIO(g.screenshot())).convert("RGB"))
    if os.environ.get("GLINFO"):
        print(g.evaluate("(()=>{const c=document.createElement('canvas').getContext('webgl');const e=c.getExtension('WEBGL_debug_renderer_info');return c.getParameter(e.UNMASKED_RENDERER_WEBGL)})()"))
    b.close()
im = Image.new("RGB", (W, H * len(P)))
for i, q in enumerate(P):
    im.paste(q, (0, i * H))
im.save(f"{out}/compare.jpg", quality=88)
print(f"SHOT {out}/compare.jpg ({', '.join(views)}; before left, after right)")
