"""Rebuild data.json from scripts/raw/part*.txt.

Raw format (exported from lastrank.fun, fields separated by ¦):
  SERVER <n>
  name¦alliance¦role¦power¦thp¦kills      (empty = not published)
  ALLI <n>
  tag¦alliance power¦alliance kills
Run from the repo root:  python3 scripts/parse.py
"""
import glob, json, datetime

order = ['776', '759', '717', '683', '714', '755', '780', '747']
players, alli, cur, mode = {}, {}, None, None
num = lambda x: int(x) if x.strip() else None

for fn in sorted(glob.glob('scripts/raw/part*.txt')):
    for line in open(fn, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip():
            continue
        if line.startswith('SERVER '):
            cur, mode = line.split()[1], 'p'; players[cur] = []; continue
        if line.startswith('ALLI '):
            cur, mode = line.split()[1], 'a'; alli[cur] = []; continue
        f = line.split('¦')
        if mode == 'p':
            n, a, r, p, h, k = f
            players[cur].append({'n': n, 'a': a, 'r': r, 'lv': None, 'p': num(p), 'h': num(h), 'k': num(k)})
        else:
            t, p, k = f
            alli[cur].append({'t': t, 'p': num(p), 'k': num(k)})

for s in order:
    players[s].sort(key=lambda x: -x['h'])
    players[s] = players[s][:200]
    alli[s].sort(key=lambda a: -(a['p'] or 0))

data = {'updated': datetime.date.today().isoformat(), 'source': 'lastrank.fun', 'servers': order,
        'players': {s: players[s] for s in order}, 'alliances': {s: alli[s] for s in order}}
json.dump(data, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for s in order:
    pl = players[s]
    print(s, len(pl), 'players |', sum(1 for r in pl if r['k']), 'with kills |', len(alli[s]), 'alliances | top', pl[0]['n'], pl[0]['h'])
