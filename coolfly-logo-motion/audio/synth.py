#!/usr/bin/env python3
"""CoolFly ident — score + sound design synthesised in code, locked to src/timeline.js (one timeline for picture and sound).

usage: python3 audio/synth.py <out_dir> [--nomark]   (--nomark: wordmark-only version B, no symbol chip)
writes: ident_full.wav (14 s film), ending.wav (4 s standalone outro), stems/*.wav, all 48 kHz stereo float → 24-bit.
Key D major, 120 BPM (0.5 s / beat). Mastered to about -14 LUFS, true peak <= -1.2 dBTP (same gain for the ending).
"""
import json, os, re, sys
import numpy as np
from scipy import signal
import pyloudnorm as pyln

SR = 48000
ROOT = os.path.dirname(os.path.abspath(__file__))
TL = json.loads(re.search(r'window\.TL\s*=\s*(\{.*\});', open(os.path.join(ROOT, '..', 'src', 'timeline.js')).read(), re.S).group(1))
TI, TE = TL['ident'], TL['ending']
ID, ED = TL['identDur'], TL['endDur']
rng = np.random.default_rng(20261129)
MARK = '--nomark' not in sys.argv


# ------------------------------------------------------------------ primitives
def n_(sec): return int(round(sec * SR))
def tt(sec): return np.arange(n_(sec)) / SR
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def nf(name):  # 'D5' -> Hz
    m = re.match(r'([A-G]#?)(-?\d)', name); return mtof(NOTE[m.group(1)] + 12 * (int(m.group(2)) + 1))


class Bus:
    def __init__(self, dur): self.x = np.zeros((2, n_(dur) + n_(4)))
    def add(self, t0, sig, pan=0.0, gain=1.0):
        sig = np.asarray(sig, float)
        if sig.ndim == 1:
            p = np.broadcast_to(np.asarray(pan, float), sig.shape) if np.ndim(pan) else np.full(sig.shape, pan)
            a = (p + 1) * np.pi / 4
            sig = np.stack([sig * np.cos(a), sig * np.sin(a)]) * np.sqrt(2)
        i0 = n_(t0)
        if i0 < 0: sig = sig[:, -i0:]; i0 = 0
        i1 = min(i0 + sig.shape[1], self.x.shape[1])
        self.x[:, i0:i1] += gain * sig[:, : i1 - i0]


def env_ar(n, a, r, curve=4.0):
    """attack seconds a (sine-in), exponential-ish release over the rest."""
    na = max(1, n_(a)); e = np.ones(n)
    e[:na] = np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    if r > 0:
        tr = np.arange(n - na) / SR
        e[na:] = np.exp(-curve * tr / r)
    return e


def fade(x, fi=0.003, fo=0.01):
    x = x.copy(); a, b = n_(fi), n_(fo)
    if a: x[..., :a] *= np.linspace(0, 1, a)
    if b: x[..., -b:] *= np.linspace(1, 0, b)
    return x


def noise(n): return rng.standard_normal(n)


def svf(x, fc, q=0.7, mode='bp'):
    """TPT state-variable filter with per-sample cutoff."""
    n = len(x); fc = np.broadcast_to(np.asarray(fc, float), (n,))
    g = np.tan(np.pi * np.clip(fc, 20, SR * 0.45) / SR); k = 1.0 / q
    a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2
    ic1 = ic2 = 0.0; out = np.empty(n)
    xl, a1l, a2l, a3l = x.tolist(), a1.tolist(), a2.tolist(), a3.tolist()
    sel = {'lp': 2, 'bp': 1, 'hp': 0}[mode]
    for i in range(n):
        v3 = xl[i] - ic2; v1 = a1l[i] * ic1 + a2l[i] * v3; v2 = ic2 + a2l[i] * ic1 + a3l[i] * v3
        ic1 = 2 * v1 - ic1; ic2 = 2 * v2 - ic2
        out[i] = v2 if sel == 2 else v1 if sel == 1 else xl[i] - k * v1 - v2
    return out


def sos(kind, f, order=2):
    return signal.butter(order, f, btype=kind, fs=SR, output='sos')
def filt(x, kind, f, order=2): return signal.sosfilt(sos(kind, f, order), x, axis=-1)


