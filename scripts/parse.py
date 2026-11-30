import re, json, sys
CLS = re.compile(r'^((WL|ENG)(\|\d+)?|—)$')
NUM = re.compile(r'^\d{6,}$')
servers, cur = {}, None
for fn in ['players_a.txt', 'players_b.txt', 'players_c.txt']:
    for line in open('scripts/raw/' + fn, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip(): continue
        if line.startswith('SERVER '):
            cur = line.split()[1]; servers[cur] = []; continue
        t = line.split(' ')
        nums = []
        while t and NUM.match(t[-1]): nums.insert(0, int(t.pop()))
        assert t and CLS.match(t[-1]), line
        cl = t.pop(); al = t.pop(); name = ' '.join(t)
        servers[cur].append({'n': name, 'a': al, 'cl': cl, 'nums': nums})

out = {}
for s, rows in servers.items():
    res = []
    for i, r in enumerate(rows):
        nums = r['nums']; p = h = k = None
        prev = rows[i-1]['nums'] if i else None
        if len(nums) == 3: p, h, k = nums
        elif len(nums) == 1: h = nums[0]
        else:
            # decide whether nums = [p,h] or [h,k] using THP descending order
            hp = res[-1]['h'] if res else 10**12
            nxt = None
            for j in range(i+1, len(rows)):
                if len(rows[j]['nums']) != 2:
                    nn = rows[j]['nums']; nxt = nn[1] if len(nn) == 3 else nn[0]; break
            lo = nxt if nxt is not None else 0
            a, b = nums
            fits_b = hp >= b >= lo   # [p,h]
            fits_a = hp >= a >= lo   # [h,k]
            if fits_a and not fits_b: h, k = a, b
            elif fits_b and not fits_a: p, h = a, b
            else:
                # both fit: power is always > THP; kills usually < THP
                if a > b and a > hp: p, h = a, b
                else: h, k = a, b
        cls = r['cl']
        role = 'WL' if cls.startswith('WL') else ('ENG' if cls.startswith('ENG') else '')
        lvl = int(cls.split('|')[1]) if '|' in cls else None
        res.append({'n': r['n'], 'a': r['a'], 'r': role, 'lv': lvl, 'p': p, 'h': h, 'k': k})
    # sanity: THP descending
    for x, y in zip(res, res[1:]):
        assert x['h'] >= y['h'], (s, x, y)
    out[s] = res[:200]

alli, cur = {}, None
for line in open('scripts/raw/alliances.txt', encoding='utf-8'):
    line = line.strip()
    if not line: continue
    if line.startswith('ALLI '): cur = line.split()[1]; alli[cur] = []; continue
    t, p, k = line.split(';')
    alli[cur].append({'t': t, 'p': int(p) if p else None, 'k': int(k) if k else None})
for s in alli: alli[s].sort(key=lambda a: -(a['p'] or 0))

order = ['776', '759', '717', '683', '714', '755', '780', '747']
data = {'updated': '2026-11-30', 'source': 'lastrank.fun', 'servers': order,
        'players': {s: out[s] for s in order}, 'alliances': {s: alli[s] for s in order}}
json.dump(data, open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for s in order: print(s, len(out[s]), sum(1 for r in out[s] if r['k']), 'kills;', len(alli[s]), 'alliances')
