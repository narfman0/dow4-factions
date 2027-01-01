#!/usr/bin/env python3
"""The Final Encore's sounds, computed, nothing recorded: a choir of one throat a shade out of tune, a bowed string that shrieks, breaking mirrors, thin blades. No words.
    sounds.py <out dir>     -> <out>/<event>/<event><n>.ogg, mono 24 kHz, and index.json ({event: [files]}, for the pack's audio/index.json)"""
import json, os, subprocess, sys, wave
import numpy as np
SR = 24000
def t_(s): return np.arange(int(s * SR)) / SR
def env(n, a, r): t = np.arange(n) / SR; L = n / SR; return np.clip(t / a, 0, 1) ** .7 * np.clip((L - t) / r, 0, 1) ** 1.3
def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * np.exp(-(np.maximum(lo - f, 0) / (lo * .25)) ** 2 - (np.maximum(f - hi, 0) / (hi * .25)) ** 2), len(x))
def slow(g, n, rate): k = max(3, int(n / SR * rate) + 2); return np.interp(np.arange(n), np.linspace(0, n, k), g.normal(size=k))
one = lambda y: y / (abs(y).max() + 1e-9)
def choir(g, s, f0=150., chord=(1, 1.498, 2.02, 2.83), bend=.0, open_=1., a=.15, r=.7, rage=.3):
    """one throat with several voices: pulses through three moving resonances, from "oo" to "ah"; the last voice of the chord is the one that hurts"""
    t = t_(s); n = len(t); x = np.linspace(0, 1, n); src = np.zeros(n)
    for j, q in enumerate(chord):
        for d in (-.006, .007): f = f0 * q * (1 + d + bend * x + .011 * np.sin(2 * np.pi * (5.2 + .3 * j) * t + g.uniform(0, 6)) * np.minimum(x * 4, 1) + .006 * slow(g, n, 6)); ph = np.cumsum(f) / SR + g.uniform(); src += ((1 - ph % 1) ** 2 - .33) / (1 + .35 * j)
    src = one(src) + .10 * (1 + rage) * g.normal(size=n); k = 1024; h = np.hanning(k); out = np.zeros(n + k); fr = np.fft.rfftfreq(k, 1 / SR)
    for i in range(0, n - k, k // 4): o = open_ * np.sin(np.pi * min(i / n * 1.2, 1)); G = 1 / (1 + ((fr - 340 - 430 * o) / 110) ** 2) + .7 / (1 + ((fr - 820 - 420 * o) / 130) ** 2) + .45 / (1 + ((fr - 2700) / 260) ** 2) + .25 / (1 + ((fr - 3500) / 300) ** 2); out[i:i + k] += np.fft.irfft(np.fft.rfft(src[i:i + k] * h) * G, k) * h
    y = np.tanh(one(out[:n]) * (1 + 2.5 * rage))
    for d, w in ((.083, .30), (.137, .22), (.211, .15)): d = int(d * SR); y[d:] += w * y[:-d].copy()      # a hall round it
    return env(n, a, r) * one(y)
def shriek(g, s, f0=620., bend=.5, a=.05, r=.3):
    """a string bowed far too hard"""
    t = t_(s); n = len(t); x = np.linspace(0, 1, n); f = f0 * (1 + bend * x ** 1.5 + .03 * np.sin(2 * np.pi * 6.5 * t) + .015 * slow(g, n, 70)); ph = np.cumsum(f) / SR; y = (ph % 1) - .5 + .6 * ((ph * 1.414) % 1 - .5) + .12 * g.normal(size=n); return env(n, a, r) * np.tanh(2 * one(band(y, 500, 5200)))
def glass(g, s, pings=24, spread=.5, low=1400):
    """a mirror breaks: one crack, then the pieces"""
    n = len(t_(s)); y = np.zeros(n); t = t_(.05); c = one(band(g.normal(size=len(t)), 1200, 8000)) * np.exp(-90 * t); y[:len(c)] += c[:n]
    for _ in range(pings):
        i = int(min(g.exponential(spread * .4), s - .1) * SR); t = t_(min(.5, (n - i) / SR)); f = g.uniform(low, low * 4.5); p = sum(w * np.sin(2 * np.pi * f * q * t) for q, w in ((1, 1), (2.32, .6), (4.25, .3)) if f * q < 11000) * np.exp(-t * g.uniform(12, 45)) * np.minimum(1, t * 3000); y[i:i + len(p)] += p * g.uniform(.1, .5)
    return one(y) * np.minimum(1, (s - t_(s)) / .1)
def blade(g, s, f=520.): t = t_(s); return one(sum(w * np.exp(-d * t) * np.sin(2 * np.pi * f * q * g.uniform(.99, 1.01) * t + g.uniform(0, 6)) for q, w, d in ((1, .6, 6), (2.76, .8, 7), (5.4, .6, 10), (8.9, .4, 16)))) * np.minimum(1, t * 1500) * .6 + .5 * one(band(g.normal(size=len(t)), 900, 7000)) * np.exp(-45 * t)
def thud(g, s, f=70.): t = t_(s); return one(np.sin(2 * np.pi * f * t * (1 - .15 * t)) * np.exp(-7 * t) + .8 * one(band(g.normal(size=len(t)), 90, 900)) * np.exp(-16 * t))
def swing(s, at, hi=2600): t = t_(s); g = np.random.default_rng(int(at * 1000)); return one(band(g.normal(size=len(t)), 500, hi)) * np.exp(-((t - at) / .08) ** 2)
def mix(s, *parts):
    y = np.zeros(int(s * SR))
    for at, x, w in parts: i = int(at * SR); x = x[:len(y) - i]; y[i:i + len(x)] += x * w
    F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); y = np.fft.irfft(F * (f / (f + 130)) ** 1.5 / (1 + (f / 7500) ** 4), len(y)); y[-600:] *= np.linspace(1, 0, 600); return np.tanh(one(y) * 1.3) * .80 / np.tanh(1.3)