def saw(freq, dur):
    """PolyBLEP band-limited saw, freq scalar or per-sample array."""
    n = n_(dur); f = np.broadcast_to(np.asarray(freq, float), (n,))
    dt = f / SR; ph = np.cumsum(dt) % 1.0
    y = 2 * ph - 1
    m = ph < dt; tq = ph[m] / dt[m]; y[m] -= tq + tq - tq * tq - 1
    m = ph > 1 - dt; tq = (ph[m] - 1) / dt[m]; y[m] -= tq * tq + tq + tq + 1
    return y


def sine(freq, dur, ph0=0.0):
    n = n_(dur); f = np.broadcast_to(np.asarray(freq, float), (n,))
    return np.sin(2 * np.pi * np.cumsum(f) / SR + ph0)


# ------------------------------------------------------------------ instruments
def kick(gain=1.0, dur=0.42, f0=140, f1=54):
    t = tt(dur); f = f1 + (f0 - f1) * np.exp(-t / 0.03)
    body = sine(f, dur) * np.exp(-t / 0.12)
    click = filt(noise(len(t)), 'bandpass', [1500, 6000]) * np.exp(-t / 0.004) * 0.35
    return fade(gain * np.tanh(1.6 * (body + click)) / np.tanh(1.6))


def hat(gain=0.15, dur=0.06, open_=False):
    t = tt(0.25 if open_ else dur)
    x = filt(noise(len(t)), 'highpass', 7000, 4) * np.exp(-t / (0.08 if open_ else 0.012))
    return fade(gain * x)


def snare(gain=0.5):
    t = tt(0.3)
    tone = sine(190 * (1 + 0.3 * np.exp(-t / 0.02)), 0.3) * np.exp(-t / 0.06)
    nz = filt(noise(len(t)), 'bandpass', [1200, 8000]) * np.exp(-t / 0.09)
    return fade(gain * (0.5 * tone + 0.8 * nz))


def pluck(freq, dur=1.2, bright=0.6, gain=0.3):
    """FM bell-pluck: carrier:mod 1:2 with decaying index + a soft 2nd partial."""
    t = tt(dur)
    idx = 2.2 * bright * np.exp(-t / 0.08) + 0.15
    mod = np.sin(2 * np.pi * 2 * freq * t) * idx
    car = np.sin(2 * np.pi * freq * t + mod)
    part = 0.25 * np.sin(2 * np.pi * 3.01 * freq * t) * np.exp(-t / 0.12)
    return fade(gain * (car + part) * env_ar(len(t), 0.002, dur * 0.45, 3.0))


def bell(freq, dur=2.5, gain=0.25):
    t = tt(dur)
    parts = [(1, 1, 1.0), (2.76, 0.5, 0.6), (5.4, 0.28, 0.35), (8.9, 0.14, 0.18)]
    y = sum(a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t / (dur * d * 0.4)) for r, a, d in parts)
    return fade(gain * y * env_ar(len(t), 0.003, 0, 0))


def pad(notes, dur, gain=0.12, cutoff=1800, att=0.6, rel=0.8, detune=0.12):
    y = np.zeros(n_(dur)); L = np.zeros_like(y); R = np.zeros_like(y)
    for nm in notes:
        f = nf(nm)
        for k, d in enumerate([-detune, -detune / 3, detune / 3, detune]):
            v = saw(f * 2 ** (d / 12), dur)
            pan = -0.6 + 1.2 * k / 3
            a = (pan + 1) * np.pi / 4
            L += v * np.cos(a); R += v * np.sin(a)
    st = np.stack([L, R]) / (4 * len(notes))
    st = filt(st, 'lowpass', cutoff, 2)
    n = st.shape[1]; e = np.ones(n); na, nr = n_(att), n_(rel)
    e[:na] = np.sin(np.linspace(0, np.pi / 2, na)) ** 2; e[n - nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
    return gain * st * e


def bass_note(freq, dur, gain=0.35):
    t = tt(dur)
    v = 0.45 * sine(freq, dur) + 0.55 * filt(saw(freq, dur), 'lowpass', 700, 2)
    return fade(gain * v * env_ar(len(t), 0.006, dur, 1.2), 0.004, 0.03)


def whoosh(dur, f0, f1, q=1.4, gain=0.5, shape=2.0, peak=0.6):
    """band-passed noise, cutoff sweeps f0→f1 (log), swell peaking at `peak` of dur."""
    n = n_(dur); u = np.linspace(0, 1, n)
    fc = f0 * (f1 / f0) ** u
    x = svf(noise(n), fc, q, 'bp') + 0.35 * svf(noise(n), fc * 1.9, q * 0.8, 'bp')
    e = np.where(u < peak, (u / peak) ** shape, ((1 - u) / (1 - peak)) ** (shape * 0.8))
    return fade(gain * x * e / 1.2)


def riser(dur, f0=300, f1=5000, gain=0.35):
    n = n_(dur); u = np.linspace(0, 1, n)
    x = svf(noise(n), f0 * (f1 / f0) ** (u ** 1.5), 2.5, 'bp')
    tone = 0.25 * sine(nf('A3') * 2 ** (u ** 2 * 1.0), dur)
    return fade(gain * (x + tone) * u ** 2.2, 0.01, 0.006)


def clack(f=1900, gain=0.35):
    t = tt(0.22)
    y = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.47 * t) + 0.3 * np.sin(2 * np.pi * f * 2.31 * t)) * np.exp(-t / 0.035)
    c = filt(noise(len(t)), 'bandpass', [2500, 9000]) * np.exp(-t / 0.004)
    return fade(gain * (0.45 * y + 0.8 * c))


