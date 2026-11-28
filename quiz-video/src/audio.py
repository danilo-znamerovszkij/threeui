"""Procedural audio for Last Orders: every sound is synthesised here (CC0 by construction).

- music_bed(): a quiet brushed-jazz trio loop (Rhodes-ish FM piano, walking bass, brushes + ride)
- sfx dictionary: tick, whoosh, strike (chalk), thud, ding, pour, bell, clink, pop
"""
import numpy as np
from scipy.signal import lfilter

SR = 44100
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env_exp(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


def adsr(n, a=0.005, r=0.05):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # soft edges
    return np.fft.irfft(X * m, len(x))


def sweep_bp(x, f0, f1, width=0.5):
    """time-varying bandpass via overlapping STFT frames"""
    n = 1024
    hop = 256
    out = np.zeros(len(x) + n)
    win = np.hanning(n)
    frames = range(0, len(x) - n, hop)
    total = max(1, len(frames))
    for k, s in enumerate(frames):
        fc = f0 * (f1 / f0) ** (k / total)
        seg = x[s:s + n] * win
        X = np.fft.rfft(seg)
        f = np.fft.rfftfreq(n, 1 / SR)
        g = np.exp(-0.5 * (np.log(np.maximum(f, 1) / fc) / width) ** 2)
        out[s:s + n] += np.fft.irfft(X * g, n) * win
    return out[:len(x)] / 1.5


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


# ---------------------------------------------------------------- SFX
def sfx_tick(pitch=1.0):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 1950 * pitch * t) * 0.6 + np.sin(2 * np.pi * 980 * pitch * t) * 0.5) * env_exp(n, 0.012)
    x += rng.standard_normal(n) * env_exp(n, 0.003) * 0.25
    return norm(x, 0.5)


def sfx_whoosh(d=0.45, up=True):
    x = rng.standard_normal(int(d * SR))
    y = sweep_bp(x, 350 if up else 3500, 3500 if up else 350, 0.6)
    e = np.sin(np.linspace(0, np.pi, len(y))) ** 2
    return norm(y * e, 0.35)


def sfx_strike():
    d = 0.32
    n = int(d * SR)
    x = rng.standard_normal(n)
    y = bandpass(x, 1800, 7000)
    # granular chalk texture
    gr = (rng.random(n // 220 + 1) > 0.35).astype(float)
    g = np.repeat(gr, 220)[:n] * (0.5 + 0.5 * rng.random(n))
    e = np.minimum(1, np.arange(n) / (0.02 * SR)) * env_exp(n, 0.16)
    return norm(y * g * e, 0.42)


def sfx_thud():
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    f = 140 * np.exp(-t * 7) + 70
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * env_exp(n, 0.07)
    return norm(x, 0.4)


def bell(f0=880, d=1.8, partials=((1, 1), (2.756, .5), (5.404, .25), (8.933, .12), (0.5, .3)), tau=0.6):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for r, a in partials:
        x += a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / (tau / (r ** 0.5)))
    x *= np.minimum(1, np.arange(n) / (0.002 * SR))
    return x


def sfx_ding():
    x = bell(1046.5, 1.6, tau=0.7) + 0.6 * bell(1568, 1.6, tau=0.5)
    return norm(x, 0.42)


def sfx_clink():
    x = bell(2600, 0.6, ((1, 1), (1.83, .7), (2.71, .5), (3.9, .3)), tau=0.12)
    x2 = bell(3150, 0.6, ((1, 1), (1.6, .6), (2.9, .4)), tau=0.1)
    x = x + np.concatenate([np.zeros(int(0.045 * SR)), x2])[:len(x)] * 0.7
    return norm(x, 0.3)


def sfx_bell_last_orders():
    one = bell(523.25, 1.4, ((1, 1), (2.4, .6), (3.9, .35), (5.4, .2), (0.5, .4)), tau=0.9)
    out = np.zeros(int(2.6 * SR))
    for k in range(4):
        s = int(k * 0.32 * SR)
        seg = one[:len(out) - s] * (1 - k * 0.12)
        out[s:s + len(seg)] += seg
    return norm(out, 0.55)


def sfx_pour(d=3.0):
    n = int(d * SR)
    x = rng.standard_normal(n)
    hiss = onepole_lp(x, 2400) - onepole_lp(x, 300)
    # bubbles: short rising sine chirps
    b = np.zeros(n)
    for _ in range(int(d * 26)):
        s = rng.integers(0, n - 4000)
        L = rng.integers(500, 1600)
        tt = np.arange(L) / SR
        f = rng.uniform(450, 1100) * (1 + 3 * tt)
        b[s:s + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.008) * rng.uniform(0.2, 0.6)
    e = np.minimum(1, np.arange(n) / (0.15 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.3 * SR))
    # pour gets lower in pitch-ish as glass fills: amplitude modulation
    am = 0.75 + 0.25 * np.sin(2 * np.pi * 6 * np.arange(n) / SR + rng.random())
    return norm((hiss * 0.6 * am + b * 0.5) * e, 0.22)


def sfx_pop():
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 600 * np.exp(-t * 30) + 220
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.03)
    return norm(x, 0.3)


# ---------------------------------------------------------------- music
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def ep_note(f, d, vel=0.5):
    """FM electric piano (Rhodes-ish)."""
    n = int(d * SR)
    t = np.arange(n) / SR
    idx = 1.8 * np.exp(-t / 0.25) * vel + 0.2
    mod = np.sin(2 * np.pi * f * t) * idx
    x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 1.1)
    x += 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.06) * vel  # tine
    x *= adsr(n, 0.003, 0.08)
    return x * vel


def bass_note(f, d, vel=0.7):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    x *= (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.45) * adsr(n, 0.004, 0.04)
    return x * vel


