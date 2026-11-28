"""Fetch the open assets referenced by the question banks (idempotent).

flags: flag-icons (MIT)  https://github.com/lipis/flag-icons
icons: OpenMoji black line set (CC BY-SA 4.0) https://openmoji.org
"""
import json, os, glob, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets')


def emoji_code(e):
    cps = [f'{ord(c):X}' for c in e if ord(c) not in (0xFE0F, 0x200D)]
    return '-'.join(cps)


def get(url, path):
    if os.path.exists(path):
        return True
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'LastOrdersQuiz/0.1'})
        data = urllib.request.urlopen(req, timeout=20).read()
        open(path, 'wb').write(data)
        return True
    except Exception as ex:
        print('FAIL', url, ex)
        return False


def main():
    os.makedirs(f'{A}/flags', exist_ok=True)
    os.makedirs(f'{A}/icons', exist_ok=True)
    qs = []
    for f in glob.glob(os.path.join(ROOT, 'data', 'questions_*.json')):
        qs += json.load(open(f))
    flags, icons = set(), set()
    for q in qs:
        v = q.get('visual', {})
        if q['format'] == 'flag':
            flags.add(v['iso2'].lower())
        if v.get('icon'):
            icons.add(v['icon'])
    for f in sorted(flags):
        get(f'https://cdn.jsdelivr.net/npm/flag-icons@7.2.3/flags/4x3/{f}.svg', f'{A}/flags/{f}.svg')
    for e in sorted(icons):
        code = emoji_code(e)
        get(f'https://cdn.jsdelivr.net/npm/openmoji@15.1.0/black/svg/{code}.svg', f'{A}/icons/{code}.svg')
    print(len(flags), 'flags', len(icons), 'icons')


if __name__ == '__main__':
    main()
