#!/bin/bash
# 검수용 본 렌더 전부: tools/render_finals.sh <폭> <샘플>
cd "$(dirname "$0")/.."; D=build/final; mkdir -p $D; X=${1:-1100}; N=${2:-32}
export CAM='CAM.update(cornice=(P(5.1*B,9,13.6),P(6.2*B,0,11.6),45,1.4),corr=(P(4.6*B,-4.6,1.65),P(6.4*B,-3.2,2.9),20,1.4),soffit=(P(5.2*B,3.2,29.2),P(5.55*B,.3,33.2),30,1.4))'
mem(){ awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo; }   # 남은 메모리(GB)
gate(){ local t=0; while [ "$(mem)" -lt "${NEEDGB:-8}" ] && [ $t -lt 900 ]; do sleep 5; t=$((t+5)); done; }   # 다른 작업과 겹쳐 메모리가 모자라 죽는 것을 막는다
r(){ [ -n "$ONLY" ] && [[ " $ONLY " != *" $3 "* ]] && return
  for k in 1 2 3; do gate; rm -f build/lt_$1.png; timeout 1500 python3 -W ignore tools/render_looktest.py $1 $2 $N 2>&1 | grep -E "Error|line [0-9]"; [ -s build/lt_$1.png ] && { cp build/lt_$1.png $D/$3.png; echo "완료 $3 $(date +%H:%M)"; return; }; echo "재시도 $3 $(date +%H:%M)"; sleep 20; done; echo "실패 $3 $(date +%H:%M)"; }
WARM="(1,.80,.58)"
export BLEND=lt_aged AGE=2.6 CITY=0;   # 유적판 구도에는 원경 건물이 보이지 않고, 가는 격자라 함께 올리면 메모리 16 GB를 넘는다
 SUN=38 ELEV=22 SUNC="(1,.81,.55)" SKY=1.6 SKYCAM=2.9 SKYTINT="(.55,1.05,1.14,1)" LIGHTTINT="(.76,1.0,1.15,1)" EXP=.22 r ordini $X aged_ordini; SUN=-50 ELEV=42 SUNC="(1,.89,.74)" SKY=1.5 LIGHTTINT="(.78,1.0,1.14,1)" EXP=.15 r cornice $X aged_cornice
export BLEND=looktest AGE=1.35
export CITY=1
SUN=-46 ELEV=32 SUNC="(1,.86,.68)" SKYCAM=1.8 STAT=2,17 r ordini $X new_ordini
SUN=-50 ELEV=42 STAT=2,17 r front $((X*3/4)) new_front; SUN=-50 ELEV=42 r cap $X new_cap; SUN=-50 ELEV=42 r cap4 $X new_cap4; SUN=-50 ELEV=42 r cap2 $X new_cap2
SUN=-74 ELEV=42 r base $X new_base; SUN=-45 ELEV=30 SUNC="(1,.84,.64)" SKYCAM=1.7 STAT=2,17 r hero $X new_hero; SUN=-20 ELEV=30 EXP=.9 r corr $X new_corridor; SUN=-50 ELEV=42 EXP=.6 r soffit $X new_soffit; SUN=-50 ELEV=42 STAT=2,17 r arch2 $X new_arch2
[ -n "$ONLY" ] && [[ " $ONLY " != *" new_sand "* ]] && { echo DONE; exit; }
timeout 1500 python3 -W ignore tools/build_arena.py $X 64 close 2>&1 | grep -E "Error|line [0-9]"; cp build/lt_sand_close.png $D/new_sand.png; echo DONE
