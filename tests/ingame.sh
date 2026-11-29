#!/bin/bash
# In-game test of Ztones on Sunrise main cffe922e60, through a running game's control socket (sunrise-ctl), with
# ztones among the game's mods. Offscreen and muted (the profile's options.txt), 10 minutes at most.
# Usage: SUNRISE_CONTROL=<the game's control file> CTL=<sunrise-ctl> bash tests/ingame.sh [phase]
#   phase: all (default), or reload (only the after-restart checks of a world the first run left).
export MSYS_NO_PATHCONV=1
[ -n "$SUNRISE_CONTROL" ] || { echo "set SUNRISE_CONTROL to the game's control file" >&2; exit 2; }
export SUNRISE_CONTROL
CTL=${CTL:-sunrise-ctl}
c() { "$CTL" "$@"; }
SHOTS=${SHOTS:-target/ingame-shots}; mkdir -p "$SHOTS"
X=${X:-300}; Y=${Y:-100}; Z=${Z:-300}
pass=0; fail=0
check() { if echo "$2" | grep -q -- "$3"; then pass=$((pass+1)); echo "PASS $1"; else fail=$((fail+1)); echo "FAIL $1: $(echo "$2" | head -c 400)"; fi; }
nocheck() { if echo "$2" | grep -q -- "$3"; then fail=$((fail+1)); echo "FAIL $1: $(echo "$2" | head -c 400)"; else pass=$((pass+1)); echo "PASS $1"; fi; }
shot() { c screenshot "$(cygpath -w "$SHOTS")\\$1.png" >/dev/null; echo "  shot $1"; }
cmd() { c command "$*" >/dev/null; }
hold_item() { cmd "item replace entity @p weapon.mainhand with $1"; c wait 4 >/dev/null; }
held() { c inventory | python -c "import sys,json; print(json.dumps(json.load(sys.stdin).get('held')))"; }
# Let the chat fade before a screenshot (10 s).
quiet() { c wait 220 >/dev/null; }
TYPES="agon azur bitt cray fort glaxx iszm jelt korp kryp lair lave mint myst reds reed roen sols sync tank test tile vect vena zane zech zest zeta zion zkul zoea zome zone zorg ztyl zyth"

c wait-ready >/dev/null
for k in "time set day" "gamerule advance_time false" "gamerule advance_weather false" "weather clear" "difficulty peaceful" "gamemode creative" "effect give @s minecraft:instant_health 1 10"; do cmd "$k"; done
cmd "forceload add $((X-24)) $((Z-24)) $((X+40)) $((Z+24))"

if [ "${1:-all}" = reload ]; then
  echo "== after restart: the blocks and the held items are as saved"
  check "wall stone kept" "$(c block $X $((Y+1)) $((Z-6)))" "ztones:agon_0"
  check "last variant kept" "$(c block $((X+35)) $((Y+16)) $((Z-6)))" "ztones:zyth_15"
  check "lamp facing kept" "$(c block $((X+2)) $((Y+2)) $((Z+3)))" "facing=north"
  check "booster kept" "$(c block $((X+6)) $((Y+1)) $Z)" "ztones:booster"
  check "garden soil kept" "$(c block $((X+10)) $Y $Z)" "ztones:clean_dirt"
  shot reload-wall
  echo "pass $pass fail $fail"; exit $fail
fi

echo "== 1 every stone places and draws (a 36 x 16 wall, one column per type)"
cmd "fill $((X-4)) $((Y+1)) $((Z-12)) $((X+40)) $((Y+24)) $((Z+24)) air"
cmd "fill $((X-4)) $Y $((Z-12)) $((X+40)) $Y $((Z+24)) stone"
i=0
for t in $TYPES; do
  for n in $(seq 0 15); do cmd "setblock $((X+i)) $((Y+1+n)) $((Z-6)) ztones:${t}_$n"; done
  i=$((i+1))
done
check "first stone" "$(c block $X $((Y+1)) $((Z-6)))" "ztones:agon_0"
check "glaxx" "$(c block $((X+5)) $((Y+8)) $((Z-6)))" "ztones:glaxx_7"
check "last stone" "$(c block $((X+35)) $((Y+16)) $((Z-6)))" "ztones:zyth_15"
cmd "gamemode spectator"
c tp $((X+17)).5 $((Y+9)) $((Z+20)).5 >/dev/null; c look 180 0 >/dev/null; quiet
shot wall-all-stones
c tp $((X+3)).5 $((Y+6)) $((Z-1)).5 >/dev/null; c look 180 0 >/dev/null; c wait 20 >/dev/null
shot wall-close
c tp $((X+21)).5 $((Y+6)) $((Z-1)).5 >/dev/null; c wait 20 >/dev/null
shot wall-close-2
cmd "gamemode creative"

