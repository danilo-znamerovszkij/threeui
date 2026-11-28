"""Score our own question banks with the synthetic TikTok panel, calibrated on real public % correct.

Calibration (from analyze_cal / sweep on 63 public items, 1,134 responses):
    pct_correct ≈ a + b1·DLR + b2·SSR_know       (fitted here on the calibration panel item means)
Applied to the TikTok panel's item means to predict real-human % correct for each quiz question.
Engagement: SSR on the 'vibe' sentence with the ENGAGE anchor scale (1 = scroll past … 5 = watch & comment).
"""
import json, glob, os, sys, re
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from ssr import ssr, mean_score
from analyze_cal import load as load_cal, B as BENCH

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EMB = 'BAAI/bge-small-en-v1.5'
bank = {}
for f in ('questions_geo.json', 'questions_hist.json', 'questions_hard.json'):
    for q in json.load(open(os.path.join(ROOT, 'data', f))):
        bank[q['id']] = q

# ---- calibration fit
cal = [r for r in load_cal('out_cal2_*_haiku.jsonl') + load_cal('out_cal2_*_sonnet.jsonl') if r['item'] in BENCH]
cs = mean_score(ssr([r['text'] for r in cal], 'know', name=EMB)[0])
items = sorted({r['item'] for r in cal})
X = np.array([[np.mean([r['conf'] for r in cal if r['item'] == i]), np.mean([s for r, s in zip(cal, cs) if r['item'] == i])] for i in items])
Y = np.array([BENCH[i]['pct_correct'] for i in items])
A = np.c_[np.ones(len(X)), X]
coef = np.linalg.lstsq(A, Y, rcond=None)[0]
resid_sd = float(np.std(Y - A @ coef))
print('calibration coef', coef.round(2), 'resid sd', round(resid_sd, 1))

# ---- TikTok panel
rows = []
for f in sorted(glob.glob(os.path.join(HERE, 'panel', 'out_tt_*.jsonl'))):
    rows += [json.loads(l) for l in open(f) if l.strip()]
know = mean_score(ssr([r['text'] for r in rows], 'know', name=EMB)[0])
eng = mean_score(ssr([r.get('vibe', '') or r['text'] for r in rows], 'engage', name=EMB)[0])
norm = lambda s: re.sub(r'[^a-z0-9]', '', str(s).lower())
out = {}
for qid in sorted({r['item'] for r in rows}):
    q = bank[qid]
    idx = [k for k, r in enumerate(rows) if r['item'] == qid]
    opts = [f'Pin {o}' if q['format'] == 'pins' else o for o in q['options']]
    ok = [float(norm(rows[k]['pick']) == norm(opts[q['answer']]) or norm(rows[k]['pick']) == norm(q['options'][q['answer']])) for k in idx]
    dlr = float(np.mean([rows[k]['conf'] for k in idx])); sk = float(np.mean(know[idx]))
    pred = float(np.clip(coef @ [1, dlr, sk], 2, 98))
    out[qid] = {'bank': 'hard' if qid.startswith('hard') else 'original', 'format': q['format'], 'difficulty': q['difficulty'],
                'est_author': q.get('est_pct_correct'), 'n': len(idx), 'synthetic_pick_pct': round(100 * np.mean(ok), 1),
                'dlr': round(dlr, 2), 'ssr_know': round(sk, 2), 'pred_human_pct': round(pred, 1),
                'ssr_engage': round(float(np.mean(eng[idx])), 2), 'prompt': q['prompt'], 'answer': q['options'][q['answer']]}
json.dump({'coef': coef.tolist(), 'resid_sd': resid_sd, 'items': out}, open(os.path.join(HERE, 'bank_scores.json'), 'w'), indent=1)

for b in ('original', 'hard'):
    S = [v for v in out.values() if v['bank'] == b]
    print(f"{b:9s} n={len(S):3d}  pred human %: mean {np.mean([v['pred_human_pct'] for v in S]):.1f}  "
          f"synthetic pick %: {np.mean([v['synthetic_pick_pct'] for v in S]):.1f}  engage {np.mean([v['ssr_engage'] for v in S]):.2f}")
fm = {}
for v in out.values():
    fm.setdefault((v['bank'], v['format']), []).append(v)
for (b, f), S in sorted(fm.items()):
    print(f"  {b:9s} {f:11s} n={len(S):2d} pred%={np.mean([v['pred_human_pct'] for v in S]):5.1f} pick%={np.mean([v['synthetic_pick_pct'] for v in S]):5.1f} engage={np.mean([v['ssr_engage'] for v in S]):.2f}")
H = [v for v in out.values() if v['est_author'] is not None]
from scipy.stats import pearsonr
print('author estimate vs panel prediction r =', round(pearsonr([v['est_author'] for v in H], [v['pred_human_pct'] for v in H])[0], 2),
      '| author mean', round(np.mean([v['est_author'] for v in H]), 1), 'panel mean', round(np.mean([v['pred_human_pct'] for v in H]), 1))
