"""Episode builder: questions -> voice (Kokoro TTS) -> timeline -> audio mix -> episode.json.

Usage (library):  build_episode(cfg) -> dict ; see batch.py for the 15s/60s plans.
"""
import hashlib, json, os, re, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import audio  # noqa: E402

MODELS = os.environ.get('KOKORO_DIR', '/tmp/claude-0/-home-user-threeui/7db96c92-26b9-5539-8748-7f4c5af95306/scratchpad/models')
CACHE = os.path.join(ROOT, '.cache', 'tts')
SR = audio.SR

_kokoro = None


def kokoro():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(os.path.join(MODELS, 'model_fp32.onnx'), os.path.join(MODELS, 'voices.npz'))
    return _kokoro


# ------------------------------------------------------------------ text helpers
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()


def two(n):
    if n < 20:
        return ONES[n]
    t, o = divmod(n, 10)
    return TENS[t] + ('-' + ONES[o] if o else '')


def year_words(y):
    y = int(y)
    if 2000 <= y <= 2009:
        return 'two thousand' + (' and ' + ONES[y - 2000] if y > 2000 else '')
    if y < 1000:
        h, r = divmod(y, 100)
        if y < 100:
            return two(y)
        return f'{ONES[h]} hundred' + (f' and {two(r)}' if r else '')
    a, b = divmod(y, 100)
    if b == 0:
        return f'{two(a)} hundred'
    if b < 10:
        return f'{two(a)} oh {ONES[b]}'
    return f'{two(a)} {two(b)}'


PRONOUNCE = {'Laozi': 'Lao Tzu', 'Suleiman': 'Soo-lay-mahn', 'Mauritius': 'Mor-ish-us', 'Brasília': 'Brazeelia',
             'Nisshōki': 'Nee-show-kee', 'Tenochtitlan': 'Tenotch-titlan', 'Xi': 'Shee', 'Qin': 'Chin'}
ROMAN = {'I': 'the First', 'II': 'the Second', 'III': 'the Third', 'IV': 'the Fourth', 'V': 'the Fifth', 'VI': 'the Sixth',
         'VII': 'the Seventh', 'VIII': 'the Eighth', 'XIV': 'the Fourteenth', 'XVI': 'the Sixteenth'}


SPOKEN = {'T. Roosevelt': 'Theodore Roosevelt', 'F. D. Roosevelt': 'Franklin D. Roosevelt', 'Indira Gandhi PM': 'Indira Gandhi',
          'Bldg': 'Building', 'Eq. Guinea': 'Equatorial Guinea', 'J.-J. Rousseau': 'Jean-Jacques Rousseau', 'E. Bulwer-Lytton': 'Edward Bulwer-Lytton',
          '1.69m': 'one point six nine metres', '5ft 7in': 'five foot seven'}


def speakable(s):
    for k, v in SPOKEN.items():
        s = s.replace(k, v)
    s = re.sub(r"\b([A-Z][a-z]+) (I{1,3}|IV|VI{0,3}|XIV|XVI)\b", lambda m: m.group(1) + ' ' + ROMAN.get(m.group(2), m.group(2)), s)
    for k, v in PRONOUNCE.items():
        s = re.sub(r'\b' + k + r'\b', v, s)
    s = s.replace('—', ', ').replace('–', ' to ').replace('&', 'and')
    s = re.sub(r'\b(\d{1,4})\s?BC\b', lambda m: year_words(m.group(1)) + ' B C', s)
    s = re.sub(r'\bAD\s?(\d{1,4})\b', lambda m: 'A D ' + year_words(m.group(1)), s)
    s = re.sub(r'(?<![\d,.])\b(1[0-9]{3}|20[0-2][0-9])\b(?![\d,])', lambda m: year_words(m.group(1)), s)
    s = re.sub(r'(\d{1,4})s\b', lambda m: (year_words(m.group(1)) if len(m.group(1)) == 4 else m.group(1)) + "'s", s)
    s = s.replace('km²', ' square kilometres').replace(' km', ' kilometres').replace('%', ' percent')
    return s


CUR = {'lang': 'en', 'i18n': None}
# spoken-only fixes found with the multilingual Whisper audit (on-screen text unchanged)
PRON_LANG = {'fr': {'Qui suis-je ?': 'Devinez qui je suis.', 'Qui suis-je?': 'Devinez qui je suis.', 'qui suis-je': 'qui je suis', 'Tesla': 'Tessla'}}
PIN_WORD = {'en': 'Pin', 'es': 'Pin', 'fr': 'Point'}
_piper = {}


def piper_tts(text, model, speaker, speed):
    import io, wave
    from piper import PiperVoice, SynthesisConfig
    if model not in _piper:
        _piper[model] = PiperVoice.load(os.path.join(MODELS, 'piper', model + '.onnx'))
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        _piper[model].synthesize_wav(text, w, syn_config=SynthesisConfig(speaker_id=speaker, length_scale=1.0 / speed))
    buf.seek(0)
    return sf.read(buf, dtype='float32')


