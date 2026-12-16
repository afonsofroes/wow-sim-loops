# Report layout

The report is a Claude Doc if the Claude Docs connector is available, otherwise a Markdown file in `reports/local/` (git-ignored). Title it `<Spec> report: <raid>`, with one tab (or `##` section) per section, in this order. Each tab opens with a one-line summary of what's in it, then tables. Write findings as measured facts plus the cast choice they point to, and nothing else (see the brief in `AGENTS.md`).

1. **Overview**
   - A per-boss table: You, Sim, Gap.
   - The cast-choice fixes, ranked by DPS lost. Each one is a single line that links to the tab with its evidence.
   - What the player already does well.
2. **Rotation**
   - The proc resource table: stacks gained, spent, wasted, and time at the cap.
   - Shocks: casts vs sim per kill, with the multi-target context.
   - Totems and GCDs spent on housekeeping.
3. **Melee uptime**
   - Swings vs sim per kill and the DPS cost. Data only.
4. **Mana**
   - An OOM table per kill: lowest %, seconds below 10%, and the windows below 10%.
   - Potion timing against the 2-minute cooldown, potion size, and mana by source.
   - What was cast and how long the player sat idle while below 10%.
5. **Per boss**
   - Two to four lines per kill: the biggest ability gaps, and anything specific to that fight.
6. **Method**
   - The log, the sim version, how each setup was built, and every assumption: food, boss level, target count, things the sim doesn't model.
   - Corrections to earlier claims, with the old and new numbers.