echo "== 2 the other blocks"
cmd "setblock $((X+2)) $((Y+1)) $Z ztones:aurora"
cmd "setblock $((X+2)) $((Y+1)) $((Z+4)) minecraft:stone"
cmd "setblock $((X+2)) $((Y+2)) $((Z+4)) minecraft:stone"
cmd "setblock $((X+2)) $((Y+2)) $((Z+3)) ztones:flat_lamp[facing=north]"
cmd "setblock $((X+3)) $((Y+1)) $((Z+4)) minecraft:stone"
cmd "setblock $((X+3)) $((Y+2)) $((Z+4)) minecraft:stone"
cmd "setblock $((X+3)) $((Y+2)) $((Z+3)) ztones:flat_lamp_transparent[facing=north]"
cmd "setblock $((X+4)) $((Y+1)) $((Z+4)) minecraft:stone"
cmd "setblock $((X+4)) $((Y+2)) $((Z+4)) minecraft:stone"
cmd "setblock $((X+4)) $((Y+2)) $((Z+3)) ztones:flat_lamp_dark[facing=north]"
cmd "setblock $((X+5)) $((Y+1)) $((Z+2)) ztones:aurora"
cmd "setblock $((X+5)) $((Y+2)) $((Z+2)) ztones:flat_lamp[facing=up]"
for dx in 6 7 8; do cmd "setblock $((X+dx)) $((Y+1)) $Z ztones:booster"; done
cmd "setblock $((X+10)) $Y $Z ztones:clean_dirt"
cmd "setblock $((X+11)) $Y $Z ztones:clean_dirt"
check "flat lamp" "$(c block $((X+2)) $((Y+2)) $((Z+3)))" "ztones:flat_lamp"
check "lamp light 15" "$(c light $((X+2)) $((Y+2)) $((Z+3)) $((X+2)) $((Y+2)) $((Z+3)))" '"block":"f"'
cmd "gamemode spectator"
c tp $((X+5)).5 $((Y+3)) $((Z-1)).5 >/dev/null; c look 0 35 >/dev/null; quiet
shot blocks
cmd "gamemode creative"

echo "== 3 garden soil grows anything: wheat without farmland, a sapling (sugar cane: see STATUS, a Sunrise gap)"
cmd "setblock $((X+10)) $((Y+1)) $Z minecraft:sugar_cane"
cmd "setblock $((X+11)) $((Y+1)) $Z minecraft:wheat"
cmd "setblock $((X+12)) $Y $Z ztones:clean_dirt"
cmd "setblock $((X+12)) $((Y+1)) $Z minecraft:oak_sapling"
c wait 10 >/dev/null
check "wheat stays on soil" "$(c block $((X+11)) $((Y+1)) $Z)" "wheat"
check "sapling stays on soil" "$(c block $((X+12)) $((Y+1)) $Z)" "sapling"

echo "== 4 removing the lamp's wall drops it"
cmd "gamemode survival"
cmd "setblock $((X+2)) $((Y+2)) $((Z+4)) minecraft:air destroy"
c wait 5 >/dev/null
check "lamp gone with its wall" "$(c block $((X+2)) $((Y+2)) $((Z+3)))" "minecraft:air"
cmd "setblock $((X+2)) $((Y+2)) $((Z+4)) minecraft:stone"
cmd "setblock $((X+2)) $((Y+2)) $((Z+3)) ztones:flat_lamp[facing=north]"

echo "== 5 Booster: Speed IV"
check "booster stands" "$(c block $((X+6)) $((Y+1)) $Z)" "ztones:booster"
c tp $((X+4)).5 $((Y+1)) $Z.5 >/dev/null; c look -90 0 >/dev/null; c wait 5 >/dev/null
c move forward 1.5 >/dev/null
check "speed from the booster" "$(c effects)" "speed"
shot booster

