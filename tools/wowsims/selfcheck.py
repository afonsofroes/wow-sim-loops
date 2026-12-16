"""Run after fetch.sh: checks the item filter and that the CLI reproduces the website on the default Enhancement setup.

On 2026-12-16 the website gave 1053.4-1054.3 DPS for setups/enh-default.json. A new wowsims build can move
this; if it does, re-check one setup in the browser before trusting the CLI.
"""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import load, request, run, SLOT
from items import candidates

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
setup = load(os.path.join(ROOT, 'setups', 'enh-default.json'))

r = request(setup, {'mh': 278217})
mh = r['raid']['parties'][0]['players'][0]['equipment']['items'][SLOT['mh']]
assert mh == {'id': 278217, 'enchant': 7662}, mh  # a swap keeps the slot's enchant
assert setup['player']['equipment']['items'][SLOT['mh']]['id'] == 19323  # the setup itself is untouched

c = candidates(setup)
assert 278217 in c['mh'] and 22395 in c['ranged'] and 'oh' not in c  # 2H axe, totem, no off-hand with a 2H
assert 16022 in c['trinket1']  # Arcanite Dragonling: this setup has Engineering
s = copy.deepcopy(setup); s['player']['profession1'] = 'Alchemy'
assert 16022 not in candidates(s)['trinket1']
s['player']['class'], s['player']['race'] = 'ClassRogue', 'RaceHuman'
c = candidates(s)
assert not c.get('mh') and all(i not in c['chest'] for i in (280955, 227024))  # no 2H, no mail for a rogue

dps, _ = run(setup)
print(f'default setup: {dps:.1f} DPS')
assert 1040 < dps < 1070, 'CLI no longer matches the 2026-12-16 website baseline; re-check in the browser'
print('ok')
