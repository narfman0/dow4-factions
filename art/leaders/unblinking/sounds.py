#!/usr/bin/env python3
"""The Unblinking's sounds, computed, nothing recorded: a bird's cry through a long throat, ringing crystal, whispering without words, wings, the staff on stone.
    sounds.py <out dir>     -> <out>/<event>/<event><n>.ogg, mono 24 kHz, and index.json ({event: [files]}, for the pack's audio/index.json)"""
import json, os, subprocess, sys, wave
import numpy as np
SR = 24000
def t_(s): return np.arange(int(s * SR)) / SR
def env(n, a, r): t = np.arange(n) / SR; L = n / SR; return np.clip(t / a, 0, 1) ** .7 * np.clip((L - t) / r, 0, 1) ** 1.3
def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * np.exp(-(np.maximum(lo - f, 0) / (lo * .25)) ** 2 - (np.maximum(f - hi, 0) / (hi * .25)) ** 2), len(x))
def slow(g, n, rate): k = max(3, int(n / SR * rate) + 2); return np.interp(np.arange(n), np.linspace(0, n, k), g.normal(size=k))
one = lambda y: y / (abs(y).max() + 1e-9)
def cry(g, s, f0=310., way=((0, .7), (.18, 1.35), (.5, 1.1), (1, .6)), rough=.6, a=.04, r=.5):
    """a bird as high as a house: a torn whistle that breaks downwards, an octave of throat under it; way = (share of the time, height)"""
    t = t_(s); n = len(t); x = np.linspace(0, 1, n); f = f0 * np.interp(x, *zip(*way)) * (1 + .03 * slow(g, n, 14) + .02 * np.sin(2 * np.pi * 23 * t) * (x > .3)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph + 1.9 * np.sin(ph * 1.5) + rough * 1.6 * np.sin(ph * .5)) + .6 * np.sin(2.01 * ph + 1.2 * np.sin(ph * .5)) + .9 * np.sin(.5 * ph + 2.2 * np.sin(.25 * ph)); y += rough * .9 * band(g.normal(size=n), 700, 4200) * (.4 + .6 * (np.sin(ph * .5) > 0))
    y = band(np.tanh(one(y) * (1.4 + 1.6 * rough)), 240, 4600); d = int(.083 * SR); y[d:] += .33 * y[:-d].copy(); d = int(.131 * SR); y[d:] += .22 * y[:-d].copy(); return env(n, a, r) * one(y)