echo "== 6 Totem Tool: ore to block, dirt to garden soil"
cmd "setblock $((X+14)) $Y $Z minecraft:iron_ore"
cmd "setblock $((X+15)) $Y $Z minecraft:dirt"
c tp $((X+14)).5 $((Y+1)) $((Z+2)).5 >/dev/null; c wait 5 >/dev/null
hold_item ztones:totem_tool
c look-at-block $((X+14)) $Y $Z >/dev/null; c interact $((X+14)) $Y $Z up >/dev/null; c wait 5 >/dev/null
check "iron ore -> iron block" "$(c block $((X+14)) $Y $Z)" "minecraft:iron_block"
c look-at-block $((X+15)) $Y $Z >/dev/null; c interact $((X+15)) $Y $Z up >/dev/null; c wait 5 >/dev/null
check "dirt -> garden soil" "$(c block $((X+15)) $Y $Z)" "ztones:clean_dirt"
check "totem took damage" "$(held)" "damage"

echo "== 7 Terrain Eater: a torch"
hold_item ztones:terrain_eater
cmd "setblock $((X+16)) $Y $Z minecraft:stone"
c look-at-block $((X+16)) $Y $Z >/dev/null; c interact $((X+16)) $Y $Z up >/dev/null; c wait 5 >/dev/null
check "torch placed" "$(c blocks $((X+15)) $((Y+1)) $((Z-1)) $((X+17)) $((Y+1)) $((Z+1)))" "torch"

echo "== 8 Ofanix: cobblestone, and the crafting table while sneaking"
hold_item ztones:ofanix
cmd "setblock $((X+18)) $Y $Z minecraft:stone"
c look-at-block $((X+18)) $Y $Z >/dev/null; c interact $((X+18)) $Y $Z up >/dev/null; c wait 5 >/dev/null
check "cobblestone placed" "$(c blocks $((X+17)) $((Y+1)) $((Z-1)) $((X+19)) $((Y+1)) $((Z+1)))" "cobblestone"
c look 0 -80 >/dev/null
c key shift down >/dev/null; c wait 3 >/dev/null; c use-item >/dev/null; c wait 5 >/dev/null; c key shift up >/dev/null
check "crafting screen open" "$(c screen)" '"screen":"container"'
c close >/dev/null
# open_table: an empty inventory with the Ofanix in hotbar 0, then the table (sneak + use).
open_table() {
  c close >/dev/null; c wait 3 >/dev/null
  cmd "clear @s"; cmd "item replace entity @p hotbar.0 with ztones:ofanix"
  c select 1 >/dev/null; c look 0 -85 >/dev/null
  c key shift down >/dev/null; c wait 3 >/dev/null; c use-item >/dev/null; c wait 5 >/dev/null; c key shift up >/dev/null
}
# result_is NAME EXPECT: what the result slot (100000) shows.
result_is() { check "$1" "$(c screen)" "\"item\":\"$2\",\"slot\":100000"; }
# ofanix_case OFANIX_SLOT STONE_SLOT VARIANT: the grid's slots are 301..309, row by row.
ofanix_case() {
  open_table; cmd "item replace entity @p hotbar.1 with ztones:agon_5 1"
  c click-slot 0 >/dev/null; c click-slot $1 >/dev/null; c click-slot 1 >/dev/null; c click-slot $2 >/dev/null; c wait 4 >/dev/null
  result_is "ofanix at $1, stone at $2 -> agon variant $(($3+1))" "ztones:agon_$3"
}
ofanix_case 301 302 0
ofanix_case 301 304 2
ofanix_case 301 309 7
ofanix_case 309 308 15
ofanix_case 309 307 14
ofanix_case 309 301 8
c click-slot 300 >/dev/null; c wait 4 >/dev/null
check "taking the result leaves the ofanix in the grid" "$(c screen)" '"item":"ztones:ofanix","slot":100009'
shot ofanix-crafting
c close >/dev/null; c wait 4 >/dev/null
check "grid given back on close" "$(c inventory)" '"ztones:ofanix"'
# A vanilla recipe in the Ofanix table: a log -> 4 planks.
open_table; cmd "item replace entity @p hotbar.2 with minecraft:oak_log 1"
c click-slot 2 >/dev/null; c click-slot 305 >/dev/null; c wait 4 >/dev/null
check "log -> planks in the ofanix table" "$(c screen)" '"count":4,"item":"minecraft:oak_planks","slot":100000'
c close >/dev/null
# Ztones' own Tile recipe ("ss ", "sSs", " ss"): 8 Tiles.
open_table
cmd "item replace entity @p hotbar.3 with minecraft:smooth_stone_slab 6"
cmd "item replace entity @p hotbar.4 with minecraft:stone 1"
c click-slot 3 >/dev/null; for g in 301 302 304 306 308 309; do c click-slot $g right >/dev/null; done; c click-slot 3 >/dev/null
c click-slot 4 >/dev/null; c click-slot 305 >/dev/null; c wait 4 >/dev/null
check "tile recipe -> 8 tiles" "$(c screen)" '"count":8,"item":"ztones:tile_0","slot":100000'
shot tile-recipe
c close >/dev/null; c wait 4 >/dev/null

