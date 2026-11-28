"""Calibrate the synthetic SSR panel against real published human % correct (data/public_benchmarks.json).

For each item we compare three synthetic difficulty signals with the human % correct:
  pick   – share of synthetic respondents whose pick is correct (behavioural, like asking for an answer)
  dlr    – mean of the respondents' directly stated 1-5 confidence ("direct Likert rating", the paper's DLR)
  ssr    – mean of the SSR 1-5 knowledge score mapped from their free text (the paper's method)
Reliability ceiling: split-half correlation of item means between two disjoint persona halves.
Calibration: leave-one-out linear fit  pct ≈ a + b·signal,  reported as LOO r and MAE (percentage points).
"""
import json, glob, re, os, sys
import numpy as np
from scipy.stats import pearsonr, spearmanr
sys.path.insert(0, os.path.dirname(__file__))
from ssr import ssr, mean_score

HERE = os.path.dirname(os.path.abspath(__file__))
B = {b['id']: b for b in json.load(open(os.path.join(HERE, '..', 'data', 'public_benchmarks.json')))}


def norm(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())


def is_correct(item, pick):
    a, p = norm(B[item]['answer']), norm(pick)
    if not p or p in ('dontknow', 'idontknow'):
        return 0.0
    if B[item]['options']:
        return float(p == a)
    return float(a in p or (len(p) > 3 and p in a))


def load(pattern):
    rows = []
    for f in sorted(glob.glob(os.path.join(HERE, 'panel', pattern))):
        rows += [json.loads(l) for l in open(f) if l.strip()]
    return rows


def item_table(rows, T=1.0):
    texts = [r['text'] for r in rows]
    pm, _ = ssr(texts, 'know', T=T)
    sc = mean_score(pm)
    for r, s in zip(rows, sc):
        r['ssr'] = float(s)
        r['ok'] = is_correct(r['item'], r['pick'])
    items = sorted({r['item'] for r in rows if r['item'] in B})
    personas = sorted({r['persona'] for r in rows})
    half = set(personas[::2])
    tab = {}
    for it in items:
        R = [r for r in rows if r['item'] == it]
        f = lambda key, S=R: float(np.mean([r[key] for r in S]))
        tab[it] = {'human': B[it]['pct_correct'], 'pick': 100 * f('ok'), 'dlr': f('conf'), 'ssr': f('ssr'),
                   'h1': {k: f(k, [r for r in R if r['persona'] in half]) for k in ('ok', 'conf', 'ssr')},
                   'h2': {k: f(k, [r for r in R if r['persona'] not in half]) for k in ('ok', 'conf', 'ssr')}}
    return tab


def loo(x, y):
    x, y = np.asarray(x), np.asarray(y)
    pred = []
    for i in range(len(x)):
        m = np.ones(len(x), bool); m[i] = False
        b, a = np.polyfit(x[m], y[m], 1)
        pred.append(np.clip(a + b * x[i], 0, 100))
    pred = np.array(pred)
    return pearsonr(pred, y)[0], float(np.mean(np.abs(pred - y))), pred


def report(name, tab):
    its = list(tab)
    y = [tab[i]['human'] for i in its]
    out = {'name': name, 'n_items': len(its)}
    for key, hk in (('pick', 'ok'), ('dlr', 'conf'), ('ssr', 'ssr')):
        x = [tab[i][key] for i in its]
        r, p = pearsonr(x, y); rho = spearmanr(x, y)[0]
        split = pearsonr([tab[i]['h1'][hk] for i in its], [tab[i]['h2'][hk] for i in its])[0]
        lr, mae, _ = loo(x, y)
        out[key] = {'pearson': round(r, 3), 'spearman': round(rho, 3), 'p': float(p), 'split_half': round(split, 3),
                    'loo_r': round(lr, 3), 'loo_mae_pp': round(mae, 1), 'mean': round(float(np.mean(x)), 2)}
    # combined model (pick + ssr)
    X = np.array([[tab[i]['pick'], tab[i]['ssr']] for i in its]); Y = np.array(y)
    preds = []
    for i in range(len(its)):
        m = np.ones(len(its), bool); m[i] = False
        A = np.c_[np.ones(m.sum()), X[m]]; coef = np.linalg.lstsq(A, Y[m], rcond=None)[0]
        preds.append(np.clip(coef @ np.r_[1, X[i]], 0, 100))
    preds = np.array(preds)
    out['combined'] = {'loo_r': round(pearsonr(preds, Y)[0], 3), 'loo_mae_pp': round(float(np.mean(np.abs(preds - Y))), 1)}
    out['human_mean'] = round(float(np.mean(y)), 1)
    return out


if __name__ == '__main__':
    results = {}
    for name, pat in [('v0_scripted_all', 'v0_scripted/out_*.jsonl'), ('v1_haiku', 'out_cal2_*_haiku.jsonl'), ('v1_sonnet', 'out_cal2_*_sonnet.jsonl')]:
        rows = load(pat)
        if not rows:
            continue
        tab = item_table(rows)
        results[name] = report(name, tab)
        results[name]['n_responses'] = len(rows)
        json.dump(tab, open(os.path.join(HERE, f'cal_items_{name}.json'), 'w'), indent=1)
        print(json.dumps(results[name], indent=1))
    json.dump(results, open(os.path.join(HERE, 'calibration_results.json'), 'w'), indent=1)
