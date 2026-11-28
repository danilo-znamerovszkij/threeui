"""Audit voice track with Whisper (faster-whisper, MIT): transcribe each episode's audio.wav
and compare against the scripted lines; flags low word-recall (mispronounced/buried VO)."""
import sys, json, re, glob, os
from faster_whisper import WhisperModel
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from build import speakable
m = WhisperModel('small.en', device='cpu', compute_type='int8')
norm = lambda s: re.findall(r"[a-z]+", s.lower())
res = {}
for d in sys.argv[1:]:
    ep = json.load(open(d + '/episode.json'))
    exp = []
    for s in ep['segments']:
        if s.get('q'): exp += norm(speakable(s['q']['voice'])) + norm(speakable(s['q'].get('fact_voice') or s['q']['fact']))
    import soundfile as sf
    from scipy.signal import resample_poly
    a, sr = sf.read(d + '/audio.wav', dtype='float32'); a = resample_poly(a, 16000, sr).astype('float32')
    segs, _ = m.transcribe(a, beam_size=3)
    txt = ' '.join(x.text for x in segs); got = set(norm(txt))
    rec = sum(w in got for w in exp) / max(1, len(exp))
    res[os.path.basename(d)] = round(rec, 2)
    print(f'{os.path.basename(d):28s} recall={rec:.2f} | {txt.strip()[:220]}')
