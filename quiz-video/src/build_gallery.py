"""Night Owl Gallery episodes (see DESIGN.md): visual/sound → short question → 3-2-1 → answer.

Spec: data/gallery_v1.json — list of videos:
  {name, title, voice, speed?, think?, end:{title, sub}, items:[{image|audio, q, answer, caption, say?, motion, focus?, zoom?, tile, portrait?}]}
Outputs out/gallery/<name>/{episode.json, audio.wav}; render with:  node src/render.cjs --player player_gallery.html out/gallery/<name>
"""
import json, os, sys, subprocess
import numpy as np
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build import tts, dur, CUR  # Kokoro TTS with cache
import audio

SR = audio.SR


def load_audio(path):
    """decode any audio file to mono float32 at SR via ffmpeg"""
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def bars_from(a, fps=30, n=36):
    """per-frame band energies (log-spaced 60 Hz–8 kHz), smoothed, normalised 0..1 — drives the music-round visual"""
    hop = SR // fps; win = 4096; out = []
    edges = np.geomspace(60, 8000, n + 1); freqs = np.fft.rfftfreq(win, 1 / SR)
    idx = [(np.searchsorted(freqs, edges[i]), max(np.searchsorted(freqs, edges[i]) + 1, np.searchsorted(freqs, edges[i + 1]))) for i in range(n)]
    w = np.hanning(win); prev = np.zeros(n)
    for s in range(0, max(1, len(a) - win), hop):
        X = np.abs(np.fft.rfft(a[s:s + win] * w))
        v = np.array([X[i:j].mean() for i, j in idx]); v = np.log1p(v * 4)
        prev = np.maximum(v, prev * 0.82); out.append(prev.copy())
    B = np.array(out); B = B / (np.percentile(B, 97) or 1)
    return np.clip(B, 0.03, 1).round(3).tolist()


