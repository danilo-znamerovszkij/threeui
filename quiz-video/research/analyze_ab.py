"""Design A/B (v1 pint-glass/bokeh vs v2 editorial) on the synthetic TikTok panel, scored with SSR ENGAGE,
plus split-half reliability of the bank panel (two independent persona halves per question)."""
import json, glob, os, sys
import numpy as np
from scipy.stats import pearsonr, ttest_rel, wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from ssr import ssr, mean_score

HERE = os.path.dirname(os.path.abspath(__file__))
EMB = 'BAAI/bge-small-en-v1.5'
rows = []
for f in sorted(glob.glob(os.path.join(HERE, 'panel', 'out_ab_*.jsonl'))):
    rows += [json.loads(l) for l in open(f) if l.strip()]
eng_p, _ = ssr([r['vibe'] for r in rows], 'engage', name=EMB)
eng = mean_score(eng_p)
for r, e, p in zip(rows, eng, eng_p):
    r['variant'], r['q'] = r['item'].split('|')
    r['eng'] = float(e); r['pmf'] = p
res = {'n_responses': len(rows), 'n_personas': len({r['persona'] for r in rows})}
for v in ('v1', 'v2'):
    S = [r for r in rows if r['variant'] == v]
    res[v] = {'n': len(S), 'engage_mean': round(float(np.mean([r['eng'] for r in S])), 3),
              'engage_pmf': np.mean([r['pmf'] for r in S], axis=0).round(3).tolist(),
              'top2box': round(float(np.mean([r['pmf'][3] + r['pmf'][4] for r in S])), 3)}
# paired by question (each question seen in both variants by different personas)
qs = sorted({r['q'] for r in rows})
a = [np.mean([r['eng'] for r in rows if r['q'] == q and r['variant'] == 'v1']) for q in qs]
b = [np.mean([r['eng'] for r in rows if r['q'] == q and r['variant'] == 'v2']) for q in qs]
res['paired_by_question'] = {'n_q': len(qs), 'mean_diff_v2_minus_v1': round(float(np.mean(np.subtract(b, a))), 3),
                             'v2_wins': int(np.sum(np.array(b) > np.array(a))), 't_p': float(ttest_rel(b, a).pvalue),
                             'wilcoxon_p': float(wilcoxon(b, a).pvalue)}
# paired by persona (each persona saw 6 v1 + 6 v2 frames)
ps = sorted({r['persona'] for r in rows})
pa = [np.mean([r['eng'] for r in rows if r['persona'] == p and r['variant'] == 'v1']) for p in ps]
pb = [np.mean([r['eng'] for r in rows if r['persona'] == p and r['variant'] == 'v2']) for p in ps]
res['paired_by_persona'] = {'n_p': len(ps), 'mean_diff': round(float(np.mean(np.subtract(pb, pa))), 3), 'v2_wins': int(np.sum(np.array(pb) > np.array(pa))),
                            'wilcoxon_p': float(wilcoxon(pb, pa).pvalue)}
# keyword look at design comments
kw = {'cheap': ['cheap', 'tacky', 'generic', 'cheesy', 'gimmick'], 'classy': ['classy', 'clean', 'elegant', 'sleek', 'polished', 'stylish', 'minimal'],
      'beer/pint': ['beer', 'pint', 'glass'], 'busy': ['busy', 'cluttered', 'distract']}
res['keywords'] = {v: {k: int(sum(any(w in r['vibe'].lower() for w in ws) for r in rows if r['variant'] == v)) for k, ws in kw.items()} for v in ('v1', 'v2')}
res['quotes'] = {v: [r['vibe'] for r in rows if r['variant'] == v][:6] for v in ('v1', 'v2')}

# ---- split-half reliability on the bank panel
tt = []
for f in sorted(glob.glob(os.path.join(HERE, 'panel', 'out_tt_*.jsonl'))):
    half = f.rstrip('.jsonl')[-1]
    for l in open(f):
        if l.strip():
            r = json.loads(l); r['half'] = half; tt.append(r)
k = mean_score(ssr([r['text'] for r in tt], 'know', name=EMB)[0])
for r, s in zip(tt, k):
    r['ssr'] = float(s)
items = sorted({r['item'] for r in tt})
rel = {}
for key in ('conf', 'ssr'):
    h0 = [np.mean([r[key] for r in tt if r['item'] == i and r['half'] == '0']) for i in items]
    h1 = [np.mean([r[key] for r in tt if r['item'] == i and r['half'] == '1']) for i in items]
    r_ = pearsonr(h0, h1)[0]
    rel[key] = {'split_half_r': round(float(r_), 3), 'spearman_brown': round(float(2 * r_ / (1 + r_)), 3)}
res['bank_split_half'] = rel
json.dump(res, open(os.path.join(HERE, 'ab_results.json'), 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in res.items() if k != 'quotes'}, indent=1, default=float))
