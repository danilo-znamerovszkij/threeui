"""TTS bake-off: same quiz-host lines per language, open-source voices (Kokoro vs Piper), scored by multilingual Whisper WER."""
import os, re, json, wave, io, numpy as np, soundfile as sf
from scipy.signal import resample_poly
M = '/tmp/claude-0/-home-user-threeui/7db96c92-26b9-5539-8748-7f4c5af95306/scratchpad/models'
LINES = {
 'en': ["Three clues. Name them before the time runs out.", "A Serbian inventor who lit up the modern world. Who am I?",
        "Red, gold, green and a black star. Whose flag?", "It's Turkmenistan. The flag features five traditional carpet patterns.",
        "Last orders! Double points.", "How did your table do? Score in the comments."],
 'es': ["Tres pistas. Dilo antes de que se acabe el tiempo.", "Un inventor serbio que iluminó el mundo moderno. ¿Quién soy?",
        "Rojo, oro, verde y una estrella negra. ¿De quién es la bandera?", "Es Turkmenistán. Su bandera lleva cinco dibujos de alfombras tradicionales.",
        "¡Última ronda! Puntos dobles.", "¿Qué tal le ha ido a tu mesa? Deja tu puntuación en los comentarios."],
 'fr': ["Trois indices. Trouvez la réponse avant la fin du temps.", "Un inventeur serbe qui a éclairé le monde moderne. Qui suis-je ?",
        "Rouge, or, vert et une étoile noire. À qui est ce drapeau ?", "C'est le Turkménistan. Son drapeau montre cinq motifs de tapis traditionnels.",
        "Dernière tournée ! Points doubles.", "Comment s'en est sortie votre table ? Donnez votre score en commentaire."]}
CANDS = {'en': [('kokoro', 'bm_george'), ('kokoro', 'bm_fable'), ('kokoro', 'af_heart'), ('kokoro', 'af_bella'), ('piper', 'en_GB-alan-medium'), ('piper', 'en_GB-northern_english_male-medium')],
         'es': [('kokoro', 'ef_dora'), ('kokoro', 'em_alex'), ('kokoro', 'em_santa'), ('piper', 'es_ES-davefx-medium'), ('piper', 'es_ES-sharvard-medium')],
         'fr': [('kokoro', 'ff_siwis'), ('piper', 'fr_FR-siwis-medium'), ('piper', 'fr_FR-tom-medium')]}
KLANG = {'en': None, 'es': 'es', 'fr': 'fr-fr'}
_k = None
def kokoro(text, voice, lang):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(f'{M}/model_fp32.onnx', f'{M}/voices.npz')
    l = lang if lang else ('en-gb' if voice[0] == 'b' else 'en-us')
    a, sr = _k.create(text, voice=voice, speed=1.05, lang=l)
    return np.asarray(a, np.float32), sr
_p = {}
def piper(text, voice):
    from piper import PiperVoice
    if voice not in _p:
        _p[voice] = PiperVoice.load(f'{M}/piper/{voice}.onnx')
    v = _p[voice]; buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        v.synthesize_wav(text, w)
    buf.seek(0); a, sr = sf.read(buf, dtype='float32'); return a, sr
def norm(s):
    return re.findall(r"[a-zà-ÿñç']+", s.lower())
if __name__ == '__main__':
    from faster_whisper import WhisperModel
    wm = WhisperModel('small', device='cpu', compute_type='int8')
    res = {}
    for lang, cands in CANDS.items():
        for eng, voice in cands:
            refw, hypw, durs = [], [], []
            for i, line in enumerate(LINES[lang]):
                a, sr = kokoro(line, voice, KLANG[lang]) if eng == 'kokoro' else piper(line, voice)
                sf.write(f'{lang}_{voice}_{i}.wav', a, sr); durs.append(len(a) / sr)
                segs, _ = wm.transcribe(resample_poly(a, 16000, sr).astype(np.float32), language=lang, beam_size=3)
                hyp = ' '.join(s.text for s in segs)
                refw += norm(line); hypw += norm(hyp)
            hs = set(hypw); rec = sum(w in hs for w in refw) / len(refw)
            res[f'{lang}|{eng}|{voice}'] = {'word_recall': round(rec, 3), 'sec_per_word': round(sum(durs) / len(refw), 3)}
            print(lang, eng, voice, res[f'{lang}|{eng}|{voice}'], flush=True)
    json.dump(res, open('bakeoff_results.json', 'w'), indent=1)