def build(video):
    CUR['lang'] = 'en'; CUR['i18n'] = None
    voice, speed = video['voice'], video.get('speed', 1.05)
    think = video.get('think', 3.0)
    narrate = video.get('narrate', True)   # False: no voice at all (music rounds: the music is enough)
    use_sfx = video.get('sfx', True)       # False: no ticks or chime over the music
    segs, vo, fx, music = [], [], [], []
    t = 0.0
    said_q = None
    for i, it in enumerate(video['items']):
        t0 = t
        seg = {k: it[k] for k in ('q', 'answer', 'caption', 'image', 'motion', 'focus', 'zoom', 'tile', 'portrait', 'dir', 'fy') if k in it}
        seg['kind'] = 'q'
        # voice the question only when it changes (or on demand)
        qv = None
        if narrate and it.get('say', it['q'] != said_q):
            qv = tts(it.get('q_voice', it['q']), voice, speed); vo.append((t0 + 0.15, qv)); said_q = it['q']
        if 'audio' in it:
            clip = load_audio(os.path.join(ROOT, 'assets', it['audio']))
            L = min(len(clip), int(it.get('clip', 9.0) * SR)); clip = clip[:L]
            fade = np.ones(L); f = int(.12 * SR); fade[:f] = np.linspace(0, 1, f); fade[-int(.6 * SR):] = np.linspace(1, 0, int(.6 * SR))
            start = (0.15 + dur(qv) + 0.2) if qv is not None else 0.3
            # duck under the spoken answer (from the reveal), fade at the end
            r = int((start + it.get('listen', 3.5) + think) * SR); d = int(.25 * SR)
            if narrate and r < L: fade[r:r + d] *= np.linspace(1, .3, len(fade[r:r + d])); fade[r + d:] *= .3
            music.append((t0 + start, clip * fade * 0.9))
            seg['bars'] = [[0.03] * 36] * int(start * 30) + bars_from(clip)
            think_s = start + it.get('listen', 3.5)  # music keeps playing under the timer and the reveal
        else:
            look = max(video.get('look', 1.2), (0.15 + dur(qv) + 0.25) if qv is not None else 0)
            think_s = look
        think_e = think_s + think
        reveal = think_e + 0.05
        atxt = it.get('answer_voice', it['answer']); atxt += '' if atxt[-1] in '.!?' else '.'  # a full stop stops Kokoro adding a trailing vowel
        av = tts(atxt, voice, speed) if narrate else None
        if av is not None: vo.append((t0 + reveal + 0.1, av))
        hold = max(it.get('hold', 1.7), dur(av) + 0.6) if av is not None else it.get('hold', video.get('hold', 1.7))
        if 'audio' in it:
            hold = max(hold, start + L / SR - reveal)
        seg['marks'] = {'think': think_s, 'thinkEnd': think_e, 'reveal': reveal, 'end': reveal + hold}
        seg['t0'], seg['t1'] = t0, t0 + reveal + hold
        if use_sfx and not ('audio' in it and video.get('quiet_music', True)):
            for k in range(int(think)):
                fx.append((t0 + think_s + k, 'tick', video.get('tick_db', -22)))
            fx.append((t0 + reveal, 'ding', video.get('ding_db', -15)))
        segs.append(seg); t = seg['t1']
    end = video.get('end', {})
    ev = tts(end.get('voice', end.get('title', 'How many did you get?')), voice, speed) if narrate else None
    if ev is not None: vo.append((t + 0.35, ev))
    segs.append({'kind': 'end', 'title': end.get('title', 'How many did you get?'), 'sub': end.get('sub', ''), 'tile': end.get('tile', 'light'),
                 't0': t, 't1': t + max(2.6, dur(ev) + 1.2 if ev is not None else 0)})
    total = segs[-1]['t1']
    # mix: voice + soft sfx + music clips, no bed
    n = int(total * SR) + SR
    mix = np.zeros(n, np.float32)
    S = audio.sfx()
    for tt, a in vo + music:
        s = int(tt * SR); L = min(len(a), n - s); mix[s:s + L] += a[:L]
    for tt, name, g in fx:
        a = S[name] * 10 ** (g / 20); s = int(tt * SR); L = min(len(a), n - s); mix[s:s + L] += a[:L]
    bed = video.get('bed')
    if bed:  # a quiet public-domain bed under the non-music questions; it fades out wherever a music question plays
        B = load_audio(os.path.join(ROOT, 'assets', bed['src']))[int(bed.get('start', 0) * SR):]
        if len(B) < n: B = np.tile(B, int(n / max(1, len(B))) + 1)
        B = B[:n] / (np.max(np.abs(B[:n])) or 1) * bed.get('gain', 0.3)
        env = np.ones(n, np.float32); f = int(.5 * SR)
        for sg, it in zip(segs, video['items']):
            if 'audio' in it:
                s0, s1 = int(sg['t0'] * SR), int(sg['t1'] * SR)
                env[max(0, s0 - f):s0] = np.minimum(env[max(0, s0 - f):s0], np.linspace(1, 0, s0 - max(0, s0 - f)))
                env[s0:s1] = 0
                env[s1:s1 + f] = np.minimum(env[s1:s1 + f], np.linspace(0, 1, len(env[s1:s1 + f])))
        e = int(total * SR); env[max(0, e - int(1.5 * SR)):e] *= np.linspace(1, 0, e - max(0, e - int(1.5 * SR)))
        env[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))
        mix += B * env
    mix = mix[:int(total * SR)]
    mix = mix / (np.max(np.abs(mix)) or 1) * 0.89
    ep = {'handle': video.get('handle', '@nightowl_quiz'), 'name': video['name'], 'title': video['title'], 'voice': voice, 'fps': 30, 'duration': round(total, 3), 'segments': segs}
    out = os.path.join(ROOT, 'out', 'gallery', video['name']); os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, 'audio.wav'), mix, SR)
    json.dump(ep, open(os.path.join(out, 'episode.json'), 'w'), ensure_ascii=False)
    return ep


if __name__ == '__main__':
    V = json.load(open(os.path.join(ROOT, 'data', 'gallery_v1.json')))
    only = sys.argv[1:]
    for v in V:
        if only and v['name'] not in only:
            continue
        ep = build(v)
        print(v['name'], len(v['items']), 'items', ep['duration'], 's', flush=True)
