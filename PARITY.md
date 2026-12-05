# Ztones parity audit

**Parity: 29%** (27 of 92 rows Same). Audited 2026-12-05.

Compared with GT: New Horizons' [Ztones-Unofficial](https://github.com/GTNewHorizons/Ztones-Unofficial) for Minecraft 1.7.10 (commit `9c60568`), against Ztones `v1.0.0-alpha.1` on Sunrise Dev `814d486`.

| Status | Rows |
|---|---|
| Same | 27 |
| Differs | 10 |
| Missing | 19 |
| Engine-blocked | 1 |
| Untested | 35 |

Parity is Same rows divided by all rows, so untested features count against it. "814d486 run" is the Windows in-game gameplay run of 2026-12-03 (37 checks passed, 4 inconclusive, then 5 of 5 after reload). "54595dff31" is the earlier build base, where the same mod code was tested. The optional W guide is an addition of this port, so it is not a row (it opened on 54595dff31; not verified on 814d486).


## Blocks

| Feature | Status | Note |
|---|---|---|
| 35 solid decorative stone types x 16 variants (560 blocks) place, render and survive reload | Same | 814d486 run (wall screenshot, reload) |
| Decorative stones need a pickaxe to drop; drop themselves | Same | 814d486 run (one stone type mined) |
| Decorative stone hardness 1.5 and explosion resistance 30 | Untested | from code; not measured in game |
| Glaxx: see-through, no face between equal variants, drops by hand | Same | 814d486 run |
| No mobs spawn on Ztones blocks | Untested | passed on 54595dff31; the 814d486 run was inconclusive (no spawns in the control room) |
| Original block and item textures | Differs | all redrawn: the original art is all rights reserved |
| Aurora block (snow sound, needs pickaxe) | Untested | renders (screenshot); mining and sound not tested |
| Garden Soil: block, shovel digging, grass sound, top texture | Untested | renders; digging not tested |
| Garden Soil: crops, saplings, flowers and mushrooms grow on it without water or farmland | Same | 814d486 run (wheat, sapling stay) |
| Garden Soil: sugar cane, cactus, bamboo, chorus and cocoa | Engine-blocked | these plants never ask the soil: [sunrise#7250](https://github.com/sunrise-org/sunrise/issues/7250) |
| Garden Soil counts as fertile soil (faster crop growth) | Differs | no fertility answer in the code, so crops grow at the slow rate |
| Flat Lamp x3: thin panel on a face, light 15 | Same | 814d486 run |
| Flat Lamp drops when its wall is removed | Same | 814d486 run |
| Flat Lamp placement | Differs | only on the clicked face (the original falls back to another solid face); can be waterlogged |
| Transparent and dark lamps: no face between equal neighbours | Untested | from code |
| Booster: flat pad, Speed IV when crossed | Same | 814d486 run |
| Booster: speeds up the player's horizontal motion by 1.5x | Untested | written, effect on a real player not measured |
| Booster support rule | Differs | carpet rule: stays on any block below, the original needs a solid top face |
| Booster sound | Differs | vanilla breeze jump (the original sound is all rights reserved) |

## Items and tools

| Feature | Status | Note |
|---|---|---|
| Mini Coal: smelts one item | Same | 814d486 run |
| Mini Charcoal: smelts one item | Untested | same code as Mini Coal |
| MSG Pill: always edible, gives Hunger | Same | 814d486 run |
| MSG Pill is wolf food | Untested | tag only |
| Diamond Zane: pickaxe, shovel and axe in one, 2500 uses | Same | 814d486 run (mines and drops); durability seen on 54595dff31 |
| Splat Axe: one hit kills slimes and magma cubes | Same | 814d486 run (slime) |
| Splat Axe: fast chopping (speed 50), 1000 uses | Untested | from code |
| Terrain Eater: right-click places a torch for one use | Same | 814d486 run |
| Terrain Eater: pickaxe, shovel, axe and shears at speed 25, 15000 uses | Untested | from code |
| Totem Tool: ore to storage block, dirt/grass to Garden Soil, one use each | Same | 814d486 run (iron ore, dirt) |
| Totem Tool also converts deepslate ores and nether gold ore | Differs | addition: those ores did not exist in 1.7.10 |
| Tool attack damage and swing speed | Differs | 26.3 attack cooldown applies; damage not tested in game |
| Tool enchantability 32 | Untested | from code |
| Ofanix: places cobblestone on a face | Same | 814d486 run |
| Ofanix: sneak right-click opens a crafting table | Same | 814d486 run |
| Ofanix table crafts, stays open while the Ofanix is moved | Same | 814d486 run |
| Closing the Ofanix table with items in the grid | Differs | items return to the inventory (1.7.10 dropped them) |
| Ofanix stays in the grid when used in a recipe | Same | 814d486 run |
| Ofanix variant crafting (16 positions) in the Ofanix table | Same | 814d486 run (6 positions in game, all 16 by unit test) |
| Ofanix variant crafting in the vanilla table and inventory grid | Untested |  |

## Controls, tooltips, menus

| Feature | Status | Note |
|---|---|---|
| Ctrl + mouse wheel cycles the held stone; hotbar does not scroll; server checked | Same | 814d486 run |
| Cycle key can be rebound | Untested | registered key mapping |
| Stone tooltips (cycle hint, no-spawn line) | Same | tested on 54595dff31, same code |
| Ofanix tooltip with and without Shift | Same | tested on 54595dff31, same code |
| Aurora, Garden Soil, MSG Pill and Terrain Eater tooltips | Untested | from code |
| Creative tab with every block and item in order | Same | tested on 54595dff31, same code (screenshot) |
| Creative tab icon changes variant every few seconds | Differs | fixed icon |
| English block and item names | Same | tested on 54595dff31, same code |
| Chinese (zh_cn) names | Untested | language file shipped; not checked on screen |

## Recipes

| Feature | Status | Note |
|---|---|---|
| Tile | Same | 814d486 run |
| Cobblestone from the Ofanix | Same | crafted on 54595dff31, same data |
| Aurora | Untested | recipe file loads; not crafted in game |
| Garden Soil | Untested | recipe file loads; not crafted in game |
| Booster | Untested | recipe file loads; not crafted in game |
| Flat Lamp | Untested | recipe file loads; not crafted in game |
| Flat Lamp style cycle (3 recipes) | Untested | recipe file loads; not crafted in game |
| 4 ice to 4 packed ice | Untested | recipe file loads; not crafted in game |
| Packed ice back to ice | Untested | recipe file loads; not crafted in game |
| Two wooden slabs to planks (6 woods) | Untested | recipe file loads; not crafted in game |
| 18 stones made from Tiles | Untested | recipe file loads; not crafted in game |
| 13 stones made from Ztyl variants and Aurora | Untested | recipe file loads; not crafted in game |
| Cray, Glaxx, Myst | Untested | recipe file loads; not crafted in game |
| Ztyl (coal and iron blocks) | Untested | recipe file loads; not crafted in game |
| Mini Coal and back | Untested | recipe file loads; not crafted in game |
| Mini Charcoal and back | Untested | recipe file loads; not crafted in game |
| MSG Pill | Untested | recipe file loads; not crafted in game |
| Ofanix | Untested | recipe file loads; not crafted in game |
| Ztyl from steel ingots | Untested | needs a mod that provides steel |
| Ore-dictionary ingredients (other mods' ingots, dusts, gems) | Differs | vanilla items only |
| Azur from lazurite | Missing |  |
| Alternative recipes in the GregTech: New Horizons pack | Missing |  |
| Variant recipes shown in a recipe viewer (NEI) | Missing | the custom variant recipe has no JEI page |

## Chest loot

| Feature | Status | Note |
|---|---|---|
| Dungeon chests: Diamond Zane | Same | 814d486 run (7 in 80) |
| Mineshaft chests: Splat Axe | Same | 814d486 run (5 in 80) |
| Village smith chests: Mini Coal, Mini Charcoal, Terrain Eater | Untested |  |
| Jungle temple: MSG Pill, Totem Tool | Untested |  |
| Desert temple: Totem Tool, Ofanix | Untested |  |

## Config options

| Feature | Status | Note |
|---|---|---|
| Enable or disable each stone type | Missing | no config file; the default is built in |
| enableVariantCycling (and its server-to-client sync) | Missing | no config file; the default is built in |
| enableVariantCrafting | Missing | no config file; the default is built in |
| enableChiselIntegration | Missing | no config file; the default is built in |
| chiselCarvingMode | Missing | no config file; the default is built in |
| enableCreatureSpawnOnZtones | Missing | no config file; the default is built in |
| Mini Coal toggle | Missing | no config file; the default is built in |
| Mini Charcoal toggle | Missing | no config file; the default is built in |
| MSG Pill toggle | Missing | no config file; the default is built in |
| Diamond Zane toggle | Missing | no config file; the default is built in |
| Splat Axe toggle | Missing | no config file; the default is built in |
| Terrain Eater toggle | Missing | no config file; the default is built in |
| Totem Tool toggle | Missing | no config file; the default is built in |
| Ofanix toggle | Missing | no config file; the default is built in |
| enableChestGen | Missing | no config file; the default is built in |

## Integrations

| Feature | Status | Note |
|---|---|---|
| Chisel carving groups | Missing | no Chisel on Sunrise |
