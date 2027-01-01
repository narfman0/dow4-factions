#!/usr/bin/env python3
"""Concept review: a small web app that keeps drawing concept pictures for a pack's units and lets the owner say yes or no to each.

    /usr/bin/python3 tools/concepts/server.py --pack ~/workspace/dow4-chaos [--pack <another>] [--comfy http://127.0.0.1:18188]

Units and their briefs are seeded from <pack>/art/concepts.json; everything made (pictures, votes, edited briefs) lives in
--data (default ~/.cache/dow4-build/concepts)/<pack id> and never in a repository. See README.md beside this file.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import mimetypes
import os
import random
import subprocess
import threading
import time
import traceback
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from PIL import Image

import engines
from antigravity import AgyError, Antigravity
from gemini import Gemini, Source

HERE = Path(__file__).resolve().parent
SOURCES = ("brief", "dummy", "redraw", "reference", "both")   # what a picture is drawn from; both = own and redrawn in turn
FORMS = {"figure": "Portrait format. Seen exactly from the front, relaxed A-pose. ",
         "object": "Landscape format. Three-quarter front view from slightly above. "}
VIEW_ORDER = ("front", "back", "left", "right")


class Store:
    """All state in one JSON file, guarded by one lock."""

    def __init__(self, data: Path, seed: dict, pack_dir: Path):
        self.dir = data
        self.pack_dir = pack_dir
        self.path = data / "state.json"
        self.lock = threading.RLock()
        (data / "img").mkdir(parents=True, exist_ok=True)
        (data / "thumb").mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            self.s = json.loads(self.path.read_text())
        else:
            self.s = {"pack": seed.get("pack", pack_dir.name), "paused": False, "target_pending": 3, "units": {}, "cands": []}
        self.s["title"] = seed.get("title", self.s["pack"])
        self.s["setting"] = seed.get("setting", "")
        self.s["engine"] = seed.get("engine", "local")                 # "antigravity" = first pictures and changes come from there
        self.s["look"] = self.s.get("look") or seed.get("look", "")    # the shared style text for that engine
        self.s["palette"] = self.s.get("palette") or seed.get("palette", "")
        self.s["reference_credit"] = seed.get("reference_credit", "")
        for u in seed.get("units", []):          # new units in the seed file appear; edited ones keep their edits
            if u["id"] not in self.s["units"]:
                self.s["units"][u["id"]] = {"title": u.get("title", u["id"]), "brief": u.get("brief", ""), "kind": u.get("kind", "figure"),
                                            "build": u.get("build", "human"), "model": u.get("model", u["id"]),
                                            "source": u.get("source", "brief"), "active": bool(u.get("active", False)), "want": 1}
        self.save()

    def save(self):
        with self.lock:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.s, indent=1))
            os.replace(tmp, self.path)

    def cand(self, cid: str) -> dict | None:
        return next((c for c in self.s["cands"] if c["id"] == cid), None)

    def counts(self, unit: str) -> dict:
        out = {"pending": 0, "approved": 0, "rejected": 0}
        for c in self.s["cands"]:
            if c["unit"] == unit:
                out[c["status"]] = out.get(c["status"], 0) + 1
        return out

    def reference(self, unit: str) -> Path | None:
        """The current model's picture, for pictures redrawn from what the pack has today."""
        p = self.pack_dir / "out" / "portraits" / f"{self.s['units'][unit].get('model', unit)}.png"
        return p if p.exists() else None


class Hub:
    """The packs under review; one of them is the current one, and only that one is drawn for."""

    def __init__(self, root: Path, packs: list[Path]):
        self.root = root
        self.stores: dict[str, Store] = {}
        for pack in packs:
            seed = json.loads((pack / "art" / "concepts.json").read_text())
            pid = seed.get("pack", pack.name)
            self.stores[pid] = Store(root / pid, seed, pack)
        self.file = root / "current.txt"
        self.share_file = root / "share.txt"
        self.share = self.share_file.exists()   # the owner allowed drawing beside a running game (fast model only)
        saved = self.file.read_text().strip() if self.file.exists() else ""
        self.cur_id = saved if saved in self.stores else next(iter(self.stores))

    @property
    def cur(self) -> Store:
        return self.stores[self.cur_id]

    def set_share(self, on: bool) -> None:
        self.share = on
        if on:
            self.share_file.write_text("the owner allowed drawing beside a running game\n")
        else:
            self.share_file.unlink(missing_ok=True)

    def switch(self, pid: str) -> bool:
        if pid not in self.stores:
            return False
        self.cur_id = pid
        self.file.write_text(pid)
        return True


