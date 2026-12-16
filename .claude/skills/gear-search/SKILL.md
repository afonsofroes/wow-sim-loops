---
name: gear-search
description: Finds gear upgrades, best-in-slot builds and tier-set comparisons for a WoW Forever character with the local WoWSims Forever CLI. Use when asked what to upgrade, what to want from a raid or dungeon, for a BiS list, whether a new tier set beats an old one, which item is better for a slot, or what a stat (hit, a set bonus, a trinket) is worth.
---

# Gear search

Sim locally with `tools/wowsims/`. Read the "Rules for every answer" and "WoWSims Forever facts" sections of `AGENTS.md` first.

## 1. Set up

1. If `tools/wowsims/.cache/wowsimcli` is missing or older than the latest wowsims release, run `sh tools/wowsims/fetch.sh`. Then run `python3 -I tools/wowsims/selfcheck.py`.
2. Get the setup to sim:
   - **Someone's character:** ask them to open their spec on the WoWSims Forever site, load their gear, and use Export → JSON (or paste the JSON into the chat). Save it as `setups/local/<name>.json`. Check that the gear, talents, consumables and fight settings (length, targets, buffs) are what they want simmed.
   - **A spec's default build:** use a file in `setups/` if there is one. Otherwise export it from the site in an **incognito** browser profile, so nobody's saved character is overwritten, and save it to `setups/`.

**Done when** selfcheck prints `ok` and the setup's baseline DPS is written down (`python3 -I tools/wowsims/sim.py <setup>`).

## 2. Answer the question asked

- **"What should I upgrade?"** → `upgrades.py <setup>`. Add `--zone "<raid or dungeon>"` for "what should I want from X". It prints a ranked Markdown table of single swaps with sources.
- **"Is X better than Y?"** → `sim.py <setup> '{"<slot>": <id>}'` for each, or `grid.py` with both items in that slot.
- **"Old set vs new set?"** → First check, with the set count unchanged, which stat variant of each piece is best, so the grid stays small. Then run `grid.py` with both sets' pieces (plus the non-set item for slots the sets share). It prints the best build per set split.
- **"What's my BiS?"** → `bis.py <setup> --start '<best tier split as JSON>' --out <file>`. Run it again from the runner-up tier split: the search changes one slot at a time, so it can't leave a set bonus it is standing on.
- **"What is a stat worth?"** → `run(setup, items, bonus={stat_index: n})` from `sim.py` over several values of n, and find where DPS stops rising.

Use `items.py find "<name>"`, `items.py item <id>` and `items.py set <setId>` to look up ids, stats, sources and set bonuses.

**Done when** every recommendation has a 20,000-iteration number against the baseline. For a BiS, also check: the full set (every piece), 0 pieces (the best non-set items in those slots), and the old set in its slots.

## 3. Check what the search can't see

- Upgrades interact: a single-swap list doesn't account for tier bonuses gained or lost, or for hit going past the cap. Re-sim the top two or three together before calling them a plan.
- Hit: total = gear (stat 17, 10 rating = 1%) + talents + buffs. Sweep to find the cap; don't assume one.
- Skipped by the search: random-suffix gear, a different weapon layout (2H vs 1H + off-hand), and DPS for tanks and healers.
- Items with no source in the DB are usually new raid loot: say so.

## 4. Reply, and write up if it's worth keeping

Reply with the ranked table and the caveats from step 3. For a study others will reuse (a spec's BiS, a tier comparison), save the build as an importable setup in `setups/`, add a write-up under `reports/` (setup and fight used, the tables, the 20,000-iteration checks, the limits) and a line in `reports/README.md`. Keep people's own characters out of committed files unless they ask.
