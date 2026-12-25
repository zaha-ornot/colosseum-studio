#!/bin/bash
# CC0 조각상 6종을 처음부터 다시 만든다. 빈 폴더에서: CC0_IN=<keijiro_ThreeDScans가 든 폴더>/ OUTB=<결과 blend> bash build.sh
# Q=<순번제 명령>을 주면 그 앞에 붙인다(work/test.sh). FROM=<번호> TO=<번호>로 일부만 한다. NEED=80: 남은 메모리 8.0 GB부터 시작.
# 읽는 자료는 Athena.fbx, Athena_normals.png, Hermes.fbx, Hermes_normals.png 네 개뿐. 한 번에 하나, 상한 4 GB. 중간 파일은 지금 폴더에.
S="$(cd "$(dirname "${BASH_SOURCE[0]}")"&&pwd)";export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1;ulimit -v 4194304;[ "$FROM" ]||rm -f inputs.log
n=0
r(){ n=$((n+1));[ $n -lt ${FROM:-0} -o $n -gt ${TO:-99} ]&&return;until [ $(awk '/MemAvailable/{print int($2/1e5)}' /proc/meminfo) -ge ${NEED:-80} ];do sleep 4;done;nice $Q python3 -W ignore $S/run.py "$@" >>build.log 2>&1||{ echo "실패 $*";exit 1; };echo "$(date +%T) $*"; }
r emb.py Athena at0.npz;r emb.py Hermes hm0.npz;r hand.py;r sym.py;r foot.py   # 노멀맵을 형상으로, 헤르메스의 손·머리·발
r w0.py;r whead.py;r w2.py;r w3.py F2;r w3.py F3                                # 아레초 몸: 금 메우기, 투구 빼기, 여인 1~3
r body.py;r m1.py tog 7 34;r m1.py pal 7 34;r headhi.py;for k in M1 M2 M3;do r male.py $k;done  # 속몸과 천(직접 만듦), 남성의 머리(원본 해상도), 남성 1~3
r hood.py M3;r hood.py F3                                                       # 머리를 덮은 천
r fin.py F1 0 statue_A .0024;r fin.py F2 1.0 statue_B .0024;r fin.py F3v 0 statue_C .0029;r fin.py M1 0 statue_D .0035;r fin.py M2 0 statue_E;r fin.py M3v 0 statue_F .0035;r F.py
echo "--- 폴더 밖에서 읽은 파일";awk '{print $3}' inputs.log|sort -u|grep -v "^$PWD/"
