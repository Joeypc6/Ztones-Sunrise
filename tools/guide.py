"""Ztones' W guide (GuideME, AE2's page form): one page per stone type, block and item, with an index of
item -> page, titles, parents, positions and icons, and the mod icon for GuideME Home."""

import json
import os
import shutil

PAGES = {}


def page(path, title, parent, position, icon, item_ids, body):
    head = ["---", "navigation:", f"  title: {title}"]
    if parent:
        head.append(f"  parent: {parent}")
    head += [f"  position: {position}", f"  icon: {icon}"]
    if item_ids:
        head.append("item_ids:")
        head += [f"- {i}" for i in item_ids]
    head.append("---")
    PAGES[path] = (title, parent, position, icon, item_ids, "\n".join(head) + "\n\n" + body.strip() + "\n")


SCENES = {}


def scene(name, blocks, zoom=4):
    SCENES[name] = {"blocks": blocks}
    return f'<GameScene zoom="{zoom}" interactive={{true}}>\n  <ImportStructure src="scenes/{name}.snbt" />\n</GameScene>\n'


# What each type is made from (ModBlocks.registerRecipes), for the pages' text.
MADE_FROM = {
    "agon": "Aurora", "azur": "Lapis Lazuli", "bitt": "any Wool", "cray": "Terracotta and Aurora (16 at a time)",
    "fort": "Ztyl ⑩ and Aurora", "glaxx": "Glass and Aurora", "iszm": "Ztyl ⑨ and Aurora", "jelt": "a Gold Ingot",
    "korp": "Obsidian", "kryp": "Soul Sand", "lair": "Netherrack", "lave": "Ice", "mint": "a Slimeball",
    "myst": "Brown Mushroom Blocks and Aurora", "reds": "Redstone Dust", "reed": "Sugar Cane", "roen": "Sandstone",
    "sols": "Blaze Powder", "sync": "an Emerald", "tank": "an Iron Ingot", "test": "a Stick",
    "tile": "Smooth Stone Slabs and Stone", "vect": "a Ghast Tear", "vena": "an Ender Pearl",
    "zane": "Ztyl ⑬ and Aurora", "zech": "Ztyl ⑤ and Aurora", "zest": "Ztyl ⑫ and Aurora",
    "zeta": "Ztyl ⑭ and Aurora", "zion": "Ztyl ⑧ and Aurora", "zkul": "Ztyl ⑪ and Aurora",
    "zoea": "Ztyl ⑮ and Aurora", "zome": "Ztyl ⑦ and Aurora", "zone": "Ztyl ④ and Aurora",
    "zorg": "Ztyl ⑥ and Aurora", "ztyl": "Tiles with a Block of Coal and a Block of Iron (32 at a time)",
    "zyth": "Ztyl ⑯ and Aurora",
}


