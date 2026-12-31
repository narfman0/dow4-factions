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


def dummy(build: str = "stocky", size: int = 1024) -> Image.Image:
    """Our own neutral A-pose figure made of grey capsules: gives pose, proportions and framing, no design."""
    k = {"stocky": dict(head=80, torso_w=170, torso_top=290, torso_bot=610, sh=185, arm=52, leg=66, hip=90, knee=760, foot=880, top=120),
         "human": dict(head=62, torso_w=120, torso_top=215, torso_bot=520, sh=135, arm=36, leg=46, hip=62, knee=720, foot=900, top=80),
         "heavy": dict(head=70, torso_w=215, torso_top=230, torso_bot=600, sh=235, arm=66, leg=80, hip=110, knee=750, foot=890, top=80)}[build]
    s = size / 1024
    im = Image.new("RGB", (size, size), "white")
    d = ImageDraw.Draw(im)
    g = (150, 150, 155)
    cx = size // 2

    def P(x, y):
        return (cx + x * s, y * s)

    def cap(a, b, r):
        r *= s
        d.line([a, b], fill=g, width=int(2 * r))
        for p in (a, b):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=g)

    h = k["head"]
    d.ellipse([*P(-h, k["top"]), *P(h, k["top"] + 2 * h)], fill=g)
    d.rounded_rectangle([*P(-k["torso_w"], k["torso_top"]), *P(k["torso_w"], k["torso_bot"])], 70 * s, fill=g)
    for sd in (-1, 1):
        sh, a = k["sh"], k["arm"]
        cap(P(sd * sh, k["torso_top"] + 40), P(sd * (sh + 80), k["torso_top"] + 190), a)
        cap(P(sd * (sh + 80), k["torso_top"] + 190), P(sd * (sh + 115), k["torso_top"] + 330), a - 6)
        d.ellipse([*P(sd * (sh + 115) - 50, k["torso_top"] + 320), *P(sd * (sh + 115) + 50, k["torso_top"] + 420)], fill=g)
        cap(P(sd * k["hip"], k["torso_bot"]), P(sd * (k["hip"] + 15), k["knee"]), k["leg"])
        cap(P(sd * (k["hip"] + 15), k["knee"]), P(sd * (k["hip"] + 20), k["foot"]), k["leg"] - 8)
        d.rounded_rectangle([*P(sd * (k["hip"] + 20) - 75, k["foot"] - 10), *P(sd * (k["hip"] + 20) + 75, k["foot"] + 60)], 25 * s, fill=g)
    return im


def sdxl_graph(prompt: str, seed: int, w: int = 896, h: int = 1152, steps: int = 28, cfg: float = 5.5,
               init: str | None = None, denoise: float = 1.0) -> dict:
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
    return g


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
