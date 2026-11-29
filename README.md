# Ztones for Sunrise

A port of **Ztones** to [Sunrise](https://github.com/sunrise-org/sunrise) (Minecraft 26.3), from GT New Horizons'
1.7.10 rewrite, [Ztones-Unofficial](https://github.com/GTNewHorizons/Ztones-Unofficial) (MIT), ported 1:1.

## What's in it

- **36 decorative stones**, each in **16 variants** (576 blocks): Agon, Azur, Bitt, Cray, Fort, Glaxx (see-through),
  Iszm, Jelt, Korp, Kryp, Lair, Lave, Mint, Myst, Reds, Reed, Roen, Sols, Sync, Tank, Test, Tile, Vect, Vena, Zane,
  Zech, Zest, Zeta, Zion, Zkul, Zoea, Zome, Zone, Zorg, Ztyl and Zyth.
- **Changing variants:** hold Left Ctrl and scroll with a stone in hand, or craft it with the Ofanix.
- **Aurora**, **Garden Soil** (every plant grows on it), three **Flat Lamps** (light 15 panels for any face) and the
  **Booster** pad (Speed IV and a push).
- Items: **Mini Coal** and **Mini Charcoal** (fuel for one item), the **MSG Pill**, **Diamond Zane**, **Splat Axe**,
  **Terrain Eater**, **Totem Tool** and the **Ofanix** (cobblestone and a pocket crafting table).
- Tools turn up in dungeon, mineshaft, temple and village chests, as in the original.
- Mobs can't spawn on Ztones blocks (the original's default).
- A W guide (GuideME) page for every block and item.

The recipes are the mod's own standalone set (the GregTech-pack recipes need GregTech's items).
`MAPPING.md` lists the 1.7.10 id of every block and item.

## Differences from the 1.7.10 mod

- Each variant is a block of its own (26.3 has no metadata): `Ztones:tile.agonBlock:3` is `ztones:agon_3`.
- Chisel integration and the config file are not ported (no Chisel on Sunrise; the defaults are used).
- The creative tab's icon is Tile ① (the original changes it at random every 4 seconds).
- The Totem Tool also takes the deepslate ores and nether gold ore, which 1.7.10 didn't have.

## Art: textures pending

The original Ztones textures (591 of them) and the booster sound are riciJak's, all rights reserved, so they are
**not in this repository**. The mod is complete otherwise; a release waits until the art is licensed or redrawn.

The art is one drop-in layer: `art/MANIFEST.txt` lists the 592 files at their 26.3 paths. Put a full set in
`art/<set>/` and run `ZTONES_ART=<set> python tools/make_content.py <Ztones-Unofficial checkout>` to copy it into
`assets/` (the generator refuses an incomplete set). For local tests the original art can be imported from a
Ztones-Unofficial checkout with `--import-art` (into `art/original/`, which git ignores).

The icon is this port's own, not riciJak's art.

## Credits

Sunrise port by **Joeypc6**. Ztones-Unofficial by OneEyeMaker and GT New Horizons (MIT). Original Ztones and all its
art by riciJak; for the modern, expanded version see [BetterBlockZ](https://modrinth.com/mod/betterblockz).
