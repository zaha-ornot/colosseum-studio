# 콜로세움 가상 스튜디오

촬영용 3D 가상 공간. 배경은 온전한 로마 시대 콜로세움, 품질은 실사에 준한 시네마틱. MetaHuman이 서고, 최종 무대는 언리얼 엔진 5.9다.

**처음이면 `docs/HANDOFF.md`를 먼저 읽는다.** 지금 단계, 할 일, 환경 준비, 알려진 함정이 있다. 상태가 바뀌면 그 문서도 고친다.

## 사용자가 정한 것
- 답과 문서는 한국어로 쓴다.
- 모델링은 추측이 아니라 자료 조사와 레퍼런스 검증이 먼저다.
- 작업과 검수는 별개의 주체가 한다. 제작한 쪽은 스스로 합격이라고 하지 않는다. 검수는 `inspector` 에이전트에게 맡긴다.
- 오늘날의 폐허가 아니라 완전한 모습, 외관 전체, MetaHuman 촬영.
- 실제와 거의 똑같아질 때까지 묻지 말고 검수와 수정을 계속한다. 합격 기준을 바꾸는 일은 예외로, 사용자에게 묻는다.
- 단계마다 그림이 든 보고를 받고 싶어 한다.

## 지킬 것
- 치수의 원본은 `reference/dimensions.json`과 `reference/orders.json`이다. 스크립트에 숫자를 박지 말고 여기서 읽는다.
- 치수마다 출처와 등급을 단다: A 실측 원문, B 서로 다른 두 자료 일치, C 한 자료나 간접 자료, X 추정. 근거를 꾸미지 않는다.
- X와 C로 만든 형태는 `docs/HANDOFF.md`의 승인 목록에 올린다.
- 합격선: 네 대상(완전판, 유적판, 아레나, 원경)의 형태, 재질, 빛, 디테일이 모두 4.0 이상. 그 전에는 전체 건물 제작(3단계)에 들어가지 않는다. 준비 작업은 해도 된다.
- 완전판이 촬영용이다. 유적판(`AGE=2.6`)은 실제 사진과 비교하는 용도뿐이다.
- 텍스처와 스캔은 CC0만 쓴다. 참고 사진, 도판, 지도는 눈으로 보는 대조용이고 저장소에 올리지 않는다.
- 이용 조건이 확인되지 않은 자료가 보이는 이미지는 외부에 내보내지 않는다(`docs/CREDITS.md`).
- 100 MB 넘는 파일은 커밋하지 않는다. 모델은 스크립트로 다시 만든다.

## 자주 쓰는 명령
윈도우에서는 `python`, 리눅스와 맥에서는 `python3`. 환경 변수 `PYTHONUTF8=1`이 있어야 한다(`.claude/settings.json`에 넣어 둠).

```
python tools/check_dimensions.py                       치수 점검
python tools/check_orders.py && python tools/check_plan.py
python tools/build_blockout.py                         비례 모형 -> build/blockout.blend
python tools/build_looktest.py 2 17                    완전판 -> build/looktest.blend
AGE=2.6 OUT=lt_aged_raw python tools/build_looktest.py 2 17   유적판 바탕 (환경 변수로 준다)
VOX=.013 python tools/weather_ruin.py lt_aged_raw lt_aged 2.6 12.4   유적판의 닳음 -> build/lt_aged.blend (약 10분)
python tools/check_looktest.py looktest                형상 점검, "실패 0"이어야 함
                                                       유적판은 닳기 전 바탕(lt_aged_raw)으로 점검한다
python tools/check_ruin.py lt_aged                     닳은 유적판 점검, "실패 0"이어야 함
python tools/check_podium.py                           관중석 점검
python tools/render_finals.py 1100 32 [장면이름 ...]   본 렌더 -> build/final/
```
그래픽 카드로 렌더하려면 `GPU=1`을 준다.

순서: 치수를 바꾸면 점검 → 비례 모형 → 외벽 두 판 → 형상 점검 → 작은 시험 렌더 → 본 렌더 → 검수. 외벽 모델은 비례 모형을 불러 쓰므로 순서를 바꾸지 않는다.
