"""Finals v2: pick 5 questions per episode on a calibrated difficulty ladder using the SSR panel scores.
Target predicted real-human % correct per slot: 68 / 52 / 40 / 28 / 15 (last = 'Last orders', double points).
Cost = |pred - target| - 8·(engage - median engage); questions are not reused across episodes."""
import json
S = json.load(open('research/bank_scores.json'))['items']
TARGET = [68, 52, 40, 28, 15]
GEO = ['silhouette', 'flag', 'pins', 'zoom', 'borders', 'river', 'higher', 'classic']
HIST = ['image', 'timeline', 'year', 'clues', 'quote', 'classic']
EPIS = [
 ('shape-shifters', 'Shape Shifters', 'night', 'af_heart', ['silhouette'], 'Silhouette round. Keep score.'),
 ('portrait-gallery', 'The Portrait Gallery', 'paper', 'bf_emma', ['image'], 'Picture round. Keep score.'),
 ('which-came-first', 'Which Came First?', 'navy', 'bm_george', ['timeline'], 'Timeline round. Keep score.'),
 ('flag-night', 'Flag Night', 'green', 'af_heart', ['flag'], 'Flag round. Keep score.'),
 ('three-clues', 'Three Clues', 'paper', 'am_michael', ['clues'], 'Three clues. Keep score.'),
 ('who-said-it', 'Who Said It?', 'night', 'bf_emma', ['quote'], 'Quotes round. Keep score.'),
 ('the-year-is', 'The Year Is…', 'navy', 'bm_george', ['year'], 'Dates round. Keep score.'),
 ('world-tour', 'The World Tour', 'green', 'bf_emma', GEO, 'Geography night. Keep score.'),
 ('history-night', 'History Night', 'paper', 'af_heart', HIST, 'History night. Keep score.'),
 ('grand-final', 'The Grand Final', 'night', 'bm_george', GEO + HIST, 'Grand final. Keep score.'),
]
CAT = {q['id']: q['category'] for f in ('questions_geo.json', 'questions_hist.json', 'questions_hard.json') for q in json.load(open('data/' + f))}
import re
NONNUM = {q['id'] for f in ('questions_geo.json', 'questions_hist.json', 'questions_hard.json') for q in json.load(open('data/' + f)) if q['format'] == 'year' and not all(re.fullmatch(r'\d{3,4}', o) for o in q['options'])}
med = sorted(v['ssr_engage'] for v in S.values())[len(S) // 2]
used, specs = set(), []
for slug, title, theme, voice, fmts, hook in EPIS:
    picked = []
    for k, tgt in enumerate(TARGET):
        cat = {'world-tour': 'geography', 'history-night': 'history'}.get(slug)
        pool = [(q, v) for q, v in S.items() if v['format'] in fmts and q not in used and (cat is None or CAT[q] == cat) and q not in NONNUM]
        if len(fmts) > 2:  # mixed episodes: avoid repeating a format
            pool = [(q, v) for q, v in pool if v['format'] not in {S[p]['format'] for p in picked}] or pool
        q, v = min(pool, key=lambda x: abs(x[1]['pred_human_pct'] - tgt) - 8 * (x[1]['ssr_engage'] - med))
        used.add(q); picked.append(q)
    picked.sort(key=lambda q: -S[q]['pred_human_pct'])
    specs.append(dict(name=slug, title=title, theme=theme, voice=voice, qids=picked, hook_voice=hook, speed=1.12,
                      predicted=[S[q]['pred_human_pct'] for q in picked]))
    print(f"{slug:18s}", [f"{S[q]['pred_human_pct']:.0f}%" for q in picked], [S[q]['answer'][:16] for q in picked])
json.dump(specs, open('data/finals_v2.json', 'w'), indent=1)