def tts(text, voice, speed=1.0):
    text = speakable(text) if CUR['lang'] == 'en' else text
    for k, v in PRON_LANG.get(CUR['lang'], {}).items():
        text = text.replace(k, v)
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(f'{voice}|{speed}|{text}'.encode()).hexdigest()[:16]
    p = os.path.join(CACHE, key + '.wav')
    if not os.path.exists(p):
        if voice.startswith('piper:'):
            _, model, *spk = voice.split(':')
            a, sr = piper_tts(text, model, int(spk[0]) if spk else None, speed)
        else:
            lang = {'es': 'es', 'fr': 'fr-fr'}.get(CUR['lang']) or ('en-gb' if voice[0] == 'b' else 'en-us')
            a, sr = kokoro().create(text, voice=voice, speed=speed, lang=lang)
        a = np.asarray(a, dtype=np.float32)
        # trim silence
        idx = np.where(np.abs(a) > 0.01)[0]
        if len(idx):
            a = a[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.06 * sr)]
        if sr != SR:
            from scipy.signal import resample_poly
            a = resample_poly(a, SR, sr).astype(np.float32)
        a = a / (np.max(np.abs(a)) or 1) * 0.92
        sf.write(p, a, SR)
    a, _ = sf.read(p, dtype='float32')
    return a


def dur(a):
    return len(a) / SR


# ------------------------------------------------------------------ copy
REVEAL = ['It\'s {a}.', 'The answer: {a}.', '{a}, of course.', 'It\'s {a}!', 'Correct answer: {a}.', 'That\'s {a}.']
TEAMS = ['Les Quizerables', 'Quizteama Aguilera', 'The Spanish Inquizition', 'Tequila Mockingbird', 'E = MC Hammered',
         'Universally Challenged', 'The Quizzly Bears', 'Agatha Quiztie', 'Beer Pressure', 'The Pint Glass Ceiling']
LABELS = {1: 'Easy', 2: 'Warm-up', 3: 'Getting tricky', 4: 'Hard', 5: 'Fiendish'}
FORMAT_NAME = {'silhouette': 'Silhouette round', 'zoom': 'Zoom round', 'pins': 'Map round', 'borders': 'Neighbours round',
               'flag': 'Flag round', 'river': 'River round', 'classic': 'General round', 'higher': 'Higher or lower',
               'image': 'Picture round', 'timeline': 'Timeline round', 'year': 'What year?', 'clues': 'Three clues',
               'quote': 'Who said it?'}


def h(s):
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


def loc(path, default):
    d = CUR['i18n']
    for k in path.split('.'):
        if not isinstance(d, dict) or k not in d:
            return default
        d = d[k]
    return d


def answer_spoken(q):
    if q.get('answer_spoken'):
        return q['answer_spoken']
    a = q['options'][q['answer']]
    if q['format'] == 'pins':
        return f'{a}, {q["visual"]["target"]}'
    if q['format'] == 'river' and not a.lower().startswith('the '):
        return 'the ' + a
    return a


def prep_question(q):
    q = json.loads(json.dumps(q))
    v = q.setdefault('visual', {})
    q['answer_en'] = q['options'][q['answer']]
    tr = loc('questions.' + q['id'], None) if CUR['i18n'] else None
    if tr:
        for k in ('prompt', 'voice', 'fact', 'fact_voice', 'answer_spoken'):
            if tr.get(k):
                q[k] = tr[k]
        if q['format'] != 'pins' and tr.get('options'):
            q['options'] = tr['options']
        for k, val in (tr.get('visual_text') or {}).items():
            v[k] = val
    if q['format'] == 'pins':
        q['options'] = [f"{PIN_WORD.get(CUR['lang'], 'Pin')} {o}" for o in q['options']]
    if v.get('icon'):
        cps = [f'{ord(c):X}' for c in v['icon'] if ord(c) not in (0xFE0F, 0x200D)]
        v['iconFile'] = '-'.join(cps)
    return q


