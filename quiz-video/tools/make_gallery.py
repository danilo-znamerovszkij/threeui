"""Collect rendered drafts/finals into gallery/ (videos.json + media) for the review artifact."""
import json, os, shutil, glob, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, 'gallery')


SCORES = {}
_sp = os.path.join(ROOT, 'research', 'bank_scores.json')
if os.path.exists(_sp):
    SCORES = json.load(open(_sp))['items']


def q_info(q):
    d = {'prompt': q['prompt'], 'answer': q['options'][q['answer']], 'difficulty': q['difficulty'], 'id': q['id'], 'format': q['format']}
    if q['id'] in SCORES:
        d['pred'] = SCORES[q['id']]['pred_human_pct']
    return d


def collect(kind):
    items = []
    for d in sorted(glob.glob(os.path.join(ROOT, 'out', kind, '*/'))):
        name = os.path.basename(d.rstrip('/'))
        if not os.path.exists(d + 'video.mp4'):
            continue
        ep = json.load(open(d + 'episode.json'))
        qs = [s['q'] for s in ep['segments'] if s['kind'] == 'question']
        os.makedirs(os.path.join(G, 'media', kind), exist_ok=True)
        dst = os.path.join(G, 'media', kind, name + '.mp4')
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(d + 'video.mp4'):
            # light temporal denoise: film grain otherwise dominates the bitrate
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + 'video.mp4', '-vf', 'hqdn3d=8:6:14:14', '-c:v', 'libx264',
                            '-crf', '27' if kind == 'finals' else '28', '-preset', 'slow', '-c:a', 'copy', '-movflags', '+faststart', dst], check=True)
        shutil.copy(d + 'poster.jpg', os.path.join(G, 'media', kind, name + '.jpg'))
        fmts = {q['format'] for q in qs}
        item = {'id': f'{kind}-{name}', 'label': name.split('_')[0].lstrip('0').rjust(2, '0'), 'src': f'media/{kind}/{name}.mp4',
                'poster': f'media/{kind}/{name}.jpg', 'theme': ep['theme'], 'voice': ep['voice'],
                'duration': round(ep['duration']), 'format': qs[0]['format'] if len(fmts) == 1 else 'mixed',
                'questions': [q_info(q) for q in qs], 'hook': (ep.get('hook') or {}).get('text')}
        if kind.startswith('finals'):
            item['title'] = ep.get('title') or name.split('_', 1)[1].replace('-', ' ').title()
            item['format'] = 'mixed'
        items.append(item)
    return items


if __name__ == '__main__':
    data = {'finals2': collect('finals_v2'), 'finals': collect('finals'), 'drafts': collect('drafts')}
    json.dump(data, open(os.path.join(G, 'videos.json'), 'w'), indent=1, ensure_ascii=False)
    print({k: len(v) for k, v in data.items()})
