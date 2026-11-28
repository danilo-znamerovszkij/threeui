"""Write a silent single-question episode per question (for frame stills used by the synthetic panel)."""
import json, os, sys
sys.path.insert(0, 'src')
from build import prep_question, FORMAT_NAME, LABELS
ids = json.load(open(sys.argv[1])); theme = sys.argv[2] if len(sys.argv) > 2 else 'night'
bank = {}
for f in ('questions_geo.json', 'questions_hist.json', 'questions_hard.json'):
    for q in json.load(open('data/' + f)): bank[q['id']] = q
for qid in ids:
    q = prep_question(bank[qid])
    m = dict(ask=0.1, opts=0.5, think=2.5, thinkEnd=5.5, elim1=5.6, elim2=6.1, reveal=6.6, fact=7.2)
    ep = dict(name=qid, theme=theme, mode='short', fps=30, duration=10, seed=qid,
              segments=[dict(kind='question', t0=0, t1=10, q=q, marks=m, label=f"{FORMAT_NAME.get(q['format'],'Round')} · {LABELS[q['difficulty']]}")])
    d = f'out/qstills/{qid}'; os.makedirs(d, exist_ok=True); json.dump(ep, open(d + '/episode.json', 'w'))
print(len(ids))
