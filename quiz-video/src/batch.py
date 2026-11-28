"""Plan + build batches.

  python3 src/batch.py drafts            -> out/drafts/NN_<theme>_<format>/   (50 x 15 s)
  python3 src/batch.py finals ids.json   -> out/finals/NN_<theme>_<topic>/    (10 x ~60 s)
"""
import json, os, sys, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build import build_episode, load_bank  # noqa: E402

THEMES = ['brass', 'ink', 'chalk', 'paper', 'neon']
VOICES = ['af_heart', 'bf_emma', 'bm_george', 'am_michael', 'bm_fable', 'af_bella']
HOOKS = ['Only regulars get this one', 'Three seconds. No Googling.', 'Your nan would know this',
         'Pub quiz, round one', 'Bet the table next to you gets this', 'Get it before the pint fills',
         'Easy… or is it?', 'One for the know-it-all']
GEO = ['silhouette', 'zoom', 'pins', 'borders', 'flag', 'river', 'classic', 'higher']
HIST = ['image', 'timeline', 'year', 'clues', 'classic', 'quote']


def plan_drafts(bank, n=50, seed=11):
    rnd = random.Random(seed)
    slots = [('geography', f) for f in GEO] + [('history', f) for f in HIST]
    used = set()
    plan = []
    for i in range(n):
        cat, fmt = slots[i % len(slots)]
        pool = [q for q in bank if q['category'] == cat and q['format'] == fmt and q['id'] not in used
                and 2 <= q['difficulty'] <= 4]
        if not pool:
            pool = [q for q in bank if q['category'] == cat and q['format'] == fmt and q['id'] not in used]
        if not pool:
            continue
        q = rnd.choice(pool)
        used.add(q['id'])
        theme = THEMES[i % 5]
        voice = VOICES[(i // 5 + i) % len(VOICES)]
        plan.append(dict(n=len(plan) + 1, qid=q['id'], theme=theme, voice=voice, hook=HOOKS[i % len(HOOKS)], fmt=fmt, cat=cat))
    return plan


def build_drafts():
    bank = load_bank()
    byid = {q['id']: q for q in bank}
    plan = plan_drafts(bank)
    out = os.path.join(ROOT, 'out', 'drafts')
    os.makedirs(out, exist_ok=True)
    for p in plan:
        name = f"{p['n']:02d}_{p['theme']}_{p['fmt']}"
        p['dir'] = name
        build_episode(dict(name=name, questions=[byid[p['qid']]], theme=p['theme'], voice=p['voice'], mode='short',
                           outdir=os.path.join(out, name), hook=p['hook']))
        print(name, p['qid'], p['voice'])
    json.dump(plan, open(os.path.join(out, 'plan.json'), 'w'), indent=1, ensure_ascii=False)


def build_finals(spec_path):
    """spec: list of {name, theme, voice, qids:[5 ids easy->hard], hook_voice?}"""
    bank = {q['id']: q for q in load_bank()}
    specs = json.load(open(spec_path))
    out = os.path.join(ROOT, 'out', os.environ.get('FINALS_DIR', 'finals'))
    for i, s in enumerate(specs):
        name = f"{i + 1:02d}_{s['name']}"
        ep = build_episode(dict(name=name, questions=[bank[x] for x in s['qids']], theme=s['theme'], voice=s['voice'],
                                mode='long', outdir=os.path.join(out, name), speed=s.get('speed', 1.08),
                                hook_voice=s.get('hook_voice', 'Five questions, easy to fiendish. Keep score.'),
                                title=s.get('title'), teams=['Les Quizerables', 'Quizteama Aguilera']))
        print(name, ep['duration'])


if __name__ == '__main__':
    if sys.argv[1] == 'drafts':
        build_drafts()
    else:
        build_finals(sys.argv[2])