def tick(f=3600, gain=0.12):
    t = tt(0.05)
    return fade(gain * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.008))


def glide(f0, f1, dur, gain=0.2, curve='exp', vib=0.0):
    n = n_(dur); u = np.linspace(0, 1, n)
    f = f0 * (f1 / f0) ** (u if curve == 'exp' else u ** 2)
    if vib: f = f * (1 + vib * np.sin(2 * np.pi * 7 * u * dur))
    y = sine(f, dur) + 0.2 * sine(2 * f, dur)
    return fade(gain * y * np.sin(np.pi * u) ** 0.7, 0.004, 0.02)


def impact(gain=1.0):
    t = tt(2.2)
    sub = 0.6 * sine(50 + 80 * np.exp(-t / 0.08), 2.2) * np.exp(-t / 0.32)
    crack = filt(noise(len(t)), 'bandpass', [900, 9000]) * np.exp(-t / 0.05)
    metal = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in [(587.3, 0.3, 0.9), (880.0, 0.22, 0.7), (1318.5, 0.15, 0.5), (2093, 0.08, 0.3)])
    return fade(gain * np.tanh(1.3 * (1.0 * sub + 0.7 * crack + 0.5 * metal)))


def rotor(dur):
    """eVTOL spool-up: tonal hum + blade-pass AM noise, both rising."""
    n = n_(dur); u = np.linspace(0, 1, n)
    spin = u ** 2
    f = 55 + 95 * spin
    hum = filt(saw(f, dur), 'lowpass', 500, 2) * 0.6 + 0.4 * sine(2 * f, dur)
    bp = 10 + 62 * spin
    am = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(bp) / SR)
    air = svf(noise(n), 500 + 2500 * spin, 0.9, 'bp') * (0.35 + 0.65 * am ** 2)
    e = (u ** 1.6) * (1 - np.clip((u - 0.97) / 0.03, 0, 1))
    return fade(e * (0.55 * hum + 0.8 * air), 0.05, 0.01)


def make_ir(rt=1.9, pre=0.014):
    n = n_(rt * 1.3); t = np.arange(n) / SR
    L, R = noise(n), noise(n)
    dark = np.exp(-6.91 * t / rt); bright = np.exp(-6.91 * t / (rt * 0.35))
    ir = np.stack([filt(L, 'lowpass', 4500) * dark + 0.4 * filt(L, 'highpass', 4500) * bright,
                   filt(R, 'lowpass', 4500) * dark + 0.4 * filt(R, 'highpass', 4500) * bright])
    ir = np.concatenate([np.zeros((2, n_(pre))), ir], axis=1)
    return ir / np.sqrt((ir ** 2).sum() / 2)


IR = make_ir()
def reverb(x):  # x: (2, n)
    y = np.stack([signal.fftconvolve(x[0], IR[0]) + 0.3 * signal.fftconvolve(x[1], IR[0]),
                  signal.fftconvolve(x[1], IR[1]) + 0.3 * signal.fftconvolve(x[0], IR[1])])
    return filt(y[:, : x.shape[1]], 'highpass', 180)


