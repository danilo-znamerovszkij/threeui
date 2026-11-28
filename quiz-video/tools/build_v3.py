"""Build the v3 finals: 10 English (voice-cast British male / American female; 5 MC + 5 open-answer)
plus Spanish (Castilian, Piper es_ES sharvard) and French (Kokoro ff_siwis) versions of the 3 top-engagement episodes."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from build import build_episode, load_bank
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bank = {q['id']: q for q in load_bank()}
F = json.load(open(os.path.join(ROOT, 'data', 'finals_v3.json')))
VOICE = {'es': 'piper:es_ES-sharvard-medium:0', 'fr': 'ff_siwis'}
LOCAL = ['three-clues', 'world-tour', 'flag-night']
only = sys.argv[1:]
jobs = [(i, s, 'en') for i, s in enumerate(F)] + [(i, s, lg) for lg in ('es', 'fr') for i, s in enumerate(F) if s['name'] in LOCAL]
for i, s, lang in jobs:
    name = f"{i + 1:02d}_{s['name']}" + ('' if lang == 'en' else f'-{lang}')
    if only and name not in only:
        continue
    tr = json.load(open(os.path.join(ROOT, 'data', 'i18n', f'{lang}.json')))['episodes'][s['name']] if lang != 'en' else {}
    ep = build_episode(dict(name=name, questions=[bank[q] for q in s['qids']], theme=s['theme'], lang=lang,
                            voice=VOICE.get(lang, s['voice']), mode='long', open=s['open'], speed=s.get('speed', 1.1),
                            outdir=os.path.join(ROOT, 'out', 'finals_v3', name), title=tr.get('title', s['title']),
                            hook_voice=tr.get('hook_voice', s['hook_voice']), teams=['Les Quizerables', 'Quizteama Aguilera']))
    print(name, lang, ep['voice'], 'open' if s['open'] else 'mc', round(ep['duration'], 1), flush=True)
