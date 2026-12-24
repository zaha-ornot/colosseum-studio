# 조각상 출처와 표기 (준비본)

쓰는 파일은 `build/statues_cc0.blend` 하나다. **CC0 스캔 두 개와 직접 만든 형상만** 들어 있다. 특정 유물의 복제가 아니라 이름 없는 입상으로 쓴다.

## 쓴 자료

| 자료 | 만든 사람 | 라이선스 | 받은 곳 |
|---|---|---|---|
| Athena (아레초의 미네르바) | 스캔 Oliver Laric, 저해상 판 Keijiro Takahashi | CC0 | https://github.com/keijiro/ThreeDScans |
| Hermes | 위와 같음 | CC0 | 위와 같음 |

| 우리 상 | CC0 원본에서 쓴 것 | 직접 만든 것 |
|---|---|---|
| statue_A 쪽머리 여인 | Athena 얼굴, 몸, 왼팔, 망토 / Hermes 손(뒤집음) | 머리카락과 쪽, 가슴의 얇은 옷주름(비늘 갑옷과 메두사를 지운 자리), 오른팔과 소매 |
| statue_B 창 든 미네르바 | Athena 얼굴, 투구, 몸 / Hermes 손(뒤집음) | 가슴의 옷주름, 든 오른팔, 창 |
| statue_C 베일 쓴 여인 | A의 몸을 좌우로 뒤집음 / Hermes 손 | 베일, 앞으로 내민 팔, 접시 |
| statue_D 토가 남자 | Hermes 머리, 손, 발 | 속몸, 튜닉, 토가 전체(천 시뮬레이션 뒤 주름을 새김), 두루마리 |
| statue_E 팔리움 남자 | Hermes 머리(뒤집음), 손, 발 | 속몸, 튜닉, 팔리움 전체 |
| statue_F 머리 덮은 토가 남자 | Hermes 머리, 손, 발 | D와 같은 몸과 토가, 머리를 덮은 자락, 접시, 두루마리 |
| statue_pedestal 받침 | 없음 | 전체 |

## 표기 문구

CC0라 의무는 없지만 적어 두기를 권한다:
- "Athena" and "Hermes", scans by Oliver Laric (threedscans.com), CC0. Low-poly versions by Keijiro Takahashi, https://github.com/keijiro/ThreeDScans. Modified.

## CC0 근거의 한계

- 근거는 스캔한 사람의 Thingiverse 게시물 메타데이터(archive.org 사본 1544125, 1538962)와 GitHub 저장소의 "not copyrighted, use them without restriction" 문구다.
- Thingiverse 원 페이지는 열지 못했고, threedscans.com 사이트 자체의 라이선스 문구도 확인하지 못했다.

## 확인할 것

- 지금의 `build/statues_cc0.blend`는 두 CC0 스캔의 파일 네 개만 넣은 빈 폴더에서 다시 만든 것이다(2026-12-24, 제작 담당의 보고). 검수자가 따로 확인하지는 않았다.
- 2026-12-24 이전의 렌더(`new_ordini`, `new_front`, `new_hero`, `new_arch2`의 10차 판까지)에는 이용 조건을 확인하지 못한 다른 스캔(브레시아의 승리의 여신, 헤카테)이 보인다. **외부에 내보내지 않는다.** 저장소에도 넣지 않았다. 지금 저장소의 `build/final/` 그림(11차)은 모두 CC0 조각상으로 다시 렌더한 것이다.

# 재질과 하늘

모두 CC0: ambientCG(Travertine, Marble), Poly Haven(sand_03, dense_sand, rock_06, rock_08, rock_boulder_dry, worn_rock_natural_01, church_bricks_03, 하늘 kloofendal_48d_partly_cloudy_puresky). 자세한 것은 `new_assets/SOURCES.txt`와 `docs/03_looktest.md`.
