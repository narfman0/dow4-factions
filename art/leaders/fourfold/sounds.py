#!/usr/bin/env python3
"""The Fourfold's sounds, computed, nothing recorded: four voices in one throat (a roar, a croak, a whisper, a wail), the burning blade, claws, wing beats. No words.
    sounds.py <out dir>     -> <out>/<event>/<event><n>.ogg, mono 24 kHz, and index.json ({event: [files]}, for the pack's audio/index.json)"""
import importlib.util, json, os, subprocess, sys, wave
import numpy as np
sp = importlib.util.spec_from_file_location("toll", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "last_toll", "sounds.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
SR, t_, env, band, slow, mix = T.SR, T.t_, T.env, T.band, T.slow, T.mix
one = lambda y: y / (abs(y).max() + 1e-9)
def voice(g, s, f0, bend, F, rough, a=.10, r=.6):
    """one throat: pulses of a rough pitch through two resonances that open and close"""
    t = t_(s); n = len(t); x = np.linspace(0, 1, n); f = f0 * (1 + bend * x + .16 * np.sin(np.pi * np.minimum(x * 1.5, 1)) + .04 * slow(g, n, 8) + .02 * slow(g, n, 50)); ph = np.cumsum(f) / SR
    src = (1 - ph % 1) ** 2 - .33 + rough * ((1 - (ph / 2) % 1) ** 3 - .25) + (.15 + .5 * rough) * g.normal(size=n) * (.3 + .7 * ((ph % 1) < .45)); k = 1024; h = np.hanning(k); out = np.zeros(n + k); fr = np.fft.rfftfreq(k, 1 / SR)
    for i in range(0, n - k, k // 4): o = np.sin(np.pi * min(i / n * 1.2, 1)); G = sum(w / (1 + ((fr - c * (1 + .45 * o)) / b) ** 2) for c, b, w in F) + .2 * (fr < 150); out[i:i + k] += np.fft.irfft(np.fft.rfft(src[i:i + k] * h) * G, k) * h
    return env(n, a, r) * np.tanh(one(out[:n]) * (1.3 + 1.8 * rough))
def four(g, s, f0=58., bend=-.15, rage=.7, a=.10, r=.6):
    """all four, not quite together"""
    d = lambda y, q: np.r_[np.zeros(int(q * SR)), y][:len(t_(s))]; whisper = one(band(g.normal(size=len(t_(s))), 2200, 5200)) * (.5 + .5 * np.clip(slow(g, len(t_(s)), 11), -1, 1)) * env(len(t_(s)), a * 2, r)
    return one(1.0 * voice(g, s, f0, bend, ((380, 120, 1.), (900, 190, .7)), .5 + .5 * rage, a, r) + .55 * d(voice(g, s, f0 * .5, bend * .6, ((260, 80, 1.), (560, 120, .6)), .9, a * 1.6, r), .05) + .38 * d(voice(g, s, f0 * 3.02, bend * 1.4 + .1, ((620, 110, 1.), (1500, 200, .8)), .15, a * 2, r), .09) + .16 * whisper)
def blaze(g, s, pops=20):
    n = len(t_(s)); y = one(band(g.normal(size=n), 140, 760)) * (.55 + .35 * np.clip(slow(g, n, 9), -1.4, 1.4)) + .3 * one(band(g.normal(size=n), 1200, 4200)) * (.5 + .4 * np.clip(slow(g, n, 15), -1, 1))
    for at in g.uniform(0, max(.05, s - .1), int(pops * s)): t = t_(.03); p = g.normal(size=len(t)) * np.exp(-t * g.uniform(180, 500)); i = int(at * SR); y[i:i + len(p)] += p[:n - i] * g.uniform(.1, .6)
    return one(y) * env(n, .10, .3)
def blade(g, s, f=230.): t = t_(s); return np.minimum(1, t * 900) * (.5 * one(sum(a * np.exp(-d * t) * np.sin(2 * np.pi * f * q * t + g.uniform(0, 6)) for q, a, d in ((1, .8, 6), (1.53, .7, 7), (2.31, .6, 8), (3.07, .5, 10), (4.4, .4, 13), (6.1, .3, 18), (9.2, .2, 28)))) + .8 * one(band(g.normal(size=len(t)), 140, 2400)) * np.exp(-28 * t))
def rush(g, s, at, w=.10, lo=140, hi=1100): t = t_(s); return one(band(g.normal(size=len(t)), lo, hi)) * np.exp(-((t - at) / w) ** 2)
def wings(g, s, beats): return one(sum(rush(g, s, q, .09, 70, 420) + .25 * rush(g, s, q + .05, .05, 900, 3000) for q in beats))
def claws(g, s, n=5):
    y = 0 * t_(s)
    for at in np.sort(g.uniform(0, .25, n)): t = t_(.12); p = sum(np.sin(2 * np.pi * g.uniform(1100, 3900) * t) * np.exp(-t * g.uniform(45, 90)) for _ in range(3)) + .7 * g.normal(size=len(t)) * np.exp(-t * 120); i = int(at * SR); y[i:i + len(p)] += p[:len(y) - i] * g.uniform(.4, 1)
    return one(y)
def lines(g, ev, i):
    k = i % 3
    if ev == "selection": s = (2.0, 1.7, 2.3)[k]; return mix(s, (.05, four(g, s - .2, (50, 57, 45)[k], (-.1, .14, -.22)[k], .3, .2, .6), .9), (0, blaze(g, s), .25), (.1, claws(g, .6), .15))
    if ev == "move": s = 1.7; return mix(s, (0, four(g, 1.4, (57, 51, 63)[k], .12, .45, .08, .5), .9), (.15, wings(g, 1.4, (.2, .75)), .55), (0, blaze(g, s), .2))
    if ev == "attack": s = 1.9; return mix(s, (0, four(g, 1.6, (72, 80, 66)[k], -.28, 1., .05, .5), 1.), (.05, blade(g, 1.2, 225 + 20 * i), .35), (0, blaze(g, s), .35))
    if ev == "combat": s = 1.7; return mix(s, (0, rush(g, .9, .30), .8), (.10, blaze(g, .9, 30), .5), (.36, blade(g, 1.3, (190, 212, 172)[k]), .9), (.08, four(g, 1.1, (86, 77, 94)[k], -.3, 1., .05, .4), .6))
    if ev == "under_fire": s = 1.2; return mix(s, (0, four(g, 1.05, (90, 82, 98)[k], -.35, 1., .03, .45), .95), (0, claws(g, .5), .25))
    if ev == "ability": s = 4.0; return mix(s, (0, four(g, 1.9, (56, 62)[i % 2], .35, .7, .5, .3), .75), (.55, wings(g, 1.4, (.35, .8)), .6), (.9, blaze(g, 1.2), .5), (1.52, rush(g, .6, .14), .8), (1.72, blade(g, 2.2, 96), 1.), (1.72, blaze(g, 2.2, 45), .7), (1.80, four(g, 2.1, (74, 82)[i % 2], -.35, 1., .04, 1.1), .9))      # cast_1: wings up at 30, the blade goes into the ground at 52
    if ev == "unit_complete": s = 4.6; return mix(s, (0, blaze(g, s, 30), .5), (.1, wings(g, 2.0, (.3, .85, 1.4)), .7), (1.1, four(g, 3.3, 52, .15, 1., .25, 1.3), 1.), (1.2, blade(g, 2.0, 120), .35))
    if ev == "die": s = 5.0; return mix(s, (0, four(g, 1.5, (84, 76)[i % 2], -.45, 1., .04, .9), .95), (1.5, blade(g, 1.4, 130), .6), (1.7, four(g, 1.6, 47, -.4, .5, .15, 1.1), .7), (2.5, wings(g, 1.2, (.2,)), .5), (3.0, blade(g, 1.8, 88), .8), (3.02, rush(g, .8, .06, .07, 60, 700), 1.), (3.1, blaze(g, 1.8, 10), .35))      # knees at frame 48, face at 95
    if ev == "strategic_point_capture": s = 2.3; return mix(s, (0, blade(g, 1.6, 140), .6), (.2, four(g, 1.9, 58, .05, .7, .1, .7), .9), (.1, wings(g, 1.4, (.3,)), .4))
if __name__ == "__main__":
    out = sys.argv[1]; index = {}
    for e, (ev, n) in enumerate(T.COUNT.items()):
        os.makedirs(f"{out}/{ev}", exist_ok=True)
        for i in range(n):
            y = lines(np.random.default_rng(4000 + 100 * e + i), ev, i); f = f"{ev}/{ev}{i + 1}"; w = wave.open(f"{out}/{f}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype("<i2").tobytes()); w.close()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/{f}.wav", "-c:a", "libvorbis", "-q:a", "5", f"{out}/{f}.ogg"], check=True); os.remove(f"{out}/{f}.wav"); index.setdefault(ev, []).append(f + ".ogg")
            print(f"{f}: {len(y) / SR:.1f} s, peak {abs(y).max():.2f}, rms {np.sqrt((y ** 2).mean()):.3f}")
    json.dump(index, open(f"{out}/index.json", "w"), indent=1)