# ------------------------------------------------------------------ the ident (0–10 s)
def build_ident():
    dur = ID + 1.5
    music, sfx, send, kickbus = Bus(dur), Bus(dur), Bus(dur), Bus(dur)

    # Act 1 — ignition, heartbeat, rotor spool (intro bar, no beat)
    drone = pad(['D3', 'A3', 'D4'], 2.3, gain=0.11, cutoff=900, att=1.6, rel=0.4, detune=0.08)
    music.add(0.0, drone)
    sfx.add(TI['ignite'], bell(nf('A5'), 2.0, 0.075), 0.0); send.add(TI['ignite'], bell(nf('A5'), 2.0, 0.08), 0.0)
    sfx.add(TI['ignite'], kick(0.16, 0.3, 90, 52))
    for p in TI['pulses']:
        sfx.add(p + 0.02, kick(0.2, 0.26, 90, 55))
        sfx.add(p + 0.02, pluck(nf('D6'), 0.6, 0.3, 0.06), 0.1); send.add(p + 0.02, pluck(nf('D6'), 0.6, 0.3, 0.06))
    r0, r1 = TI['rotorDraw'][0], TI['launch'] - 0.04
    sfx.add(r0, rotor(r1 - r0), np.linspace(-0.1, 0.1, n_(r1 - r0)), 0.3)
    sfx.add(1.15, riser(TI['launch'] - 0.06 - 1.15, 250, 6000, 0.24))
    send.add(1.15, riser(TI['launch'] - 0.06 - 1.15, 250, 6000, 0.2))

    # Launch (bar 2 downbeat)
    L = TI['launch']
    sfx.add(L, impact(0.55)); send.add(L, impact(0.25))
    sfx.add(L - 0.02, whoosh(0.55, 400, 6000, 1.2, 0.55, 1.4, 0.35), 0.0)
    # Bar 2 (Bm) and bar 3 (G): pulse, bass, pad
    chords = [(2.0, ['B3', 'D4', 'F#4'], 'B1'), (4.0, ['G3', 'B3', 'D4'], 'G1')]
    for t0, ch, bn in chords:
        music.add(t0, pad(ch, 2.05, 0.16, 2400, 0.25, 0.25))
        for k in range(8):  # 8th-note bass, off-beats softer
            music.add(t0 + k * 0.25, bass_note(nf(bn) * (2 if k % 4 == 3 else 1), 0.22, 0.24 if k % 2 == 0 else 0.15))
    for b in range(8):  # beats 2.0 … 5.5
        tb = 2.0 + 0.5 * b
        if tb not in (2.0,): kickbus.add(tb, kick(0.62))
        music.add(tb + 0.25, hat(0.07), 0.25)
        music.add(tb + 0.125, hat(0.035), -0.3); music.add(tb + 0.375, hat(0.035), 0.3)
    # flight: nodes, loop swirl, exit whoosh
    for tn in (2.42, 3.14, 3.72): sfx.add(tn, tick(3800, 0.09), 0.3); sfx.add(tn + 0.03, tick(5200, 0.05), 0.35)
    sfx.add(2.70, whoosh(0.8, 700, 2600, 1.6, 0.30, 1.6, 0.5), np.sin(np.linspace(0, 2 * np.pi, n_(0.8))) * 0.6)
    sfx.add(3.80, whoosh(0.7, 3500, 500, 1.3, 0.55, 2.2, 0.55), np.linspace(0.1, 0.95, n_(0.7)))
    # Act 3 — bars condense, dot paints, dives
    b1 = TI['bar1']; sfx.add(b1[0] - 0.08, whoosh(b1[1] - b1[0] + 0.1, 1200, 5000, 1.5, 0.45, 2.5, 0.85), np.linspace(-0.9, -0.2, n_(b1[1] - b1[0] + 0.1)))
    sfx.add(b1[1], clack(1760, 0.36), -0.25); kickbus.add(b1[1], kick(0.5, 0.3)); send.add(b1[1], clack(1760, 0.2))
    c1 = TI['chip']
    if MARK:
        sfx.add(c1[0] - 0.05, whoosh(c1[1] - c1[0] + 0.06, 1800, 7000, 1.6, 0.3, 2.5, 0.85), np.linspace(-0.9, -0.4, n_(c1[1] - c1[0] + 0.06)))
        sfx.add(c1[1], clack(2637, 0.28), -0.4); send.add(c1[1], clack(2637, 0.16))
    de = TI['dotEnter']
    pe = (0.9, -0.3) if MARK else (0.3, -0.25)   # A: enters from the right; B: dives from above
    sfx.add(de[0] - 0.03, whoosh(0.5, 5000, 900, 1.8, 0.5, 1.2, 0.2), np.linspace(*pe, n_(0.5)))
    sfx.add(de[0], glide(1500, 700, de[1] - de[0], 0.10), np.linspace(*pe, n_(de[1] - de[0])))
    sfx.add(de[1], tick(2400, 0.12), -0.3)
    dv = TI['dive']
    sfx.add(dv[0], glide(1900, 420, dv[1] - dv[0] + 0.02, 0.14, 'pow'), np.linspace(-0.3, -0.15, n_(dv[1] - dv[0] + 0.02)))
    sfx.add(5.0, riser(1.0, 400, 8000, 0.34)); send.add(5.0, riser(1.0, 400, 8000, 0.2))
    for k in range(16):  # snare roll building into the apex
        tk = 5.0 + k * 0.0625; g = 0.06 + 0.22 * (k / 15) ** 2
        music.add(tk, snare(g), 0.1)
    # APEX impact (bar 4 downbeat)
    A = TI['apex']
    sfx.add(A, impact(1.0), -0.15); send.add(A, impact(0.55), -0.15); kickbus.add(A, kick(0.9, 0.5, 160, 50))
    sfx.add(A, bell(nf('D6'), 2.5, 0.12), -0.1); send.add(A, bell(nf('D6'), 2.5, 0.12))
    # zip + hop (pitch follows height), land, F unfolds, downwash, twinkles
    z = TI['zip']; sfx.add(z[0], glide(600, 2600, 0.09, 0.12), -0.1)
    hl = TI['hopLand']; hd = hl - z[1]
    u = np.linspace(0, 1, n_(hd)); hop_f = 900 * 2 ** (1.0 * (4 * u * (1 - u)) - 0.15 * u)
    hop = sine(hop_f, hd) * np.sin(np.pi * u) ** 0.8 * 0.11
    sfx.add(z[1], fade(hop), np.linspace(-0.25, 0.35, n_(hd))); send.add(z[1], fade(hop) * 0.6)
    sfx.add(z[1], whoosh(hd, 800, 2400, 1.4, 0.18, 1.2, 0.5), np.linspace(-0.25, 0.35, n_(hd)))
    music.add(6.0, pad(['D3', 'F#3', 'A3', 'E4'], 2.05, 0.15, 2600, 0.05, 0.3))
    music.add(6.0, bass_note(nf('D2'), 0.7, 0.22)); music.add(7.0, bass_note(nf('D2'), 0.7, 0.2))
    for tb in (6.5, 7.5): music.add(tb, hat(0.06), 0.2)
    sfx.add(hl, kick(0.55, 0.3, 110, 50), 0.3); sfx.add(hl, clack(1318.5, 0.18), 0.3)
    sfx.add(TI['fStem'][1] - 0.04, clack(2093, 0.16), 0.3); sfx.add(TI['fTop'][1] - 0.03, clack(2794, 0.14), 0.35)
    dw = whoosh(0.9, 3000, 700, 0.9, 0.42, 1.0, 0.25)
    sfx.add(TI['letters'] - 0.02, np.stack([dw, np.roll(dw, n_(0.012))]) * 0.9)
    twinkle = ['D6', 'E6', 'F#6', 'A6', 'B6', 'D7']
    for r, nm in enumerate(twinkle):
        tk = TI['letters'] + r * (TI['letterStagger'] * 1.6)
        pn = (-1) ** r * (0.25 + 0.1 * r)
        sfx.add(tk, pluck(nf(nm), 0.9, 0.5, 0.075), pn); send.add(tk, pluck(nf(nm), 0.9, 0.5, 0.07), pn)
    # FINAL LOCK (bar 5 downbeat): hit, shimmer sweep, spec ticks, resolve
    F = TI['sweep'][0]
    sfx.add(F - 0.42, riser(0.4, 600, 7000, 0.16)); send.add(F - 0.42, riser(0.4, 600, 7000, 0.1))
    kickbus.add(F, kick(0.8, 0.5, 150, 52)); sfx.add(F, impact(0.42), 0.0); send.add(F, impact(0.3))
    music.add(F, pad(['D3', 'A3', 'C#4', 'E4', 'F#4'], 2.3, 0.17, 3000, 0.04, 0.9))
    music.add(F, bass_note(nf('D2'), 1.4, 0.22))
    sw = TI['sweep']
    for k, nm in enumerate(['A6', 'C#7', 'E7', 'F#7', 'A7']):
        tk = sw[0] + 0.05 + k * 0.1
        sfx.add(tk, bell(nf(nm), 1.4, 0.035), -0.7 + 0.35 * k); send.add(tk, bell(nf(nm), 1.4, 0.05), -0.7 + 0.35 * k)
    # pre-wipe swell into the ending
    sfx.add(ID - 0.4, whoosh(0.9, 400, 1600, 0.8, 0.06, 2.0, 0.5), 0.0)
    return music, sfx, send, kickbus