def write(root, ns, types, en):
    PAGES.clear()
    SCENES.clear()
    page("index.md", "Ztones", None, 0, "tile_0", [], f"""
# Ztones

Ztones adds **{len(types)} kinds of decorative stone**, each in 16 patterns, plus a few handy blocks and tools.

{scene("overview", [[x, 0, z, f"{ns}:{types[(x * 6 + z) % len(types)]}_{(x + z) % 16}"] for x in range(6) for z in range(6)], 3)}
- [Decorative stones](stones/index.md): all {len(types)} kinds and their 16 variants
- [Changing variants](variants.md): scroll with Ctrl held, or craft with the Ofanix
- Blocks: [Aurora](aurora.md), [Garden Soil](clean_dirt.md), [Flat Lamps](flat_lamp.md), [Booster](booster.md)
- Items: [Mini Coal](mini_coal.md), [MSG Pill](hunger_pill.md), [Diamond Zane](diamond_zane.md),
  [Splat Axe](splat_axe.md), [Terrain Eater](terrain_eater.md), [Totem Tool](totem_tool.md), [Ofanix](ofanix.md)

Mobs can't spawn on any Ztones block.
""")
    page("stones/index.md", "Decorative stones", "index.md", 10, "agon_0", [], "# Decorative stones\n\n"
         "Almost every kind is made from **Tiles**: eight around one more ingredient make eight of that kind's first "
         "variant. The Ztyl-based kinds use eight of one Ztyl variant around an Aurora instead.\n\n"
         + "\n".join(f"- [{en[f'Ztones.{k}.name']}]({k}.md): {MADE_FROM[k]}" for k in types) + "\n")
    for i, kind in enumerate(types):
        title = en[f"Ztones.{kind}.name"]
        ids = [f"{ns}:{kind}_{n}" for n in range(16)]
        glass = " It is see-through, like glass, and breaks without a tool." if kind == "glaxx" else \
            " Mine it with a pickaxe."
        recipe = "\n".join(f'<RecipeFor id="{ns}:{kind}_0" />' for _ in range(1))
        page(f"stones/{kind}.md", title, "stones/index.md", 10 + i, f"{kind}_0", ids, f"""
# {title}

{title} is a decorative stone in 16 variants, made from {MADE_FROM[kind]}.{glass}

{scene(kind, [[n % 4, 3 - n // 4, 0, f"{ns}:{kind}_{n}"] for n in range(16)])}
<ItemGrid>
{chr(10).join(f'  <ItemIcon id="{i}" />' for i in ids)}
</ItemGrid>

{recipe}

The crafting makes the first variant; see [Changing variants](../variants.md) for the other 15.
""")
    page("variants.md", "Changing variants", "index.md", 20, "ofanix", [], """
# Changing variants

Each decorative stone comes in 16 variants. There are two ways to change one into another:

- **Scrolling:** hold a stack of a decorative stone, hold **Left Ctrl** (the "Cycle Ztone variants" key, under
  Ztones in Controls) and turn the mouse wheel. The whole stack changes to the next or previous variant.
- **Crafting with the [Ofanix](ofanix.md):** put the Ofanix and one block in a crafting grid. Where the block lies
  against the Ofanix picks the variant, and the Ofanix stays in the grid.

| Variant | Ofanix at the top left, block at | Variant | Ofanix at the bottom right, block at |
|---|---|---|---|
| ① | right of it | ⑨ | top left |
| ② | two to the right | ⑩ | top middle |
| ③ | below it | ⑪ | top right |
| ④ | below right | ⑫ | middle left |
| ⑤ | below, two right | ⑬ | middle |
| ⑥ | two below | ⑭ | middle right |
| ⑦ | two below, one right | ⑮ | two to the left |
| ⑧ | bottom right | ⑯ | left of it |
""")
    page("aurora.md", "Aurora", "index.md", 30, "aurora", [f"{ns}:aurora"], f"""
# Aurora

A soft, glowing-looking block of glass and dye. Several decorative stones need it. It sounds like snow when you walk
on it, and needs a pickaxe.

{scene("aurora", [[0, 0, 0, f"{ns}:aurora"], [1, 0, 0, f"{ns}:aurora"], [0, 1, 0, f"{ns}:aurora"]])}
<RecipeFor id="{ns}:aurora" />
""")
    page("clean_dirt.md", "Garden Soil", "index.md", 40, "clean_dirt", [f"{ns}:clean_dirt"], f"""
# Garden Soil

Clean, fertile soil: **any plant** grows on it, with no farmland or water needed (crops, sugar cane, cacti,
saplings, flowers, nether wart...). Mobs never spawn on it. Dig it with a shovel.

The [Totem Tool](totem_tool.md) turns Dirt and Grass into Garden Soil, and Garden Soil back into Dirt.

{scene("clean_dirt", [[x, 0, 0, f"{ns}:clean_dirt"] for x in range(3)] + [[0, 1, 0, "minecraft:sugar_cane"], [1, 1, 0, "minecraft:wheat"], [2, 1, 0, "minecraft:cactus"]])}
<RecipeFor id="{ns}:clean_dirt" />
""")
    page("flat_lamp.md", "Flat Lamps", "index.md", 50, "flat_lamp",
         [f"{ns}:flat_lamp", f"{ns}:flat_lamp_transparent", f"{ns}:flat_lamp_dark"], f"""
# Flat Lamps

A thin light panel giving full light (15). Place it on any side of a block: floor, wall or ceiling. You walk through
it, and it breaks at once. It drops when the block it hangs on goes.

- **Flat Lamp**: the plain panel.
- **Flat Lamp (Transparent)** and **Flat Lamp (Dark)**: see-through panels; side by side they join seamlessly.

Craft one into the next to change its look: Flat Lamp → Dark → Transparent → Flat Lamp.

{scene("lamps", [[0, 0, 0, "minecraft:stone"], [1, 0, 0, "minecraft:stone"], [2, 0, 0, "minecraft:stone"], [0, 1, 0, f"{ns}:flat_lamp[facing=up]"], [1, 1, 0, f"{ns}:flat_lamp_transparent[facing=up]"], [2, 1, 0, f"{ns}:flat_lamp_dark[facing=up]"]])}
<RecipeFor id="{ns}:flat_lamp" />
""")
    page("booster.md", "Booster", "index.md", 60, "booster", [f"{ns}:booster"], f"""
# Booster

A pad that throws you forward: run over it to get **Speed IV** for a moment and a push in the way you are going.
It sits on top of a solid block and breaks at once.

{scene("booster", [[x, 0, 0, "minecraft:stone"] for x in range(4)] + [[x, 1, 0, f"{ns}:booster"] for x in range(4)])}
<RecipeFor id="{ns}:booster" />
""")
    page("mini_coal.md", "Mini Coal", "index.md", 70, "mini_coal", [f"{ns}:mini_coal", f"{ns}:mini_charcoal"], f"""
# Mini Coal and Mini Charcoal

An eighth of a coal (or charcoal): each burns for **200 ticks**, enough to smelt one item. One coal makes eight;
eight make a coal again.

<RecipeFor id="{ns}:mini_coal" />

<RecipeFor id="{ns}:mini_charcoal" />
""")
    page("hunger_pill.md", "MSG Pill", "index.md", 80, "hunger_pill", [f"{ns}:hunger_pill"], f"""
# MSG Pill

Eat it (you always can, even full) to **lose hunger fast**: it gives a strong Hunger effect for 7 seconds. Wolves
eat it too. It can be found in jungle temples.

<RecipeFor id="{ns}:hunger_pill" />
""")
    page("diamond_zane.md", "Diamond Zane", "index.md", 90, "diamond_zane", [f"{ns}:diamond_zane"], """
# Diamond Zane

A pickaxe, shovel and axe in one, as strong as diamond: it mines anything a diamond pickaxe can, digs at speed 10
and lasts 2,500 uses. It enchants very well (32). It has no recipe: look for it in dungeon chests.
""")
    page("splat_axe.md", "Splat Axe", "index.md", 100, "splat_axe", [f"{ns}:splat_axe"], """
# Splat Axe

A very fast axe (speed 50 on wood, plants and vines) with 1,000 uses. One hit kills any **slime or magma cube**,
whatever its size. Found in mineshafts.
""")
    page("terrain_eater.md", "Terrain Eater", "index.md", 110, "terrain_eater", [f"{ns}:terrain_eater"], """
# Terrain Eater

A pickaxe, shovel, axe and shears in one, at speed 25, with 15,000 uses. **Right-click** a block to place a torch
there, for one use of the tool. Found in village smiths' chests.
""")
    page("totem_tool.md", "Totem Tool", "index.md", 120, "totem_tool", [f"{ns}:totem_tool"], f"""
# Totem Tool

Right-click an ore (not from below) to turn it into its block, for one of its 360 uses:

- Coal, Iron, Gold, Redstone, Lapis, Diamond, Emerald and Nether Quartz ore become their storage block.
- Dirt and Grass become [Garden Soil](clean_dirt.md); Garden Soil becomes Dirt.

Found in desert and jungle temples.
""")
    page("ofanix.md", "Ofanix", "index.md", 130, "ofanix", [f"{ns}:ofanix"], f"""
# Ofanix

A pocket crafting table and a never-ending cobblestone:

- **Right-click** a block face to place cobblestone there.
- **Sneak and right-click** in the air to open a crafting table.
- In a crafting grid it stays put: craft it alone for a cobblestone, or with a decorative stone to pick its variant
  ([Changing variants](variants.md)).

<RecipeFor id="{ns}:ofanix" />
""")

    guide_dir = os.path.join(root, "assets", ns, "ae2guide")
    shutil.rmtree(guide_dir, ignore_errors=True)
    os.makedirs(os.path.join(guide_dir, "scenes"))
    os.makedirs(os.path.join(guide_dir, "stones"))
    index = {"items": {}, "titles": {}, "parents": {}, "positions": {}, "icons": {}, "categories": {}, "requires": {}}
    for path, (title, parent, position, icon, item_ids, text) in PAGES.items():
        with open(os.path.join(guide_dir, path), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        index["titles"][path] = title
        index["positions"][path] = str(position)
        index["icons"][path] = f"{ns}:{icon}"
        if parent:
            index["parents"][path] = parent
        for item in item_ids:
            index["items"].setdefault(item, path)
    with open(os.path.join(guide_dir, "index.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    with open(os.path.join(guide_dir, "guide.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"title": "Ztones", "start": "index.md"}, f)
    for name, value in SCENES.items():
        with open(os.path.join(guide_dir, "scenes", f"{name}.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(value, f)
    write_zh(root, ns, types, en)
    icon = os.path.join(root, "icon.png")
    if os.path.exists(icon):
        shutil.copyfile(icon, os.path.join(root, "assets", ns, "icon.png"))


# ---- 简体中文 (the original mod's other language)

ZH_MADE = {
    "agon": "极光石", "azur": "青金石", "bitt": "任意羊毛", "cray": "陶瓦和极光石（一次 16 个）",
    "fort": "Ztyl ⑩ 和极光石", "glaxx": "玻璃和极光石", "iszm": "Ztyl ⑨ 和极光石", "jelt": "一个金锭",
    "korp": "黑曜石", "kryp": "灵魂沙", "lair": "下界岩", "lave": "冰", "mint": "一个黏液球",
    "myst": "棕色蘑菇方块和极光石", "reds": "红石粉", "reed": "甘蔗", "roen": "砂岩", "sols": "烈焰粉",
    "sync": "一颗绿宝石", "tank": "一个铁锭", "test": "一根木棍", "tile": "平滑石台阶和石头",
    "vect": "一滴恶魂之泪", "vena": "一颗末影珍珠", "zane": "Ztyl ⑬ 和极光石", "zech": "Ztyl ⑤ 和极光石",
    "zest": "Ztyl ⑫ 和极光石", "zeta": "Ztyl ⑭ 和极光石", "zion": "Ztyl ⑧ 和极光石", "zkul": "Ztyl ⑪ 和极光石",
    "zoea": "Ztyl ⑮ 和极光石", "zome": "Ztyl ⑦ 和极光石", "zone": "Ztyl ④ 和极光石", "zorg": "Ztyl ⑥ 和极光石",
    "ztyl": "瓷砖、煤炭块和铁块（一次 32 个）", "zyth": "Ztyl ⑯ 和极光石",
}

ZH_PAGES = {
    "index.md": ("Ztones", "# Ztones\n\nZtones 添加了 **36 种装饰石头**，每种有 16 种图案，另有一些实用的方块和工具。\n\n"
                 "<GameScene zoom=\"3\" interactive={true}>\n  <ImportStructure src=\"scenes/overview.snbt\" />\n</GameScene>\n\n"
                 "- [装饰石头](stones/index.md)：全部 36 种及其 16 种变种\n- [切换变种](variants.md)：按住 Ctrl 滚动鼠标滚轮，或用 Ofanix 合成\n"
                 "- 方块：[极光石](aurora.md)、[花园土](clean_dirt.md)、[平板灯](flat_lamp.md)、[加速板](booster.md)\n"
                 "- 物品：[迷你煤炭](mini_coal.md)、[味精药丸](hunger_pill.md)、[钻石Zane](diamond_zane.md)、[飞溅斧](splat_axe.md)、"
                 "[地形吞噬者](terrain_eater.md)、[图腾工具](totem_tool.md)、[Ofanix](ofanix.md)\n\n生物无法在任何 Ztones 方块上生成。\n"),
    "variants.md": ("切换变种", "# 切换变种\n\n每种装饰石头有 16 种变种，有两种切换方法：\n\n"
                    "- **滚动：**手持装饰石头，按住**左 Ctrl**（控制设置中 Ztones 下的“切换 Ztone 变种”），滚动鼠标滚轮。整组都会变为下一个或上一个变种。\n"
                    "- **用 [Ofanix](ofanix.md) 合成：**将 Ofanix 和一个方块放入合成格。方块相对 Ofanix 的位置决定变种，Ofanix 会留在合成格中。\n\n"
                    "Ofanix 在左上角时，方块在其右侧为 ①，右侧第二格为 ②，下方为 ③，右下为 ④，下方右侧第二格为 ⑤，下方第二格为 ⑥，下方第二格右侧为 ⑦，最右下为 ⑧。\n\n"
                    "Ofanix 在右下角时，方块在左上为 ⑨，上中为 ⑩，右上为 ⑪，左中为 ⑫，正中为 ⑬，右中为 ⑭，左侧第二格为 ⑮，左侧为 ⑯。\n"),
    "aurora.md": ("极光石", "# 极光石\n\n由玻璃和染料制成的柔和方块，多种装饰石头需要它。走在上面有雪的声音，需要用镐挖掘。\n\n<RecipeFor id=\"ztones:aurora\" />\n"),
    "clean_dirt.md": ("花园土", "# 花园土\n\n干净而肥沃的泥土：**任何植物**都能在上面生长，不需要耕地或水（作物、甘蔗、仙人掌、树苗、花、下界疣……）。生物不会在上面生成。用锹挖掘。\n\n"
                      "[图腾工具](totem_tool.md)可将泥土和草方块变为花园土，并将花园土变回泥土。\n\n<RecipeFor id=\"ztones:clean_dirt\" />\n"),
    "flat_lamp.md": ("平板灯", "# 平板灯\n\n发出最大亮度（15）的薄灯板，可放在方块的任意一面：地面、墙壁或天花板。可以穿过，一击即碎；所附着的方块消失时会掉落。\n\n"
                     "- **平板灯**：普通灯板。\n- **平板灯（透明）**和**平板灯（暗）**：半透明灯板，并排放置时无缝相连。\n\n"
                     "合成可切换外观：平板灯 → 暗 → 透明 → 平板灯。\n\n<RecipeFor id=\"ztones:flat_lamp\" />\n"),
    "booster.md": ("加速板", "# 加速板\n\n跑过它即可获得短暂的**速度 IV**，并沿前进方向被推一把。放在实心方块上，一击即碎。\n\n<RecipeFor id=\"ztones:booster\" />\n"),
    "mini_coal.md": ("迷你煤炭", "# 迷你煤炭和迷你木炭\n\n八分之一块煤炭（或木炭）：每个燃烧 **200 刻**，正好冶炼一个物品。一块煤炭可制成八个，八个又可合成一块煤炭。\n\n"
                     "<RecipeFor id=\"ztones:mini_coal\" />\n\n<RecipeFor id=\"ztones:mini_charcoal\" />\n"),
    "hunger_pill.md": ("味精药丸", "# 味精药丸\n\n吃下（即使饱了也能吃）会**快速消耗饥饿值**：获得 7 秒强力饥饿效果。狼也会吃。可在丛林神庙中找到。\n\n<RecipeFor id=\"ztones:hunger_pill\" />\n"),
    "diamond_zane.md": ("钻石Zane", "# 钻石Zane\n\n镐、锹和斧合一，强度同钻石：能挖钻石镐能挖的一切，挖掘速度 10，耐久 2500，附魔能力极高（32）。没有配方：在地牢箱子中寻找。\n"),
    "splat_axe.md": ("飞溅斧", "# 飞溅斧\n\n非常快的斧（木头、植物和藤蔓上速度 50），耐久 1000。一击杀死任何大小的**史莱姆或岩浆怪**。可在废弃矿井中找到。\n"),
    "terrain_eater.md": ("地形吞噬者", "# 地形吞噬者\n\n镐、锹、斧和剪刀合一，速度 25，耐久 15000。**右键**方块即可在那里放置火把，消耗一次耐久。可在村庄铁匠的箱子中找到。\n"),
    "totem_tool.md": ("图腾工具", "# 图腾工具\n\n右键矿石（不能从下方）可将其变为对应的方块，消耗 360 次耐久中的一次：\n\n"
                      "- 煤、铁、金、红石、青金石、钻石、绿宝石和下界石英矿石变为对应的储存方块。\n- 泥土和草方块变为[花园土](clean_dirt.md)；花园土变为泥土。\n\n可在沙漠神殿和丛林神庙中找到。\n"),
    "ofanix.md": ("Ofanix", "# Ofanix\n\n随身工作台和取之不尽的圆石：\n\n- **右键**方块的一面即可在那里放置圆石。\n- **潜行右键**空气打开工作台。\n"
                  "- 在合成格中它会留下：单独合成得到一块圆石，或与装饰石头一起合成以选择变种（[切换变种](variants.md)）。\n\n<RecipeFor id=\"ztones:ofanix\" />\n"),
}


def write_zh(root, ns, types, en):
    guide_dir = os.path.join(root, "assets", ns, "ae2guide")
    pages = dict(ZH_PAGES)
    pages["stones/index.md"] = ("装饰石头", "# 装饰石头\n\n几乎每种都由**瓷砖**制成：八个瓷砖围住一个额外材料，得到八个该种类的第一个变种。基于 Ztyl 的种类则用八个某一 Ztyl 变种围住一个极光石。\n\n"
                                + "\n".join(f"- [{en[f'Ztones.{k}.name']}]({k}.md)：{ZH_MADE[k]}" for k in types) + "\n")
    for kind in types:
        title = en[f"Ztones.{kind}.name"]
        extra = "它像玻璃一样透明，徒手即可破坏。" if kind == "glaxx" else "用镐挖掘。"
        ids = [f"{ns}:{kind}_{n}" for n in range(16)]
        pages[f"stones/{kind}.md"] = (title, f"""# {title}

{title} 是一种有 16 种变种的装饰石头，由{ZH_MADE[kind]}制成。{extra}

<GameScene zoom="4" interactive={{true}}>
  <ImportStructure src="scenes/{kind}.snbt" />
</GameScene>

<ItemGrid>
{chr(10).join(f'  <ItemIcon id="{i}" />' for i in ids)}
</ItemGrid>

<RecipeFor id="{ns}:{kind}_0" />

合成得到第一个变种；其余 15 种见[切换变种](../variants.md)。
""")
    titles = {}
    for path, (title, body) in pages.items():
        out = os.path.join(guide_dir, "_zh_cn", path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"---\nnavigation:\n  title: {title}\n---\n\n{body}")
        titles[path] = title
    index_path = os.path.join(guide_dir, "index.json")
    with open(index_path, encoding="utf-8") as f:
        index = json.load(f)
    index["titles_zh_cn"] = titles
    with open(index_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
