"""Builds Ztones' content (blocks, items, models, recipes, loot, tags, languages, guide) for Sunrise 26.3 from the
GTNH 1.7.10 source (github.com/GTNewHorizons/Ztones-Unofficial, MIT) checked out at deps/ztones-src.

1.7.10 keeps a stone's 16 variants as metadata of one block; 26.3 has no metadata, so each variant is a block of its
own: `Ztones:tile.agonBlock` meta 3 is `ztones:agon_3`, `Ztones:stoneTile` meta n is `ztones:tile_n` and
`Ztones:tile.glaxx` meta n is `ztones:glaxx_n` (MAPPING.md lists every id).

Usage: [ZTONES_SRC=<ztones-src>] [ZTONES_ART=<set>] python tools/make_content.py [--import-art [DIR]]   (writes assets/ and data/ next to tools/)
"""

import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("ZTONES_SRC") or os.path.join(ROOT, "..", "deps", "ztones-src")
RES = os.path.join(SRC, "src", "main", "resources", "assets", "ztones")
# The art layer: textures and sounds at their 26.3 paths (art/<set>/textures/block/aurora.png ...). `original` is
# riciJak's art, imported from the source by --import-art, for local tests only (all rights reserved); a permitted or
# redrawn set is a folder beside it with the same files (art/MANIFEST.txt), chosen with ZTONES_ART=<set>.
ART_SET = os.environ.get("ZTONES_ART", "redraw")
ART = os.path.join(ROOT, "art", ART_SET)
NS = "ztones"

# ZtoneType, in its order (the creative tab's).
TYPES = [
    "agon", "azur", "bitt", "cray", "fort", "glaxx", "iszm", "jelt", "korp", "kryp", "lair", "lave", "mint", "myst",
    "reds", "reed", "roen", "sols", "sync", "tank", "test", "tile", "vect", "vena", "zane", "zech", "zest", "zeta",
    "zion", "zkul", "zoea", "zome", "zone", "zorg", "ztyl", "zyth",
]
VARIANTS = 16
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯"

# 1.7.10's setResistance(r) is an explosion resistance of r * 3 / 5 in 26.3's units (stone: 10 -> 6).
def resistance(r):
    return round(r * 0.6, 4)


files = {}


PROPERTY_KEYS = ("occludes", "skip_rendering", "spawn_rule", "ignited_by_lava")


def put(path, value):
    # A block declaration's behaviour keys live in its `properties` (sunrise-mod-package's BlockProperties).
    if isinstance(value, dict) and "/sunrise/block/" in path:
        props = value.setdefault("properties", {})
        for k in PROPERTY_KEYS:
            if k in value:
                props[k] = value.pop(k)
    files[path] = value if isinstance(value, (bytes, str)) else json.dumps(value, indent=2, ensure_ascii=False)


def loot_self(block):
    put(f"data/{NS}/loot_table/blocks/{block}.json", {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{block}"}],
                   "condition": {"type": "minecraft:survives_explosion"}}],
        "random_sequence": f"{NS}:blocks/{block}",
    })


def simple_state(block, model=None):
    put(f"assets/{NS}/blockstates/{block}.json", {"variants": {"": {"model": model or f"{NS}:block/{block}"}}})


def item_def(item, model):
    put(f"assets/{NS}/items/{item}.json", {"model": {"type": "minecraft:model", "model": model}})


def ztone_id(kind, n):
    return f"{kind}_{n}"


# ---- Blocks

lang = {"itemGroup.ztones": "Ztones"}
lang_zh = {"itemGroup.ztones": "Z石头"}
tab = []
pickaxe = []
glaxx_blocks = []


def read_lang(name):
    out = {}
    with open(os.path.join(RES, "lang", name), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                out[k] = v
    return out


en = read_lang("en_US.lang")
zh = read_lang("zh_CN.lang")


def name(key_en, ours, zh_key=None):
    lang[ours] = en[key_en]
    lang_zh[ours] = zh.get(zh_key or key_en, en[key_en])


# AuroraBlock: Material.rock, hardness 1.5, resistance 12, snow steps.
put(f"data/{NS}/sunrise/block/aurora.json", {
    "template": "minecraft:stone",
    "properties": {"hardness": 1.5, "explosion_resistance": resistance(12), "sounds": "minecraft:snow_block",
                   "requires_tool": True},
    "spawn_rule": "never",
})
put(f"assets/{NS}/models/block/aurora.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/aurora"}})
simple_state("aurora")
item_def("aurora", f"{NS}:block/aurora")
loot_self("aurora")
name("Ztones.aurora.name", f"block.{NS}.aurora")
pickaxe.append(f"{NS}:aurora")
tab.append("aurora")

