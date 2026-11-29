"""Design-of-experiments sampler for Night Owl Quiz opening screens.

Builds N screen specs that cover every level of every design dimension in a balanced way
(each dimension is cycled through a shuffled deck, so levels appear about equally often and are
decorrelated from each other). Every spec is tagged so the review gallery can filter and score
by dimension.

Dimensions: format, palette, type system, layout (format-compatible), ornaments, owl badge, art treatment, hook style.
"""
import json, os, random, sys, glob, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
rnd = random.Random(1975)

PALETTES = ['dawn', 'nightowl', 'greenhouse', 'aurora', 'terracotta', 'paper', 'riso', 'solar']
TYPES = ['fell', 'fell_sc', 'fell_ital', 'fraunces', 'bodoni', 'playfair', 'gloock', 'instrument', 'bricolage', 'unbounded', 'syne']
ORN = [[], ['sunburst'], ['vine'], ['domes'], ['panels'], ['stars'], ['orbit', 'stars'], ['vine', 'domes'], ['sunburst', 'panels'], ['frame']]
BADGE = ['corner', 'corner', 'hero', 'none']
TREAT = ['duotone', 'gradmap', 'riso', 'plain']
HOOKSTYLE = ['fellital', 'mono', 'none']

LAYOUTS = {  # format -> compatible layouts
    'classic3': ['poster', 'split', 'plate'], 'open': ['poster', 'fullbleed', 'typeonly', 'plate', 'hookfirst', 'split', 'owlhero'],
    'out_loud': ['typeonly', 'hookfirst', 'owlhero'], 'one_to_ten': ['number', 'number', 'typeonly'],
    'globe_spin': ['globe', 'poster', 'hookfirst'], 'chgk': ['typeonly', 'blackbox', 'clock', 'plate', 'card'],
    'art_id': ['plate', 'fullbleed', 'split', 'card', 'poster'], 'music_id': ['wave', 'poster', 'split'],
    'instrument_id': ['wave', 'poster', 'card'], 'language_id': ['wave', 'typeonly'],
    'constellation': ['poster', 'hookfirst', 'fullbleed', 'card'], 'who_am_i': ['card', 'plate', 'typeonly', 'split'],
    'symbol': ['card', 'poster', 'plate'], 'tarot': ['card', 'plate', 'split'],
}
SHARE = {'classic3': 90, 'open': 90, 'out_loud': 55, 'one_to_ten': 60, 'globe_spin': 80, 'chgk': 80, 'art_id': 95, 'music_id': 60,
         'instrument_id': 45, 'language_id': 60, 'constellation': 65, 'who_am_i': 70, 'symbol': 60, 'tarot': 60}
LABEL = {'classic3': 'three options', 'open': 'no options', 'out_loud': 'say it out loud', 'one_to_ten': '1 to 10', 'globe_spin': 'spin the globe',
         'chgk': 'what? where? when?', 'art_id': 'picture round', 'music_id': 'who wrote this?', 'instrument_id': 'name the instrument',
         'language_id': 'which language?', 'constellation': 'the night sky', 'who_am_i': 'who am i?', 'symbol': 'read the symbol', 'tarot': 'the tarot'}
GLYPH = {'astrology_and_zodiac': '♈♉♊♋♌♍♎♏♐♑♒♓', 'astronomy': '☉☽♄♃♂♀☿', 'christianity': '☧✝⚓', 'world_religions': '☸☯✡☪', 'hinduism': 'ॐ',
         'tarot': '☉☽★', 'default': '☉☽✦'}


def deck(levels):
    while True:
        d = list(levels); rnd.shuffle(d)
        yield from d


