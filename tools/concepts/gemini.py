"""Pictures through the Gemini API: the same image model as Antigravity, paid by the picture. Used as soon as the key file exists.

The app counts what it has asked for and stops at its own monthly limit; the real bill is the one in Google AI Studio.
"""
from __future__ import annotations

import base64
import io
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

from antigravity import AgyError, Antigravity

MODEL, PRICE = "gemini-3-pro-image", 0.14        # dollars a picture at 1K or 2K, rounded up


def find_image(x) -> str | None:
    """The last picture (base64) anywhere in an answer."""
    found = None
    if isinstance(x, dict):
        if x.get("type") == "image" and isinstance(x.get("data"), str):
            found = x["data"]
        for v in x.values():
            found = find_image(v) or found
    elif isinstance(x, list):
        for v in x:
            found = find_image(v) or found
    return found


class Gemini:
    name = "gemini"

    def __init__(self, key_file: Path, limit: float, ledger: Path, url: str = "https://generativelanguage.googleapis.com"):
        self.key_file, self.limit, self.ledger, self.url = key_file, limit, ledger, url
        self.reserve, self.resets, self.empty_until, self.hold_until = 0.0, "", 0.0, 0.0

    def key(self) -> str:
        try:
            return self.key_file.read_text().strip()
        except OSError:
            return ""

    def spent(self) -> float:
        try:
            return float(json.loads(self.ledger.read_text()).get(time.strftime("%Y-%m"), 0))
        except (OSError, ValueError):
            return 0.0

    def book(self) -> None:
        try:
            d = json.loads(self.ledger.read_text())
        except (OSError, ValueError):
            d = {}
        d[time.strftime("%Y-%m")] = round(self.spent() + PRICE, 3)
        self.ledger.write_text(json.dumps(d))

    @property
    def left(self) -> float:
        return max(0.0, 1 - self.spent() / self.limit) if self.limit > 0 else 0.0

    def quota(self, folder: Path, fresh: bool = False) -> float:
        return self.left

    def ready(self) -> bool:
        return self.spent() + PRICE <= self.limit and time.time() > self.hold_until

    def draw(self, folder: Path, text: str, source: bytes | None = None, timeout: float = 240) -> bytes:
        """One picture. With `source`, an edited version of that picture."""
        form = {"type": "image", "mime_type": "image/jpeg", "image_size": "2K"}
        parts = [{"type": "text", "text": "Make one picture. " + text}]
        if source is not None:
            parts.append({"type": "image", "mime_type": "image/png", "data": base64.b64encode(source).decode()})
        elif "Portrait format" in text:
            form["aspect_ratio"] = "3:4"
        elif "Landscape format" in text:
            form["aspect_ratio"] = "3:2"
        req = urllib.request.Request(self.url + "/v1beta/interactions", data=json.dumps({"model": MODEL, "input": parts, "response_format": form}).encode(),
                                     headers={"x-goog-api-key": self.key(), "Content-Type": "application/json", "Api-Revision": "2026-05-20"})
        try:
            try:
                answer = json.load(urllib.request.urlopen(req, timeout=timeout))
            except urllib.error.HTTPError as e:
                raw = e.read().decode("utf-8", "replace")
                try:
                    d = json.loads(raw)
                    raw = (d[0] if isinstance(d, list) else d)["error"]["message"]
                except (ValueError, KeyError, IndexError, TypeError):
                    pass
                raise AgyError(f"Gemini API: {e.code} {raw[:300]}") from None
            except (OSError, ValueError) as e:
                self.book()                     # no clear answer: it may have been drawn and billed
                raise AgyError(f"Gemini API: {type(e).__name__}") from None
            self.book()
            data = find_image(answer)
            if not data:
                raise AgyError("Gemini API: answered without a picture")
            buf = io.BytesIO()
            Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB").save(buf, "PNG")
            return buf.getvalue()
        except AgyError:
            self.hold_until = time.time() + 600
            raise


class Source:
    """The Gemini API while its key file exists, else Antigravity. Everything else is asked of the one in use."""

    def __init__(self, agy: Antigravity | None, gemini: Gemini | None):
        self._agy, self._gemini = agy, gemini

    def __getattr__(self, what):
        return getattr(self._gemini if self._gemini and (self._gemini.key() or not self._agy) else self._agy, what)