# ------------------------------------------------------------------ episode
def _build_episode(cfg):
    """cfg: name, questions[list], theme, voice, speed, mode ('short'|'long'), outdir, hook, think(s)"""
    voice, speed, mode = cfg['voice'], cfg.get('speed', 1.05), cfg['mode']
    CUR['lang'] = cfg.get('lang', 'en')
    CUR['i18n'] = json.load(open(os.path.join(ROOT, 'data', 'i18n', CUR['lang'] + '.json'))) if CUR['lang'] != 'en' else None
    is_open = cfg.get('open', False)
    think_len = cfg.get('think', 5.0 if is_open else 3.0)
    segs, vev, fev = [], [], []
    t = 0.0
    qs = [prep_question(q) for q in cfg['questions']]
    rnd = np.random.default_rng(h(cfg['name']) % 2**32)
    teams = loc('teams', None) or cfg.get('teams') or (list(rnd.choice(TEAMS, 2, replace=False)) if mode == 'long' else [rnd.choice(TEAMS)])
    team_scores = {tm: 0 for tm in teams}
    total_pts = 0

    if mode == 'long':
        hook_line = cfg.get('hook_voice', 'Five questions, easy to fiendish. Keep score.')
    for qi, q in enumerate(qs):
        last = (mode == 'long' and qi == len(qs) - 1)
        if last:
            # last orders interstitial
            bell_seg = {'kind': 'lastorders', 't0': t, 't1': t + 2.4}
            segs.append(bell_seg)
            fev.append((t + 0.05, 'bell', -3))
            vb = tts(loc('voice_lines.last_orders', 'Last orders! Double points.'), voice, speed)
            vev.append((t + 0.55, vb))
            t += max(2.4, 0.55 + dur(vb) + 0.3)
            bell_seg['t1'] = t
        t0 = t
        ask_at = 0.08 if (qi == 0) else 0.3
        va = tts(q['voice'], voice, speed)
        if qi == 0 and mode == 'long':
            # hook spoken first, while Q1 is already on screen
            vh = tts(hook_line, voice, speed)
            vev.append((t0 + 0.05, vh))
            ask_at = 0.05 + dur(vh) + 0.25
        opts = 0.3 if qi == 0 else max(0.55, ask_at + 0.45)
        L = mode == 'long'
        think = max(ask_at + dur(va) + (-0.4 if L else 0.15), opts + 1.0)
        think_end = think + think_len
        e1 = think_end + (0.1 if L else 0.12)
        e2 = e1 + (0.45 if L else 0.55)
        rv = e2 + (0.5 if L else 0.6)
        if is_open:
            e1 = e2 = think_end + 0.05
            rv = think_end + 0.3
        vr = tts(rnd.choice(loc('voice_lines.reveal_templates', REVEAL)).format(a=answer_spoken(q)), voice, speed)
        fact_at = rv + max(0.7, dur(vr) + 0.1)
        vf = tts(q.get('fact_voice') or q['fact'], voice, speed)
        fact_v_at = rv + dur(vr) + 0.2
        end = max(fact_v_at + dur(vf) + 0.55, rv + 3.2)
        if qi in cfg.get('mute_facts', ()):
            vf = None
            fact_at = rv + 0.5
            read = 0.6 + 0.14 * len(q['fact'].split())
            end = max(rv + dur(vr) + 0.35, fact_at + read)
        if mode == 'short':
            budget = cfg.get('duration', 15.0) - cfg.get('outro', 1.7) - t0
            if end > budget:
                # drop fact voice; keep fact card on screen
                vf = None
                end = min(budget, max(rv + 3.0, budget))
            end = max(end, budget)
        seg = {'kind': 'question', 't0': t0, 't1': t0 + end, 'q': q, 'open': is_open,
               'label': loc('ui.format_names.' + q['format'], FORMAT_NAME.get(q['format'], 'Round')) + ' · ' + loc('ui.difficulty_labels.' + str(q['difficulty']), LABELS[q['difficulty']]),
               'marks': {'ask': ask_at, 'opts': opts, 'think': think, 'thinkEnd': think_end, 'elim1': e1, 'elim2': e2,
                         'reveal': rv, 'fact': fact_at},
               'factLabel': loc('ui.double', 'Double points') if last else loc('ui.worth_knowing', cfg.get('fact_label', 'Worth knowing'))}
        if mode == 'long':
            tm = teams[qi % len(teams)]
            p_right = {1: .95, 2: .85, 3: .6, 4: .45, 5: .3}[q['difficulty']]
            right = rnd.random() < p_right
            wrongs = [i for i in range(3) if i != q['answer']]
            pick = q['answer'] if right else int(rnd.choice(wrongs))
            seg['rival'] = {'team': tm, 'pick': pick}
            pts = 2 if last else 1
            total_pts += pts
            for other in teams:
                ok = right if other == tm else (rnd.random() < p_right)
                team_scores[other] += pts if ok else 0
        segs.append(seg)
        vev.append((t0 + ask_at, va))
        vev.append((t0 + rv + 0.05, vr))
        if vf is not None:
            vev.append((t0 + fact_v_at, vf))
        # sfx
        fev.append((t0 + 0.0, 'whoosh', -16 if qi else -22)) if cfg.get('style', 'v2') == 'v1' or qi else None
        for i in range(3):
            fev.append((t0 + opts + i * 0.09, 'pop', -12)) if cfg.get('style', 'v2') == 'v1' else None
        fev.append((t0 + think - 0.05, 'pour', -6)) if cfg.get('style', 'v2') == 'v1' else None
        for k in range(int(think_len)):
            fev.append((t0 + think + k, 'tick' if k < think_len - 1 else 'tock', -6 if cfg.get('style', 'v2') == 'v1' else -13))
        fev.append((t0 + e1, 'strike', -3 if cfg.get('style', 'v2') == 'v1' else -11)) if not is_open else None
        fev.append((t0 + e1 + 0.05, 'thud', -14 if cfg.get('style', 'v2') == 'v1' else -20)) if not is_open else None
        fev.append((t0 + e2, 'strike', -3 if cfg.get('style', 'v2') == 'v1' else -11)) if not is_open else None
        fev.append((t0 + e2 + 0.05, 'thud', -14 if cfg.get('style', 'v2') == 'v1' else -20)) if not is_open else None
        fev.append((t0 + rv, 'ding', -4 if cfg.get('style', 'v2') == 'v1' else -9))
        fev.append((t0 + rv + 0.08, 'clink', -10)) if cfg.get('style', 'v2') == 'v1' else None
        t = t0 + end

    if mode == 'long':
        sc = {'kind': 'score', 't0': t, 't1': t + 4.0, 'total': total_pts,
              'teams': [{'name': k, 'score': v} for k, v in sorted(team_scores.items(), key=lambda x: -x[1])],
              'ranks': [[f'0–{total_pts // 3}', loc('ui.ranks', ['Designated driver'] * 3)[0]], [f'{total_pts // 3 + 1}–{2 * total_pts // 3}', loc('ui.ranks', ['', 'Pub regular', ''])[1]],
                        [f'{2 * total_pts // 3 + 1}–{total_pts}', loc('ui.ranks', ['', '', 'Quizmaster'])[2]]]}
        vs = tts(loc('voice_lines.score', 'How did your table do? Score in the comments.'), voice, speed)
        vev.append((t + 0.4, vs))
        sc['t1'] = t + max(4.0, 0.3 + dur(vs) + 0.9)
        segs.append(sc)
        fev.append((t, 'whoosh', -10))
        t = sc['t1']
        duration = t
    else:
        outro = {'kind': 'outro', 't0': t, 't1': cfg.get('duration', 15.0), 'cap': cfg.get('outro_cap', 'Time at the bar'),
                 'title': cfg.get('outro_title', 'Got it? Tell the table.'), 'sub': cfg.get('outro_sub', '↓ the comments are the bar')}
        segs.append(outro)
        fev.append((t, 'whoosh_dn', -12))
        duration = outro['t1']
        if outro['t1'] - outro['t0'] < 1.0:
            outro['t1'] = outro['t0'] + 1.0
            duration = outro['t1']

    ep = {'lang': CUR['lang'], 'strings': loc('ui', None), 'name': cfg['name'], 'title': cfg.get('title'), 'theme': cfg['theme'], 'voice': voice, 'mode': mode, 'fps': cfg.get('fps', 30),
          'duration': round(duration, 3), 'seed': cfg['name'], 'segments': segs}
    if cfg.get('hook'):
        ep['hook'] = {'text': cfg['hook'], 't0': 0.2, 't1': min(3.2, segs[0]['t0'] + segs[0].get('marks', {}).get('think', 3))}
    if cfg.get('dry'):
        ep['dry'] = True
        return ep
    out = cfg['outdir']
    os.makedirs(out, exist_ok=True)
    mixd = audio.mix(duration, vev, fev, theme=cfg['theme'], music_gain_db=cfg.get('music_db', -24), seed=h(cfg['name']) % 1000)
    sf.write(os.path.join(out, 'audio.wav'), mixd, SR)
    json.dump(ep, open(os.path.join(out, 'episode.json'), 'w'), ensure_ascii=False, indent=1)
    return ep


def load_bank():
    qs = []
    for f in ('questions_geo.json', 'questions_hist.json', 'questions_hard.json'):
        p = os.path.join(ROOT, 'data', f)
        if os.path.exists(p):
            qs += json.load(open(p))
    return qs


def build_episode(cfg):
    """Long mode: drop spoken facts (easiest first) until duration <= target."""
    if cfg['mode'] != 'long':
        return _build_episode(cfg)
    target = cfg.get('target', 62.0)
    order = sorted(range(len(cfg['questions'])), key=lambda i: cfg['questions'][i]['difficulty'])
    muted = []
    while True:
        cfg['mute_facts'] = tuple(muted)
        ep = _build_episode(dict(cfg, dry=True))
        if ep['duration'] <= target or len(muted) == len(order):
            return ep if not ep.get('dry') else _build_episode(cfg)
        muted.append(order[len(muted)])