# CleanDirtBlock (Garden Soil): Material.grass, shovel, hardness 0.5, resistance 15, grass steps; every plant grows on
# it (canSustainPlant, in code) and it is fertile.
put(f"data/{NS}/sunrise/block/clean_dirt.json", {
    "template": "minecraft:dirt",
    "properties": {"hardness": 0.5, "explosion_resistance": resistance(15), "sounds": "minecraft:grass_block"},
    "spawn_rule": "never",
})
put(f"assets/{NS}/models/block/clean_dirt.json", {
    "parent": "minecraft:block/cube_bottom_top",
    "textures": {"top": f"{NS}:block/clean_dirt_top", "side": f"{NS}:block/clean_dirt", "bottom": f"{NS}:block/clean_dirt"},
})
simple_state("clean_dirt")
item_def("clean_dirt", f"{NS}:block/clean_dirt")
loot_self("clean_dirt")
name("Ztones.cleanDirt.name", f"block.{NS}.clean_dirt")
tab.append("clean_dirt")

# FlatLampBlock: a 1-pixel panel on any face, no collision, light 15, instant to break. The amethyst cluster's class
# gives the six facings and the "on the face it was placed on, broken when that face goes" rules.
FACING_SHAPE = {
    "up": [[0, 0, 0, 1, 0.0625, 1]],
    "down": [[0, 0.9375, 0, 1, 1, 1]],
    "north": [[0, 0, 0.9375, 1, 1, 1]],
    "south": [[0, 0, 0, 1, 1, 0.0625]],
    "east": [[0, 0, 0, 0.0625, 1, 1]],
    "west": [[0.9375, 0, 0, 1, 1, 1]],
}
FACING_TURN = {"up": {}, "down": {"x": 180}, "north": {"x": 90}, "south": {"x": 90, "y": 180},
               "east": {"x": 90, "y": 90}, "west": {"x": 90, "y": 270}}
LAMPS = [("flat_lamp", "lampf", "Ztones.flatLamp.name", False),
         ("flat_lamp_transparent", "lampt", "Ztones.flatTransparentLamp.name", True),
         ("flat_lamp_dark", "lampb", "Ztones.flatDarkenedLamp.name", True)]


def panel_models(block, texture, render):
    put(f"assets/{NS}/models/block/{block}.json", {
        "parent": "minecraft:block/block",
        "render_type": render,
        "ambientocclusion": False,
        "textures": {"particle": texture, "all": texture},
        "elements": [{"from": [0, 0, 0], "to": [16, 1, 16], "faces": {
            "down": {"uv": [0, 0, 16, 16], "texture": "#all", "cullface": "down"},
            "up": {"uv": [0, 0, 16, 16], "texture": "#all"},
            "north": {"uv": [0, 15, 16, 16], "texture": "#all"},
            "south": {"uv": [0, 15, 16, 16], "texture": "#all"},
            "west": {"uv": [0, 15, 16, 16], "texture": "#all"},
            "east": {"uv": [0, 15, 16, 16], "texture": "#all"}}}],
    })
    # setBlockBoundsForItemRender: a 2-pixel plate across the middle.
    put(f"assets/{NS}/models/block/{block}_inventory.json", {
        "parent": "minecraft:block/block",
        "render_type": render,
        "textures": {"particle": texture, "all": texture},
        "elements": [{"from": [0, 7, 0], "to": [16, 9, 16], "faces": {
            f: {"uv": [0, 0, 16, 16] if f in ("up", "down") else [0, 7, 16, 9], "texture": "#all"}
            for f in ("down", "up", "north", "south", "west", "east")}}],
    })
    item_def(block, f"{NS}:block/{block}_inventory")


