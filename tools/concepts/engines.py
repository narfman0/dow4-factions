"""Image engines for the concept review app: ComfyUI client, graphs, the neutral dummy figure.

Only standard library plus Pillow. Model file names are those on the owner's GPU box; change them in MODELS.
"""
from __future__ import annotations

import io
import json
import time
import urllib.error
import urllib.request
import uuid

from PIL import Image, ImageDraw

MODELS = {
    "sdxl": "juggernautXL_v9.safetensors",
    "qwen_unet": "qwen_image_edit_2509_fp8_e4m3fn.safetensors",
    "qwen_clip": "qwen_2.5_vl_7b_fp8_scaled.safetensors",
    "qwen_vae": "qwen_image_vae.safetensors",
}

STYLE = (". Full body from head to feet, one single figure, front view, standing straight in an A-pose with the arms a little "
         "away from the body, neutral even studio lighting, plain white background, detailed science fiction game "
         "concept art, crisp hard-surface detail, no text, no logo, no ground, no shadow")
STYLE_OBJECT = (". The whole object, one single object, three-quarter front view from slightly above, isolated on a pure white "
                "background like a product render, neutral even studio lighting, detailed science fiction game concept art, "
                "crisp hard-surface detail, no people, no text, no logo, no ground, no shadow")
# The fast model reads the start of a prompt hardest, so what frames the picture goes first, then the brief, then colours.
HEAD = "science fiction game character concept art, full body, front view, A-pose, plain white background, "
HEAD_OBJECT = "science fiction game vehicle concept art, the whole object in frame, three-quarter front view, plain white background, "
HEAD_REDRAW = "science fiction game concept art, plain white background, "
TAIL = ", even studio lighting, no text, no ground, no shadow"
DETAIL = ", intricate, highly detailed, sharp focus, fine surface detail, weathered metal, rivets, scratches"
NEGATIVE = ("text, watermark, logo, signature, several figures, crowd, cropped, cut off feet, cut off head, action pose, "
            "scenery, landscape, dark background, grey background, picture frame, border, vignette, blurry, lowres")

# Turnaround views drawn from an approved concept (image 1 = the concept).
VIEWS = {
    "front": "Redraw this exact design standing in a neutral A-pose, seen exactly from the front, facing the camera, arms "
             "hanging a little away from the body, legs straight and slightly apart. Keep the same design, armour, gear and "
             "every colour.",
    "back": "Show this exact design from directly behind, seen from the back, standing in the same A-pose. Keep the same "
            "armour, gear and every colour; show the back of the helmet, the backpack and the back plates.",
    "left": "Show this exact design in a pure side view, facing left, same A-pose, same armour, gear and colours.",
    "right": "Show this exact design in a pure side view, facing right, same A-pose, same armour, gear and colours.",
}
VIEW_STYLE = " Full body, head to feet, plain white background, even lighting, no text, no extra objects, no shadow."


class ComfyError(RuntimeError):
    pass


class Comfy:
    def __init__(self, url: str):
        self.url = url.rstrip("/")

    def _open(self, path: str, data: bytes | None = None, ctype: str = "application/json", timeout: float = 60):
        req = urllib.request.Request(self.url + path, data=data, headers={"Content-Type": ctype} if data is not None else {})
        try:
            return urllib.request.urlopen(req, timeout=timeout).read()
        except urllib.error.HTTPError as e:
            raise ComfyError(f"{path}: HTTP {e.code} {e.read()[:600].decode('utf-8', 'replace')}") from e
        except (urllib.error.URLError, OSError) as e:
            raise ComfyError(f"{path}: {e}") from e

    def stats(self) -> dict | None:
        try:
            d = json.loads(self._open("/system_stats", timeout=4))
            dev = (d.get("devices") or [{}])[0]
            return {"vram_free_gb": round(dev.get("vram_free", 0) / 2**30, 1), "vram_total_gb": round(dev.get("vram_total", 0) / 2**30, 1)}
        except (ComfyError, ValueError):
            return None

    def free(self) -> None:
        self._open("/free", json.dumps({"unload_models": True, "free_memory": True}).encode())

    def upload(self, im: Image.Image, name: str) -> str:
        buf = io.BytesIO()
        im.convert("RGB").save(buf, "PNG")
        b = uuid.uuid4().hex
        body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n'.encode()
                + buf.getvalue()
                + f'\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n'.encode())
        return json.loads(self._open("/upload/image", body, f"multipart/form-data; boundary={b}"))["name"]

    def run(self, graph: dict, timeout: float = 900, should_stop=lambda: False) -> bytes:
        """Queue one graph, wait, return the first saved image as PNG bytes."""
        pid = json.loads(self._open("/prompt", json.dumps({"prompt": graph, "client_id": uuid.uuid4().hex}).encode()))["prompt_id"]
        end = time.time() + timeout
        while True:
            hist = json.loads(self._open(f"/history/{pid}"))
            if pid in hist:
                break
            if time.time() > end or should_stop():
                try:
                    self._open("/interrupt", b"{}")
                    self._open("/queue", json.dumps({"delete": [pid]}).encode())
                except ComfyError:
                    pass
                raise ComfyError("stopped" if should_stop() else "timed out")
            time.sleep(1.0)
        h = hist[pid]
        if h.get("status", {}).get("status_str") != "success":
            raise ComfyError("generation failed: " + json.dumps(h.get("status", {}))[:800])
        for node in h.get("outputs", {}).values():
            for im in node.get("images", []):
                q = f"/view?filename={im['filename']}&subfolder={im.get('subfolder', '')}&type={im.get('type', 'output')}"
                return self._open(q, timeout=120)
        raise ComfyError("no image in the result")