def ride(d=0.5, vel=0.25):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in (3120, 4370, 5230, 6610, 7790):
        x += np.sign(np.sin(2 * np.pi * f * t + rng.random() * 6))
    x = bandpass(x + rng.standard_normal(n) * 2, 4000, 12000)
    return x * np.exp(-t / 0.18) * vel / 6


def brush(d=0.25, vel=0.2):
    n = int(d * SR)
    x = bandpass(rng.standard_normal(n), 1500, 9000)
    e = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return x * e * vel


PROGS = {
    # (root midi, chord tones as semitones above root) per bar
    'brass': [(50, [3, 7, 10, 14]), (55, [4, 10, 14, 21]), (48, [4, 7, 11, 14]), (57, [4, 10, 13, 19])],
    'ink': [(53, [4, 7, 11, 14]), (51, [4, 7, 10, 14]), (50, [3, 7, 10, 14]), (55, [4, 10, 14, 17])],
    'chalk': [(45, [3, 7, 10, 14]), (50, [3, 7, 10, 14]), (55, [4, 10, 14, 21]), (48, [4, 7, 11, 14])],
    'paper': [(48, [4, 7, 11, 14]), (57, [3, 7, 10, 14]), (50, [3, 7, 10, 14]), (55, [4, 10, 14, 21])],
    'neon': [(52, [3, 7, 10, 14]), (57, [4, 10, 14, 19]), (50, [4, 7, 11, 14]), (47, [4, 10, 13, 19])],
}


def music_bed(dur, theme='brass', bpm=96, seed=1):
    r = np.random.default_rng(seed)
    beat = 60 / bpm
    bar = beat * 4
    n = int((dur + 2) * SR)
    out = np.zeros(n)
    prog = PROGS.get(theme, PROGS['brass'])

    def add(x, at, g=1.0):
        s = int(at * SR)
        if s >= n:
            return
        L = min(len(x), n - s)
        out[s:s + L] += x[:L] * g

    swing = beat * 0.62
    b = 0
    tb = 0.0
    while tb < dur + bar:
        root, tones = prog[b % len(prog)]
        # comping: hit on beat 1 "and" of 2 (pushed), sometimes 4
        hits = [0, beat * 1 + swing] + ([beat * 3 + swing] if r.random() < 0.5 else [])
        for h in hits:
            for k, tt in enumerate(tones):
                add(ep_note(hz(root + 12 + tt), beat * 1.6, 0.18 + 0.05 * r.random()), tb + h + k * 0.008)
        # walking bass
        nxt = prog[(b + 1) % len(prog)][0]
        walk = [root, root + tones[0], root + 7, nxt + (1 if r.random() < 0.5 else -1)]
        for i, mn in enumerate(walk):
            add(bass_note(hz(mn - 12), beat * 0.95, 0.55), tb + i * beat)
        # ride: ding ding-a ding
        for i in range(4):
            add(ride(0.6, 0.22 if i % 2 == 0 else 0.16), tb + i * beat)
            if i % 2 == 1:
                add(ride(0.4, 0.12), tb + i * beat + swing)
        for i in (1, 3):
            add(brush(0.22, 0.16), tb + i * beat)
        # soft brush swish over the bar
        add(brush(bar, 0.025), tb)
        tb += bar
        b += 1
    # gentle lowpass for warmth
    out = onepole_lp(out, 5200)
    return out[:int(dur * SR)]


def room_tone(dur, seed=3):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    x = r.standard_normal(n)
    x = onepole_lp(x, 400)
    x = onepole_lp(x, 400)
    x = x / (np.max(np.abs(x)) or 1) * 0.08
    return x


SFX = None


def sfx():
    global SFX
    if SFX is None:
        SFX = dict(tick=sfx_tick(), tock=sfx_tick(0.75), whoosh=sfx_whoosh(), whoosh_dn=sfx_whoosh(0.4, False),
                   strike=sfx_strike(), thud=sfx_thud(), ding=sfx_ding(), clink=sfx_clink(),
                   bell=sfx_bell_last_orders(), pour=sfx_pour(3.0), pop=sfx_pop())
    return SFX


def mix(duration, voice_events, sfx_events, theme='brass', music_gain_db=-25.0, duck_db=-9.0, seed=1):
    """voice_events: list of (t, np.array mono at SR). sfx_events: list of (t, name, gain_db)."""
    n = int(duration * SR)
    v = np.zeros(n)
    for t, a in voice_events:
        s = int(t * SR)
        L = min(len(a), n - s)
        if L > 0:
            v[s:s + L] += a[:L]
    fx = np.zeros(n)
    S = sfx()
    for t, name, g in sfx_events:
        a = S[name] * 10 ** (g / 20)
        s = int(max(0, t) * SR)
        L = min(len(a), n - s)
        if L > 0:
            fx[s:s + L] += a[:L]
    m = music_bed(duration, theme, seed=seed) * 10 ** (music_gain_db / 20) * 4
    m += room_tone(duration, seed) * 0.25
    # sidechain duck from voice envelope
    envv = np.abs(v)
    k = int(0.05 * SR)
    envv = np.convolve(envv, np.ones(k) / k, mode='same')
    duck = np.where(envv > 0.01, 10 ** (duck_db / 20), 1.0)
    duck = np.convolve(duck, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same')
    # fades
    fade = np.ones(n)
    fi, fo = int(0.05 * SR), int(0.6 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    out = v * 1.0 + fx + m * duck
    out *= fade
    # soft limiter
    out = np.tanh(out * 1.1) / np.tanh(1.1)
    peak = np.max(np.abs(out)) or 1
    out = out / peak * 0.89
    return out.astype(np.float32)

PROGS.update(night=PROGS['chalk'], green=PROGS['brass'], navy=PROGS['ink'])
