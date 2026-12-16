"""Ranked upgrade list for a character: every item each slot can take, simmed one swap at a time against current gear.

    python3 tools/wowsims/upgrades.py setups/local/me.json
    python3 tools/wowsims/upgrades.py setups/local/me.json --zone "Barrow Deeps" --top 3

Screens at 3000 iterations with a fixed seed (same fights for every item), then re-sims the best few per slot
at 20000. Gains are for that one swap on its own: two upgrades together can be worth more or less than the sum
(tier set bonuses, hit cap). Writes a Markdown table to stdout.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import load, batch
from items import SLOTS, candidates, clashes, gear_of, name, sources, ilvl, BY

ap = argparse.ArgumentParser()
ap.add_argument('setup')
ap.add_argument('--zone', help='only items whose source mentions this text, e.g. "Barrow Deeps"')
ap.add_argument('--top', type=int, default=5, help='upgrades listed per slot')
ap.add_argument('--min-ilvl', type=int, default=55)
ap.add_argument('--min-gain', type=float, default=1.0, help='DPS; smaller gains are within noise')
a = ap.parse_args()

setup = load(a.setup)
gear = gear_of(setup)
cands = candidates(setup, a.min_ilvl)
if a.zone:
    cands = {s: [i for i in ids if any(a.zone.lower() in x.lower() for x in sources(i))] for s, ids in cands.items()}

cases = [('base', {})]
for slot in SLOTS:
    for iid in cands.get(slot, []):
        if iid != gear.get(slot) and not clashes(gear, slot, iid):
            cases.append(((slot, iid), {slot: iid}))
print(f'Screening {len(cases) - 1} swaps...', file=sys.stderr)
screen = batch(setup, cases, iters=3000)
base3 = screen.pop('base')[0]

shortlist = {}
for (slot, iid), (dps, _) in screen.items():
    if dps > base3 + a.min_gain:
        shortlist.setdefault(slot, []).append((dps, iid))
recheck = [('base', {})] + [((s, i), {s: i}) for s, l in shortlist.items() for _, i in sorted(l, reverse=True)[:a.top]]
final = batch(setup, recheck, iters=20000)
base = final.pop('base')[0]

rows, seen = [], set()
for gain, s, i in sorted(((d - base, s, i) for (s, i), (d, _) in final.items() if d - base >= a.min_gain), reverse=True):
    if i not in seen:  # a ring or trinket fits two slots: keep its best one
        seen.add(i); rows.append((gain, s, i))
print(f'Baseline {base:.1f} DPS ({a.setup}). Gains at 20000 iterations, about ±1 DPS.\n')
print('| Gain | Slot | Item | ilvl | Replaces | Source |')
print('|---|---|---|---|---|---|')
for gain, slot, iid in rows:
    print(f'| +{gain:.1f} | {slot} | {name(iid)} ({iid}) | {ilvl(BY[iid])} | {name(gear[slot]) if gear.get(slot) else "—"} '
          f'| {"; ".join(sources(iid)[:2])} |')
if not rows:
    print('| — | — | No upgrade above the noise | | | |')
