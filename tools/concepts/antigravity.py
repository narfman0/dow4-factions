"""Pictures through the Antigravity CLI (unmodified, headless): a strong image model on an account with a weekly allowance.

The command given with --agy-cmd is called as `<command> <folder> <arguments of agy ...>` and must run agy in that folder.
"""
from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path


class AgyError(RuntimeError):
    pass


def reset_seconds(text: str) -> int | None:
    """Seconds until the picture quota is back, from an answer that says it is used up; None when it does not say that."""
    m = re.search(r"reset after (?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", text)
    if m and any(m.groups()):
        h, mi, sec = (int(x or 0) for x in m.groups())
        return h * 3600 + mi * 60 + sec
    return 6 * 3600 if re.search(r"(?i)quota exceeded|resource_?exhausted|exhausted your capacity", text) else None


class Antigravity:
    name = "antigravity"

    def __init__(self, cmd: str, reserve: float = 0.1, memory: Path | None = None):
        self.memory = memory                # file that keeps "pictures are used up until ..." over a restart
        self.empty_until = 0.0              # pictures have a quota of their own, which `agy usage` does not show
        if memory and memory.is_file():
            self.empty_until = float(memory.read_text().strip() or 0)
        self.cmd = cmd
        self.reserve = reserve              # stop drawing when less than this share of the allowance is left
        self.left: float | None = None      # share left, 0..1
        self.resets: str = ""
        self.checked = 0.0
        self.hold_until = 0.0               # after a failure: wait, a loop of failures would eat the allowance

    def call(self, folder: Path, args: list[str], timeout: float) -> dict:
        try:
            r = subprocess.run([self.cmd, str(folder), *args], capture_output=True, text=True, timeout=timeout)
        except (subprocess.TimeoutExpired, OSError) as e:
            raise AgyError(f"Antigravity: {type(e).__name__}") from e
        try:
            d = json.loads(r.stdout)
        except ValueError:
            raise AgyError("Antigravity: " + ((r.stderr or r.stdout).strip()[-300:] or f"no answer, exit {r.returncode}")) from None
        if d.get("status") != "SUCCESS":
            raise AgyError("Antigravity: " + str(d.get("error") or d.get("status"))[:300])
        return d

    def quota(self, folder: Path, fresh: bool = False) -> float | None:
        if fresh or time.time() - self.checked > 600:
            self.checked = time.time()
            try:
                d = self.call(folder, ["usage", "--json"], 60)
                buckets = [b for g in d["command"]["data"]["groups"] for b in g["buckets"] if "remaining_fraction" in b]
                low = min(buckets, key=lambda b: b["remaining_fraction"])
                self.left, self.resets = low["remaining_fraction"], low.get("reset_time", "")
            except (AgyError, KeyError, TypeError, ValueError):
                self.left = None
        return self.left

    def ready(self) -> bool:
        """Only with a known allowance above the reserve, and not right after a failure."""
        return self.left is not None and self.left > self.reserve and time.time() > max(self.hold_until, self.empty_until)

    def draw(self, folder: Path, text: str, source: bytes | None = None, timeout: float = 420) -> bytes:
        """One picture. With `source`, an edited version of that picture."""
        folder.mkdir(parents=True, exist_ok=True)
        out = folder / "out.png"
        out.unlink(missing_ok=True)
        if source is not None:
            (folder / "input.png").write_bytes(source)
            how = ("Look at input.png in the current folder. Use your image generation tool once, with input.png as its input picture, to make an "
                   "edited version of it, then save that in the current folder as out.png. Use no other reference pictures. ")
        else:
            how = ("Use your image generation tool once to make one picture, then save it in the current folder as out.png. Do not use reference "
                   "pictures. Invent an original design. ")
        prompt = how + "Do not search the web, do not write code, change nothing else. If the tool fails, do not retry; answer with its exact error text. " + text
        (folder / "prompt.txt").write_text(prompt)
        try:
            d = self.call(folder, ["-p", prompt, "--output-format", "json", "--print-timeout", f"{int(timeout) - 30}s"], timeout)
            if not out.is_file():           # a tool that failed or was refused still ends with SUCCESS
                raise AgyError("Antigravity: no picture: " + str(d.get("response", "")).strip()[:400])
            return out.read_bytes()
        except AgyError as e:
            wait = reset_seconds(str(e))
            if wait is not None:
                self.empty_until = time.time() + wait
                if self.memory:
                    self.memory.write_text(str(self.empty_until))
            else:
                self.hold_until = time.time() + 600
            raise
