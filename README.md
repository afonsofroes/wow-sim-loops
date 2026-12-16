# WoW Forever sim loop

Find your next gear upgrades, your best-in-slot build, and whether a new tier set is worth it, by simming your WoW Forever character in [WoWSims Forever](https://www.wowsims.com/forever/). Every answer comes with simmed DPS numbers, not guesswork.

It's built to be driven by an AI coding agent such as [Claude Code](https://claude.com/claude-code): you ask in plain words, and the agent runs the sims and explains the results. The scripts also work on their own from a terminal.

## What you can ask

- "Here's my character, what should I upgrade first?"
- "What should I want from Barrow Deeps?"
- "Is the new raid set better than my 0.5 set? How many pieces?"
- "Is Totem of Rage better than Totem of the Maelstrom?"
- "What's my BiS?" / "Am I hit capped?"
- With a Warcraft Logs link: "Compare my Barrow Deeps log to the sim. Where am I losing DPS?"

## Setup (once)

You need macOS, Linux, or Windows with WSL, plus Python 3, `curl` and `unzip`.

```sh
git clone https://github.com/afonsofroes/wow-log-analysis && cd wow-log-analysis
sh tools/wowsims/fetch.sh                   # downloads the official wowsimcli and the item database
python3 -I tools/wowsims/selfcheck.py       # should end with "ok"
```

Re-run both after a WoWSims release, so the sim matches the website.

## Getting your character in

1. Open your spec on the [WoWSims Forever site](https://www.wowsims.com/forever/) and set up your gear, talents, consumables and buffs (the Import menu can pull them from the WoW addon).
2. Export → JSON, and save it as `setups/local/<yourname>.json`. That folder is git-ignored, so your character stays on your machine. Or just paste the JSON into the chat with the agent.
3. The fight settings (length, number of targets, boss level, raid buffs) come from that export too. Set them to the fight you care about.

## Running it yourself

```sh
python3 -I tools/wowsims/sim.py setups/local/me.json                       # your DPS
python3 -I tools/wowsims/upgrades.py setups/local/me.json                  # ranked upgrades, every slot (~5 min)
python3 -I tools/wowsims/upgrades.py setups/local/me.json --zone "Barrow Deeps"
python3 -I tools/wowsims/sim.py setups/local/me.json '{"ranged": 22395}'   # try one item (slot: item id)
python3 -I tools/wowsims/bis.py setups/local/me.json --out bis.json        # full BiS search (a few minutes)
python3 -I tools/wowsims/items.py find "Spiritcaller"                      # look up item ids and sets
```

`grid.py` compares every combination of a few items per slot, which is the tool for tier set questions. Each script explains its options at the top of the file.

## How it works and its limits

- Each sim runs the official `wowsimcli`, the same engine as the website, at about 1 s per sim, several at once. Candidates are screened at 3,000 iterations with the same random fights for all of them; every number reported is re-simmed at 20,000 (about ±1 DPS).
- The search covers phase-1 items of rare quality or better that your class, faction and professions can use, in your current weapon layout (two-hander, one-hander + shield, or dual wield).
- Not covered: random-suffix items ("of the Tiger"), switching weapon layout, and tank or healer value (the tools rank by DPS).
- An upgrade list scores each item on its own. Two upgrades together can be worth more or less than the sum (tier bonuses, hit cap), so re-sim your top picks together.

## What's in here

- `tools/wowsims/`: the sim scripts.
- `setups/`: shared setups (a spec's default build, studied BiS builds), importable on the website.
- `reports/`: write-ups such as the [Enhancement Spiritcaller's Rage vs Five Thunders study](reports/2026-12-16-enh-bis-spiritcaller.md).
- `AGENTS.md` and `.claude/skills/`: instructions for the AI agent (`gear-search` for gear, `log-report` for logs).

Found something the sim gets wrong for your class? Add it under "Class notes" in `AGENTS.md`.