def croon(g, s, f0=92., bend=.1, a=.3, r=.7):
    """the same throat at rest: a low clucking purr"""
    t = t_(s); n = len(t); x = np.linspace(0, 1, n); f = f0 * (1 + bend * x + .05 * slow(g, n, 5)); ph = np.cumsum(f) / SR; puls = 17 + 5 * slow(g, n, 3); tr = .45 + .55 * np.clip(np.sin(2 * np.pi * np.cumsum(puls) / SR), 0, 1) ** .6
    src = (1 - ph % 1) ** 2 - .33 + .35 * np.sin(2 * np.pi * 2.01 * ph) + .22 * g.normal(size=n) * ((ph % 1) < .4); k = 1024; h = np.hanning(k); out = np.zeros(n + k); fr = np.fft.rfftfreq(k, 1 / SR)
    for i in range(0, n - k, k // 4): u = i / n; F1, F2 = 420 + 260 * np.sin(np.pi * u * 1.3), 1250 + 420 * np.sin(np.pi * u); G = 1 / (1 + ((fr - F1) / 100) ** 2) + .6 / (1 + ((fr - F2) / 160) ** 2) + .2 * (fr < 170); out[i:i + k] += np.fft.irfft(np.fft.rfft(src[i:i + k] * h) * G, k) * h
    return env(n, a, r) * one(one(out[:n]) * tr)
def glass(g, s, f=520., n=5, spread=.5, decay=1.6):
    """splinters that ring one after another, pairs a little apart, so that they beat"""
    t = t_(s); y = 0 * t
    for i, at in enumerate(np.sort(g.uniform(0, spread, n))):
        q = t - at; on = q > 0; b = f * g.choice((1, 1.125, 1.335, 1.5, 1.78, 2.0)); v = sum(w * np.sin(2 * np.pi * b * m * q + g.uniform(0, 6)) * np.exp(-decay * (1 + .35 * k) * np.maximum(q, 0)) for k, (m, w) in enumerate(((1, 1), (1.004, .8), (2.76, .5), (5.40, .28), (8.93, .12)))); y += on * v * np.minimum(1, np.maximum(q, 0) * 400) * g.uniform(.5, 1)
    return one(y)
def whisper(g, s, a=.3, r=.6):
    """many at once, no word among them"""
    n = len(t_(s)); y = np.zeros(n)
    for _ in range(4):
        x = g.normal(size=n); k = 768; h = np.hanning(k); o = np.zeros(n + k); fr = np.fft.rfftfreq(k, 1 / SR); F1, F2, am = 900 + 420 * slow(g, n, 6), 2500 + 700 * slow(g, n, 7), np.clip(.35 + .7 * slow(g, n, 8), 0, 2)
        for i in range(0, n - k, k // 4): o[i:i + k] += am[i] * np.fft.irfft(np.fft.rfft(x[i:i + k] * h) * (1 / (1 + ((fr - F1[i]) / 150) ** 2) + .8 / (1 + ((fr - F2[i]) / 260) ** 2)), k) * h
        y += o[:n]
    return env(n, a, r) * one(y)
def wing(s, at, wide=.13): t = t_(s); g = np.random.default_rng(int(at * 1000) + 5); return one(band(g.normal(size=len(t)), 120, 900)) * np.exp(-((t - at) / wide) ** 2)
def tap(g, s, f=150.): t = t_(s); y = sum(a * np.exp(-d * t) * np.sin(2 * np.pi * f * q * t + g.uniform(0, 6)) for q, a, d in ((1, 1, 16), (1.7, .7, 20), (2.9, .5, 26), (6.3, .3, 30))); return np.minimum(1, t * 900) * (one(y) + .6 * one(band(g.normal(size=len(t)), 300, 3000)) * np.exp(-60 * t))
def mix(s, *parts):
    y = np.zeros(int(s * SR))
    for at, x, w in parts: i = int(at * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x * w
    F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); y = np.fft.irfft(F * (f / (f + 150)) ** 1.5, len(y)); y[-600:] *= np.linspace(1, 0, 600); return np.tanh(one(y) * 1.3) * .80 / np.tanh(1.3)
def lines(g, ev, i):
    k = i % 3; B = ((0, .8), (.3, 1.2), (1, .9)), ((0, 1.1), (.4, .8), (1, 1.25)), ((0, .9), (.2, 1.3), (.6, 1.), (1, .7))
    if ev == "selection": s = (2.0, 1.7, 2.3)[k]; return mix(s, (.05, croon(g, s - .3, (96, 110, 84)[k], (.25, -.2, .1)[k]), .85), (0, glass(g, s, (520, 585, 466)[k], 4), .32), (.1, whisper(g, s - .2), .22))
    if ev == "move": s = 1.6; return mix(s, (0, cry(g, .55, (250, 280, 225)[k], B[k], .35, .05, .25), .55), (.25, croon(g, 1.2, (105, 92, 118)[k], .2, .1, .5), .7), (.45, tap(g, .8), .7), (.5, glass(g, 1.1, 620, 3, .2), .25))
    if ev == "attack": s = 1.9; return mix(s, (0, cry(g, 1.25, (330, 365, 300)[k], ((0, .7), (.15, 1.4), (.5, 1.15), (1, .55)), .7), 1.), (.1, glass(g, 1.8, 700 + 40 * i, 5, .5), .35), (0, whisper(g, 1.5), .2))
    if ev == "combat": s = 1.7; return mix(s, (0, wing(1.0, .32), .8), (.40, tap(g, .9, (120, 135, 108)[k]), .9), (.40, glass(g, 1.3, (640, 720, 560)[k], 8, .18, 2.6), .7), (.12, cry(g, .8, (380, 350, 410)[k], ((0, 1.1), (.3, 1.3), (1, .6)), .8, .03, .3), .55))
    if ev == "under_fire": s = 1.1; return mix(s, (0, cry(g, .9, (420, 390, 455)[k], ((0, 1.3), (.25, 1.05), (.5, 1.25), (1, .6)), .8, .02, .35), .9), (0, glass(g, 1., 820, 3, .1, 3.), .3))
    if ev == "ability": s = 4.2; return mix(s, (0, wing(1.2, .55, .18), .9), (1.0, wing(1.0, .35, .16), .6), (1.65, wing(1.0, .35, .16), .6), (.6, glass(g, 3.6, (392, 440)[i % 2], 16, 1.9, .9), .85), (.7, cry(g, 2.5, (290, 270)[i % 2], ((0, .5), (.2, 1.2), (.55, 1.25), (.8, 1.1), (1, .5)), .55, .25, 1.0), .7), (.5, whisper(g, 3.3, .8, 1.2), .55))      # cast_1: he rises at frame 16, comes down at 76
    if ev == "unit_complete": s = 4.6; return mix(s, (0, glass(g, 4.5, 330, 14, 1.6, .8), .9), (.2, whisper(g, 3.2, 1.0, 1.2), .5), (1.3, wing(1.2, .4, .2), .8), (1.5, cry(g, 2.4, 300, ((0, .6), (.15, 1.35), (.45, 1.1), (.6, 1.3), (1, .55)), .65, .08, .9), 1.), (3.2, tap(g, 1.2, 110), .8))
    if ev == "die": s = 4.8; return mix(s, (0, cry(g, 1.4, (400, 370)[i % 2], ((0, 1.3), (.3, 1.1), (1, .5)), .9, .02, .7), .9), (1.5, tap(g, 1., 95), .6), (1.7, croon(g, 1.5, 90, -.35, .2, .9), .7), (2.75, tap(g, 1.4, 70), 1.), (2.8, glass(g, 2.0, 480, 18, .7, 2.0), .8), (2.9, whisper(g, 1.8, .1, 1.5), .35))      # die_1: on his knees at frame 48, on his face at 88
    if ev == "strategic_point_capture": s = 2.2; return mix(s, (0, tap(g, 1.0, 130), .8), (.05, glass(g, 2.1, 440, 6, .4, 1.2), .6), (.3, croon(g, 1.7, 100, .3), .6))
COUNT = {"selection": 6, "move": 6, "attack": 5, "combat": 5, "under_fire": 4, "ability": 2, "unit_complete": 1, "die": 2, "strategic_point_capture": 1}
if __name__ == "__main__":
    out = sys.argv[1]; index = {}
    for e, (ev, n) in enumerate(COUNT.items()):
        os.makedirs(f"{out}/{ev}", exist_ok=True)
        for i in range(n):
            y = lines(np.random.default_rng(9000 + 100 * e + i), ev, i); f = f"{ev}/{ev}{i + 1}"; w = wave.open(f"{out}/{f}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype("<i2").tobytes()); w.close()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/{f}.wav", "-c:a", "libvorbis", "-q:a", "5", f"{out}/{f}.ogg"], check=True); os.remove(f"{out}/{f}.wav"); index.setdefault(ev, []).append(f + ".ogg")
            print(f"{f}: {len(y) / SR:.1f} s, peak {abs(y).max():.2f}, rms {np.sqrt((y ** 2).mean()):.3f}")
    json.dump(index, open(f"{out}/index.json", "w"), indent=1)
