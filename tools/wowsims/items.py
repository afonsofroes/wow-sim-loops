"""Item database helpers: names, sources, set bonuses, and the items each gear slot can take.

    python3 tools/wowsims/items.py set 2110        # a tier set's pieces and bonuses
    python3 tools/wowsims/items.py item 280955     # one item's stats and sources
    python3 tools/wowsims/items.py find "Spiritcaller"
"""
import collections, functools, json, os, sys

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache')
DB = json.load(open(os.path.join(CACHE, 'db.json')))
BY = {i['id']: i for i in DB['items']}
ZONES = {z['id']: z['name'] for z in DB['zones']}
NPCS = {n['id']: n['name'] for n in DB['npcs']}

# Gear slots in the order of player.equipment.items, and the item type each takes (proto ItemType).
SLOTS = ['head', 'neck', 'shoulder', 'back', 'chest', 'wrist', 'hands', 'waist', 'legs', 'feet',
         'ring1', 'ring2', 'trinket1', 'trinket2', 'mh', 'oh', 'ranged']
SLOT_TYPE = dict(head=1, neck=2, shoulder=3, back=4, chest=5, wrist=6, hands=7, waist=8, legs=9, feet=10,
                 ring1=11, ring2=11, trinket1=12, trinket2=12, mh=13, oh=13, ranged=14)
PAIR = {'ring1': 'ring2', 'ring2': 'ring1', 'trinket1': 'trinket2', 'trinket2': 'trinket1'}

# proto enums: Class, ArmorType, WeaponType (1 axe 2 dagger 3 fist 4 mace 5 off-hand 6 polearm 7 shield 8 staff
# 9 sword), HandType (1 main 2 one 3 off 4 two), RangedWeaponType (1 bow 2 crossbow 3 gun 4 thrown 5 wand
# 6 idol 7 libram 8 totem). Vanilla proficiencies.
CLASS = {'ClassWarrior': 1, 'ClassPaladin': 2, 'ClassHunter': 3, 'ClassRogue': 4, 'ClassPriest': 5,
         'ClassShaman': 7, 'ClassMage': 8, 'ClassWarlock': 9, 'ClassDruid': 11}
ARMOR = {1: 4, 2: 4, 3: 3, 4: 2, 5: 1, 7: 3, 8: 1, 9: 1, 11: 2}          # heaviest armor type
ONE_HAND = {1: {1, 2, 3, 4, 9}, 2: {1, 4, 9}, 3: {1, 2, 3, 9}, 4: {2, 3, 4, 9}, 5: {2, 4},
            7: {1, 2, 3, 4}, 8: {2, 9}, 9: {2, 9}, 11: {2, 3, 4}}
TWO_HAND = {1: {1, 4, 6, 8, 9}, 2: {1, 4, 6, 9}, 3: {1, 6, 8, 9}, 4: set(), 5: {8},
            7: {1, 4, 8}, 8: {8}, 9: {8}, 11: {4, 8}}
RANGED = {1: {1, 2, 3, 4}, 2: {7}, 3: {1, 2, 3, 4}, 4: {1, 2, 3, 4}, 5: {5}, 7: {8}, 8: {5}, 9: {5}, 11: {6}}
PROFESSION = {'Alchemy': 1, 'Blacksmithing': 2, 'Enchanting': 3, 'Engineering': 4, 'Leatherworking': 8,
              'Tailoring': 11}
# The DB doesn't flag every profession-only item: these need Engineering to use.
ENGINEERING_ONLY = {16022}  # Arcanite Dragonling
HORDE_RACES ={'RaceOrc', 'RaceUndead', 'RaceTauren', 'RaceTroll', 'RaceBloodElf'}
ALLIANCE_RACES = {'RaceHuman', 'RaceDwarf', 'RaceNightElf', 'RaceGnome'}


def name(iid): return BY[iid]['name'] if iid in BY else f'item {iid}'
def ilvl(i): return i['scalingOptions']['0'].get('ilvl', 0)
def stats(i): return i['scalingOptions']['0'].get('stats', {})


def sources(iid):
    out = []
    for s in BY.get(iid, {}).get('sources', []):
        kind, v = next(iter(s.items()))
        where = ZONES.get(v.get('zoneId'), '')
        who = NPCS.get(v.get('npcId'), v.get('npcName', ''))
        out.append(' '.join(x for x in (kind, where, who) if x))
    return sorted(set(out)) or ['no source in the sim DB (often new raid loot)']


def _weapon_ok(i, cls, hands):
    wt, ht = i.get('weaponType'), i.get('handType')
    if ht == 4:
        return 4 in hands and wt in TWO_HAND[cls]
    if wt == 7: return 7 in hands                      # shield
    if wt == 5: return 5 in hands                      # held-in-off-hand
    return bool(hands & {1, 2, 3}) and wt in ONE_HAND[cls] and (
        (ht in (1, 2) and 1 in hands) or (ht in (2, 3) and 3 in hands))


