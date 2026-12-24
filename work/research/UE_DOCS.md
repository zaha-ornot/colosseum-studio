# 언리얼 5.9 공식 문서 확인 (2026-12-24)

`work/fullbuild/FULLBUILD.md`의 미확인 항목을 dev.epicgames.com 원문으로 확인했다. **문서만 읽었고 언리얼에서 시험한 것은 없다.** A = 5.9 문서 원문, C = 간접 자료, X = 추정.

## 1. 결론

| 항목 | 답 | 등급 |
|---|---|---|
| 언리얼 좌표계 | 왼손, 위 Z | A [1] |
| FBX의 Y | 오른손에서 왼손으로 바꿀 때 Y를 뒤집는다는 문장이 있다. 단 Interchange FBX의 한 옵션 설명이다 | A(그 옵션), 다른 경로는 X |
| **USD의 Y** | **뒤집는다고 적은 문장을 찾지 못했다. 미확인으로 둔다** | - |
| USD 단위와 위 축 | 기본값 metersPerUnit 0.01, 위 Z가 언리얼과 같다 | A [3] |
| Nanite 메시당 삼각형 한도 | 숫자가 없다. 직접 재라고만 한다 | A [4] |
| Nanite 권장 메시 크기 | 권장 숫자를 찾지 못했다 | - |
| Nanite 인스턴스 한도 | 장면 전체 1,600만(Nanite가 아닌 것도 포함) | A [4] |
| 재질 슬롯 한도 | 5.9 문서에서 숫자를 찾지 못했다. "64개"는 검색 발췌로만 봤다 | C |

## 2. 축과 단위
- [1] "In the Unreal Editor the coordinate system is left-handed and uses a Z-up axis."
- [2] Interchange FBX의 좌표 정책 `KEEP_XYZ_AXES`: "mapped directly to UEFN's internal X, Y, and Z axes, **only flipping the Y axis to change from right-handed to left-handed coordinates**." 문구가 UEFN 기준이다. 다른 값은 `MATCH_UP_AXIS`, `MATCH_UP_FORWARD_AXES`다.
- [5] FBX 옵션: Convert Scene은 FBX 좌표계를 언리얼 좌표계로 바꾼다. Force Front XAxis는 앞을 "-Y axis" 대신 X축으로 둔다. **켜면 방향이 돌아갈 수 있으므로 꺼 둔다**(X).
- [6] Interchange의 FBX 지원은 "currently Experimental"이다. 콘솔 명령 `Interchange.FeatureFlags.Import.FBX`로 켠다.
- [3] USD 스테이지 옵션: "Defaults to 0.01 (i.e. 1cm per unit, which equals UE units)", "Defaults to ZAxis, which equals the UE convention". 새 스테이지 옵션의 기본값 설명이다. 파일을 1 cm, 위 Z로 만든 선택과 맞는다.

**FULLBUILD.md에 주는 뜻:** 배치표의 (x, -y, z)와 yaw 부호 반전은 왼손 좌표계와 맞는 합리적인 추정이지만 USD에서는 여전히 **X**다. 축 확인자의 200 cm 막대가 언리얼에서 -Y를 향하면 맞고, +Y를 향하면 배치표의 Y와 yaw 부호를 되돌려야 한다.

## 3. Nanite
- **한도 [4]:** "practical limits still remain. For example, instance counts, **triangles per mesh**, material complexity ... should be carefully measured".
- **인스턴스 [4]:** "hard-locked to 16 million instances". 이 건물의 380개 메시와 주두 160개는 한참 아래다.
- **실제 예 [7]:** 문서의 비교 메시가 1,545,338 삼각형, 압축 패키지 19.64 MB다. 우리 최대 메시(99만, 주두 160만)와 비슷한 크기지만 **한도나 권장값은 아니다**.
- **디스크 [7]:** 평균 14.4 bytes/삼각형, 100만에 약 13.8 MB. 표본 프로젝트의 평균이다. 87M이면 약 1.25 GB라는 FULLBUILD 계산과 맞는다. 명시적 탄젠트를 켜면 저장량이 약 10% 는다.
- **이음새 [7]:** "never causes cracks when the mesh uses the same precision setting, and the translation between the mesh center is a multiple of that precision."
  - [8] 위치 정밀도의 간격은 2^(-값) cm다. 원점이 1 m 눈금이므로 0 이상 정수는 모두 배수 조건을 만족한다(계산).
  - 기본값 Auto는 메시마다 다를 수 있다. **구간 메시 전부에 같은 값을 직접 넣어야 한다.** 시작값 제안은 4(0.0625 cm)다(X).
- **재질 [4]:** 블렌드 모드 Opaque와 Masked를 지원한다. 지원하지 않는 재질은 기본 재질로 바뀌고 로그에 경고가 뜬다. Mesh Decal은 안 된다.
- **폴백:** Nanite를 쓰지 못하는 곳에서는 간략 메시가 쓰인다. 레이 트레이싱 설정에 따라 그림자나 반사가 달라질 수 있어 시험이 필요하다(X).
- **들여오기 [4]:** 라이트맵을 굽지 않으면 Generate Lightmap UVs를 끄라고 권한다.