for block, tex, key, transparent in LAMPS:
    decl = {
        "template": "minecraft:amethyst_cluster",
        "properties": {"hardness": 0.0, "explosion_resistance": resistance(12), "sounds": "minecraft:stone",
                       "light": 15, "requires_tool": False},
        "shapes": {"properties": ["facing"], "values": FACING_SHAPE},
        "collision_shapes": {"default": []},
        "occludes": False,
        "default_state": {"facing": "up"},
    }
    if transparent:
        # shouldSideBeRendered: no face between two of the same transparent lamp.
        decl["skip_rendering"] = [{"neighbor": "self"}]
    put(f"data/{NS}/sunrise/block/{block}.json", decl)
    panel_models(block, f"{NS}:block/{block}", "minecraft:translucent" if transparent else "minecraft:cutout")
    variants = {}
    for facing, turn in FACING_TURN.items():
        for water in ("false", "true"):
            variants[f"facing={facing},waterlogged={water}"] = {"model": f"{NS}:block/{block}", **turn}
    put(f"assets/{NS}/blockstates/{block}.json", {"variants": variants})
    loot_self(block)
    name(key, f"block.{NS}.{block}")
    tab.append(block)

# BoosterBlock: a 1-pixel pad on a solid top face, no collision, instant to break; a player crossing it is sped up
# (code). The carpet's class gives "on a block, broken when it goes".
put(f"data/{NS}/sunrise/block/booster.json", {
    "template": "minecraft:white_carpet",
    "properties": {"hardness": 0.0, "explosion_resistance": resistance(12), "sounds": "minecraft:stone",
                   "ignited_by_lava": False},
    "collision_shapes": {"default": []},
    "spawn_rule": "never",
})
panel_models("booster", f"{NS}:block/booster", "minecraft:cutout")
simple_state("booster")
loot_self("booster")
name("Ztones.booster.name", f"block.{NS}.booster")
tab.append("booster")