def load_content():
    items = []
    p = os.path.join(ROOT, 'data', 'nightowl', 'content_pillars.json')
    if os.path.exists(p):
        for q in json.load(open(p)):
            fmt = q['format']
            fmt = {'art_id': 'art_id', 'who_am_i': 'who_am_i', 'symbol': 'symbol', 'constellation': 'constellation'}.get(fmt, fmt)
            if q['pillar'] == 'tarot': fmt = 'tarot'
            items.append(dict(src=q['id'], pillar=q['pillar'], fmt=fmt, question=q['question'], options=q.get('options') or None,
                              hooks=q.get('hooks', []), kw=q.get('art_keywords', []), visual=q.get('visual', 'art')))
    p = os.path.join(ROOT, 'data', 'nightowl', 'content_formats.json')
    if os.path.exists(p):
        F = json.load(open(p))
        for q in F.get('chgk', []):
            items.append(dict(src=q['id'], pillar='chgk', fmt='chgk', question=q['question'], hooks=q.get('hooks', []), kw=['clock', 'library', 'map'], visual='art'))
        for q in F.get('music_id', []):
            items.append(dict(src=q['id'], pillar='music', fmt='music_id', question='Who composed this?', options=q.get('options'), hooks=[], kw=['composer', 'portrait', q.get('composer', '')], visual='wave'))
        for q in F.get('instrument_id', []):
            items.append(dict(src=q['id'], pillar='music', fmt='instrument_id', question=q.get('question') or 'Name the instrument you hear', options=q.get('options'), hooks=[], kw=['instrument', 'music'], visual='wave'))
        for q in F.get('language_id', []):
            items.append(dict(src=q['id'], pillar='language', fmt='language_id', question='Which language is this?', options=q.get('options'), hooks=[],
                              script=q.get('phrase') or q.get('native') or q.get('text'), visual='wave'))
        for s in F.get('one_to_ten', []):
            qs = s.get('questions') or []
            for k in (0, 6, 9):
                if k < len(qs):
                    qq = qs[k] if isinstance(qs[k], dict) else {'question': str(qs[k])}
                    items.append(dict(src=f"{s.get('id','set')}-{k+1}", pillar='one_to_ten', fmt='one_to_ten', question=qq.get('question', ''), count=f'{k+1:02d} / 10',
                                      hooks=[], label=s.get('theme', '1 to 10'), visual='number'))
        for q in F.get('globe_spin', []):
            items.append(dict(src=q['id'], pillar='geography', fmt='globe_spin', question=q.get('question', 'Which country lights up?'), iso=q.get('iso3') or q.get('iso_numeric') or q.get('iso'),
                              hooks=q.get('hooks', []), visual='globe'))
        for q in F.get('out_loud', []):
            items.append(dict(src=q['id'], pillar='out_loud', fmt='out_loud', question=q.get('question') or q.get('prompt', ''), hooks=q.get('hooks', []), visual='type'))
        HOOKS = [h['text'] if isinstance(h, dict) else h for h in F.get('hooks', [])]
    else:
        HOOKS = []
    return items, HOOKS


def art_index():
    p = os.path.join(ROOT, 'assets', 'art', 'CREDITS.json')
    if not os.path.exists(p):
        return []
    A = json.load(open(p))
    return [a for a in A if os.path.exists(os.path.join(ROOT, 'assets', 'art', a['file']))]


PILLAR_THEME = {'greek_mythology': ['greek-myth'], 'norse_and_world_myth': ['world-myth'], 'hinduism': ['hindu'], 'christianity': ['christian'],
                'world_religions': ['buddhist', 'christian', 'cultures'], 'biology': ['animals', 'botany', 'owls'], 'anatomy_medicine': ['anatomy'],
                'astronomy': ['astronomy'], 'astrology_and_zodiac': ['zodiac', 'astronomy'], 'tarot': ['alchemy-tarot'], 'engineering': ['engineering', 'architecture'],
                'famous_lives': ['portraits'], 'cultures_humanity': ['cultures', 'architecture'], 'art_history': ['portraits', 'architecture', 'greek-myth'],
                'chgk': ['maps', 'engineering', 'gardens', 'ocean', 'architecture', 'owls'], 'music': ['composers', 'music'], 'language': ['cultures', 'maps'],
                'geography': ['maps', 'ocean']}
USED = {}


def pick_art(art, item, theme_hint):
    words = [w.lower() for w in item.get('kw', []) if w] + [item.get('pillar', '').replace('_', ' ')]
    themes = PILLAR_THEME.get(item.get('pillar'), [])
    best, score = None, -1e9
    for a in art:
        hay = ' '.join([a.get('title', ''), a.get('theme', ''), ' '.join(a.get('keywords', []))]).lower()
        s = sum(2 for w in words if w and len(w) > 2 and w in hay) + (4 if a.get('theme') in themes else 0) - 1.5 * USED.get(a['file'], 0) + rnd.random() * 1.2
        if s > score:
            best, score = a, s
    if best:
        USED[best['file']] = USED.get(best['file'], 0) + 1
    return best


