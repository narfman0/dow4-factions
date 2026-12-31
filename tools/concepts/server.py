#!/usr/bin/env python3
"""Concept review: a small web app that keeps drawing concept pictures for a pack's units and lets the owner say yes or no to each.

    /usr/bin/python3 tools/concepts/server.py --pack ~/workspace/dow4-votann [--comfy http://127.0.0.1:18188] [--port 8790]

Units and their briefs are seeded from <pack>/art/concepts.json; everything made (pictures, votes, edited briefs) lives in
--data (default ~/.cache/dow4-build/concepts/<pack id>) and never in a repository. See README.md beside this file.
"""
from __future__ import annotations

import argparse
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

HERE = Path(__file__).resolve().parent
SOURCES = ("brief", "dummy", "reference")   # what a picture is drawn from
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


class Worker(threading.Thread):
    def __init__(self, store: Store, comfy: engines.Comfy, start_cmd: str | None):
        super().__init__(daemon=True)
        self.store, self.comfy, self.start_cmd = store, comfy, start_cmd
        self.job: dict | None = None
        self.gpu: dict | None = None
        self.errors: list[dict] = []
        self.last_unit: dict[str, float] = {}
        self.last_start = 0.0
        self.idle_since: float | None = None
        self.freed = True
        self.times: list[float] = []

    # -- what to do next ---------------------------------------------------------------------------------------------------
    def next_job(self) -> dict | None:
        st = self.store
        with st.lock:
            best = None                                  # fresh pictures first: they take seconds and keep the review going
            for uid, u in st.s["units"].items():
                if not u.get("active"):
                    continue
                n = st.counts(uid)
                if n["pending"] >= st.s.get("target_pending", 3):
                    continue
                key = (n["pending"], self.last_unit.get(uid, 0))
                if best is None or key < best[0]:
                    best = (key, uid)
            if best:
                return {"type": "new", "unit": best[1]}
            for c in st.s["cands"]:                      # then the slow model: "more like this" ...
                if c.get("vary_queued") and c["status"] != "rejected":
                    return {"type": "vary", "cand": c["id"], "unit": c["unit"]}
            for c in st.s["cands"]:                      # ... and the four views of every approved picture
                if c["status"] == "approved" and c.get("views_state") == "queued":
                    for v in VIEW_ORDER:
                        if v not in c.get("views", {}):
                            return {"type": "view", "cand": c["id"], "view": v, "unit": c["unit"]}
            return None

    def stop_now(self) -> bool:
        return bool(self.store.s.get("paused"))

    # -- drawing ---------------------------------------------------------------------------------------------------------
    def prompt_for(self, unit: dict) -> str:
        style = engines.STYLE if unit.get("kind", "figure") == "figure" else engines.STYLE_OBJECT
        pal = self.store.s.get("palette", "")
        return unit["brief"].strip().rstrip(".") + (". " + pal.strip().rstrip(".") if pal else "") + style

    def draw_new(self, uid: str) -> dict:
        st = self.store
        with st.lock:
            unit = dict(st.s["units"][uid])
        src = unit.get("source", "brief")
        seed = random.randrange(1, 2**31)
        prompt = self.prompt_for(unit)
        rec = {"unit": uid, "seed": seed, "source": src, "derived_from": ""}
        if src == "reference":
            ref = st.reference(uid)
            if ref is None:
                raise engines.ComfyError(f"{uid}: no picture of the current model in out/portraits; choose another source")
            im = Image.open(ref).convert("RGBA")
            bg = Image.new("RGBA", im.size, "white")
            bg.alpha_composite(im)
            name = self.comfy.upload(bg.resize((1024, 1024), Image.LANCZOS), f"dow4c_ref_{st.s['pack']}_{uid}.png")
            noun = "figure" if unit.get("kind", "figure") == "figure" else "object"
            prompt = (f"Redraw this {noun} as a much more detailed, sharper concept design of the same thing: keep its overall shape, "
                      f"proportions, gear and colours, add fine mechanical and material detail. It is {prompt}")
            graph, rec["engine"] = engines.qwen_graph(prompt, seed, name), "qwen"
            rec["derived_from"] = st.s.get("reference_credit") or "the pack's current model"
        elif src == "dummy" and unit.get("kind", "figure") == "figure":
            name = self.comfy.upload(engines.dummy(unit.get("build", "human")), f"dow4c_dummy_{unit.get('build', 'human')}.png")
            # the fast model drawing over the dummy keeps its build, pose and white ground and still invents the design
            graph, rec["engine"] = engines.sdxl_graph(prompt, seed, init=name, denoise=random.choice((0.84, 0.88, 0.92))), "sdxl"
        else:
            rec["source"] = "brief"
            w, h = (896, 1152) if unit.get("kind", "figure") == "figure" else (1152, 896)
            graph, rec["engine"] = engines.sdxl_graph(prompt, seed, w, h), "sdxl"
        rec["prompt"] = prompt
        rec["png"] = self.comfy.run(graph, should_stop=self.stop_now)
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

    def add(self, rec: dict) -> None:
        st = self.store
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
        st = self.store
        self.gpu = self.comfy.stats()
        if st.s.get("paused"):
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
        if self.gpu is None:
            if self.start_cmd and time.time() - self.last_start > 120:
                self.last_start = time.time()
                subprocess.Popen(self.start_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(5)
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


def make_handler(store: Store, worker: Worker):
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
            u = urlparse(self.path)
            q = parse_qs(u.query)
            if u.path in ("/", "/index.html"):
                return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            if u.path == "/api/state":
                with store.lock:
                    s = store.s
                    units = [{"id": k, **v, "counts": store.counts(k), "has_reference": store.reference(k) is not None} for k, v in s["units"].items()]
                    body = {"pack": s["pack"], "paused": s["paused"], "target_pending": s["target_pending"], "palette": s.get("palette", ""),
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
                    if b.get("build") in ("stocky", "human", "heavy"):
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
                elif p == "/api/vary":
                    c = store.cand(b.get("id", ""))
                    if c is None or not (store.dir / c["file"]).exists():
                        return self.js({"error": "no such picture"}, 400)
                    c["vary_queued"] = int(c.get("vary_queued", 0)) + max(1, min(6, int(b.get("n", 2))))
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
    ap.add_argument("--pack", required=True, type=Path, help="pack repository (reads art/concepts.json and out/portraits)")
    ap.add_argument("--data", type=Path, help="where pictures and votes are kept")
    ap.add_argument("--comfy", default="http://127.0.0.1:18188")
    ap.add_argument("--start-cmd", help="shell command that starts ComfyUI when it does not answer")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8790)
    a = ap.parse_args()
    pack = a.pack.expanduser().resolve()
    seed = json.loads((pack / "art" / "concepts.json").read_text())
    data = (a.data or Path.home() / ".cache/dow4-build/concepts" / seed.get("pack", pack.name)).expanduser()
    store = Store(data, seed, pack)
    worker = Worker(store, engines.Comfy(a.comfy), a.start_cmd)
    worker.start()
    print(f"concept review for {store.s['pack']}: http://{a.host}:{a.port}  data {data}", flush=True)
    ThreadingHTTPServer((a.host, a.port), make_handler(store, worker)).serve_forever()


if __name__ == "__main__":
    main()