# ------------------------------------------------------------------ the ending (reusable, 4 s)
def build_ending():
    """"Horizon": restrained — a breath-like swell into the 4-note sonic logo, a soft deep landing on the lock,
    a glassy shimmer while the horizon line draws, a warm pad tail. Same audio for the film pull-back and the standalone."""
    dur = ED + 1.0
    music, sfx, send, kickbus = Bus(dur), Bus(dur), Bus(dur), Bus(dur)
    lock = TE['lock']
    # breath: a filtered pad swelling into the lock, plus a reversed bell (reverse-reverb feel)
    n = n_(lock + 0.05); u = np.linspace(0, 1, n)
    sw = pad(['A3', 'D4', 'E4'], lock + 0.05, 0.13, 900, 0.6, 0.05)
    sw = sw * (u ** 1.4)
    music.add(0.0, sw)
    rb = bell(nf('A5'), 1.2, 0.065)[::-1]
    sfx.add(lock - 1.2 + 0.01, fade(rb, 0.01, 0.003)); send.add(lock - 1.2 + 0.01, fade(rb, 0.01, 0.003) * 0.7)
    air = svf(noise(n_(1.1)), 900 + 2600 * np.linspace(0, 1, n_(1.1)) ** 2, 0.7, 'bp') * np.linspace(0, 1, n_(1.1)) ** 2 * 0.05
    sfx.add(lock - 1.1, np.stack([air, np.roll(air, n_(0.015))]))
    # the line drawing out: a glassy high tone spreading to both sides
    lt = TE['line']; ln = lt[1] - lt[0] + 0.6
    t = tt(ln); gl = (np.sin(2 * np.pi * nf('E7') * t) + 0.5 * np.sin(2 * np.pi * nf('A7') * t)) * np.sin(np.pi * np.clip(t / ln, 0, 1)) ** 2 * 0.018
    for pn in (-0.75, 0.75): sfx.add(lt[0], fade(gl), np.linspace(0, pn, len(gl))); send.add(lt[0], fade(gl), np.linspace(0, pn, len(gl)))
    sfx.add(TE['accent'][0], pluck(nf('A6'), 0.8, 0.4, 0.05), 0.0); send.add(TE['accent'][0], pluck(nf('A6'), 0.8, 0.4, 0.05))
    # sonic logo: A4 – D5 – E5 – A5 rising in 16ths, the last note on the lock
    logo = [('A4', lock - 0.375, -0.3), ('D5', lock - 0.25, -0.1), ('E5', lock - 0.125, 0.1), ('A5', lock, 0.0)]
    for nm, tk, pn in logo:
        last = nm == 'A5'
        sfx.add(tk, pluck(nf(nm), 2.8 if last else 1.0, 0.6, 0.2 if last else 0.13), pn)
        sfx.add(tk, bell(nf(nm) * 2, 2.6 if last else 0.9, 0.045), pn)
        send.add(tk, pluck(nf(nm), 2.8 if last else 1.0, 0.6, 0.22), pn)
    # the landing: soft and deep, not a slam
    tl = tt(1.6); sub = sine(46 + 40 * np.exp(-tl / 0.06), 1.6) * np.exp(-tl / 0.42) * 0.42
    kickbus.add(lock, fade(sub)); send.add(lock, fade(sub) * 0.3)
    sfx.add(lock, filt(impact(0.16), 'lowpass', 2500))
    music.add(lock - 0.02, pad(['D3', 'A3', 'E4', 'F#4', 'A4'], ED - lock + 0.4, 0.17, 2200, 0.12, 1.5))
    music.add(lock, bass_note(nf('D2'), 1.8, 0.2))
    # glint gliding along the horizon: one soft high bell travelling L→R
    gt = TE['glint']; sfx.add(gt[0] + 0.3, bell(nf('E7'), 1.6, 0.018), np.linspace(-0.6, 0.6, n_(1.6))); send.add(gt[0] + 0.3, bell(nf('E7'), 1.6, 0.03))
    return music, sfx, send, kickbus


