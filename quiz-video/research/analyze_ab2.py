"""3-arm design test (v1 pint/bokeh, v2 editorial-flat, v3 editorial-warm), SSR ENGAGE on blind viewer comments."""
import json, glob, os, sys, itertools
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0, os.path.dirname(__file__))
from ssr import ssr, mean_score
HERE = os.path.dirname(os.path.abspath(__file__))
VAR = ('v1', 'v3', 'v4') if os.environ.get('R3') else ('v1', 'v2', 'v3')
rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(HERE, 'panel', 'out_ab3_*.jsonl' if os.environ.get('R3') else 'out_ab2_*.jsonl'))) for l in open(f) if l.strip()]
pm, _ = ssr([r['vibe'] for r in rows], 'engage', name='BAAI/bge-small-en-v1.5')
for r, p in zip(rows, pm):
    r['v'], r['q'] = r['item'].split('|'); r['eng'] = float(mean_score(p)); r['t2b'] = float(p[3] + p[4])
res = {'n': len(rows)}
for v in VAR:
    S = [r for r in rows if r['v'] == v]
    res[v] = {'n': len(S), 'engage': round(float(np.mean([r['eng'] for r in S])), 3), 'top2box': round(float(np.mean([r['t2b'] for r in S])), 3),
              'sd': round(float(np.std([r['eng'] for r in S])), 3)}
qs = sorted({r['q'] for r in rows})
for a, b in itertools.combinations(VAR, 2):
    x = [np.mean([r['eng'] for r in rows if r['q'] == q and r['v'] == a]) for q in qs]
    y = [np.mean([r['eng'] for r in rows if r['q'] == q and r['v'] == b]) for q in qs]
    res[f'{b}_vs_{a}'] = {'mean_diff': round(float(np.mean(np.subtract(y, x))), 3), f'{b}_wins_of_12': int(np.sum(np.array(y) > np.array(x))), 'wilcoxon_p': float(wilcoxon(y, x).pvalue)}
res['quotes'] = {v: [r['vibe'] for r in rows if r['v'] == v][:8] for v in VAR}
json.dump(res, open(os.path.join(HERE, 'ab3_results.json' if os.environ.get('R3') else 'ab2_results.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'quotes'}, indent=1))