def candidates(setup, min_ilvl=55):
    """{slot: [item ids]} the setup's character can equip, from phase-1 rare+ items at min_ilvl or above.
    Weapons follow the setup's current layout: a two-hander is compared with two-handers, a shield with shields,
    dual wield with one-handers. ponytail: 2H vs 1H+off-hand isn't explored; compare those layouts as two setups.
    Random-suffix items ("of the Tiger") are skipped: they need a suffix chosen."""
    p = setup['player']
    cls = CLASS[p['class']]
    banned_faction = 2 if p['race'] in ALLIANCE_RACES else 1 if p['race'] in HORDE_RACES else None
    profs = {PROFESSION.get(p.get('profession1')), PROFESSION.get(p.get('profession2'))}
    eq = p['equipment']['items']
    mh, oh = BY.get(eq[14].get('id'), {}), BY.get(eq[15].get('id'), {})
    mh_hands = {4} if mh.get('handType') == 4 else {1}
    oh_hands = {7} if oh.get('weaponType') == 7 else {5} if oh.get('weaponType') == 5 else {3} if oh else set()
    out = collections.defaultdict(list)
    for i in DB['items']:
        if i['phase'] != 1 or i['quality'] < 3 or i.get('reqLvl', 0) > 60 or i.get('randomSuffixOptions'):
            continue
        if i.get('factionRestriction') == banned_faction:
            continue
        if i.get('requiredProfession') and i['requiredProfession'] not in profs:
            continue
        if i['id'] in ENGINEERING_ONLY and 4 not in profs:
            continue
        if i.get('classAllowlist') and cls not in i['classAllowlist']:
            continue
        if i.get('armorType', 0) > ARMOR[cls]:
            continue
        t = i.get('type')
        if t != 14 and ilvl(i) < min_ilvl:
            continue
        for slot in SLOTS:
            if SLOT_TYPE[slot] != t:
                continue
            if slot == 'mh' and not _weapon_ok(i, cls, mh_hands): continue
            if slot == 'oh' and not (oh_hands and _weapon_ok(i, cls, oh_hands)): continue
            if slot == 'ranged' and i.get('rangedWeaponType') not in RANGED[cls]: continue
            out[slot].append(i['id'])
    return out


def clashes(gear, slot, iid):
    """True if a unique ring/trinket is already in the paired slot."""
    other = PAIR.get(slot)
    return bool(other and gear.get(other) == iid and (BY[iid].get('unique') or BY[iid].get('limitCategory')))


def gear_of(setup):
    return {s: x.get('id') for s, x in zip(SLOTS, setup['player']['equipment']['items'])}


@functools.cache
def _tooltips(f):
    return json.load(open(os.path.join(CACHE, f)))


def tooltip_text(spell_id):
    """Plain text of a spell tooltip; numbers inside formulas show as their base value."""
    for f in ('tooltips.json', 'tooltips_extra.json'):
        sp = _tooltips(f)['spells'].get(str(spell_id))
        if sp:
            def txt(x):
                if isinstance(x, str): return x
                if isinstance(x, list): return ''.join(txt(y) for y in x)
                if isinstance(x, dict):
                    n = x.get('n')
                    return str(n['fx'].get('b', '#')) if isinstance(n, dict) and isinstance(n.get('fx'), dict) else '#'
                return str(x)
            return f"{sp.get('n')}: {txt(sp.get('d', ''))}"
    return f'spell {spell_id}: no tooltip'


def set_info(set_id):
    tt = _tooltips('tooltips.json')['sets'][str(set_id)]
    pieces = [(i['id'], i['name'], ilvl(i)) for i in DB['items'] if i.get('setId') == set_id]
    return tt['n'], pieces, [(n, tooltip_text(s)) for n, s in tt['b']]


if __name__ == '__main__':
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == 'set':
        n, pieces, bonuses = set_info(int(arg))
        print(n)
        for p in pieces: print(' ', *p)
        for b in bonuses: print(' ', *b)
    elif cmd == 'find':
        for i in DB['items']:
            if arg.lower() in i['name'].lower() or arg.lower() in (i.get('setName') or '').lower():
                print(i['id'], i['name'], 'ilvl', ilvl(i), 'phase', i['phase'], 'set', i.get('setName'), i.get('setId'))
    else:
        i = BY[int(arg)]
        print(i['name'], 'ilvl', ilvl(i), 'set', i.get('setName'), i.get('setId'), stats(i))
        for e in i.get('itemEffects', []): print('  effect', e.get('buffName'))
        for s in sources(int(arg)): print('  ', s)