# ------------------------------------------------------------------ mix
def mix(parts, dur):
    music, sfx, send, kickbus = parts
    n = n_(dur)
    k = kickbus.x[:, :n]
    # sidechain: duck the music under each kick
    kenv = np.abs(k).max(axis=0)
    kenv = signal.lfilter([1 - np.exp(-1 / (0.09 * SR))], [1, -np.exp(-1 / (0.09 * SR))], kenv)
    duck = 1 - 0.55 * np.clip(kenv / (kenv.max() + 1e-9), 0, 1)
    m = music.x[:, :n] * duck
    s = sfx.x[:, :n]
    wet = reverb(send.x[:, :n] + 0.18 * m + 0.08 * s)
    out = 1.0 * m + 1.0 * s + 0.62 * k + 0.42 * wet
    out = filt(out, 'highpass', 40, 4)
    return out, {'music': m, 'sfx': s, 'kick': 0.62 * k, 'reverb': 0.42 * wet}


def limiter(x, ceiling_db=-1.2, look=0.002, rel=0.06):
    c = 10 ** (ceiling_db / 20)
    up = signal.resample_poly(x, 4, 1, axis=1)
    pk = np.abs(up).max(axis=0).reshape(-1, 4).max(axis=1)[: x.shape[1]]
    pk = np.pad(pk, (0, x.shape[1] - len(pk)))
    g = np.minimum(1, c / np.maximum(pk, 1e-9))
    nl = n_(look)
    g = np.minimum.reduce([np.roll(g, -i) for i in range(nl)])  # lookahead min
    a = np.exp(-1 / (rel * SR)); out = np.empty_like(g); cur = 1.0
    for i, v in enumerate(g.tolist()):
        cur = v if v < cur else a * cur + (1 - a) * v
        out[i] = cur
    return x * out


