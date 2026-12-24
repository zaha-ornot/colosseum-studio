#!/bin/bash
# 시험 렌더 순번제: work/test.sh <명령...>  한 번에 하나만, 낮은 우선순위로 돈다
exec flock /home/user/colosseum-studio/work/render.lock nice -n 8 "$@"
