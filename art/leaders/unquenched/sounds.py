#!/usr/bin/env python3
"""The Unquenched's sounds, computed, nothing recorded: a roar out of a furnace, its draught and crackling, iron on iron. No words.
    sounds.py <out dir>     -> <out>/<event>/<event><n>.ogg, mono 24 kHz, and index.json ({event: [files]}, for the pack's audio/index.json)"""
import json, os, subprocess, sys, wave
import numpy as np
SR = 24000
def t_(s): return np.arange(int(s * SR)) / SR
def env(n, a, r): t = np.arange(n) / SR; L = n / SR; return np.clip(t / a, 0, 1) ** .7 * np.clip((L - t) / r, 0, 1) ** 1.3
def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * np.exp(-(np.maximum(lo - f, 0) / (lo * .25)) ** 2 - (np.maximum(f - hi, 0) / (hi * .25)) ** 2), len(x))
def slow(g, n, rate): k = max(3, int(n / SR * rate) + 2); return np.interp(np.arange(n), np.linspace(0, n, k), g.normal(size=k))
one = lambda y: y / (abs(y).max() + 1e-9)
def roar(g, s, f0=62., bend=-.2, rage=1., a=.12, r=.7):
    """a throat of iron: torn pulses an octave apart, through three moving resonances, driven until it breaks up"""
    t = t_(s); n = len(t); x = np.linspace(0, 1, n); f = f0 * (1 + bend * x + .22 * np.sin(np.pi * np.minimum(x * 1.6, 1)) + .05 * slow(g, n, 9) + .03 * slow(g, n, 60)); ph = np.cumsum(f) / SR
    src = (1 - ph % 1) ** 2 - .33 + .8 * ((1 - (ph / 2) % 1) ** 3 - .25) + .5 * ((1 - (ph * 1.497) % 1) ** 2 - .33) + (.30 + .35 * rage) * g.normal(size=n) * (.35 + .65 * ((ph % 1) < .45)); k = 1024; h = np.hanning(k); out = np.zeros(n + k); fr = np.fft.rfftfreq(k, 1 / SR)
    for i in range(0, n - k, k // 4):
        u = i / n; o = np.sin(np.pi * min(u * 1.25, 1)); F1, F2, F3 = 330 + 360 * o, 820 + 520 * o, 2250 + 300 * o; G = 1 / (1 + ((fr - F1) / 130) ** 2) + .75 / (1 + ((fr - F2) / 190) ** 2) + .40 * rage / (1 + ((fr - F3) / 480) ** 2) + .30 * (fr < 150); out[i:i + k] += np.fft.irfft(np.fft.rfft(src[i:i + k] * h) * G, k) * h
    y = np.tanh(one(out[:n]) * (1.6 + 2.2 * rage)); d = int(.061 * SR); y[d:] += .28 * y[:-d].copy(); return env(n, a, r) * one(y)
def fire(g, s, draught=1., pops=18):
    """the draught of the furnace and its crackling"""
    n = len(t_(s)); y = one(band(g.normal(size=n), 110, 620)) * (.55 + .30 * np.clip(slow(g, n, 7), -1.4, 1.4)) * draught + .25 * one(band(g.normal(size=n), 900, 3800)) * (.5 + .4 * np.clip(slow(g, n, 14), -1, 1)) * draught
    for at in g.uniform(0, max(.05, s - .1), int(pops * s)): t = t_(.03); p = g.normal(size=len(t)) * np.exp(-t * g.uniform(180, 500)); i = int(at * SR); y[i:i + len(p)] += p[:n - i] * g.uniform(.1, .7)
    return one(y) * env(n, .12, .35)
def iron(g, s, f=190., loud=1., hard=1.):
    """a blade as long as a man on iron or stone"""
    t = t_(s); y = sum(a * np.exp(-d * t) * np.sin(2 * np.pi * f * q * g.uniform(.985, 1.015) * t + g.uniform(0, 6)) for q, a, d in ((1, .8, 7), (1.58, .7, 8), (2.24, .6, 9), (2.92, .5, 11), (4.1, .45, 13), (5.3, .4, 16), (7.7, .3, 22), (10.3, .2, 30))); hit = one(band(g.normal(size=len(t)), 120, 2600)) * np.exp(-30 * t); return loud * np.minimum(1, t * 900) * (.5 * one(y) + .8 * hard * hit)
def scrape(g, s): n = len(t_(s)); return one(band(g.normal(size=n), 1500, 5200) * (1 + .6 * np.sin(2 * np.pi * np.cumsum(np.linspace(38, 74, n)) / SR)) + sum(.6 * np.sin(2 * np.pi * q * np.cumsum(np.linspace(1, 1.12, n)) / SR) for q in (1730, 2410, 3350))) * env(n, .08, .2)
def swing(s, at): t = t_(s); g = np.random.default_rng(int(at * 1000)); return one(band(g.normal(size=len(t)), 130, 900)) * np.exp(-((t - at) / .11) ** 2)
def mix(s, *parts):
    y = np.zeros(int(s * SR))
    for at, x, w in parts: i = int(at * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x * w
    F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); y = np.fft.irfft(F * (f / (f + 150)) ** 1.5 * (1 + 1.1 * np.exp(-((f - 650) / 450) ** 2)), len(y)); y[-600:] *= np.linspace(1, 0, 600); return np.tanh(one(y) * 1.4) * .80 / np.tanh(1.4)      # small loudspeakers have no bass: the weight goes into the middle
def lines(g, ev, i):
    k = i % 3
    if ev == "selection": s = (1.9, 1.6, 2.2)[k]; return mix(s, (.05, roar(g, s - .2, (50, 57, 45)[k], (-.1, .15, -.25)[k], .35, .25, .6), .85), (0, fire(g, s), .40))
    if ev == "move": s = 1.6; return mix(s, (0, roar(g, 1.3, (58, 52, 64)[k], .12, .5, .08, .5), .85), (0, fire(g, s), .35), (.55, iron(g, .9, (120, 104, 133)[k], 1, .8), .35))
    if ev == "attack": s = 1.9; return mix(s, (0, roar(g, 1.6, (74, 82, 68)[k], -.28, 1., .05, .5), 1.), (0, fire(g, s, 1.2), .4), (.10, iron(g, 1.2, 210 + 18 * i, 1, .6), .35))
    if ev == "combat": s = 1.7; return mix(s, (0, swing(.9, .30), .75), (.36, iron(g, 1.3, (168, 190, 150)[k], 1, 1.3), .95), (.10, roar(g, 1.1, (88, 78, 96)[k], -.3, 1., .05, .4), .6), (.38, fire(g, 1.2, 1., 40), .4))
    if ev == "under_fire": s = 1.2; return mix(s, (0, roar(g, 1.05, (92, 84, 100)[k], -.35, 1., .03, .45), .9), (0, iron(g, .8, (260, 236, 290)[k], 1, .5), .3))
    if ev == "ability": s = 3.6; return mix(s, (0, fire(g, .95, 1.), .5), (.72, roar(g, 2.7, (70, 78)[i % 2], -.15, 1., .10, 1.1), 1.), (.76, roar(g, 2.5, (35, 39)[i % 2], -.1, .8, .12, 1.0), .6), (.75, fire(g, 2.8, 1.4, 45), .7), (.74, iron(g, 1.6, 92, 1, 1.4), .5))      # cast_1 opens at frame 24
    if ev == "unit_complete": s = 4.2; return mix(s, (0, fire(g, s, 1.3, 35), .7), (.15, iron(g, 1.8, 84, 1, 1.5), .7), (.7, scrape(g, .8), .18), (1.2, roar(g, 2.8, 56, .1, 1., .25, 1.1), 1.))
    if ev == "die": s = 5.0; return mix(s, (0, roar(g, 1.5, (84, 76)[i % 2], -.45, 1., .04, .9), .9), (.9, fire(g, 1.5, 1.4, 60), .8), (1.5, iron(g, 1.3, 88, 1, 1.5), .7), (1.8, roar(g, 1.6, 46, -.4, .6, .15, 1.1), .7), (2.65, iron(g, 1.9, 70, 1, 1.8), 1.), (2.7, fire(g, 2.2, .7, 14), .5))      # knees at frame 48, face at 80
    if ev == "strategic_point_capture": s = 2.2; return mix(s, (0, iron(g, 1.6, 110, 1, 1.2), .7), (.25, roar(g, 1.7, 60, .05, .7, .1, .7), .8), (0, fire(g, s), .4))
COUNT = {"selection": 6, "move": 6, "attack": 5, "combat": 5, "under_fire": 4, "ability": 2, "unit_complete": 1, "die": 2, "strategic_point_capture": 1}
if __name__ == "__main__":
    out = sys.argv[1]; index = {}
    for e, (ev, n) in enumerate(COUNT.items()):
        os.makedirs(f"{out}/{ev}", exist_ok=True)
        for i in range(n):
            y = lines(np.random.default_rng(7000 + 100 * e + i), ev, i); f = f"{ev}/{ev}{i + 1}"; w = wave.open(f"{out}/{f}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype("<i2").tobytes()); w.close()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/{f}.wav", "-c:a", "libvorbis", "-q:a", "5", f"{out}/{f}.ogg"], check=True); os.remove(f"{out}/{f}.wav"); index.setdefault(ev, []).append(f + ".ogg")
            print(f"{f}: {len(y) / SR:.1f} s, peak {abs(y).max():.2f}, rms {np.sqrt((y ** 2).mean()):.3f}")
    json.dump(index, open(f"{out}/index.json", "w"), indent=1)