BUILDS = {  # heads tall; half widths of shoulders, waist, hips and limb radii in head heights; crotch as a share of the height
    "human": dict(hh=7.5, sh=0.80, waist=0.52, hip=0.62, arm=0.19, leg=0.27, crotch=0.50),
    "marine": dict(hh=7.0, sh=1.12, waist=0.70, hip=0.78, arm=0.29, leg=0.38, crotch=0.50),
    "stocky": dict(hh=5.2, sh=0.98, waist=0.74, hip=0.80, arm=0.27, leg=0.35, crotch=0.57),
    "heavy": dict(hh=6.2, sh=1.38, waist=0.88, hip=0.92, arm=0.37, leg=0.46, crotch=0.52),
}


def dummy(build: str = "human", size: int = 1024) -> Image.Image:
    """Our own neutral A-pose figure in plain grey: gives build, pose and framing, no design."""
    import math
    k = BUILDS.get(build, BUILDS["human"])
    im = Image.new("RGB", (size, size), "white")
    d = ImageDraw.Draw(im)
    g = (150, 150, 155)
    s = size / 1024
    top, total, cx = 62 * s, 900 * s, size / 2
    h = total / k["hh"]                        # one head height

    def cap(a, b, r):
        d.line([a, b], fill=g, width=int(2 * r))
        for q in (a, b):
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=g)

    d.ellipse([cx - 0.39 * h, top, cx + 0.39 * h, top + h], fill=g)                       # head
    y_sh, y_cr = top + 1.42 * h, top + k["crotch"] * total
    y_waist = y_sh + 0.62 * (y_cr - y_sh)
    d.rectangle([cx - 0.2 * h, top + 0.85 * h, cx + 0.2 * h, y_sh], fill=g)                # neck
    d.polygon([(cx - k["sh"] * h, y_sh - 0.12 * h), (cx + k["sh"] * h, y_sh - 0.12 * h), (cx + k["sh"] * h, y_sh + 0.3 * h),
               (cx + k["waist"] * h, y_waist), (cx + k["hip"] * h, y_cr), (cx - k["hip"] * h, y_cr), (cx - k["waist"] * h, y_waist),
               (cx - k["sh"] * h, y_sh + 0.3 * h)], fill=g)                                 # chest, waist, hips
    arm_len, ang = 0.36 * total, math.radians(21)
    for sd in (-1, 1):
        ra = k["arm"] * h
        sx, sy = cx + sd * (k["sh"] * h + 0.35 * ra), y_sh + 0.25 * h
        ex, ey = sx + sd * math.sin(ang) * arm_len * 0.48, sy + math.cos(ang) * arm_len * 0.48
        wx, wy = ex + sd * math.sin(ang * 0.7) * arm_len * 0.46, ey + math.cos(ang * 0.7) * arm_len * 0.46
        cap((sx, sy), (ex, ey), ra)
        cap((ex, ey), (wx, wy), ra * 0.85)
        d.ellipse([wx - ra * 0.95, wy, wx + ra * 0.95, wy + ra * 2.3], fill=g)             # hand
        rl = k["leg"] * h
        hx = cx + sd * (k["hip"] * h - rl * 0.95)
        y_ft = top + total - rl * 0.55
        kx, ky = hx + sd * 0.06 * h, y_cr + 0.5 * (y_ft - y_cr)
        cap((hx, y_cr - 0.1 * h), (kx, ky), rl)
        cap((kx, ky), (kx + sd * 0.03 * h, y_ft - rl * 0.5), rl * 0.82)
        fx = kx + sd * 0.03 * h
        d.rounded_rectangle([fx - rl * 1.05, y_ft - rl * 0.45, fx + rl * 1.05, top + total], rl * 0.35, fill=g)   # foot
    return im


