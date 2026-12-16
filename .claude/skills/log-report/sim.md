# WoWSims Forever: one setup per pull

Build each pull's setup JSON as below, save it under `setups/local/`, and run it locally with `python3 -I tools/wowsims/sim.py setups/local/<file>.json` (run `tools/wowsims/fetch.sh` and `selfcheck.py` first). Per-ability numbers aren't in that summary: read `raidMetrics.parties[0].players[0].actions` (casts, hits, crits per target) and `secondsOomAvg` from the CLI's JSON output (see `run()` in `tools/wowsims/sim.py`). Use the site below to export a starting setup, or when the CLI and the site disagree.

Open `https://www.wowsims.com/forever/<class>/<spec>/` in a preview tab and wait for the engine to load. Simulate is greyed out until it has.

## Build the setup JSON

1. Click Export (`[data-testid=export-link]`) and read the JSON from the dialog. The right text block contains `apiVersion`. That gives the current schema to edit.
2. Edit it inside the page, keep it on `window`, and close the dialog. The fields used last time:

```js
const it=(id,e)=>e?{id,enchant:e}:{id};
j.player.equipment.items=[/* slot order; {} for an empty slot */];
j.player.talentsString='...';
j.player.enableItemSwap=false;
j.player.buffs={};
j.raidBuffs={battleShout:1, moonkinAura:true};   // only what was up on that pull
j.debuffs={sunderArmor:true};                    // only what was up on that pull
const c=j.player.consumables;
c.flaskId=13512; c.elixirIds=[9187]; c.foodId=13935;
c.resourcePotId=6149;           // the potion actually drunk (Greater 6149, Major 13444)
c.conjuredId=12662;             // Demonic Rune, only if used; otherwise delete the field
c.mhImbueId=0; c.extraIds=[]; delete c.explosiveId; delete c.swapMhImbueId;
j.encounter.duration=218; j.encounter.durationVariation=5;   // seconds, from the log
j.encounter.targets[0].level=60;                              // or 63: see AGENTS.md
// extra targets: copy targets[0], rename it, push it
window.__setups = {...(window.__setups||{}), boss: JSON.stringify(j)};
```

## Import and run

1. Click Import (`[data-testid=import-link]`), then click the text area `textarea.ui-code-text-area-input` to focus it.
2. Paste with `document.execCommand('insertText', false, window.__setups.boss)`. Setting `.value` directly doesn't register with the page.
3. Click `[role=dialog] button:has-text("Import")`, then `button:has-text("Simulate")`.
4. Read the results tab: overall DPS ("Last run") and the per-ability table (casts, DPS, crit %), plus OOM time if shown.

Run one import per kill. To test one change (a different potion, boss level or target count), copy the setup with only that change and run it on its own.
