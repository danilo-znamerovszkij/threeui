"""Small pre-declared sweep: embedding model x SSR temperature, plus DLR+SSR ensemble. LOO-evaluated."""
import json, numpy as np, os
from scipy.stats import pearsonr, zscore
from analyze_cal import load, B, loo
from ssr import ssr, mean_score
rows = load('out_cal2_*_haiku.jsonl') + load('out_cal2_*_sonnet.jsonl')
rows = [r for r in rows if r['item'] in B]
items = sorted({r['item'] for r in rows}); y = np.array([B[i]['pct_correct'] for i in items])
idx = {i: [k for k, r in enumerate(rows) if r['item'] == i] for i in items}
dlr = np.array([np.mean([rows[k]['conf'] for k in idx[i]]) for i in items])
out = {'n_items': len(items), 'n_resp': len(rows), 'dlr': {'r': round(pearsonr(dlr, y)[0], 3), 'loo': [round(v, 3) for v in loo(dlr, y)[:2]]}}
texts = [r['text'] for r in rows]
for model in ['BAAI/bge-base-en-v1.5', 'BAAI/bge-small-en-v1.5', 'sentence-transformers/all-MiniLM-L6-v2']:
    for T in [1.0, 0.5, 0.25]:
        pm, _ = ssr(texts, 'know', name=model, T=T); sc = mean_score(pm)
        s = np.array([np.mean(sc[idx[i]]) for i in items])
        ens = (zscore(s) + zscore(dlr)) / 2
        out[f'{model.split("/")[1]}|T={T}'] = {'ssr_r': round(pearsonr(s, y)[0], 3), 'ssr_loo_r,mae': [round(v, 3) for v in loo(s, y)[:2]],
                                               'ens_r': round(pearsonr(ens, y)[0], 3), 'ens_loo_r,mae': [round(v, 3) for v in loo(ens, y)[:2]]}
        print(model, T, out[f'{model.split("/")[1]}|T={T}'], flush=True)
print('DLR', out['dlr'])
json.dump(out, open('sweep_results.json', 'w'), indent=1)