### 새로 찾은 주의점: UV1의 돌별 난수
[8] `lerp_u_vs`: "Disable if data stored in UVs isn't valid to interpolate, for example **if indexes are stored in UVs**."
- 우리 UV1은 (돌별 난수, 깊이)라서 이 경고에 가깝다. 한 돌 안에서는 난수가 같으므로 돌끼리 정점이 떨어져 있으면 괜찮을 것으로 본다(X).
- 멀리서 돌 색이 번지거나 깜박이면 먼저 이 옵션을 꺼 본다. 단 끄면 UV 오차가 LOD 선택에 반영되지 않는다고 한다.

## 4. 재질 슬롯과 들여오기 옵션
- **FBX [9]:** 재질마다 슬롯이 하나 생기고 원본 재질 이름이 붙는다. 다시 들여올 때 이름으로 짝을 맞춘다. 재질 이름을 고정해 둔 현재 방식이 맞다.
- **USD:** 슬롯 이름이 어떻게 정해지는지 적은 문장은 찾지 못했다. 첫 구간에서 확인해야 한다.
- **재질 재사용 [10]:** `reuse_existing_materials`는 같은 이름의 재질이 프로젝트에 있으면 그것을 쓴다. **M_Travertine_Wall 등을 먼저 만들어 두고** 들여오면 16구간에서 중복을 줄일 수 있다(X).
- **슬롯 64개:** Epic 커뮤니티 튜토리얼 [11]의 검색 발췌에만 있다. 우리 메시는 슬롯이 적어 이 한도와 무관하다.
- **메시 합치기 [12]:** `combine_static_meshes`는 5.9에서 폐기 표시됐고 `combine_static_meshes_behavior`로 바뀌었다. 구간의 23개 메시를 따로 두려면 합치지 않는 값을 골라야 한다.
- **Nanite 켜기 [12]:** `build_nanite`를 켜고 `nanite_triangle_threshold`를 0으로 두면 모든 메시에 적용된다.
- **UV 채널 [13]:** USD primvar는 임의의 UV 번호에 놓일 수 있다("arbitrary UV set indices"). **UV0과 UV1이 바뀌지 않았는지 확인해야 한다.**
- **찌그러진 삼각형 [14]:** `remove_degenerates`가 있다. 구간마다 있는 넓이 0에 가까운 삼각형 6~7천 개에 쓸 수 있으나 얼마나 지우는지는 시험해야 한다.
- **USD 지원 등급:** 5.9 USD 문서에서 Interchange USD의 등급을 찾지 못했다. FULLBUILD의 "에셋은 정식, 레벨은 실험"은 5.8 기준 검색 발췌 그대로다. 5.9 릴리스 노트에는 Interchange USD의 primvar 관련 수정이 있다 [15].

## 5. 사용자 PC에서 첫 구간으로 볼 순서
1. 축 확인자: X 100, Y 200, Z 300 cm의 길이와 방향. Y의 부호를 기록한다.
2. 메시 23개가 따로 들어왔는지, Nanite가 켜졌는지, 위치 정밀도가 모두 같은지.
3. 슬롯 이름과 개수, UV0과 UV1의 순서.
4. 이웃 구간 하나를 더 놓고 이음새, 멀리서 돌별 색을 본다.

## 6. 열지 못한 것
커뮤니티 페이지 두 곳([11]과 USD 지원표 jB8v)은 200으로 응답하지만 본문이 브라우저 스크립트로만 그려져 읽지 못했다. 우회하지 않았다. 추측으로 넣은 문서 주소 몇 개는 빈 응답이었으므로, "찾지 못했다"는 문서에 없다는 뜻이 아니다.

## 출처
모두 `https://dev.epicgames.com/documentation/en-us/unreal-engine/` 아래, 5.9판.
- [1] coordinate-system-and-spaces-in-unreal-engine
- [2] python-api/class/InterchangeCoordinateSystemPolicy
- [3] API/Plugins/USDClasses/FUsdStageOptions
- [4] nanite-virtualized-geometry-in-unreal-engine
- [5] fbx-import-options-reference-in-unreal-engine
- [6] importing-assets-using-interchange-in-unreal-engine
- [7] nanite-technical-details
- [8] python-api/class/MeshNaniteSettings
- [9] fbx-material-pipeline-in-unreal-engine
- [10] python-api/class/InterchangeGenericMaterialPipeline
- [11] https://dev.epicgames.com/community/learning/tutorials/OPD2/unreal-engine-modeling (발췌만)
- [12] python-api/class/InterchangeGenericMeshPipeline
- [13] python-api/class/InterchangeUsdPipeline
- [14] python-api/class/InterchangeGenericCommonMeshesProperties
- [15] unreal-engine-5-9-release-notes