SAD, SOUR, WIDE = (1, 1.189, 1.498, 2.0), (1, 1.06, 1.498, 2.12), (1, 1.498, 2.0, 2.83)
def lines(g, ev, i):
    k = i % 3; f = (147., 165., 131.)[k]
    if ev == "selection": s = (2.0, 1.7, 2.3)[k]; return mix(s, (.03, choir(g, s - .1, f, (SAD, WIDE, SOUR)[k], (.0, .05, -.06)[k], .6, .25, .8), 1.), (.3, glass(g, 1., 7, 1.2, 2200), .12))
    if ev == "move": s = 1.6; return mix(s, (0, choir(g, 1.4, f * 1.19, SAD, .12, .8, .08, .5), 1.), (.45, blade(g, .9, 480 + 60 * k), .25))
    if ev == "attack": s = 1.9; return mix(s, (0, choir(g, 1.6, f * 1.5, SOUR, .12, 1., .05, .5, .8), 1.), (.12, shriek(g, 1.0, 560 + 50 * k, .5), .30), (.10, blade(g, 1.2, 560 + 40 * i), .35))
    if ev == "combat": s = 1.6; return mix(s, (0, swing(.8, .25), .7), (.12, swing(.8, .25, 3600), .5), (.30, blade(g, 1.2, (610, 540, 690)[k]), .9), (.34, thud(g, .7), .6), (.05, choir(g, 1.0, f * 1.68, SOUR, -.1, 1., .04, .4, .9), .55), (.36, glass(g, 1., 12, .5), .25))
    if ev == "under_fire": s = 1.3; return mix(s, (0, choir(g, 1.1, f * 1.8, SOUR, -.22, 1., .03, .5, .8), 1.), (.02, glass(g, 1.1, 20, .5), .45))
    if ev == "ability": s = 3.8; return mix(s, (0, choir(g, .95, f * .75, SAD, .25, .3, .3, .2), .45), (.80, choir(g, 2.9, (196., 220.)[i % 2], WIDE, .06, 1., .05, 1.1, 1.), 1.), (.82, shriek(g, 2.2, 784, .5, .10, .9), .32), (.80, glass(g, 2.6, 60, 1.6), .45), (.80, thud(g, 1., 62), .7))      # cast_1 opens at frame 25
    if ev == "unit_complete": s = 4.4; return mix(s, (0, glass(g, 2.2, 55, 1.2), .6), (0, thud(g, 1., 58), .6), (.5, choir(g, 1.6, 110., SAD, .0, .4, .5, .5), .6), (1.5, choir(g, 2.8, 165., WIDE, .06, 1., .15, 1.1, .7), 1.), (1.6, shriek(g, 1.6, 660, .3, .2, .7), .18))
    if ev == "die": s = 5.2; return mix(s, (0, choir(g, 1.3, (220., 196.)[i % 2], SOUR, -.3, 1., .03, .6, 1.), .9), (.05, glass(g, 1.3, 30, .6), .5), (.80, glass(g, 1., 20, .5), .35), (1.55, thud(g, .8, 66), .6), (1.9, choir(g, 1.6, 131., SAD, -.25, .8, .2, .9), .8), (3.25, thud(g, 1.2, 52), 1.), (3.30, glass(g, 1.9, 90, 1.1), .9))      # knee at frame 48, face at 100
    if ev == "strategic_point_capture": s = 2.3; return mix(s, (0, blade(g, 1.5, 440), .4), (.15, choir(g, 2.0, 165., WIDE, .03, 1., .1, .8, .4), 1.))
COUNT = {"selection": 6, "move": 6, "attack": 5, "combat": 5, "under_fire": 4, "ability": 2, "unit_complete": 1, "die": 2, "strategic_point_capture": 1}
if __name__ == "__main__":
    out = sys.argv[1]; index = {}
    for e, (ev, n) in enumerate(COUNT.items()):
        os.makedirs(f"{out}/{ev}", exist_ok=True)
        for i in range(n):
            y = lines(np.random.default_rng(9300 + 100 * e + i), ev, i); f = f"{ev}/{ev}{i + 1}"; w = wave.open(f"{out}/{f}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype("<i2").tobytes()); w.close()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/{f}.wav", "-c:a", "libvorbis", "-q:a", "5", f"{out}/{f}.ogg"], check=True); os.remove(f"{out}/{f}.wav"); index.setdefault(ev, []).append(f + ".ogg")
            print(f"{f}: {len(y) / SR:.1f} s, peak {abs(y).max():.2f}, rms {np.sqrt((y ** 2).mean()):.3f}")
    json.dump(index, open(f"{out}/index.json", "w"), indent=1)
