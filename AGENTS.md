# WoW Forever sim loop

Find gear upgrades and best-in-slot builds for WoW Forever characters by simming them in WoWSims Forever, and (optionally) compare a Warcraft Logs report with the sim. `README.md` is the guide for people; this file is for agents.

- **Upgrades, BiS, tier sets, "is X better than Y", what a stat is worth:** use the `gear-search` skill.
- **A Warcraft Logs link, or "what did I do wrong on this fight":** use the `log-report` skill.

Layout: `tools/wowsims/` (sim tools), `setups/` (shared sim setups; people's own characters go in the git-ignored `setups/local/`), `reports/` (write-ups, indexed in `reports/README.md`).

## Rules for every answer

- **Numbers from the sim, not from memory.** Every claim that one item, set or choice is better comes with simmed DPS and the setup it was simmed on. Say which fight: length, target count, boss level, buffs.
- **Rank by DPS**, biggest first, and say when a gap is inside the noise (about ±1 DPS at 20,000 iterations).
- **Corrections go in the open.** When a new fact overturns an earlier claim, say what changed and redo the numbers.
- **Keep people's data out of the repo.** Character setups, names and log links stay in `setups/local/` or the conversation unless the person asks to commit them.

## The sim tools (`tools/wowsims/`)

- **Setup first:** `sh tools/wowsims/fetch.sh` (official `wowsimcli` release, checksum-verified, plus the item DB, into the git-ignored `.cache/`), then `python3 -I tools/wowsims/selfcheck.py`. Re-run both when wowsims releases.
- A **setup** is the JSON from the WoWSims site's Export → JSON (Import → JSON takes it back). `sim.py` runs one; `upgrades.py` ranks single-item upgrades; `grid.py` tries every combination of a few items per slot and groups them by tier-set piece count; `bis.py` runs a full best-in-slot search; `items.py` looks up items, sets and sources.
- **About 1 s per sim, run in parallel.** Screens use 3,000 iterations with a fixed seed (every candidate sees the same fights); anything quoted is re-simmed at 20,000.
- **The search covers** phase-1 items of rare quality or better that the setup's class, faction and professions can use, with the same weapon layout (2H, 1H+shield, dual wield) as the setup. It skips random-suffix items ("of the Tiger"). Name these limits in the answer.
- **DPS only.** The tools rank by DPS. Tank and healer setups need a different metric; say so instead of ranking them.

## WoWSims Forever facts

- **Site:** `https://www.wowsims.com/forever/<class>/<spec>/`. Use it to export a setup or to double-check the CLI. The engine needs a few seconds to load before Simulate is clickable.
- **The site remembers the last setup in browser storage**, so in someone's normal browser profile it opens on their character. To read a spec's defaults, use an incognito profile, and never press Restore Defaults in someone's own profile.
- **Load setups through Import → JSON** rather than clicking through gear (procedure in `.claude/skills/log-report/sim.md`).
- **Item DB facts** (`db.json`): stat indices follow `Stat` in the wowsims `proto/common.proto` (0 Str, 1 Agi, 3 Int, 5 Spell Damage, 13 Spirit, 14 AP, 17 Hit rating, 18 Crit rating). 10 hit rating = 1%. Only `phase: 1` items are in the game now. In `factionRestriction`, 1 is Alliance and 2 is Horde. Items with no `sources` are often new raid loot. Tier sets have several stat variants of each piece (same set id) and crafted lower-ilvl copies that also count.
- **Hit cap is measured, not assumed.** Melee against a level-63 target caps at 8% (`sim/core/target.go`). Count every source: gear, talents (on Forever, Tidal Focus is 1% per rank) and race (Dwarves get +1%, Artisan's Precision in `sim/core/racials.go`). For other setups, sweep bonus hit (`run(..., bonus={17: n})`) and report where DPS stops rising.
- **Things the sim doesn't model:** procs from some odd gear (for example Shadow Bolt procs, worth 17–20 DPS), extra adds, and movement. Name them before calling a gap.
- **Multi-target fights change the rotation.** On 2 targets the Enhancement sim keeps Flame Shock on both and almost drops Earth Shock. Confirm target count before comparing.
- **Boss level is a judgement call** when matching a log: a melee miss rate of about 2% points to level 60, 14–15% to level 63. Say which you used.

## Class notes

### Enhancement Shaman

- **Tier sets:** The Five Thunders (0.5, set 1679) and The Spiritcaller's Rage (raid, set 2110). 5pc Spiritcaller is BiS; the Crown is the piece to skip. See `reports/2026-12-16-enh-bis-spiritcaller.md`.
- **Forever changes the sim uses:** Tidal Focus also gives 1% hit per rank. Totem of Rage is +2% shock damage, not a flat bonus. Totem of the Maelstrom lets Lightning Bolt trigger Maelstrom Weapon at half the chance.
- **Sim priority:** Flame Shock if missing, Stormstrike, Lightning Bolt at 5 Maelstrom, Earth Shock. Magma Totem recast as it expires. The sim never spends a GCD on Totemic Call, Totemic Recall or refreshing a totem.
- **Maelstrom Weapon:** at 5 stacks, cast Lightning Bolt immediately. In logs, count stacks gained, spent, wasted (gains at 5) and time at 5.
- **Mana:** Poison Cleansing Totem uses the water slot, so a fight that needs it has no Mana Spring. Mana potions share a 2-minute cooldown; the first one's timing decides when the second is ready.

Add a section like this when a new class's quirks are found.

## Warcraft Logs Forever

- **Site:** `forever.warcraftlogs.com`. On first load it shows an "I am a human" check that the person has to click; ask them, then carry on in the same browser tab.
- **Use the JSON endpoints** from inside a loaded report tab with `fetch()`; the table pages render client-side, so a plain fetch comes back empty. Endpoints are in `.claude/skills/log-report/wcl.md`.
- **Fights:** take fight IDs and start/end timestamps from `fights-and-participants`; they change with every report. Skip trash and long events unless asked.
- **Resource type IDs** (resources-graph): `100` = mana %, `1000` = health, `1001` = attack power, `1002` = spell power. Using 1000 for mana was a real mistake once.
- **Potions:** read the mana restored before naming the potion. About 800 mana is Greater Mana Potion (6149); about 1,500+ is Major (13444).
