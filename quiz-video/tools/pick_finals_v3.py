"""Finals v3: 10 episodes, 5 multiple-choice + 5 open-answer, explicit voice casting.
Open answers are harder than 3-option MC; we convert MC-calibrated predictions with the guessing correction
    open% ≈ (MC% − 33.3) / 0.667
and aim open episodes at an open-answer ladder of 60 / 45 / 33 / 22 / 12 %."""
import json, re
S = json.load(open('research/bank_scores.json'))['items']
BANK = {q['id']: q for f in ('questions_geo.json', 'questions_hist.json', 'questions_hard.json') for q in json.load(open('data/' + f))}
MC_T = [68, 52, 40, 28, 15]
OPEN_T = [60, 45, 33, 22, 12]
to_open = lambda p: max(1.0, (p - 33.3) / 0.667)
GEO = ['silhouette', 'flag', 'pins', 'zoom', 'borders', 'river', 'higher', 'classic']
HIST = ['image', 'timeline', 'year', 'clues', 'quote', 'classic']
EPIS = [  # slug, title, theme, voice, formats, open?, hook
 ('shape-shifters', 'Shape Shifters', 'night', 'af_heart', ['silhouette'], True, 'Name the country from its shape. No options. Keep score.'),
 ('portrait-gallery', 'The Portrait Gallery', 'paper', 'bm_george', ['image'], False, 'Picture round. Keep score.'),
 ('which-came-first', 'Which Came First?', 'navy', 'af_heart', ['timeline'], False, 'Timeline round. Keep score.'),
 ('flag-night', 'Flag Night', 'green', 'bm_george', ['flag'], True, 'Flag round. No options. Shout it out.'),
 ('three-clues', 'Three Clues', 'paper', 'af_bella', ['clues'], True, 'Three clues. Name them before the time runs out.'),
 ('who-said-it', 'Who Said It?', 'night', 'bm_fable', ['quote'], True, 'Quotes round. No options. Keep score.'),
 ('the-year-is', 'The Year Is…', 'navy', 'af_heart', ['year'], True, 'Dates round. Closest year wins.'),
 ('world-tour', 'The World Tour', 'green', 'bm_fable', GEO, False, 'Geography night. Keep score.'),
 ('history-night', 'History Night', 'paper', 'af_bella', HIST, False, 'History night. Keep score.'),
 ('grand-final', 'The Grand Final', 'night', 'bm_george', GEO + HIST, False, 'Grand final. Keep score.'),
]
NONNUM = {q for q, v in BANK.items() if v['format'] == 'year' and not all(re.fullmatch(r'\d{3,4}', o) for o in v['options'])}
med = sorted(v['ssr_engage'] for v in S.values())[len(S) // 2]
used, specs = set(), []
# open episodes first: they need the easy end of each pool
for slug, title, theme, voice, fmts, is_open, hook in sorted(EPIS, key=lambda e: not e[5]):
    cat = {'world-tour': 'geography', 'history-night': 'history'}.get(slug)
    picked = []
    for tgt in (OPEN_T if is_open else MC_T):
        pool = [(q, v) for q, v in S.items() if v['format'] in fmts and q not in used and q not in NONNUM and (cat is None or BANK[q]['category'] == cat)]
        if len(fmts) > 2:
            pool = [(q, v) for q, v in pool if v['format'] not in {S[p]['format'] for p in picked}] or pool
        score = (lambda v: to_open(v['pred_human_pct'])) if is_open else (lambda v: v['pred_human_pct'])
        q, v = min(pool, key=lambda x: abs(score(x[1]) - tgt) - 8 * (x[1]['ssr_engage'] - med))
        used.add(q); picked.append(q)
    key = (lambda q: -to_open(S[q]['pred_human_pct'])) if is_open else (lambda q: -S[q]['pred_human_pct'])
    picked.sort(key=key)
    pred = [round(to_open(S[q]['pred_human_pct']) if is_open else S[q]['pred_human_pct'], 1) for q in picked]
    specs.append(dict(name=slug, title=title, theme=theme, voice=voice, qids=picked, open=is_open, hook_voice=hook, speed=1.1,
                      predicted=pred, mode_label='open answer' if is_open else 'three options'))
order = [e[0] for e in EPIS]
specs.sort(key=lambda s: order.index(s['name']))
for s in specs:
    print(f"{s['name']:18s} {'OPEN' if s['open'] else 'MC  '} {s['voice']:10s}", [f'{p:.0f}%' for p in s['predicted']], [S[q]['answer'][:14] for q in s['qids']])
json.dump(specs, open('data/finals_v3.json', 'w'), indent=1, ensure_ascii=False)
