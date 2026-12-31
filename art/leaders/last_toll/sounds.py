#!/usr/bin/env python3
"""The Last Toll's sounds, computed, nothing recorded: a groan inside a cracked bell, its strokes, chain and dripping water. No words.
    sounds.py <out dir>     -> <out>/<event>/<event><n>.ogg, mono 24 kHz, and index.json ({event: [files]}, for the pack's audio/index.json)"""
import json, os, subprocess, sys, wave
import numpy as np
SR = 24000
def t_(s): return np.arange(int(s * SR)) / SR
def env(n, a, r): t = np.arange(n) / SR; L = n / SR; return np.clip(t / a, 0, 1) ** .7 * np.clip((L - t) / r, 0, 1) ** 1.3
def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * np.exp(-(np.maximum(lo - f, 0) / (lo * .25)) ** 2 - (np.maximum(f - hi, 0) / (hi * .25)) ** 2), len(x))
def slow(g, n, rate): k = max(3, int(n / SR * rate) + 2); return np.interp(np.arange(n), np.linspace(0, n, k), g.normal(size=k))
def bell(g, s, f=98., loud=1., crack=.35):
    """a big cracked bell: detuned pairs beat, the crack rattles while it is loud"""
    t = t_(s); y = 0 * t
    for q, a, d in ((.5, .55, .55), (1, .65, .8), (1.19, .6, 1.0), (1.5, .25, 1.5), (2, .5, 1.3), (2.52, .25, 2.2), (3.02, .18, 3.), (4.12, .12, 4.5), (5.4, .08, 6.)):
        w = g.uniform(.4, 1.6); y += a * np.exp(-d * t) * (np.sin(2 * np.pi * f * q * t + g.uniform(0, 6)) + .7 * np.sin(2 * np.pi * (f * q + w) * t + g.uniform(0, 6)))
    r = band(g.normal(size=len(t)), 900, 3200) * np.exp(-3.2 * t) * (np.sin(2 * np.pi * f * .5 * t) > .3); hit = band(g.normal(size=len(t)), 150, 1800) * np.exp(-38 * t)
    return loud * np.minimum(1, t * 500) * (.30 * y + crack * r / max(abs(r).max(), 1e-9) * .5 + .5 * hit / max(abs(hit).max(), 1e-9))