ISO3_NUM = None


def iso_num(code):
    global ISO3_NUM
    if code is None:
        return None
    code = str(code)
    if code.isdigit():
        return code.zfill(3)
    try:
        import pycountry
        c = pycountry.countries.get(alpha_3=code.upper()) or pycountry.countries.get(alpha_2=code.upper()) or pycountry.countries.lookup(code)
        return c.numeric
    except Exception:
        return None


def main():
    items, HOOKS = load_content()
    art = art_index()
    by_fmt = {}
    for it in items:
        by_fmt.setdefault(it['fmt'], []).append(it)
    total_share = sum(SHARE[f] for f in SHARE if by_fmt.get(f))
    P, T, O, B, TR, HS = deck(PALETTES), deck(TYPES), deck(ORN), deck(BADGE), deck(TREAT), deck(HOOKSTYLE)
    HD = deck(HOOKS or ['one for the night owls'])
    specs = []
    for fmt, share in SHARE.items():
        pool = by_fmt.get(fmt, [])
        if not pool:
            continue
        n = round(N * share / total_share)
        L = deck(LAYOUTS[fmt]); pool_d = deck(pool)
        for k in range(n):
            it = next(pool_d); lay = next(L); hs = next(HS)
            hook = rnd.choice(it['hooks']) if it.get('hooks') and rnd.random() < .6 else next(HD)
            vis = {'kind': 'art'}
            if fmt == 'globe_spin' or it.get('visual') == 'globe':
                vis = {'kind': 'globe', 'iso': iso_num(it.get('iso')), 'lon': rnd.uniform(-180, 180), 'lat': rnd.uniform(-20, 40)}
            elif fmt == 'constellation' and rnd.random() < .6:
                vis = {'kind': 'constellation', 'n': rnd.randint(5, 9)}
            elif fmt in ('music_id', 'instrument_id', 'language_id') and lay == 'wave':
                vis = {'kind': 'wave', 'seed': rnd.random() * 10}
            elif fmt == 'symbol' and rnd.random() < .5:
                g = GLYPH.get(it.get('pillar'), GLYPH['default']); vis = {'kind': 'symbol', 'glyph': rnd.choice(g)}
            elif fmt in ('one_to_ten', 'out_loud') or it.get('visual') == 'type':
                vis = {'kind': 'none'}
            if vis['kind'] == 'art':
                a = pick_art(art, it, None)
                if a:
                    vis['file'] = a['file']; cap = f"{a.get('title','')[:60]} · {a.get('institution','')}"
                else:
                    vis = {'kind': 'constellation', 'n': 6}; cap = ''
            else:
                cap = ''
            spec = dict(id=f'{len(specs) + 1:04d}', seed=len(specs) * 7 + 3, format=fmt, pillar=it.get('pillar'), src=it['src'],
                        palette=next(P), type=next(T), layout=lay, orn=next(O), badge=next(B), treat=next(TR),
                        hookStyle=None if hs == 'none' else hs, hook=None if hs == 'none' else hook,
                        question=it['question'], options=it.get('options') if fmt in ('classic3', 'music_id', 'instrument_id', 'language_id') and lay in ('poster', 'split', 'wave', 'plate') else None,
                        label=it.get('label') or LABEL[fmt], count=it.get('count') or f"{rnd.randint(1, 5):02d} / 05",
                        visual=vis, caption=cap, script=it.get('script'))
            specs.append(spec)
    rnd.shuffle(specs)
    for i, s in enumerate(specs):
        s['id'] = f'{i + 1:04d}'
    json.dump(specs, open(os.path.join(ROOT, 'out', 'screens_specs.json'), 'w'), ensure_ascii=False, indent=0)
    from collections import Counter
    for dim in ('format', 'palette', 'type', 'layout', 'badge', 'treat'):
        print(dim, dict(Counter(s[dim] for s in specs)))
    print(len(specs), 'specs')


if __name__ == '__main__':
    main()
