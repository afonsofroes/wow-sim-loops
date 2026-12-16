# Enhancement BiS with The Spiritcaller's Rage (2026-12-16)

The question: does the new raid set, **The Spiritcaller's Rage** (set 2110), beat the 0.5 set, **The Five Thunders** (set 1679), and what is BiS with it?

**Method.** The site's default Enhancement build (`setups/enh-default.json`), not a player character. Default fight: 180 s, 1 target, level 63, Mechanical, full raid buffs. Local `wowsimcli` v1.0.72 and v1.0.73 (same results), which reproduces the site (1053.5 vs 1053.4-1054.3). Screens at 3,000 iterations with a fixed seed, checks at 20,000 (about ±1 DPS).

## Tier sets

| Setup | DPS | vs default |
|---|---|---|
| Default build (6pc Five Thunders) | 1053.9 | — |
| Default build, 5pc Spiritcaller swapped in | 1085.1 | +31 |
| **New BiS (5pc Spiritcaller)** | **1176.9** | **+123** |
| New BiS + Spiritcaller Crown (6pc) | 1164.6 | +111 |
| New BiS, best non-set items in the Spiritcaller slots (0pc) | 1150.6 | +97 |
| New BiS, Five Thunders in its slots (6pc) | 1119.1 | +65 |

- With the rest of the default gear, 5pc Spiritcaller is best. Keeping 4pc Five Thunders for its spell-damage proc tops out at 1075.6.
- The set bonuses are worth about +26 DPS (5pc vs the best non-set items). The 2pc (+1% haste), 4pc (+24 AP) and 5pc (Stormstrike cooldown −0.5 s) are the useful ones.
- The Crown loses to Thaloruun by 12 DPS. There is no 6pc bonus, so 5pc is the target.

## BiS

| Slot | Item | Source |
|---|---|---|
| Head | Thaloruun, Crown of the Wild King (278488) | not in sim DB |
| Neck | King's Covenant (278495) | Hyjal Summit, Valdrus Blackthorne |
| Shoulders | Spiritcaller Spaulders (280956) | raid set |
| Back | Astral Veil (278539) | Hyjal Summit, Vaelorian |
| Chest | Spiritcaller Armor (280955) | raid set |
| Wrist | Vambraces of Echoing Stone (279494) | Barrow Deeps, Amethrax |
| Hands | Spiritcaller Grips (280952) | raid set |
| Waist | Moonsplitter Cord (278308) | Hyjal Summit, Anara Chillwind |
| Legs | Spiritcaller Leggings (280954) | raid set |
| Feet | Spiritcaller Treads (280953) | raid set |
| Rings | Ring of Violet Diamonds (278921), Band of Fallen Ambition (280212) | Barrow Deeps, Amethrax; not in sim DB |
| Trinkets | Arcanite Dragonling (16022), Heart of Wyrmthalak (22321) | Engineering; Blackrock Spire |
| Weapon | Wyr'raendor, the Rotcleaver (278217) | Hyjal Summit, Ancient of Decay |
| Totem | Totem of the Maelstrom (272432) | vendor |

Importable: `setups/enh-bis-spiritcaller.json`. Enchants are the default build's.

Single swaps from BiS: Unstoppable Force −28, Blackhand's Breadth for the Dragonling −9, Totem of Rage −2.5 (the sim's Totem of Rage is +2% shock damage).

## Hit

The build has 6.8% hit: 5.8% from gear and 1% from Tidal Focus. The sim caps melee hit at 7.0% against this target. Hit sweeps flatten at 7.0% with and without Tidal Focus, although the code's base miss is 8%; the missing 1% wasn't traced. Going 0.2% short costs 3.9 DPS, and no hit swap the search tried made that back.

## Limits

Random-suffix items, one-handers and off-hands weren't searched. Single target only. Items with no source in the sim DB are assumed to be new raid loot.
