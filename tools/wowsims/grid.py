"""Every combination of a few items per slot, ranked, plus the best build for each tier-set piece count.

    python3 tools/wowsims/grid.py setups/enh-default.json '{
      "head": [252605, 227021, 280957], "shoulder": [227019, 280956], "chest": [227024, 280955],
      "hands": [227006, 280952], "legs": [252486, 227020, 280954], "feet": [227023, 280953]}'

Slots left out keep the setup's item. Set counts include those untouched slots.
"""
import collections, itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import load, batch, SLOT
from items import BY

setup = load(sys.argv[1])
opts = json.loads(sys.argv[2])
cases = [(i, dict(zip(opts, combo))) for i, combo in enumerate(itertools.product(*opts.values()))]
res = batch(setup, cases)

def sets(items):
    ids = [x.get('id') for x in setup['player']['equipment']['items']]
    for k, v in items.items(): ids[SLOT[k]] = v
    c = collections.Counter(BY[i].get('setName') for i in ids if i and BY[i].get('setName'))
    return tuple(sorted(c.items()))

def label(items): return ', '.join(f'{k}={BY[v]["name"]}' for k, v in items.items())

rows = sorted(cases, key=lambda c: -res[c[0]][0])
print('Top 10:')
for i, items in rows[:10]:
    print(f'{res[i][0]:8.1f}  {dict(sets(items))}  {label(items)}')
print('\nBest per set split:')
best = {}
for i, items in cases:
    k = sets(items)
    if k not in best or res[i][0] > res[best[k][0]][0]: best[k] = (i, items)
for k, (i, items) in sorted(best.items(), key=lambda x: -res[x[1][0]][0]):
    print(f'{res[i][0]:8.1f}  {dict(k)}  {label(items)}')
