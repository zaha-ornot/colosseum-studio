#!/bin/bash
# 80칸 한 바퀴(5칸씩 16구간). 사용: AGE=1.35 bash tools/fb_all.sh <LOD>
cd "$(dirname "$0")/.."; export LOD=$1 AGE=${AGE:-1.35} OUT=${OUT:-fb}
mkdir -p build/logs
for K in $(seq 2 5 77); do python3 tools/fb_run.py ${OUT}_s$(printf %02d $K)_lod$LOD nice -n 8 python3 -W ignore tools/fb_seg.py $K $((K+4)) > build/logs/log_${OUT}_s${K}_lod$LOD.txt 2>&1 || { echo "실패 $K"; tail -3 build/logs/log_${OUT}_s${K}_lod$LOD.txt; }; done
grep -l "면 이상" build/logs/log_${OUT}_s*_lod$LOD.txt; echo done
