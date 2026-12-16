---
name: log-report
description: Builds an objective performance report from a WoW Forever Warcraft Logs report, compared fight by fight against a WoWSims Forever sim of the same character. Use when given a forever.warcraftlogs.com link, or when asked to analyse a log, compare a log to the sim, or find mistakes, wasted procs or OOM problems.
---

# Log report

Every report has the same steps: gather what the log says, sim the same pull, measure the gaps, then write the report. Read the "Rules for every answer" and "Warcraft Logs Forever" sections of `AGENTS.md` first.

## Report rules (unless the player asks for something else)

- **Objective.** Report what happened against the sim, with numbers. The only advice is about **cast choices**: cast more of this rather than that, use this proc, spend stacks at the cap, drink a potion at this mana level. Positioning, uptime habits, addons, WeakAuras and gear appear as data only, never as a to-do. Gear questions go to the `gear-search` skill.
- **Mana is in scope** for mana users: check going OOM, idle time spent waiting for mana, and potion timing.

Work in one browser preview tab per site. Run all calculations as `fetch()` code inside the tab and return only the derived numbers.

## 1. Scope the log

1. Open the log. If the human check appears, ask the player to click it, then carry on in that tab.
2. Call `fights-and-participants` ([wcl.md](wcl.md)). List the boss kills with their IDs, start/end timestamps and durations, and find the player's actor ID.
3. Get the character's sim setup: `setups/local/<name>.json` if it exists, otherwise ask the player to export it from the WoWSims site (Export → JSON). Confirm gear, talents and consumables against the log's summary page and its buffs.

**Done when** every boss kill in scope has an ID, start/end timestamps, a duration, and the player's actor ID.

## 2. Pull the per-fight facts

For each kill, use the endpoints and snippets in [wcl.md](wcl.md):

- **DPS and damage by ability**: casts, hits and crit % for each ability.
- **Casts**: count per ability, plus GCDs spent on totem housekeeping (Totemic Call/Recall, totem refreshes).
- **Proc resources**: Maelstrom Weapon stacks gained, spent and wasted, and time spent at 5 stacks.
- **Melee**: swings, and miss/dodge/parry %. The miss % feeds the boss-level choice.
- **Raid buffs and debuffs** actually up on that pull.
- **Target count**: from damage taken by targets (`view=targets`) and from the fight's mechanics. Ask the player when unsure.
- **Mana** (type `100`):
  - starting %, lowest %, seconds below 20%, 10% and 5%, and every window below 10%;
  - each potion: time, mana % when drunk, mana restored, mana wasted, and when the second potion's cooldown came up;
  - casts made and idle gaps over 2.5s while below 10%;
  - mana gained by source.

**Done when** every kill has every item above, or a stated reason why one is missing.

## 3. Sim each pull

Follow [sim.md](sim.md). Use one setup per kill: the real duration, the buffs and debuffs present, the chosen boss level, the real target count, and the consumables actually used. Record the sim's DPS and its casts and DPS per ability.

**Done when** every kill has a sim result from its own setup, and every assumption (food, boss level, targets, anything the sim doesn't model) is written down.

## 4. Measure the gaps

For each kill, diff the player against the sim ability by ability: casts, and DPS contribution. Explain each gap with the facts from step 2. Example: "11 bolts vs 16.4; 6 stacks wasted; 1.5s average at 5 stacks". Rank the findings by DPS lost. Then find the patterns that repeat across kills; those lead the report.

**Done when** every ability that differs by more than about 5 DPS has a cause from the data, or is labelled "variance" (crit luck, procs).

## 5. Write the report

Build it with the layout in [report.md](report.md). Update `setups/local/<name>.json` if the setup changed. Add a line to `reports/README.md` only if the player wants the report kept in the repo.

**Done when** the player has the report and the top three findings.
