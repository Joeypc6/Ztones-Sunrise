#!/bin/bash
# Performance at one spot: idle 60 s, then `sunrise-ctl bench 8` -> $OUT. With PLACE=1 the Ztones blocks are placed
# first (the 576-stone wall, the three lamps, aurora, garden soil, three boosters). Usage:
#   SUNRISE_CONTROL=<socket> CTL=<sunrise-ctl> OUT=<file.json> [PLACE=1] bash tests/perf.sh
export MSYS_NO_PATHCONV=1
c() { "$CTL" "$@"; }
cmd() { c command "$*" >/dev/null; }
X=300; Y=100; Z=300
c wait-ready >/dev/null
for k in "time set day" "gamerule advance_time false" "gamerule advance_weather false" "weather clear" "difficulty peaceful"; do cmd "$k"; done
cmd "forceload add $((X-24)) $((Z-24)) $((X+40)) $((Z+24))"
cmd "fill $((X-4)) $((Y+1)) $((Z-12)) $((X+40)) $((Y+24)) $((Z+24)) air"
cmd "fill $((X-4)) $Y $((Z-12)) $((X+40)) $Y $((Z+24)) stone"
if [ "$PLACE" = 1 ]; then
  i=0
  for t in agon azur bitt cray fort glaxx iszm jelt korp kryp lair lave mint myst reds reed roen sols sync tank test tile vect vena zane zech zest zeta zion zkul zoea zome zone zorg ztyl zyth; do
    cmd "fill $((X+i)) $((Y+1)) $((Z-6)) $((X+i)) $((Y+1)) $((Z-6)) ztones:${t}_0"
    for n in $(seq 1 15); do cmd "setblock $((X+i)) $((Y+1+n)) $((Z-6)) ztones:${t}_$n"; done
    i=$((i+1))
  done
  for d in 0 1 2; do cmd "setblock $((X+2+d)) $((Y+1)) $Z ztones:flat_lamp[facing=up]"; done
  cmd "setblock $((X+6)) $((Y+1)) $Z ztones:booster"; cmd "setblock $((X+7)) $((Y+1)) $Z ztones:booster"
  cmd "setblock $((X+9)) $((Y+1)) $Z ztones:aurora"; cmd "setblock $((X+10)) $Y $Z ztones:clean_dirt"
fi
cmd "gamemode spectator"
c tp $((X+17)).5 $((Y+9)) $((Z+20)).5 >/dev/null; c look 180 0 >/dev/null
c wait 1200 >/dev/null
c bench 8 > "$OUT"
c quit >/dev/null
