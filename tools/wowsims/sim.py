"""Run WoWSims Forever setups through the local wowsimcli.

A setup is the JSON the website's Export > JSON gives (and Import > JSON takes), e.g. setups/enh-default.json.
Overrides swap items by slot name: {"mh": 278217, "head": 280957}. Enchants already in the slot are kept.

    python3 tools/wowsims/sim.py setups/enh-default.json '{"mh": 278217}'
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache')
CLI = os.path.join(CACHE, 'wowsimcli')
SLOT = dict(head=0, neck=1, shoulder=2, back=3, chest=4, wrist=5, hands=6, waist=7, legs=8, feet=9,
            ring1=10, ring2=11, trinket1=12, trinket2=13, mh=14, oh=15, ranged=16)
HIT = 17  # StatHitRating in proto/common.proto; 10 rating = 1% (HitRatingPerHitPercent)


def load(path):
    return json.load(open(path))


def request(setup, items=None, bonus=None, iters=10000, seed=1):
    """Website export JSON -> RaidSimRequest. bonus = {stat_index: value} added as bonus stats."""
    j = json.loads(json.dumps(setup))
    eq = j['player']['equipment']['items']
    for slot, iid in (items or {}).items():
        eq[SLOT[slot]] = {**eq[SLOT[slot]], 'id': iid}
    if bonus:
        st = [0] * 40
        for k, v in bonus.items():
            st[int(k)] = v
        j['player']['bonusStats'] = {'apiVersion': 4, 'stats': st}
    return {'raid': {'parties': [{'players': [j['player']], 'buffs': j.get('partyBuffs', {})}],
                     'buffs': j.get('raidBuffs', {}), 'debuffs': j.get('debuffs', {}), 'numActiveParties': 1},
            'encounter': j['encounter'], 'simOptions': {'iterations': iters, 'randomSeed': seed}}


def run(setup, items=None, bonus=None, iters=10000, seed=1):
    """Returns (dps, stdev). A fixed seed means every variant sees the same fights."""
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        json.dump(request(setup, items, bonus, iters, seed), f)
    try:
        out = subprocess.run([CLI, 'sim', '--infile', f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)
    if out.returncode:
        raise RuntimeError(out.stderr[-2000:] or out.stdout[-2000:])
    r = json.loads(out.stdout)
    if r.get('error'):
        raise RuntimeError(r['error'])
    d = r['raidMetrics']['dps']
    return d['avg'], d['stdev']


def batch(setup, cases, iters=10000, workers=9):
    """cases: [(name, items)] or [(name, items, bonus)]. Returns {name: (dps, stdev)}."""
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(lambda c: run(setup, c[1], c[2] if len(c) > 2 else None, iters), cases))
    return {c[0]: r for c, r in zip(cases, res)}


if __name__ == '__main__':
    setup = load(sys.argv[1])
    items = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    dps, sd = run(setup, items, iters=20000)
    print(f'{dps:.1f} DPS (stdev {sd:.0f}, 20000 iterations)')