def write(path, x):
    import wave
    y = np.clip(x, -1, 1)
    pcm = np.ascontiguousarray((y.T * 8388607).astype('<i4'))
    b = pcm.astype('<i4').view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(b)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = args[0] if args else os.path.join(ROOT, 'render')
    os.makedirs(os.path.join(out, 'stems'), exist_ok=True)
    ident, ist = mix(build_ident(), ID + 1.2)
    ending, est = mix(build_ending(), ED)
    # ending: hard length, fade with the picture
    fn = n_(TE['fade'][1] - TE['fade'][0]); ending[:, -fn:] *= np.cos(np.linspace(0, np.pi / 2, fn)) ** 2
    full = np.zeros((2, n_(ID + ED)))
    nI = n_(ID + 0.9)
    tail = np.ones(nI); tail[n_(ID - 0.05):] = np.cos(np.linspace(0, np.pi / 2, nI - n_(ID - 0.05))) ** 2
    full[:, :nI] += ident[:, :nI] * tail
    full[:, n_(ID):] += ending[:, : full.shape[1] - n_(ID)]
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(full.T)
    gain = 10 ** ((-14.0 - lufs) / 20)
    full_m = limiter(full * gain); end_m = limiter(ending * gain)
    write(os.path.join(out, 'ident_full.wav'), full_m)
    write(os.path.join(out, 'ending.wav'), end_m)
    for k, v in ist.items(): write(os.path.join(out, 'stems', f'ident_{k}.wav'), np.clip(v * gain, -1, 1))
    for k, v in est.items(): write(os.path.join(out, 'stems', f'ending_{k}.wav'), np.clip(v * gain, -1, 1))
    up = signal.resample_poly(full_m, 4, 1, axis=1)
    print(f'raw {lufs:.1f} LUFS, gain {20*np.log10(gain):+.1f} dB → full {meter.integrated_loudness(full_m.T):.1f} LUFS, '
          f'ending {meter.integrated_loudness(end_m.T):.1f} LUFS, true peak {20*np.log10(np.abs(up).max()):.2f} dBTP')
    # loudness per second (sanity: rises through the build, hits are the loudest)
    rms = [20 * np.log10(np.sqrt((full_m[:, n_(s):n_(s + 0.5)] ** 2).mean()) + 1e-9) for s in np.arange(0, ID + ED, 0.5)]
    print('RMS dBFS per 0.5 s:', ' '.join(f'{r:.0f}' for r in rms))


if __name__ == '__main__':
    main()
