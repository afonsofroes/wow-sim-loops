"""Best-in-slot search by coordinate descent: sim every candidate in each slot, keep the best, repeat until stable.

    python3 tools/wowsims/bis.py setups/enh-default.json --start '{"chest": 280955}' --out /tmp/bis.json

Screens at 3000 iterations with a fixed seed (same fights for every candidate), then re-checks the
final build against the starting build at 20000. Start from each tier-set split you care about:
descent can't leave a set bonus it is standing on one piece at a time.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import load, batch
from items import SLOTS, candidates, clashes, gear_of, name, sources

ap = argparse.ArgumentParser()
ap.add_argument('setup'); ap.add_argument('--start', default='{}'); ap.add_argument('--out', required=True)
ap.add_argument('--zone', help='only items whose source mentions this text')
ap.add_argument('--min-ilvl', type=int, default=55); ap.add_argument('--passes', type=int, default=4)
a = ap.parse_args()

setup = load(a.setup)
cands = candidates(setup, a.min_ilvl)
if a.zone:
    cands = {s: [i for i in ids if any(a.zone.lower() in x.lower() for x in sources(i))] for s, ids in cands.items()}
cur = gear_of(setup)
cur.update(json.loads(a.start))
start = dict(cur)
log = []

for p in range(a.passes):
    changed = False
    for slot in SLOTS:
        ids = [i for i in cands.get(slot, []) if not clashes(cur, slot, i)]
        if cur.get(slot) is None or not ids:
            continue
        res = batch(setup, [(i, {**cur, slot: i}) for i in set(ids) | {cur[slot]}], iters=3000)
        top = sorted(res.items(), key=lambda x: -x[1][0])[:5]
        base = res[cur[slot]][0]
        log.append(dict(pass_=p, slot=slot, cur=cur[slot], top=[(k, name(k), round(v[0], 1)) for k, v in top]))
        print(p, slot, name(cur[slot]), round(base, 1), '->', [(name(k), round(v[0], 1)) for k, v in top[:3]], flush=True)
        if top[0][0] != cur[slot] and top[0][1][0] > base + 0.5:
            cur[slot] = top[0][0]; changed = True
    json.dump(dict(cur=cur, log=log), open(a.out, 'w'), indent=1)
    if not changed:
        break

final = batch(setup, [('start', start), ('final', cur)], iters=20000)
print(f"start {final['start'][0]:.1f}  final {final['final'][0]:.1f}  (20000 iterations)")
for s in SLOTS:
    if cur.get(s): print(f'{s:9} {cur[s]:7} {name(cur[s])}  [{"; ".join(sources(cur[s])[:1])}]')
