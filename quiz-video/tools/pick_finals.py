"""Choose 5 questions per final episode (difficulty 1->5), preferring ones unused in drafts/other finals."""
import json, sys
sys.path.insert(0, 'src')
from build import load_bank
bank = load_bank()
used_drafts = {p['qid'] for p in json.load(open('out/drafts/plan.json'))}
EPIS = [
 ('shape-shifters', 'Shape Shifters', 'brass', 'af_heart', ['silhouette'] * 5, 'Silhouette round. Five countries, easy to fiendish. Keep score.'),
 ('portrait-gallery', 'The Portrait Gallery', 'paper', 'bf_emma', ['image'] * 5, 'Picture round. Five famous faces. Keep score.'),
 ('which-came-first', 'Which Came First?', 'ink', 'bm_george', ['timeline'] * 5, 'Timeline round. Which came first? Keep score.'),
 ('flag-night', 'Flag Night', 'neon', 'af_heart', ['flag'] * 5, 'Flag round. Easy to fiendish. Keep score.'),
 ('drop-a-pin', 'Drop a Pin', 'chalk', 'am_michael', ['pins'] * 5, 'Map round. Find the city. Keep score.'),
 ('split-flap-years', 'Split-Flap Years', 'paper', 'bm_george', ['year'] * 5, 'Dates round. Five years to nail. Keep score.'),
 ('who-said-it', 'Who Said It?', 'ink', 'bf_emma', ['quote'] * 5, 'Quotes round. Who said it? Keep score.'),
 ('three-clues', 'Three Clues', 'chalk', 'af_heart', ['clues'] * 5, 'Three clues, five mystery people. Keep score.'),
 ('world-tour', 'The World Tour', 'brass', 'bf_emma', ['flag', 'silhouette', 'river', 'borders', 'zoom'], 'Geography night. Five questions, easy to fiendish.'),
 ('grand-final', 'The Grand Final', 'neon', 'bm_george', ['classic', 'timeline', 'pins', 'image', 'zoom'], 'Grand final. Geography and history. Keep score.'),
]
taken = set()
specs = []
for slug, title, theme, voice, fmts, hook in EPIS:
    qids = []
    for d, f in zip(range(1, 6), fmts):
        pool = [q for q in bank if q['format'] == f and q['id'] not in taken]
        pool.sort(key=lambda q: (abs(q['difficulty'] - d), q['id'] in used_drafts, q['id']))
        q = pool[0]; taken.add(q['id']); qids.append(q['id'])
    # ensure non-decreasing difficulty
    qids.sort(key=lambda i: next(q['difficulty'] for q in bank if q['id'] == i))
    specs.append(dict(name=slug, title=title, theme=theme, voice=voice, qids=qids, hook_voice=hook))
    print(slug, [(i, next(q['difficulty'] for q in bank if q['id'] == i)) for i in qids])
json.dump(specs, open('data/finals.json', 'w'), indent=1)
