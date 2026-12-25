# 원본 장면: 콜로세움 전경

보고서의 전체뷰를 그린 장면 그대로다. 외벽 80칸, 안쪽 관중석, 상부 열주와 지붕, 차양, 조각상, 광장, 경계석, 티투스 욕장, 주변 땅과 나무, 하늘과 해가 들어 있다. 그림도 파일 안에 있다. 블렌더 5.3으로 저장했다.

한 파일 100 MB 제한 때문에 셋으로 나눴다. 합치면 `colosseum_full.blend` (202,675,773 바이트)가 된다.

- 윈도우(명령 프롬프트): `copy /b colosseum_full.blend.001+colosseum_full.blend.002+colosseum_full.blend.003 colosseum_full.blend`
- 리눅스와 맥: `cat colosseum_full.blend.00? > colosseum_full.blend`
- sha256: `3ec9894396ae32965165fac452ee8dd661f932cc344fcfb6ca662fee6f34ae34`

카메라는 `cam_ground`(광장), `cam_air`(하늘), `cam_inside`(안쪽 내려다보기) 세 개다. 차양 `velarium_hypothesis`는 렌더에서 숨겨 두었다. 하늘에서 본 보고 그림은 차양을 켜고 해의 방향과 노출을 달리해 그렸다.

**독립 검수 전이다.** 검수 25의 합격은 외벽 두 칸과 아레나의 정해진 구도에 대한 것이고, 이 전체 장면에 대한 것이 아니다. 치수표 등급 C와 X(추정)가 들어 있고 사용자 승인 전이다. 외벽은 전체뷰용 간략판이라 근접에는 쓰지 않는다. 차양의 줄과 천, 주변 건물, 땅, 나무, 조각상의 배열은 추정이다.

쓴 자료는 모두 CC0다(`docs/CREDITS.md`). 다시 만들기: `tools/scene_export.py`.
