# 콜로세움 모델: 공용 3D 라이브러리(`D:\assets3d`)용 꾸러미

`assets3d/`는 공용 라이브러리와 같은 구성이다. PC에서 아래 명령을 실행하면 라이브러리에 들어간다. 파이썬만 있으면 되고 따로 설치할 것은 없다.

```
python tools/library_install.py D:/assets3d --dry   # 무엇을 쓸지 보기만 한다
python tools/library_install.py D:/assets3d         # 넣고 catalog.json 과 index.html 을 다시 만든다
```

- 다른 프로젝트가 넣은 파일은 고치거나 지우지 않는다. 이름이 겹치면 아무것도 쓰지 않고 멈춘다.
- 넣은 목록은 `sources/colosseum-studio.json`에 남는다.
- 모델을 고친 뒤 다시 만들기: `python tools/library_export.py scenes`, `bake <이름>`, `preview <이름>`, `list` 순서. 블렌더 파이썬(`bpy`)이 필요하다.

## 형식
- GLB, 단위 미터, y가 위. 블렌더로 읽으면 앞이 -y, 원점은 바닥 가운데다.
- 색(`_BC`), 요철(`_N`, OpenGL 방향), 금속만 거칠기(`_ORM`) 그림을 `textures/`에서 읽는다. **GLB만 따로 옮기면 색이 사라진다.**
- 언리얼의 요철은 DirectX 방향이라 녹색 채널을 뒤집어야 한다. GLB로 가져오면 대개 자동으로 처리되지만 언리얼에서 시험하지는 못했다.
- 재질은 블렌더의 계산식 재질을 룩 테스트 장면 안에서 구운 것이다. 우묵한 곳의 때(AO)가 색에 들어 있다.

## 넣은 기준
룩 테스트 14차 검수(`docs/reviews/review_25.md`)에 합격한 장면의 모델만 넣었다. 추정한 부분은 각 `info.json`의 `weak`에 적었다.

넣지 않은 것:
- 80칸 전체 외벽(`fb14`)과 새 전경 모델(`full_lod1`): 검수 전
- 팔라티노와 첼리오 옹벽: 독립 검수 기록이 없음
- 태양신 거상과 메타 수단스: 검수 26이 치수를 고치라고 함
- 주거지, 상부 열주, 안쪽 회랑: 만드는 중
- 유적판 외벽: 사진 비교용