echo "== 9 Splat Axe: a slime dies at one hit"
hold_item ztones:splat_axe
cmd "difficulty easy"
cmd "summon minecraft:slime $((X+20)) $((Y+1)) $((Z+4)) {Size:3,NoAI:1b}"
c tp $((X+20)).5 $((Y+1)) $((Z+2)).5 >/dev/null
c wait 5 >/dev/null
id=$(c entities | python -c "import sys,json; d=json.load(sys.stdin); e=[x['id'] for x in d['entities'] if x.get('type')=='minecraft:slime']; print(e[0] if e else '')")
c look-at-entity $id >/dev/null; c attack $id >/dev/null; c wait 5 >/dev/null
nocheck "slime gone" "$(c entities)" '"type":"minecraft:slime"' 
cmd "difficulty peaceful"

echo "== 10 Ctrl + wheel cycles the held stone"
hold_item ztones:agon_0
c key ctrl down >/dev/null; c wait 2 >/dev/null; c scroll-at 200 120 1 >/dev/null; c wait 4 >/dev/null; c key ctrl up >/dev/null
check "agon 0 -> agon 1" "$(held)" "ztones:agon_1"
check "the hotbar didn't scroll" "$(held)" "ztones:agon"
c key ctrl down >/dev/null; c wait 2 >/dev/null; c scroll-at 200 120 -1 >/dev/null; c scroll-at 200 120 -1 >/dev/null; c wait 4 >/dev/null; c key ctrl up >/dev/null
check "back two -> agon 15" "$(held)" "ztones:agon_15"

echo "== 11 MSG Pill: eaten when full, gives Hunger"
cmd "gamemode survival"
hold_item ztones:hunger_pill
c use-item --hold 1.2 >/dev/null; c wait 5 >/dev/null
check "hunger effect" "$(c effects)" "hunger"
cmd "effect clear @s"

echo "== 12 the mining tools break and drop"
cmd "gamemode survival"
hold_item ztones:diamond_zane
cmd "setblock $((X+22)) $Y $Z ztones:tile_3"
c tp $((X+22)).5 $((Y+1)) $((Z+2)).5 >/dev/null; c wait 3 >/dev/null
check "tile mined and dropped with the zane" "$(c break $((X+22)) $Y $Z)" '"ztones:tile_3":1'
cmd "item replace entity @p weapon.mainhand with minecraft:air"
cmd "setblock $((X+23)) $Y $Z ztones:tile_4"
nocheck "no drop by hand (needs a pickaxe)" "$(c break $((X+23)) $Y $Z)" '"ztones:tile_4":1'
cmd "setblock $((X+24)) $Y $Z ztones:glaxx_4"
check "glaxx drops by hand" "$(c break $((X+24)) $Y $Z)" '"ztones:glaxx_4":1' 

echo "== 13 Mini Coal smelts exactly one item"
cmd "setblock $((X+26)) $((Y+1)) $Z minecraft:air"
cmd "setblock $((X+26)) $((Y+1)) $Z minecraft:furnace"
cmd "item replace block $((X+26)) $((Y+1)) $Z container.0 with minecraft:raw_iron 2"
cmd "item replace block $((X+26)) $((Y+1)) $Z container.1 with ztones:mini_coal 1"
c wait 440 >/dev/null
out=$(c container $((X+26)) $((Y+1)) $Z)
check "one ingot from one mini coal" "$out" '"count":1,"item":"minecraft:iron_ingot"'
check "the second raw iron is left" "$out" '"count":1,"item":"minecraft:raw_iron"'

