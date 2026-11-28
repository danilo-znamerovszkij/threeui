import sys, json, os
sys.path.insert(0, 'src')
from build import build_episode, load_bank
bank = {q['id']: q for q in load_bank()}
ids = sys.argv[1].split(','); theme = sys.argv[2]; voice = sys.argv[3]; mode = sys.argv[4] if len(sys.argv) > 4 else 'short'
ep = build_episode(dict(name='t_' + '_'.join(ids)[:40] + theme, questions=[bank[i] for i in ids], theme=theme, voice=voice, mode=mode,
                        outdir='out/test/' + theme + '_' + ids[0], hook='Only regulars get this one'))
print(json.dumps({s['kind']: [round(s['t0'], 2), round(s['t1'], 2), s.get('marks')] for s in ep['segments']}))