def sdxl_graph(prompt: str, seed: int, w: int = 896, h: int = 1152, steps: int = 28, cfg: float = 5.5,
               init: str | None = None, denoise: float = 1.0, hires: float = 0.0) -> dict:
    g = {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": MODELS["sdxl"]}},
        "pos": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": prompt}},
        "neg": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": NEGATIVE}},
        "ks": {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": ["pos", 0], "negative": ["neg", 0], "latent_image": ["lat", 0],
                                                    "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "dpmpp_2m", "scheduler": "karras",
                                                    "denoise": denoise}},
        "dec": {"class_type": "VAEDecode", "inputs": {"samples": ["ks", 0], "vae": ["ck", 2]}},
        "save": {"class_type": "SaveImage", "inputs": {"images": ["dec", 0], "filename_prefix": "dow4-concepts/sdxl"}},
    }
    if init:
        g["img"] = {"class_type": "LoadImage", "inputs": {"image": init}}
        g["lat"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["img", 0], "vae": ["ck", 2]}}
    else:
        g["lat"] = {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}}
    if hires:   # second pass: enlarge the picture and sample it again lightly, which is where the fine detail comes from
        g["up"] = {"class_type": "ImageScaleBy", "inputs": {"image": ["dec", 0], "upscale_method": "lanczos", "scale_by": hires}}
        g["lat2"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["up", 0], "vae": ["ck", 2]}}
        g["ks2"] = {"class_type": "KSampler", "inputs": {**g["ks"]["inputs"], "latent_image": ["lat2", 0], "denoise": 0.4, "steps": 18}}
        g["dec2"] = {"class_type": "VAEDecode", "inputs": {"samples": ["ks2", 0], "vae": ["ck", 2]}}
        g["save"]["inputs"]["images"] = ["dec2", 0]
    return g


def blob(size: int = 1024) -> Image.Image:
    """A plain grey lump in the middle of a white square: it sets the frame for an object (whole, centred, white ground), no design."""
    im = Image.new("RGB", (size, size), "white")
    d = ImageDraw.Draw(im)
    g = (150, 150, 155)
    d.rounded_rectangle([size * 0.16, size * 0.34, size * 0.84, size * 0.72], size * 0.09, fill=g)
    d.rounded_rectangle([size * 0.36, size * 0.24, size * 0.66, size * 0.40], size * 0.05, fill=g)
    return im


def cutout(im: Image.Image, size: int = 1024, margin: float = 0.08) -> Image.Image:
    """A picture with transparency, cut to its subject and set on a white square: the subject fills the frame."""
    im = im.convert("RGBA")
    box = im.getbbox()
    if box:
        im = im.crop(box)
    side = max(8, int(max(im.size) * (1 + 2 * margin)))
    bg = Image.new("RGBA", (side, side), "white")
    bg.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    return bg.convert("RGB").resize((size, size), Image.LANCZOS)


def qwen_graph(prompt: str, seed: int, image: str, steps: int = 20, cfg: float = 4.0) -> dict:
    return {
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": MODELS["qwen_unet"], "weight_dtype": "default"}},
        "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODELS["qwen_clip"], "type": "qwen_image", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": MODELS["qwen_vae"]}},
        "img": {"class_type": "LoadImage", "inputs": {"image": image}},
        "scale": {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": ["img", 0], "upscale_method": "lanczos", "megapixels": 1.0,
                                                                         "resolution_steps": 8}},
        "pos": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["clip", 0], "prompt": prompt, "vae": ["vae", 0], "image1": ["scale", 0]}},
        "neg": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["clip", 0], "prompt": "", "vae": ["vae", 0], "image1": ["scale", 0]}},
        "lat": {"class_type": "VAEEncode", "inputs": {"pixels": ["scale", 0], "vae": ["vae", 0]}},
        "aura": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["unet", 0], "shift": 3.0}},
        "ks": {"class_type": "KSampler", "inputs": {"model": ["aura", 0], "positive": ["pos", 0], "negative": ["neg", 0], "latent_image": ["lat", 0],
                                                    "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "euler", "scheduler": "simple",
                                                    "denoise": 1.0}},
        "dec": {"class_type": "VAEDecode", "inputs": {"samples": ["ks", 0], "vae": ["vae", 0]}},
        "save": {"class_type": "SaveImage", "inputs": {"images": ["dec", 0], "filename_prefix": "dow4-concepts/qwen"}},
    }