echo "== 14 the W guide (GuideME)"
c chat "/guideme ztones" >/dev/null; c wait 30 >/dev/null
check "guide open" "$(c screen)" '"screen"'
shot guide-start
c ui > "$SHOTS/guide-ui.json" 2>/dev/null
c key esc >/dev/null; c wait 5 >/dev/null

echo "== 15 chest loot: the dungeon chest gets the Diamond Zane (7.7% a chest), the mineshaft the Splat Axe"
cmd "kill @e[type=item]"; cmd "gamemode spectator"
c tp $((X+30)).5 $((Y+4)) $((Z+12)).5 >/dev/null
for i in $(seq 1 80); do
  cmd "loot spawn $((X+30)) $((Y+3)) $((Z+10)) loot minecraft:chests/simple_dungeon"
  cmd "loot spawn $((X+30)) $((Y+3)) $((Z+10)) loot minecraft:chests/abandoned_mineshaft"
done
c wait 10 >/dev/null
counts=$(c entities | python -c "import sys,json; d=json.load(sys.stdin); it=[e.get('item',{}).get('item') for e in d['entities'] if e.get('kind')=='item']; print(it.count('ztones:diamond_zane'), it.count('ztones:splat_axe'), len(it))")
n=$(echo $counts | cut -d' ' -f1); m=$(echo $counts | cut -d' ' -f2)
echo "  item stacks: $counts (zanes, splat axes, all) from 80 dungeon + 80 mineshaft chests"
cmd "kill @e[type=item]"; cmd "gamemode creative"
check "zane in dungeon chests" "$n" '[1-9]'
check "splat axe in mineshaft chests" "$m" '[1-9]'

echo "== 16 no mob spawns on Ztones blocks (two dark rooms, stone floor vs Agon floor)"
# Day: the dark rooms are the only places monsters can spawn, so the mob cap is free for them.
cmd "difficulty normal"; cmd "time set day"; cmd "kill @e[type=!player]"
SX=$((X+60)); SY=$((Y-30)); SZ=$Z
cmd "forceload add $((SX-2)) $((SZ-2)) $((SX+40)) $((SZ+18))"
for k in 0 1; do
  ox=$((SX+k*22))
  cmd "fill $ox $SY $SZ $((ox+17)) $((SY+4)) $((SZ+17)) minecraft:bedrock"
  cmd "fill $((ox+1)) $((SY+1)) $((SZ+1)) $((ox+16)) $((SY+3)) $((SZ+16)) minecraft:air"
done
cmd "fill $((SX+1)) $SY $((SZ+1)) $((SX+16)) $SY $((SZ+16)) minecraft:stone"
cmd "fill $((SX+23)) $SY $((SZ+1)) $((SX+38)) $SY $((SZ+16)) ztones:agon_0"
c tp $((SX+19)).5 $((SY+30)) $((SZ+8)).5 >/dev/null; cmd "gamemode spectator"
c wait 1600 >/dev/null
stone=$(c command "execute if entity @e[type=!player,x=$((SX+1)),y=$((SY+1)),z=$((SZ+1)),dx=15,dy=2,dz=15]")
agon=$(c command "execute if entity @e[type=!player,x=$((SX+23)),y=$((SY+1)),z=$((SZ+1)),dx=15,dy=2,dz=15]")
echo "  mobs on stone: $(echo "$stone" | grep -o '"result":[0-9]*'); on Agon: $(echo "$agon" | grep -o '"result":[0-9]*')"
check "mobs spawn on the stone floor (control)" "$stone" '"result":[1-9]'
check "none on the Agon floor" "$agon" '"result":0'
cmd "difficulty peaceful"; cmd "time set day"; cmd "gamemode creative"

echo "== 17 Chinese (zh_cn): names and the guide"
c options-set lang zh_cn >/dev/null; c wait 40 >/dev/null
cmd "item replace entity @p weapon.mainhand with ztones:clean_dirt"
c tp $((X+5)).5 $((Y+1)) $((Z+2)).5 >/dev/null; c wait 10 >/dev/null
c chat "/guideme ztones" >/dev/null; c wait 30 >/dev/null
shot guide-zh
c key esc >/dev/null
c options-set lang en_us >/dev/null; c wait 20 >/dev/null

echo "== save"
cmd "gamemode creative"
c save >/dev/null
echo "pass $pass fail $fail"
exit $fail