def groan(g, s, f0=46., bend=-.18, rough=.5, a=.35, r=.8):
    """a slow voice without a mouth: pulses with a rough pitch through two moving resonances, and what the bell around it makes of them"""
    t = t_(s); n = len(t); x = np.linspace(0, 1, n); f = f0 * (1 + bend * x + .10 * np.sin(np.pi * x) + .035 * slow(g, n, 7) + .012 * slow(g, n, 40)); ph = np.cumsum(f) / SR; p = ph % 1
    src = (1 - p) ** 3 - .25 + rough * .5 * ((1 - (ph / 2) % 1) ** 4 - .2) + .20 * g.normal(size=n) * (p < .35); y = 0 * t; k = 1024; h = np.hanning(k)
    out = np.zeros(n + k); fr = np.fft.rfftfreq(k, 1 / SR)
    for i in range(0, n - k, k // 4):
        u = i / n; F1, F2 = 300 + 170 * np.sin(np.pi * u), 620 + 330 * np.sin(np.pi * u * 1.2); G = 1 / (1 + ((fr - F1) / 90) ** 2) + .55 / (1 + ((fr - F2) / 130) ** 2) + .16 / (1 + ((fr - 2100) / 420) ** 2) + .25 * (fr < 130)
        out[i:i + k] += np.fft.irfft(np.fft.rfft(src[i:i + k] * h) * G, k) * h
    y = out[:n]; y /= abs(y).max() + 1e-9; F = np.fft.rfft(y, 2 * n); fq = np.fft.rfftfreq(2 * n, 1 / SR); ring = sum(w / (1 + ((fq - 98 * q) / 2.2) ** 2) for q, w in ((1, 1), (1.19, .9), (2, .8), (2.52, .5), (4.12, .3)))
    b = np.fft.irfft(F * ring, 2 * n)[:n]; return env(n, a, r) * (.80 * y + .35 * b / (abs(b).max() + 1e-9))
def drip(g, s, n):
    y = 0 * t_(s)
    for at in g.uniform(.05, max(.1, s - .25), n):
        L = g.uniform(.04, .11); t = t_(L); f = g.uniform(480, 1300); d = np.sin(2 * np.pi * (f * t + f * g.uniform(3, 9) * t * t)) * np.exp(-t * 42) * np.minimum(1, t * 900); i = int(at * SR); y[i:i + len(d)] += d[:len(y) - i] * g.uniform(.3, 1)
    return y + .10 * band(g.normal(size=len(y)), 500, 2600) * (.6 + .4 * np.clip(slow(g, len(y), 9), -1, 1))
def chain(g, s, n, start=0.):
    y = 0 * t_(s)
    for at in start + np.sort(g.uniform(0, max(.05, s - start - .2), n)):
        t = t_(.16); p = sum(np.sin(2 * np.pi * g.uniform(900, 4200) * t) * np.exp(-t * g.uniform(28, 70)) for _ in range(4)); i = int(at * SR); y[i:i + len(p)] += p[:len(y) - i] * g.uniform(.10, .30)
    return y
def swing(s, at):
    t = t_(s); g = np.random.default_rng(int(at * 1000)); return band(g.normal(size=len(t)), 90, 520) * np.exp(-((t - at) / .13) ** 2) * 1.6
def mix(s, *parts):
    y = np.zeros(int(s * SR))
    for at, x, w in parts: i = int(at * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x * w
    F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); y = np.fft.irfft(F * (f / (f + 170)) ** 1.6 * (1 + 1.4 * np.exp(-((f - 600) / 420) ** 2)), len(y))      # small loudspeakers have no bass: the weight goes into the middle
    y[-600:] *= np.linspace(1, 0, 600); return np.tanh(y / abs(y).max() * 1.35) * .80 / np.tanh(1.35)
def lines(g, ev, i):
    if ev == "selection": s = (2.6, 2.2, 2.9)[i % 3]; return mix(s, (.1, groan(g, s - .3, (46, 41, 52)[i % 3], (-.15, .12, -.25)[i % 3]), .85), (0, drip(g, s, 7), .30), (0, bell(g, s, 98, 1, .1), .16))
    if ev == "move": s = 2.0; return mix(s, (0, groan(g, 1.7, (50, 44, 56)[i % 3], .10, .7, .15, .6), .8), (0, chain(g, s, 16), .55), (.2, drip(g, 1.6, 6), .3))
    if ev == "attack": s = 2.3; return mix(s, (0, groan(g, 1.5, (60, 66, 54)[i % 3], -.30, 1., .06, .5), .95), (.05, chain(g, 1.2, 14), .5), (.55, bell(g, 1.75, 92 + 5 * i), .55))
    if ev == "combat": s = 2.4; return mix(s, (0, swing(1.2, .32), .8), (0, chain(g, .6, 10), .5), (.42, bell(g, 1.9, (98, 92, 104)[i % 3], 1, .6), 1.), (.45, groan(g, 1.2, 58, -.3, 1., .05, .5), .45))
    if ev == "under_fire": s = 1.7; return mix(s, (0, bell(g, 1.6, (128, 117, 139)[i % 3], 1, .5), .5), (.08, groan(g, 1.4, (64, 58, 70)[i % 3], -.35, 1., .05, .5), .8))
    if ev == "ability": s = 4.6; return mix(s, *[(q, bell(g, s - q, 87.3, 1, .5), .9 + .1 * k) for k, q in enumerate((0, .57, 1.13))], (.3, groan(g, 3.8, 40, .25, .8, .8, 1.2), .55), (0, chain(g, 1.6, 12), .3))      # the three strokes of cast_1 (frames 26, 43, 60)
    if ev == "unit_complete": s = 5.0; return mix(s, (0, bell(g, 5.0, 77.8, 1, .4), 1.), (.7, groan(g, 3.6, 38, .30, .8, 1.1, 1.0), .8), (0, drip(g, s, 16), .3))
    if ev == "die": s = 5.6; return mix(s, (0, groan(g, 3.0, (62, 55)[i % 2], -.45, 1.1, .08, 1.4), .9), (1.55, bell(g, 3.9, 82.4, 1, .9), .9), (1.9, bell(g, 3.4, 82.4, .5, .9), .6), (2.85, bell(g, 2.7, 73.4, 1, 1.), 1.), (1.2, chain(g, 2.4, 22), .5), (3.0, drip(g, 2.5, 22), .4))    # die_1: on its rim at 48, over at 86
    if ev == "strategic_point_capture": s = 2.6; return mix(s, (0, bell(g, 2.6, 98, 1, .3), .8), (.3, groan(g, 2.0, 46, .1), .5))
COUNT = {"selection": 6, "move": 6, "attack": 5, "combat": 5, "under_fire": 4, "ability": 2, "unit_complete": 1, "die": 2, "strategic_point_capture": 1}
if __name__ == "__main__":
    out = sys.argv[1]; index = {}
    for e, (ev, n) in enumerate(COUNT.items()):
        os.makedirs(f"{out}/{ev}", exist_ok=True)
        for i in range(n):
            y = lines(np.random.default_rng(100 * e + i), ev, i); f = f"{ev}/{ev}{i + 1}"; w = wave.open(f"{out}/{f}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype("<i2").tobytes()); w.close()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/{f}.wav", "-c:a", "libvorbis", "-q:a", "5", f"{out}/{f}.ogg"], check=True); os.remove(f"{out}/{f}.wav"); index.setdefault(ev, []).append(f + ".ogg")
            print(f"{f}: {len(y) / SR:.1f} s, peak {abs(y).max():.2f}, rms {np.sqrt((y ** 2).mean()):.3f}, below 200 Hz {(lambda P, q: P[q < 200].sum() / P.sum())(abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR)):.0%}")
    json.dump(index, open(f"{out}/index.json", "w"), indent=1)