class Worker(threading.Thread):
    def __init__(self, hub: Hub, comfy: engines.Comfy, start_cmd: str | None, busy_cmd: str | None, agy: Source | None):
        super().__init__(daemon=True)
        self.agy = agy
        self.hub, self.comfy, self.start_cmd, self.busy_cmd = hub, comfy, start_cmd, busy_cmd
        self.store: Store = hub.cur            # the pack of the step that is running
        self.busy: bool | None = None          # a game runs on the GPU box (None = not known)
        self.busy_at = 0.0
        self.use_hires = True
        self.job: dict | None = None
        self.gpu: dict | None = None
        self.errors: list[dict] = []
        self.last_unit: dict[str, float] = {}
        self.idle_since: float | None = None
        self.freed = True
        self.times: list[float] = []

    # -- what to do next ---------------------------------------------------------------------------------------------------
    def lite(self) -> bool:
        """A game runs and the owner allowed drawing beside it: fast model only, no detail pass."""
        return self.busy is True and self.hub.share

    def cloud(self) -> bool:
        return self.agy is not None and self.store.s.get("engine") == "antigravity"

    def next_cloud_job(self) -> dict | None:
        """The allowance is small: asked-for changes first, then one waiting picture a unit, never a stream."""
        st = self.store
        with st.lock:
            for c in st.s["cands"]:
                if c.get("vary_queued") and c["status"] != "rejected":
                    return {"type": "vary", "cand": c["id"], "unit": c["unit"]}
            free = [uid for uid, u in st.s["units"].items() if u.get("active") and st.counts(uid)["pending"] == 0]
            return {"type": "new", "unit": min(free, key=lambda x: self.last_unit.get(x, 0))} if free else None

    def draw_cloud(self, job: dict) -> dict:
        st = self.store
        uid = job["unit"]
        with st.lock:
            unit = dict(st.s["units"][uid])
            look = st.s.get("look", "")
            parent = dict(st.cand(job["cand"])) if job["type"] == "vary" else None
            said = [c["note"] for c in st.s["cands"] if c["unit"] == uid and c["status"] == "rejected" and c.get("note")][-4:]
        form = FORMS["figure" if unit.get("kind", "figure") == "figure" else "object"]
        folder = st.dir / "agy" / uid
        rec = {"unit": uid, "seed": random.randrange(1, 2**31), "engine": self.agy.name, "source": "brief", "derived_from": ""}
        if parent is not None:
            change = parent.get("change") or "a new variant: same kind of thing, colours, pose and framing, different plates, trim and gear"
            rec.update(parent=parent["id"], derived_from=parent.get("derived_from", ""), source=parent["source"], change=change)
            rec["prompt"] = f"Change this: {change}. Keep everything else as it is, with the same view, framing and plain white background. {look}"
            rec["png"] = self.agy.draw(folder, rec["prompt"], (st.dir / parent["file"]).read_bytes())
        else:
            wish = (" Earlier tries were turned down, take this to heart: " + "; ".join(said) + ".") if said else ""
            rec["prompt"] = f"Picture description: {form}{unit['brief'].strip()}{wish} {look}"
            rec["png"] = self.agy.draw(folder, rec["prompt"])
        return rec

    def cloud_step(self) -> bool:
        """Draw one picture with Antigravity if there is something to draw; needs no GPU box. True = a picture was tried."""
        st = self.store
        self.agy.quota(st.dir)
        if st.s.get("paused") or not self.agy.ready():
            return False
        job = self.next_cloud_job()
        if job is None:
            return False
        t0 = time.time()
        self.job = {**job, "since": t0}
        self.last_unit[job["unit"]] = t0
        try:
            rec = self.draw_cloud(job)
            if job["type"] == "vary":
                with st.lock:
                    c = st.cand(job["cand"])
                    if c is not None:
                        c["vary_queued"] = max(0, int(c.get("vary_queued", 0)) - 1)
            self.add({**rec, "secs": round(time.time() - t0, 1)})
        except AgyError as e:
            self.err(str(e))
        finally:
            self.job = None
            self.agy.quota(st.dir, fresh=True)
        return True

    def next_job(self) -> dict | None:
        st = self.store
        lite = self.lite()
        cloud = self.cloud()
        with st.lock:
            best = None                                  # fresh pictures first: they take seconds and keep the review going
            for uid, u in st.s["units"].items():
                if cloud or not u.get("active") or (lite and u.get("source") == "reference"):
                    continue
                n = st.counts(uid)
                if n["pending"] >= st.s.get("target_pending", 3):
                    continue
                key = (n["pending"], self.last_unit.get(uid, 0))
                if best is None or key < best[0]:
                    best = (key, uid)
            if best:
                return {"type": "new", "unit": best[1]}
            if lite:                                     # the slow model waits until the box is free
                return None
            for c in st.s["cands"]:                      # then the slow model: "more like this" ...
                if c.get("vary_queued") and c["status"] != "rejected" and not cloud:
                    return {"type": "vary", "cand": c["id"], "unit": c["unit"]}
            for c in st.s["cands"]:                      # ... and the four views of every approved picture
                if c["status"] == "approved" and c.get("views_state") == "queued":
                    for v in VIEW_ORDER:
                        if v not in c.get("views", {}):
                            return {"type": "view", "cand": c["id"], "view": v, "unit": c["unit"]}
            return None

    def check_busy(self, fresh: bool = False) -> bool | None:
        """Ask the GPU box whether a game is running there (exit 0 of --busy-cmd = yes). At most every 20 s."""
        if not self.busy_cmd:
            return False
        if fresh or time.time() - self.busy_at > 20:
            self.busy_at = time.time()
            try:
                rc = subprocess.run(self.busy_cmd, shell=True, timeout=12, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
                self.busy = True if rc == 0 else False if rc == 1 else None
            except subprocess.TimeoutExpired:
                self.busy = None
        return self.busy

    def start_gpu(self) -> str:
        """Start the image server on the GPU box. Only ever on the owner's click, and never beside a running game."""
        if not self.start_cmd:
            return "no start command is configured"
        if self.check_busy(fresh=True):
            return "a game is running on the GPU box"
        subprocess.Popen(self.start_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return ""

    def stop_now(self) -> bool:
        return bool(self.store.s.get("paused")) or self.hub.cur is not self.store or (self.check_busy() is True and not self.hub.share)

    # -- drawing ---------------------------------------------------------------------------------------------------------
    def prompt_for(self, unit: dict) -> str:
        style = engines.STYLE if unit.get("kind", "figure") == "figure" else engines.STYLE_OBJECT
        pal = self.store.s.get("palette", "")
        return unit["brief"].strip().rstrip(".") + (". " + pal.strip().rstrip(".") if pal else "") + style

    def fast_prompt(self, unit: dict, redraw: bool = False) -> str:
        """Prompt for the fast model: what frames the picture first (it weighs the start hardest), then the subject by name,
        the brief, then colours. Colours before the brief turned armour into gold plate; a colour can be pressed with (words:1.3).
        A redraw keeps the pose and camera of the picture it starts from, so it gets no pose words."""
        figure = unit.get("kind", "figure") == "figure"
        pal = self.store.s.get("palette", "").strip().rstrip(".")
        pal = pal[len("Colours:"):].strip() if pal.lower().startswith("colours:") else pal
        setting = self.store.s.get("setting", "").strip()
        named = f"{setting} {unit.get('title', '')}, " if setting else ""
        head = engines.HEAD_REDRAW if redraw else engines.HEAD if figure else engines.HEAD_OBJECT
        return head + named + unit["brief"].strip().rstrip(".") + (", " + pal if pal else "") + engines.TAIL + engines.DETAIL

    def draw_new(self, uid: str) -> dict:
        st = self.store
        with st.lock:
            unit = dict(st.s["units"][uid])
        src = unit.get("source", "brief")
        figure = unit.get("kind", "figure") == "figure"
        if src == "both":                       # take turns, so that both kinds lie side by side for the choice
            with st.lock:
                mine = [c for c in st.s["cands"] if c["unit"] == uid and not c.get("parent")]
            redrawn = sum(1 for c in mine if c.get("derived_from"))
            src = "redraw" if st.reference(uid) is not None and redrawn < len(mine) - redrawn else ("dummy" if figure else "brief")
        seed = random.randrange(1, 2**31)
        prompt = self.prompt_for(unit)
        rec = {"unit": uid, "seed": seed, "source": src, "derived_from": ""}
        graph = plain = None
        if src == "redraw":
            # the fast model over the pack's current model: its shape, pose and colours stay, the surface is drawn anew
            ref = st.reference(uid)
            if ref is None:
                raise engines.ComfyError(f"{uid}: no picture of the current model in out/portraits; choose another source")
            prompt = self.fast_prompt(unit, redraw=True)
            kw = dict(init=self.comfy.upload(engines.cutout(Image.open(ref)), f"dow4c_ref_{st.s['pack']}_{uid}.png"),
                      denoise=random.choice((0.55, 0.62, 0.68)))   # above 0.7 turrets and guns get lost
            plain, graph, rec["engine"] = engines.sdxl_graph(prompt, seed, **kw), engines.sdxl_graph(prompt, seed, hires=1.5, **kw), "sdxl"
            rec["derived_from"] = st.s.get("reference_credit") or "the pack's current model"
            rec["strength"] = kw["denoise"]
        elif src == "reference":
            ref = st.reference(uid)
            if ref is None:
                raise engines.ComfyError(f"{uid}: no picture of the current model in out/portraits; choose another source")
            name = self.comfy.upload(engines.cutout(Image.open(ref)), f"dow4c_ref_{st.s['pack']}_{uid}.png")
            noun = "figure" if unit.get("kind", "figure") == "figure" else "object"
            prompt = (f"Redraw this {noun} as a much more detailed, sharper concept design of the same thing: keep its overall shape, "
                      f"proportions, gear and colours, add fine mechanical and material detail. It is {prompt}")
            graph, rec["engine"] = engines.qwen_graph(prompt, seed, name), "qwen"
            rec["derived_from"] = st.s.get("reference_credit") or "the pack's current model"
        elif src == "dummy" and unit.get("kind", "figure") == "figure":
            name = self.comfy.upload(engines.dummy(unit.get("build", "human")), f"dow4c_dummy_{unit.get('build', 'human')}.png")
            # the fast model drawing over the dummy keeps its build, pose and white ground and still invents the design
            prompt = self.fast_prompt(unit)
            kw = dict(init=name, denoise=random.choice((0.86, 0.9, 0.93)))
            plain, graph, rec["engine"] = engines.sdxl_graph(prompt, seed, **kw), engines.sdxl_graph(prompt, seed, hires=1.5, **kw), "sdxl"
        elif not figure:
            # objects: over a plain grey lump, which keeps the whole thing in the frame on white (text alone crops and adds scenery)
            rec["source"] = "brief"
            prompt = self.fast_prompt(unit)
            kw = dict(init=self.comfy.upload(engines.blob(), "dow4c_blob.png"), denoise=random.choice((0.9, 0.95)))
            plain, graph, rec["engine"] = engines.sdxl_graph(prompt, seed, **kw), engines.sdxl_graph(prompt, seed, hires=1.5, **kw), "sdxl"
        else:
            rec["source"] = "brief"
            prompt = self.fast_prompt(unit)
            plain, graph, rec["engine"] = engines.sdxl_graph(prompt, seed, 896, 1152), engines.sdxl_graph(prompt, seed, 896, 1152, hires=1.5), "sdxl"
        rec["prompt"] = prompt
        if plain is not None and (not self.use_hires or self.lite()):
            graph = plain
        try:
            rec["png"] = self.comfy.run(graph, should_stop=self.stop_now)
        except engines.ComfyError as e:
            if plain is None or graph is plain or str(e) in ("stopped", "timed out"):
                raise
            self.use_hires = False              # the detail pass does not run on this server: go on without it and say so
            self.err("detail pass failed, drawing without it: " + str(e))
            rec["png"] = self.comfy.run(plain, should_stop=self.stop_now)
        rec["detail_pass"] = plain is not None and graph is not plain
        return rec

    def draw_vary(self, cid: str) -> dict:
        st = self.store
        with st.lock:
            parent = dict(st.cand(cid))
            unit = dict(st.s["units"][parent["unit"]])
        seed = random.randrange(1, 2**31)
        name = self.comfy.upload(Image.open(st.dir / parent["file"]), f"dow4c_vary_{cid}.png")
        prompt = ("Draw a new variant of this design: the same kind of thing with the same colours, pose and framing, but with "
                  "different details, plates and gear. It is " + self.prompt_for(unit))
        png = self.comfy.run(engines.qwen_graph(prompt, seed, name), should_stop=self.stop_now)
        return {"unit": parent["unit"], "seed": seed, "source": parent["source"], "derived_from": parent.get("derived_from", ""),
                "engine": "qwen", "prompt": prompt, "png": png, "parent": cid}

    def draw_view(self, cid: str, view: str) -> None:
        st = self.store
        with st.lock:
            c = dict(st.cand(cid))
            kind = st.s["units"][c["unit"]].get("kind", "figure")
        name = self.comfy.upload(Image.open(st.dir / c["file"]), f"dow4c_view_{cid}.png")
        prompt = engines.VIEWS[view] + engines.VIEW_STYLE
        if kind != "figure":
            prompt = prompt.replace("standing in a neutral A-pose, ", "").replace("standing in the same A-pose", "").replace(
                ", same A-pose", "").replace("Full body, head to feet", "The whole object")
        png = self.comfy.run(engines.qwen_graph(prompt, c["seed"], name), should_stop=self.stop_now)
        rel = f"img/{c['unit']}/{cid}_{view}.png"
        (st.dir / rel).write_bytes(png)
        thumb(st.dir, rel, png)
        with st.lock:
            live = st.cand(cid)
            if live is not None and live["status"] == "approved":
                live.setdefault("views", {})[view] = rel
                if all(v in live["views"] for v in VIEW_ORDER):
                    live["views_state"] = "review"
            st.save()

    def add(self, rec: dict, store: Store | None = None) -> None:
        st = store or self.store
        cid = time.strftime("%m%d%H%M%S") + uuid.uuid4().hex[:4]
        rel = f"img/{rec['unit']}/{cid}.png"
        (st.dir / "img" / rec["unit"]).mkdir(parents=True, exist_ok=True)
        (st.dir / rel).write_bytes(rec.pop("png"))
        thumb(st.dir, rel)
        with st.lock:
            st.s["cands"].append({"id": cid, "file": rel, "status": "pending", "note": "", "ts": time.time(), **rec})
            st.save()

    # -- loop ------------------------------------------------------------------------------------------------------------
    def run(self):
        while True:
            try:
                self.step()
            except Exception as e:  # keep the loop alive whatever a job does
                self.err(f"{type(e).__name__}: {e}")
                traceback.print_exc()
                time.sleep(5)

    def err(self, msg: str):
        self.errors = (self.errors + [{"ts": time.time(), "msg": msg[:600]}])[-8:]

    def step(self):
        st = self.store = self.hub.cur
        self.gpu = self.comfy.stats()
        if self.cloud() and self.cloud_step():
            return
        if (self.check_busy() is True and not self.hub.share) or st.s.get("paused"):   # a game on the GPU box counts as a pause
            if self.gpu and not self.freed:
                try:
                    self.comfy.free()
                except engines.ComfyError:
                    pass
                self.freed = True
            time.sleep(2)
            return
        job = self.next_job()
        if job is None:
            self.idle_since = self.idle_since or time.time()
            if self.gpu and not self.freed and time.time() - self.idle_since > 300:   # nothing to draw: hand the memory back
                try:
                    self.comfy.free()
                except engines.ComfyError:
                    pass
                self.freed = True
            time.sleep(2)
            return
        self.idle_since = None
        if self.gpu is None:                    # the image server is off: only the owner's click starts it (start_gpu)
            time.sleep(3)
            return
        t0 = time.time()
        self.job = {**job, "since": t0}
        self.freed = False
        try:
            if job["type"] == "view":
                try:
                    self.draw_view(job["cand"], job["view"])
                except engines.ComfyError as e:
                    if str(e) != "stopped":
                        with st.lock:
                            c = st.cand(job["cand"])
                            if c is not None:
                                c["views_state"] = "failed"
                            st.save()
                    raise
            elif job["type"] == "vary":
                with st.lock:
                    c = st.cand(job["cand"])
                    if c is not None:
                        c["vary_queued"] = max(0, int(c.get("vary_queued", 0)) - 1)
                    st.save()
                self.add({**self.draw_vary(job["cand"]), "secs": round(time.time() - t0, 1)})
            else:
                self.last_unit[job["unit"]] = time.time()
                self.add({**self.draw_new(job["unit"]), "secs": round(time.time() - t0, 1)})
            self.times = (self.times + [time.time() - t0])[-20:]
        except engines.ComfyError as e:
            if str(e) != "stopped":
                self.err(str(e))
                time.sleep(4)
        finally:
            self.job = None


def thumb(data: Path, rel: str, png: bytes | None = None) -> None:
    im = Image.open(io.BytesIO(png) if png else data / rel).convert("RGB")
    im.thumbnail((420, 560), Image.LANCZOS)
    out = data / "thumb" / (rel[4:-4] + ".jpg")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "JPEG", quality=86)


def make_handler(hub: Hub, worker: Worker):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def send(self, code: int, body: bytes, ctype: str = "application/json", cache: bool = False):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "max-age=86400" if cache else "no-store")
            self.end_headers()
            self.wfile.write(body)

        def js(self, obj, code: int = 200):
            self.send(code, json.dumps(obj).encode())

        def do_GET(self):
            store = hub.cur
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path in ("/", "/index.html"):
                return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            if u.path == "/api/state":
                with store.lock:
                    s = store.s
                    units = [{"id": k, **v, "counts": store.counts(k), "has_reference": store.reference(k) is not None} for k, v in s["units"].items()]
                    body = {"packs": [{"id": k, "title": v.s.get("title", k)} for k, v in hub.stores.items()], "busy": worker.busy,
                            "can_start": bool(worker.start_cmd), "detail_pass": worker.use_hires, "share": hub.share,
                            "forms": FORMS, "cloud": worker.agy is not None and s.get("engine") == "antigravity", "look": s.get("look", ""),
                            "quota": {"name": worker.agy.name, "spent": round(worker.agy.spent(), 2) if worker.agy.name == "gemini" else 0,
                                      "limit": worker.agy.limit if worker.agy.name == "gemini" else 0, "left": worker.agy.left, "reserve": worker.agy.reserve, "resets": worker.agy.resets,
                                      "empty_until": worker.agy.empty_until if worker.agy.empty_until > time.time() else 0,
                                      "hold": max(0, round(worker.agy.hold_until - time.time()))} if worker.agy else None,
                            "pack": s["pack"], "paused": s["paused"], "target_pending": s["target_pending"], "palette": s.get("palette", ""),
                            "reference_credit": s.get("reference_credit", ""), "units": units, "gpu": worker.gpu, "job": worker.job,
                            "errors": worker.errors, "avg_secs": round(sum(worker.times) / len(worker.times), 1) if worker.times else None,
                            "now": time.time()}
                return self.js(body)
            if u.path == "/api/cands":
                status, unit = q.get("status", ["pending"])[0], q.get("unit", [""])[0]
                with store.lock:
                    rows = [c for c in store.s["cands"] if c["status"] == status and (not unit or c["unit"] == unit)]
                rows = rows[-300:] if status != "pending" else rows[:300]
                return self.js({"cands": rows if status == "pending" else rows[::-1]})
            if u.path == "/api/export":
                with store.lock:
                    rows = [c for c in store.s["cands"] if c["status"] == "approved" and c.get("views_state") == "ok"]
                return self.js({"dir": str(store.dir), "approved": rows})
            if u.path.startswith(("/img/", "/thumb/")):
                p = (store.dir / u.path.lstrip("/")).resolve()
                if store.dir.resolve() in p.parents and p.is_file():
                    return self.send(200, p.read_bytes(), mimetypes.guess_type(p.name)[0] or "application/octet-stream", cache=True)
            self.js({"error": "not found"}, 404)

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            try:
                b = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                return self.js({"error": "bad json"}, 400)
            p = urlparse(self.path).path
            if p == "/api/control" and isinstance(b.get("pack"), str):
                return self.js({"ok": True} if hub.switch(b["pack"]) else {"error": "no such pack"})
            if p == "/api/control" and isinstance(b.get("share"), bool):
                hub.set_share(b["share"])
                return self.js({"ok": True})
            if p == "/api/control" and b.get("start") is True:
                msg = worker.start_gpu()
                return self.js({"error": msg} if msg else {"ok": True})
            store = hub.cur
            if p == "/api/add":                 # a picture made elsewhere, put in by hand
                if b.get("unit") not in store.s["units"]:
                    return self.js({"error": "no such unit"}, 400)
                try:
                    im = Image.open(io.BytesIO(base64.b64decode(b.get("data", "")))).convert("RGB")
                except Exception:  # anything that is not a picture
                    return self.js({"error": "that is not a picture"}, 400)
                im.thumbnail((2048, 2048), Image.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, "PNG")
                worker.add({"unit": b["unit"], "seed": random.randrange(1, 2**31), "engine": "by hand", "source": "hand", "derived_from": "",
                            "prompt": "added by hand", "secs": 0, "png": buf.getvalue()}, store)
                return self.js({"ok": True})
            with store.lock:
                s = store.s
                if p == "/api/vote":
                    c = store.cand(b.get("id", ""))
                    if c is None or b.get("status") not in ("approved", "rejected", "pending"):
                        return self.js({"error": "no such picture or status"}, 400)
                    c["status"], c["note"] = b["status"], str(b.get("note", c.get("note", "")))[:500]
                    c["voted"] = time.time()
                    full = store.dir / c["file"]
                    if c["status"] == "approved":
                        if not full.exists():
                            return self.js({"error": "the full picture of a rejected one is gone"}, 400)
                        c.setdefault("views", {})
                        c["views_state"] = "queued" if len(c["views"]) < len(VIEW_ORDER) else c.get("views_state", "review")
                        unit = s["units"][c["unit"]]
                        if store.counts(c["unit"])["approved"] >= unit.get("want", 1):
                            unit["active"] = False        # enough approved: stop drawing this unit until asked again
                    elif c["status"] == "rejected":
                        c.pop("views_state", None)
                        c.pop("vary_queued", None)
                        for rel in [c["file"], *c.pop("views", {}).values()]:       # the small picture stays for the record
                            (store.dir / rel).unlink(missing_ok=True)
                elif p == "/api/unit":
                    unit = s["units"].get(b.get("id", ""))
                    if unit is None:
                        return self.js({"error": "no such unit"}, 400)
                    for k in ("brief", "title"):
                        if isinstance(b.get(k), str):
                            unit[k] = b[k][:3000]
                    if b.get("source") in SOURCES:
                        unit["source"] = b["source"]
                    if b.get("build") in engines.BUILDS:
                        unit["build"] = b["build"]
                    if isinstance(b.get("active"), bool):
                        unit["active"] = b["active"]
                    if isinstance(b.get("want"), int):
                        unit["want"] = max(1, min(9, b["want"]))
                elif p == "/api/control":
                    if isinstance(b.get("paused"), bool):
                        s["paused"] = b["paused"]
                    if isinstance(b.get("target_pending"), int):
                        s["target_pending"] = max(1, min(12, b["target_pending"]))
                    if isinstance(b.get("palette"), str):
                        s["palette"] = b["palette"][:1000]
                    if isinstance(b.get("look"), str):
                        s["look"] = b["look"][:3000]
                elif p == "/api/vary":
                    c = store.cand(b.get("id", ""))
                    if c is None or not (store.dir / c["file"]).exists():
                        return self.js({"error": "no such picture"}, 400)
                    c["vary_queued"] = int(c.get("vary_queued", 0)) + max(1, min(6, int(b.get("n", 2))))
                    if isinstance(b.get("change"), str):
                        c["change"] = b["change"].strip()[:600]
                elif p == "/api/views":
                    c = store.cand(b.get("id", ""))
                    if c is None or c["status"] != "approved":
                        return self.js({"error": "no such approved picture"}, 400)
                    if b.get("action") == "ok" and len(c.get("views", {})) == len(VIEW_ORDER):
                        c["views_state"] = "ok"
                    elif b.get("action") == "redo":
                        only = b.get("view")
                        for v in ([only] if only in VIEW_ORDER else list(VIEW_ORDER)):
                            rel = c.get("views", {}).pop(v, None)
                            if rel:
                                (store.dir / rel).unlink(missing_ok=True)
                        c["seed"] = random.randrange(1, 2**31) if only is None else c["seed"] + 1
                        c["views_state"] = "queued"
                    else:
                        return self.js({"error": "views not ready"}, 400)
                else:
                    return self.js({"error": "not found"}, 404)
                store.save()
            self.js({"ok": True})

    return H


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", required=True, type=Path, action="append", help="pack repository (art/concepts.json, out/portraits); repeatable")
    ap.add_argument("--data", type=Path, default=Path.home() / ".cache/dow4-build/concepts", help="where pictures and votes are kept, one folder per pack")
    ap.add_argument("--comfy", default="http://127.0.0.1:18188")
    ap.add_argument("--start-cmd", help="shell command that starts ComfyUI on the GPU box; run only when the owner clicks Start")
    ap.add_argument("--busy-cmd", help="shell command that exits 0 while a game runs on the GPU box (1 = free): drawing waits meanwhile")
    ap.add_argument("--agy-cmd", help="command that runs the Antigravity CLI: called as <command> <folder> <agy arguments ...>")
    ap.add_argument("--agy-reserve", type=float, default=0.1, help="stop drawing when less than this share of the allowance is left")
    ap.add_argument("--gemini-key", type=Path, help="file with a Gemini API key; while it exists pictures come from there instead of Antigravity")
    ap.add_argument("--gemini-limit", type=float, default=10, help="dollars a month this app may spend on pictures (default 10)")
    ap.add_argument("--gemini-url", default="https://generativelanguage.googleapis.com", help="for tests")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8790)
    a = ap.parse_args()
    data = a.data.expanduser()
    data.mkdir(parents=True, exist_ok=True)
    hub = Hub(data, [p.expanduser().resolve() for p in a.pack])
    agy = Antigravity(a.agy_cmd, a.agy_reserve, data / "agy-empty-until.txt") if a.agy_cmd else None
    gem = Gemini(a.gemini_key.expanduser(), a.gemini_limit, data / "gemini-spend.json", a.gemini_url) if a.gemini_key else None
    source = Source(agy, gem) if agy or gem else None
    worker = Worker(hub, engines.Comfy(a.comfy), a.start_cmd, a.busy_cmd, source)
    worker.start()
    print(f"concept review for {', '.join(hub.stores)} (current {hub.cur_id}): http://{a.host}:{a.port}  data {data}", flush=True)
    ThreadingHTTPServer((a.host, a.port), make_handler(hub, worker)).serve_forever()


if __name__ == "__main__":
    main()