# ZtoneGenericBlock: Material.rock (pickaxe, needs a tool to drop), hardness 1.5, resistance 30; Glaxx is
# Material.glass, resistance 15, glass steps, drawn see-through with no face between two of the same variant.
for kind in TYPES:
    glass = kind == "glaxx"
    for n in range(VARIANTS):
        block = ztone_id(kind, n)
        if glass:
            decl = {
                "template": "minecraft:white_stained_glass",
                "properties": {"hardness": 1.5, "explosion_resistance": resistance(15), "sounds": "minecraft:glass"},
                "skip_rendering": [{"neighbor": "self"}],
                "spawn_rule": "never",
            }
            glaxx_blocks.append(f"{NS}:{block}")
        else:
            decl = {
                "template": "minecraft:stone",
                "properties": {"hardness": 1.5, "explosion_resistance": resistance(30), "sounds": "minecraft:stone",
                               "requires_tool": True},
                "spawn_rule": "never",
            }
            pickaxe.append(f"{NS}:{block}")
        put(f"data/{NS}/sunrise/block/{block}.json", decl)
        model = {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{kind}/{block}"}}
        if glass:
            model["render_type"] = "minecraft:translucent"
        put(f"assets/{NS}/models/block/{block}.json", model)
        simple_state(block)
        item_def(block, f"{NS}:block/{block}")
        loot_self(block)
        lang[f"block.{NS}.{block}"] = en[f"Ztones.{kind}.{n}.name"]
        lang_zh[f"block.{NS}.{block}"] = zh.get(f"Ztones.{kind}.{n}.name", en[f"Ztones.{kind}.{n}.name"])
        tab.append(block)
    put(f"data/{NS}/tags/item/{kind}.json", {"values": [f"{NS}:{ztone_id(kind, n)}" for n in range(VARIANTS)]})
    put(f"data/{NS}/tags/block/{kind}.json", {"values": [f"{NS}:{ztone_id(kind, n)}" for n in range(VARIANTS)]})
    lang[f"{NS}.type.{kind}"] = en[f"Ztones.{kind}.name"]
    lang_zh[f"{NS}.type.{kind}"] = zh.get(f"Ztones.{kind}.name", en[f"Ztones.{kind}.name"])

put(f"data/{NS}/tags/item/ztones.json", {"values": [f"#{NS}:{k}" for k in TYPES]})
put(f"data/{NS}/tags/block/ztones.json", {"values": [f"#{NS}:{k}" for k in TYPES]})
put("data/minecraft/tags/block/mineable/pickaxe.json", {"replace": False, "values": pickaxe})
put("data/minecraft/tags/block/mineable/shovel.json", {"replace": False, "values": [f"{NS}:clean_dirt"]})
# Saplings, flowers and the like take it as ground (the code part lets every plant grow on it).
put("data/minecraft/tags/block/dirt.json", {"replace": False, "values": [f"{NS}:clean_dirt"]})
put("data/minecraft/tags/block/impermeable.json", {"replace": False, "values": glaxx_blocks})

# ---- Items

ITEMS = []


def item(iid, decl, texture, key, zh_key=None):
    put(f"data/{NS}/sunrise/item/{iid}.json", decl)
    put(f"assets/{NS}/models/item/{iid}.json", {"parent": "minecraft:item/handheld" if decl.get("_tool") else "minecraft:item/generated",
                                                 "textures": {"layer0": f"{NS}:item/{texture}"}})
    decl.pop("_tool", None)
    put(f"data/{NS}/sunrise/item/{iid}.json", decl)
    item_def(iid, f"{NS}:item/{iid}")
    name(key, f"item.{NS}.{iid}", zh_key)
    ITEMS.append(iid)


def modifiers(damage, speed):
    # ItemTool.getAttributeModifiers: the tool's damageVsEntity on top of the player's 1.
    return [
        {"type": "minecraft:attack_damage", "amount": damage, "id": "minecraft:base_attack_damage",
         "operation": "add_value", "slot": "mainhand"},
        {"type": "minecraft:attack_speed", "amount": speed, "id": "minecraft:base_attack_speed",
         "operation": "add_value", "slot": "mainhand"},
    ]


MINI_FUEL = {"burn_time": f"{NS}:cooking/time_mini", "speed_multiplier": "minecraft:cooking/speed_default"}
put(f"data/{NS}/context_int_provider/cooking/time_mini.json", {
    "type": "minecraft:div", "left": 200,
    "right": {"type": "minecraft:conditional", "condition": "minecraft:block/fast_cooking",
              "on_false": "minecraft:cooking/normal_burn_time_reduction_factor",
              "on_true": "minecraft:cooking/fast_burn_time_reduction_factor"},
})
item("mini_coal", {"template": "minecraft:coal", "components": {"minecraft:cooking_fuel": MINI_FUEL}},
     "mini_coal", "Ztones.miniCoal.name")
item("mini_charcoal", {"template": "minecraft:charcoal", "components": {"minecraft:cooking_fuel": MINI_FUEL}},
     "mini_charcoal", "Ztones.miniCharcoal.name")
# HungerPillItem: ItemFood(0, 0, wolf meat), always edible, eaten in 16 ticks, Hunger 41 for 7 s.
item("hunger_pill", {"template": "minecraft:rotten_flesh", "components": {
    "minecraft:food": {"nutrition": 0, "saturation": 0.0, "can_always_eat": True},
    "minecraft:consumable": {"consume_seconds": 0.8, "on_consume_effects": [
        {"type": "minecraft:apply_effects", "effects": [{"id": "minecraft:hunger", "duration": 140, "amplifier": 40,
                                                         "show_icon": True}], "probability": 1.0}]},
}}, "hunger", "Ztones.hungerPill.name")
# DiamondZaneItem: harvest level 3, 2500 uses, efficiency 10, damage 2 (5 against entities), enchantability 32;
# a pickaxe, shovel and axe at once.
ZANE_RULES = [{"blocks": "#minecraft:incorrect_for_diamond_tool", "correct_for_drops": False}] + [
    {"blocks": f"#minecraft:mineable/{t}", "speed": 10.0, "correct_for_drops": True} for t in ("pickaxe", "shovel", "axe")]
item("diamond_zane", {"_tool": True, "template": "minecraft:diamond_pickaxe", "components": {
    "minecraft:max_damage": 2500, "minecraft:enchantable": {"value": 32},
    "minecraft:tool": {"rules": ZANE_RULES, "damage_per_block": 1},
    "minecraft:attribute_modifiers": modifiers(5.0, -2.8),
    "!minecraft:repairable": {},
}}, "diamond_zane", "Ztones.diamondZane.name")
# SplatAxeItem: harvest level 3, 1000 uses, efficiency 50 on wood, plants and vines, damage 1 (3 against entities);
# a hit kills a slime outright (code).
item("splat_axe", {"_tool": True, "template": "minecraft:diamond_pickaxe", "components": {
    "minecraft:max_damage": 1000, "minecraft:enchantable": {"value": 32},
    "minecraft:tool": {"rules": [
        {"blocks": "#minecraft:incorrect_for_diamond_tool", "correct_for_drops": False},
        {"blocks": "#minecraft:mineable/axe", "speed": 50.0, "correct_for_drops": True},
        {"blocks": ["minecraft:vine", "minecraft:cocoa", "minecraft:glow_lichen"], "speed": 50.0},
    ], "damage_per_block": 1},
    "minecraft:attribute_modifiers": modifiers(3.0, -3.0),
    "!minecraft:repairable": {},
}}, "splat_axe", "Ztones.splatAxe.name")
# TerrainEaterItem: harvest level 3, 15000 uses, efficiency 25, damage 2 (4 against entities); pickaxe, shovel, axe and
# shears; places a torch (code).
EATER_RULES = [{"blocks": "#minecraft:incorrect_for_diamond_tool", "correct_for_drops": False}] + [
    {"blocks": f"#minecraft:mineable/{t}", "speed": 25.0, "correct_for_drops": True} for t in ("pickaxe", "shovel", "axe")] + [
    {"blocks": "minecraft:cobweb", "speed": 25.0, "correct_for_drops": True},
    {"blocks": "#minecraft:leaves", "speed": 25.0, "correct_for_drops": True},
    {"blocks": "#minecraft:wool", "speed": 25.0},
    {"blocks": ["minecraft:vine", "minecraft:glow_lichen"], "speed": 25.0, "correct_for_drops": True},
]
item("terrain_eater", {"_tool": True, "template": "minecraft:diamond_pickaxe", "components": {
    "minecraft:max_damage": 15000, "minecraft:enchantable": {"value": 32},
    "minecraft:tool": {"rules": EATER_RULES, "damage_per_block": 1},
    "minecraft:attribute_modifiers": modifiers(4.0, -2.8),
    "!minecraft:repairable": {},
}}, "terrain_eater", "Ztones.terrainEater.name")
# TotemToolItem: 360 uses, turns ore into its block and dirt into garden soil (code).
item("totem_tool", {"_tool": True, "template": "minecraft:diamond", "max_stack_size": 1, "components": {
    "minecraft:max_damage": 360, "minecraft:damage": 0,
}}, "totem_tool", "Ztones.totemTool.name")
# OfanixItem: one to a stack, stays in the crafting grid (setContainerItem(this)); places cobblestone, opens a
# crafting table while sneaking (code).
item("ofanix", {"template": "minecraft:diamond", "crafting_remainder": f"{NS}:ofanix", "max_stack_size": 1}, "ofanix", "Ztones.ofanix.name")

for tag in ("mining", "mining_loot", "durability"):
    put(f"data/minecraft/tags/item/enchantable/{tag}.json",
        {"replace": False, "values": [f"{NS}:diamond_zane", f"{NS}:splat_axe", f"{NS}:terrain_eater"]})
put("data/minecraft/tags/item/wolf_food.json", {"replace": False, "values": [f"{NS}:hunger_pill"]})
for tag, items in {"pickaxes": ["diamond_zane", "terrain_eater"], "shovels": ["diamond_zane", "terrain_eater"],
                   "axes": ["diamond_zane", "splat_axe", "terrain_eater"]}.items():
    put(f"data/minecraft/tags/item/{tag}.json", {"replace": False, "values": [f"{NS}:{i}" for i in items]})
# OreDictionary ingotSteel: no steel in vanilla; another mod's steel joins the tag.
put("data/c/tags/item/ingots/steel.json", {"replace": False, "values": []})

# Tooltips and other text.
for key_en, ours in [
    ("Ztones.enabledVariantCycling.tooltip", f"tooltip.{NS}.variant_cycling"),
    ("Ztones.disabledCreatureSpawn.tooltip", f"tooltip.{NS}.no_spawn"),
    ("Ztones.hungerPill.tooltip", f"tooltip.{NS}.hunger_pill"),
    ("Ztones.terrainEater.tooltip", f"tooltip.{NS}.terrain_eater"),
    ("Ztones.ofanix.show.tooltip", f"tooltip.{NS}.ofanix.show"),
    ("Ztones.ofanix.tooltip", f"tooltip.{NS}.ofanix"),
    ("Ztones.ofanix.sneak.tooltip", f"tooltip.{NS}.ofanix.sneak"),
    ("Ztones.keybindings", f"key.categories.{NS}"),
    ("Ztones.keybinding.cycle", f"key.{NS}.cycle"),
]:
    name(key_en, ours)
lang[f"container.{NS}.crafting"] = "Crafting"
lang_zh[f"container.{NS}.crafting"] = "合成"

# ---- Recipes (the original's, without GregTech: the mod's own set when dreamcraft isn't loaded)

def shaped(rid, pattern, key, result, count=1, category="building"):
    put(f"data/{NS}/recipe/{rid}.json", {"type": "minecraft:crafting_shaped", "category": category,
                                         "pattern": pattern, "key": key, "result": {"id": result, "count": count}})


def shapeless(rid, ingredients, result, count=1, category="misc"):
    put(f"data/{NS}/recipe/{rid}.json", {"type": "minecraft:crafting_shapeless", "category": category,
                                         "ingredients": ingredients, "result": {"id": result, "count": count}})


DYES = [f"minecraft:{c}_dye" for c in ("white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray",
                                        "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black")]
shaped("aurora", ["gg ", "gdg", " gg"], {"g": "minecraft:glass", "d": DYES}, f"{NS}:aurora", 8)
shaped("tile", ["ss ", "sSs", " ss"], {"s": "minecraft:smooth_stone_slab", "S": "minecraft:stone"}, f"{NS}:tile_0", 8)
shaped("clean_dirt", ["ddd", "dws", "sss"], {"d": ["minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol"],
                                             "s": ["minecraft:sand", "minecraft:red_sand"], "w": "minecraft:wheat_seeds"},
       f"{NS}:clean_dirt", 8)
shaped("booster", ["rr"], {"r": "minecraft:redstone_block"}, f"{NS}:booster", 9, "redstone")
shaped("flat_lamp", ["igi", "gGg", "igi"], {"i": "minecraft:iron_ingot", "g": "minecraft:glass",
                                            "G": "minecraft:glowstone_dust"}, f"{NS}:flat_lamp", 16)
shapeless("flat_lamp_from_transparent", [f"{NS}:flat_lamp_transparent"], f"{NS}:flat_lamp", category="building")
shapeless("flat_lamp_transparent_from_dark", [f"{NS}:flat_lamp_dark"], f"{NS}:flat_lamp_transparent", category="building")
shapeless("flat_lamp_dark_from_flat", [f"{NS}:flat_lamp"], f"{NS}:flat_lamp_dark", category="building")
shaped("packed_ice", ["ii", "ii"], {"i": "minecraft:ice"}, "minecraft:packed_ice", 4)
shapeless("ice_from_packed_ice", ["minecraft:packed_ice"], "minecraft:ice", category="building")
for wood in ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak"):
    shapeless(f"{wood}_planks_from_slabs", [f"minecraft:{wood}_slab"] * 2, f"minecraft:{wood}_planks", category="building")
shapeless("mini_coal", ["minecraft:coal"], f"{NS}:mini_coal", 8)
shaped("coal_from_mini_coal", ["ccc", "c c", "ccc"], {"c": f"{NS}:mini_coal"}, "minecraft:coal", 1, "misc")
shapeless("mini_charcoal", ["minecraft:charcoal"], f"{NS}:mini_charcoal", 8)
shaped("charcoal_from_mini_charcoal", ["ccc", "c c", "ccc"], {"c": f"{NS}:mini_charcoal"}, "minecraft:charcoal", 1, "misc")
shapeless("hunger_pill", ["minecraft:slime_ball", "minecraft:rotten_flesh", "minecraft:sugar"], f"{NS}:hunger_pill")
shaped("ofanix", ["eil", "ici", "wid"], {"i": "minecraft:iron_ingot", "c": "minecraft:crafting_table",
                                         "w": "minecraft:water_bucket", "l": "minecraft:lava_bucket",
                                         "d": "minecraft:diamond", "e": "minecraft:ender_pearl"}, f"{NS}:ofanix", 1, "equipment")
shapeless("cobblestone_from_ofanix", [f"{NS}:ofanix"], "minecraft:cobblestone", category="building")

TILE = f"#{NS}:tile"


def ring(kind, middle, around=TILE, count=8, rid=None):
    key = "t" if around == TILE else "z"
    shaped(rid or kind, [key * 3, f"{key}m{key}", key * 3], {key: around, "m": middle}, f"{NS}:{kind}_0", count)


ring("agon", f"{NS}:aurora")
ring("azur", "minecraft:lapis_lazuli")
ring("bitt", "#minecraft:wool")
ring("cray", f"{NS}:aurora", "minecraft:terracotta", 16)
ring("glaxx", f"{NS}:aurora", "minecraft:glass")
ring("jelt", "minecraft:gold_ingot")
ring("korp", "minecraft:obsidian")
ring("kryp", "minecraft:soul_sand")
ring("lair", "minecraft:netherrack")
ring("lave", "minecraft:ice")
ring("mint", "minecraft:slime_ball")
ring("myst", f"{NS}:aurora", "minecraft:brown_mushroom_block")
ring("reds", "minecraft:redstone")
ring("reed", "minecraft:sugar_cane")
ring("roen", ["minecraft:sandstone", "minecraft:chiseled_sandstone", "minecraft:cut_sandstone"])
ring("sols", "minecraft:blaze_powder")
ring("sync", "minecraft:emerald")
ring("tank", "minecraft:iron_ingot")
ring("test", "minecraft:stick")
ring("vect", "minecraft:ghast_tear")
ring("vena", "minecraft:ender_pearl")
# The aurora-ringed types: eight of one Ztyl variant (the stained hardened clay's metadata) around an aurora.
for kind, meta in [("fort", 9), ("iszm", 8), ("zane", 12), ("zech", 4), ("zest", 11), ("zeta", 13), ("zion", 7),
                   ("zkul", 10), ("zoea", 14), ("zome", 6), ("zone", 3), ("zorg", 5), ("zyth", 15)]:
    ring(kind, f"{NS}:aurora", f"{NS}:ztyl_{meta}")
shaped("ztyl", ["ttt", "cti", "ttt"], {"t": TILE, "c": "minecraft:coal_block", "i": "minecraft:iron_block"}, f"{NS}:ztyl_0", 32)
ring("ztyl", "#c:ingots/steel", rid="ztyl_from_steel")

# Ofanix variant crafting (registerOfanixRecipes): the Ofanix and one block of a type; where the block lies against
# the Ofanix picks the variant. 26.3's shaped recipes also match mirrored, which would make variant 0 ("ox") and 15
# ("xo") one recipe, so the 576 shapes are one recipe kind of the mod's own (`craft.rs`, never mirrored).
put(f"data/{NS}/recipe/ofanix_variants.json", {"type": f"{NS}:ofanix_variant", "category": "building"})

# ---- Chest loot (ChestLootGenerator): each item's own pool, its 1.7.10 chance per chest kept.
CHESTS = {
    # ChestGenHooks list -> 26.3 table, with each item's (min, max, chance per chest).
    "village_blacksmith": ("minecraft:chests/village/village_weaponsmith",
                           [("mini_coal", 2, 2, 0.11), ("mini_charcoal", 2, 2, 0.11), ("terrain_eater", 1, 1, 0.057)]),
    "jungle_temple": ("minecraft:chests/jungle_temple", [("hunger_pill", 1, 2, 0.06), ("totem_tool", 1, 1, 0.06)]),
    "desert_pyramid": ("minecraft:chests/desert_pyramid", [("totem_tool", 1, 1, 0.027), ("ofanix", 1, 1, 0.027)]),
    "simple_dungeon": ("minecraft:chests/simple_dungeon", [("diamond_zane", 1, 1, 0.077)]),
    "abandoned_mineshaft": ("minecraft:chests/abandoned_mineshaft", [("splat_axe", 1, 1, 0.066)]),
}
for name_, (table, entries) in CHESTS.items():
    pools = []
    for iid, lo, hi, chance in entries:
        entry = {"type": "minecraft:item", "name": f"{NS}:{iid}", "weight": round(chance * 1000)}
        if hi > 1:
            entry["modifier"] = {"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}
        elif lo > 1:
            entry["modifier"] = {"type": "minecraft:set_count", "count": lo}
        pools.append({"rolls": 1, "entries": [entry, {"type": "minecraft:empty", "weight": 1000 - round(chance * 1000)}]})
    put(f"data/{NS}/loot_table/chests/{name_}.json", {"type": "minecraft:chest", "pools": pools})
    put(f"data/{NS}/loot_modifiers/{name_}.json", {
        "type": "neoforge:add_table", "table": f"{NS}:chests/{name_}",
        "condition": {"type": "neoforge:loot_table_id", "loot_table_id": table},
    })
# A second village chest kind of 1.7.10's blacksmith.
put(f"data/{NS}/loot_modifiers/village_toolsmith.json", {
    "type": "neoforge:add_table", "table": f"{NS}:chests/village_blacksmith",
    "condition": {"type": "neoforge:loot_table_id", "loot_table_id": "minecraft:chests/village/village_toolsmith"},
})

# The Ofanix's crafting table (ContainerOfanix): the result in slot 0, the grid in 1..9, all the menu's own.
put(f"data/{NS}/sunrise/menu/crafting.json", {"slots": 10, "owned_slots": [64] * 10, "results": [0]})

# ---- Creative tab, languages, sounds, textures

put(f"data/{NS}/sunrise/creative_tab/main.json", {"title": "itemGroup.ztones", "icon": f"{NS}:tile_0",
                                                   "items": [f"{NS}:{b}" for b in tab] + [f"{NS}:{i}" for i in ITEMS]})
lang[f"subtitles.{NS}.booster"] = "Booster whooshes"
lang_zh[f"subtitles.{NS}.booster"] = "加速板：呼啸"
# GuideME reads the language from `guideme.lang_code` (vanilla's `language.code` is "zho-Hans_CN"): without it the
# _zh_cn guide pages never show.
lang_zh["guideme.lang_code"] = "zh_cn"
put(f"assets/{NS}/lang/en_us.json", dict(sorted(lang.items())))
put(f"assets/{NS}/lang/zh_cn.json", dict(sorted(lang_zh.items())))
# The original booster.ogg is riciJak's (all rights reserved): the event plays vanilla's breeze jump whoosh instead.
put(f"assets/{NS}/sounds.json", {"booster": {"category": "player", "subtitle": f"subtitles.{NS}.booster",
                                             "sounds": [{"name": "minecraft:entity.breeze.jump", "type": "event"}]}})

copies = {
    "textures/blocks/aurora.png": "textures/block/aurora.png",
    "textures/blocks/booster.png": "textures/block/booster.png",
    "textures/blocks/cleanDirt.png": "textures/block/clean_dirt.png",
    "textures/blocks/cleanDirt1.png": "textures/block/clean_dirt_top.png",
    "textures/blocks/lampf.png": "textures/block/flat_lamp.png",
    "textures/blocks/lampt.png": "textures/block/flat_lamp_transparent.png",
    "textures/blocks/lampb.png": "textures/block/flat_lamp_dark.png",
    "textures/items/diamond_zane.png": "textures/item/diamond_zane.png",
    "textures/items/hunger.png": "textures/item/hunger.png",
    "textures/items/mini_charcoal.png": "textures/item/mini_charcoal.png",
    "textures/items/mini_coal.png": "textures/item/mini_coal.png",
    "textures/items/ofanix.png": "textures/item/ofanix.png",
    "textures/items/splat_axe.png": "textures/item/splat_axe.png",
    "textures/items/terrain_eater.png": "textures/item/terrain_eater.png",
    "textures/items/totem_tool.png": "textures/item/totem_tool.png",
}
for kind in TYPES:
    for n in range(VARIANTS):
        copies[f"textures/blocks/sets/{kind}/{kind}_ ({n}).png"] = f"textures/block/{kind}/{kind}_{n}.png"

# The variant cycling's and the Ofanix recipes' ids, for the code.
put("src/generated.rs", "// Generated by tools/make_content.py: do not edit.\n"
    f"pub(crate) const TYPES: [&str; {len(TYPES)}] = [{', '.join(json.dumps(t) for t in TYPES)}];\n"
    f"pub(crate) const VARIANTS: usize = {VARIANTS};\n")


def main():
    for d in ("assets", "data"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    for path, value in files.items():
        out = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w" if isinstance(value, str) else "wb", **({"encoding": "utf-8", "newline": "\n"} if isinstance(value, str) else {})) as f:
            f.write(value)
    if "--import-art" in sys.argv:
        # --import-art [DIR]: a folder laid out as the 1.7.10 assets (textures/blocks/..., textures/items/...), into
        # art/<ZTONES_ART>/; without DIR, the original from the source checkout (art/original, local tests only).
        at = sys.argv.index("--import-art")
        given = sys.argv[at + 1] if len(sys.argv) > at + 1 and not sys.argv[at + 1].startswith("--") else None
        base = given or RES
        for src, dst in copies.items():
            out = os.path.join(ART, dst)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copyfile(os.path.join(base, src), out)
    with open(os.path.join(ROOT, "art", "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Every art file the mod needs, at its path in an art set (16x16 PNGs).\n")
        f.write("\n".join(sorted(copies.values())) + "\n")
    missing = [d for d in copies.values() if not os.path.exists(os.path.join(ART, d))]
    if missing:
        sys.exit(f"art set {ART} lacks {len(missing)} files, first {missing[0]} (run with --import-art for the original)")
    for dst in copies.values():
        out = os.path.join(ROOT, "assets", NS, dst)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copyfile(os.path.join(ART, dst), out)
    # The guide and the icon (tools/guide.py) after the content.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import guide
    guide.write(ROOT, NS, TYPES, en)
    print(len(files), "files,", len(copies), "copied")


if __name__ == "__main__":
    main()
