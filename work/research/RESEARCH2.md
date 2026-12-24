# 조사 2: 풀 문제 여덟 가지

2026-12-23. 풀 문제 8개. 모델 파일과 docs는 고치지 않음.

등급: A 실측 원문, B 두 자료 일치, C 한 자료나 간접 자료, X 추정. A는 원문을 직접 읽은 발굴·실측 보고에만 줌.

## 모델에 먼저 반영할 것

1. 1·2층 회랑 쪽 면에 벽기둥과 엔타블레이처를 넣고 홍예 받침 띠를 벽기둥에서 끊기
2. 티투스 욕장 쪽 PORTICVS 간격 7.25 -> 약 6.65 m, 기둥 8 -> 7개
3. 2·3층 난간벽 0.6 -> 1.0 m 검토
4. podium_h 3.75와 포디움 단 깊이 1.63 재검토
5. 경계석 폭·두께 수정
6. 메타 수단스 수반(후대 것일 가능성)과 신전 콜로세움 쪽 계단 재검토

## 1. 홍예 받침(impost) 돌림띠의 끝

### 답

- 돈다. 받침 띠는 기둥 옆면(아치 안쪽) 전체를 지나 모서리를 돌아 회랑 쪽 면으로 들어온 뒤, 그 면 가운데에 선 납작한 벽기둥(필라스터) 옆구리에 닿아 끝난다. 벽기둥 앞을 가로지르지 않는다.
- 1층 바깥 회랑과 안쪽 회랑, 2층 바깥 회랑이 이 방식이다. 벽기둥은 받침 띠보다 더 높이 올라가 따로 기둥머리를 갖고, 그 위로 회랑을 따라 이어지는 엔타블레이처가 있으며 고리 모양 볼트가 거기서 시작한다.
- 2층 안쪽 회랑(중간층 아래)과 3층에는 벽기둥이 없고, 받침 띠가 기둥 안쪽 면을 끊기지 않고 가로지른다. 3층 바깥 회랑은 교차 볼트였다고 Taylor-Cresy가 적었다.

### 등급

| 항목 | 등급 |
|---|---|
| 띠의 경로와 벽기둥(1·2층) | B |
| 3층에서 띠가 이어짐 | C |
| 띠·엔타블레이처 높이(도판 픽셀 측정) | C |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Desgodetz, Les édifices antiques de Rome, 1682, 콜로세움 도판 I~III | 도판 직접 봄 | 도판 I(평면), II(안쪽 펼친 입면, 252-253쪽), III(단면, 256-257쪽) | reference/surveys/desgodetz_0268, 0271, 0275.png (로컬) |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 도판 직접 봄 | 도판 CXXIII, CXXIV(단면), CXXIX E·F·G(기둥 평면) | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 원문 직접 읽음 | 50, 52, 53쪽. "these piers have pilasters supporting an architrave, from which spring the vaults of the corridors" | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |

### 반대 증거

- 없음. 다만 외벽 기둥 안쪽 면을 똑바로 찍은 현대 사진과는 대조하지 못했다. 북쪽 출입구 사진(q_Fornice-nord_prospetto.jpg)에는 받침 띠가 모서리를 도는 부분까지만 보인다.

### 모델 권고값

- 현재 모델 가정(띠가 회랑 면을 따라 돈다)을 고친다: 띠를 벽기둥 옆면에서 끊는다.
- 1·2층 회랑 쪽 면마다 벽기둥 추가: 폭 0.88 m(2 pi 8½ po), 돌출 약 0.11~0.13 m(도판 숫자가 흐려 C), 가운데 배치. 좌우 남는 면 약 0.7 m씩.
- 1층(바닥 기준): 받침 띠 윗면 약 5.15 m(C, 픽셀), 볼트 시작 9.04 m, 볼트 솟음 2.49 m, 회랑 엔타블레이처 높이 약 0.57 m(C), 벽기둥 머리(목 포함) 약 0.63 m(C).
- 2층 바깥 회랑: 볼트 시작 8.40 m, 솟음 2.60 m. 2층 안쪽 회랑 꼭대기 6.65 m, 그 위 중간층 3.41 m.
- 평면: 외벽 기둥 깊이 2.65 m, 바깥 회랑 폭 5.02 m, 둘째 기둥 2.10 m, 안쪽 회랑 4.26 m(모두 Desgodetz 환산, 1 pied 0.32484 m).
- 3층: 벽기둥 없이 띠를 안쪽 면 전체에 이어 붙인다.

### 확인 못 한 것

- 벽기둥 밑동의 받침 몰딩 모양
- Taylor-Cresy 도판 CXXIX의 돌출 숫자(스캔이 흐려 확정 못 함)
- 현대 사진 대조

### 도판

- plates/q1_taylor-cresy_plCXXIII_1층단면.png
- plates/q1_desgodetz_plIII_단면.png
- plates/q1_desgodetz_plII_안쪽입면.png
- plates/q1_desgodetz_plI_평면.png

## 2. 2·3층 아치 조각상

### 답

- 존재는 확실한 편이다. 티투스 동전에는 2·3층 모든 아치에 인물이 하나씩 있고, 건물에는 받침대와 고정 구멍이 남아 있다. 개별 자세, 재질, 크기를 직접 알려 주는 자료는 찾지 못했다.
- 받침은 난간벽 가운데를 바깥으로 내민 형태다. 난간벽과 한 몸이고 인물은 아치 바깥 선 가까이에 선다.
- 가장 방어 가능한 유형은 옷을 입은(드레이퍼리) 신상·인물 입상과 일부 나체 신상(메르쿠리우스 등)을 섞은 그리스 원작풍 입상이다. 아래 아치에서 옷 입은 몸통 여럿과 메르쿠리우스 머리가 나왔다.
- 중앙 출입구 위 2층은 조각상 대신 사두마차다.

### 등급

| 항목 | 등급 |
|---|---|
| 조각상이 있었음 | B |
| 받침이 난간벽 가운데 돌출 | B |
| 난간벽 높이 1.0 m | C |
| 인물 유형 | C |
| 인물 높이 | C |
| 개별 도상 배정 | X |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Mattingly, BMC Roman Empire II, 1930, Titus 190 | 원문 직접 읽음 | 262쪽, no.190: 둘째 층 6개 아치 모두 인물, 가운데 셋에 사두마차, 셋째 층 7개 아치에 인물 | https://archive.org/stream/coinsofromanempi00matt_0/coinsofromanempi00matt_0_djvu.txt |
| Donaldson, Architectura Numismatica, 1859, no.79 | 원문 직접 읽음 | 295쪽: 두 위층 아치마다 조각상, 중앙은 사두마차, 실제 건물에도 돌출부 | https://archive.org/stream/architecturanumi00dona/architecturanumi00dona_djvu.txt |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 원문 직접 읽음 | 52, 54쪽: 받침대 잔존은 30, 33번 두 곳, 장부 구멍 | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |
| Colagrossi, L'Anfiteatro Flavio, 1913 | 원문 직접 읽음 | 42, 44-45, 258쪽: 난간벽 1 m, 33번 위 3층의 받침 자국, 옷 입은 몸통들과 메르쿠리우스 머리 | https://archive.org/stream/lanfiteatroflavi00colauoft/lanfiteatroflavi00colauoft_djvu.txt |
| Middleton, The Remains of Ancient Rome, vol.2, 1892 | 원문 직접 읽음 | 89-90쪽: 온전한 난간벽은 3층 한 곳뿐, 고정 구멍 | https://archive.org/stream/remainsofancient02middiala/remainsofancient02middiala_djvu.txt |
| Durm, Die Baukunst der Etrusker / der Römer, 1905 | 원문 직접 읽음 | 672쪽 부근(콜로세움 절): 2층 난간 높이 1.00 m | https://archive.org/stream/diebaukunstdere00durmgoog/diebaukunstdere00durmgoog_djvu.txt |
| 고르디아누스 3세 메달 사진 | 도판 직접 봄 | 위 두 층 아치에 인물 | reference/photos/pa_medaglione_Gordiano.jpg (로컬) |

### 반대 증거

- 재질: Colagrossi가 인용한 Grisar는 대리석과 청동을 함께 든다. 유물 몸통은 대리석이지만 아치 조각상이라고 증명되지는 않았다.
- 난간벽 높이는 기존 자료끼리 충돌한다(S26 거의 바닥, S25 약 0.7, S24 1.2~1.4 m). Durm과 Colagrossi의 1.0 m가 서로 독립인지 모른다.
- Guazzesi 등은 상설 조각상이 아니라고 보았다(Visconti 1851 주석이 전함).
- 동전은 80년대와 3세기 것이라 140년의 모습을 직접 보여 주지는 않는다.

### 모델 권고값

- 난간벽 윗면을 회랑 바닥에서 0.6 -> 1.0 m로 올리는 것을 검토(C).
- 받침 폭 1.1~1.35 m, 돌출은 기존 값 유지, 윗면은 난간 윗면과 같거나 조금 높게.
- 인물 2.3 m(범위 2.0~2.6) 유지. 흰 대리석, 접합부에 금속 장부.
- 유형 6~8종을 섞되 이름을 붙이지 말고 X_statue_*로 표시. 옷 입은 남녀 입상 60~70%, 나체 신상 나머지(비율은 X).
- 사두마차는 축 출입구 위 2층.

### 확인 못 한 것

- 하테리 부조를 직접 보지 못함
- Elkins 논문들과 Legrottaglie 2008 미확인
- Taylor-Cresy 도판의 받침 폭 숫자 판독 불가

## 3. 4층 청동 방패, 돛대, 차양

### 답

- 방패: 4층 큰 창이 없는 칸 한가운데에 고정 구멍이 남아 있다. 네 개는 원을 그리고, 두 개는 맨 아래 구멍 양옆에 수평으로 놓인다. Colagrossi는 이를 둥근 방패에 월계관을 두르고 아래에 끈을 묶은 것으로 읽었다.
- 지름: 양옆 구멍이 받침돌 세 개 사이 두 틈의 가운데, 곧 큰 창 옆선과 같은 수직선에 있다. 큰 창 폭이 1.72 m(Colagrossi)~2.04 m(Desgodetz)이므로 고정 원의 지름은 약 1.7~2.0 m다. 관까지 넣으면 더 크다.
- 배치: 구멍은 큰 창 없는 모든 칸에 있지 않다. 동전에는 둥근 것과 네모난 것이 섞여 있다.
- 돛대: 칸당 3개, 모두 240개. 받침돌 홈에 발을 세우고 코니스 구멍을 지난다. 단면 상한은 0.38~0.40 m 각. 전체 길이를 알려 주는 고대 자료나 유구는 없다.
- 차양: 가운데가 열린 형태라는 데 읽은 자료들이 대체로 일치하고, 줄과 천의 구성은 모두 학설이다.

### 등급

| 항목 | 등급 |
|---|---|
| 둥근 방패가 창 없는 칸에 있었음 | B |
| 지름 약 2.0 m | C |
| 월계관과 끈 | C |
| 받침돌 240개, 관통 구멍 | B |
| 돛대 굵기 상한 0.38~0.40 m | B |
| 돛대 길이 | X (S15 모형 값만 C) |
| 차양 구성 | X |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Colagrossi, L'Anfiteatro Flavio, 1913 | 원문 직접 읽음 | 45-47쪽(구멍 직접 관찰), 257-264쪽(배치), 90-91쪽(차양) | https://archive.org/stream/lanfiteatroflavi00colauoft/lanfiteatroflavi00colauoft_djvu.txt |
| Mattingly, BMC Roman Empire II, 1930, Titus 190 | 원문 직접 읽음 | 262쪽: 4층 일곱 칸에 "globes, squares" | https://archive.org/stream/coinsofromanempi00matt_0/coinsofromanempi00matt_0_djvu.txt |
| Donaldson, Architectura Numismatica, 1859, no.79 | 원문 직접 읽음 | 295쪽: 원판만, 또는 네모와 원 번갈아 | https://archive.org/stream/architecturanumi00dona/architecturanumi00dona_djvu.txt |
| 고르디아누스 3세 메달 사진 | 도판 직접 봄 | 4층에 둥근 것이 줄지어 보임 | reference/photos/pa_medaglione_Gordiano.jpg (로컬) |
| Desgodetz, Les édifices antiques de Rome, 1682, 콜로세움 도판 I~III | 도판 직접 봄 | 도판의 받침돌과 구멍: 1 pi 2¾ po = 0.399 m 각 | reference/surveys/desgodetz_0268, 0271, 0275.png (로컬) |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 원문 직접 읽음 | 53-54쪽: 15인치 각 = 0.381 m | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |
| Middleton, The Remains of Ancient Rome, vol.2, 1892 | 원문 직접 읽음 | 102-103쪽: 코니스 구멍 약 14피트 아래 받침돌, 안쪽에도 짝 돛대, 아레나 위는 열림 | https://archive.org/stream/remainsofancient02middiala/remainsofancient02middiala_djvu.txt |
| Parker, The Archaeology of Rome VII, 1876 | 원문 직접 읽음 | 23-24쪽: 돛대가 벽 위로 20피트(6.1 m) 이상 | https://archive.org/stream/TheArchaeologyOfRomeV7/TheArchaeologyOfRomeV7_djvu.txt |

### 반대 증거

- Nibby는 clipei를 코니스 위 장식으로 보았다(Colagrossi 46쪽이 전함).
- 4층 벽은 3세기에 다시 쌓았으므로 지금 남은 구멍이 140년 상태라는 보장이 없다.
- Parker는 돛대 높이의 근거를 대지 않았다.
- Colagrossi의 황제 초상 방패 11개·13개설은 추정이다.

### 모델 권고값

- 방패 지름 2.0 m 유지, 둘레에 폭 0.15~0.2 m 월계관과 아래쪽 끈을 더하는 안(C/X).
- 방패 중심은 큰 창 중심 높이와 맞춘다(X). 고정 자리 6곳.
- 칸 배치는 "창 없는 칸마다 하나"를 기본으로 하되 X로 표시한다.
- 돛대 굵기 0.36~0.38 m. 길이는 현행 9.4 m 유지(C). 받침돌 윗면 43.11, 코니스 윗면 48.27이라 벽 위 노출은 약 4.2 m. Parker 값을 쓰면 전체 약 11.3 m이므로 범위를 8.5~11.5로 넓힌다.
- 코니스 구멍은 0.40 m 각, 프리즈와 아키트레이브에도 같은 폭의 홈.

### 확인 못 한 것

- Graefe, Vela erunt(1979) 원문
- 구멍이 있는 칸 번호: 원문 스캔 글자가 XIII인데 남은 외벽 범위로 보아 XXIII의 오독일 수 있음
- 양각 도안의 내용

## 4. 축 출입구 돌출 현관(protiro)

### 답

- 네 축 출입구 모두에 기둥이 받치는 돌출 현관이 있었다고 Beste-Rea가 동전과 하테리 부조로 말한다. 그 위 사두마차는 "아마도"다.
- 북쪽: 홈이 파인 파보나체토(프리기아 대리석) 기둥 조각과 흰 대리석 엔타블레이처 조각, 계단이 끊긴 자리가 확인되었다. 동쪽: 기둥 두 개짜리 현관을 2010~2011년에 유물로 일부 복원했다.
- 높이: 북쪽 아치 위 외벽 코니스가 다음 층 바닥까지 통째로 없다는 관찰로 보아, 현관 지붕은 1층 엔타블레이처 높이(약 10.5 m)에 맞물렸다고 보는 것이 자연스럽다(추론).

### 등급

| 항목 | 등급 |
|---|---|
| 현관이 있었음 | B |
| 파보나체토 기둥, 흰 대리석 엔타블레이처(북쪽) | B |
| 기둥 두 개 | C |
| 높이 약 10.5 m | X |
| 돌출 깊이 | X |
| 사두마차 | B(동전), 위치는 C |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Beste & Rea, Colosseo. Il podio e il palco dell'imperatore, RM 128, 2022, 336-358 | 원문 직접 읽음 | 350쪽 §25와 주 49 | https://publications.dainst.org/journals/rm/article/download/4033/7689 (doi 10.34780/izc6-l6zf) |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 원문 직접 읽음 | 49쪽(북쪽 아치 폭 16피트 4인치 = 4.98 m), 61-62쪽 | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 도판 직접 봄 | 도판 CXXIX A~D: 바닥, 계단, 기둥 받침, 홈 단면 | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |
| Colagrossi, L'Anfiteatro Flavio, 1913 | 원문 직접 읽음 | 44쪽: 기둥 조각 둘, 끊긴 계단, 사라진 코니스 | https://archive.org/stream/lanfiteatroflavi00colauoft/lanfiteatroflavi00colauoft_djvu.txt |
| Middleton, The Remains of Ancient Rome, vol.2, 1892 | 원문 직접 읽음 | 88-89쪽: 계단이 멈추고 대리석 기둥이 선 평평한 면 | https://archive.org/stream/remainsofancient02middiala/remainsofancient02middiala_djvu.txt |
| Visconti 1851 주석(Lucangeli 모형 해설) | 원문 직접 읽음 | 8쪽: 단축 쪽 문에 파보나체토 기둥과 대리석 코니스, 사두마차 대리석 받침 | reference/sources/web/ws1.txt (로컬) |
| Notizie degli scavi di antichità, 1895 | 원문 직접 읽음 | 원형극장 부근 출토: 지름 0.80 m 파보나체토 홈 기둥 조각, 지름 0.80 m 받침 | https://archive.org/stream/notiziedegliscav1895accauoft/notiziedegliscav1895accauoft_djvu.txt |
| 고르디아누스 3세 메달 사진 | 도판 직접 봄 | 오른쪽에 박공 달린 아치 구조물이 따로 있음 | reference/photos/pa_medaglione_Gordiano.jpg (로컬) |

### 반대 증거

- Middleton은 이 기둥을 티투스 욕장으로 이어지는 주랑의 시작으로 보았다(89쪽). Guattani는 처음에 다리로 여겼다.
- 메달 오른쪽의 박공 구조물이 현관인지 다른 건물인지는 논란이 있다.
- 지름 0.80 m 조각이 현관에서 나왔다는 증명은 없다. 맨 위 회랑 기둥일 수도 있다.

### 모델 권고값

- 기둥 2개, 파보나체토, 홈 있음, 지름 0.80 m(C). 코린토식 비례 10배면 기둥 높이 약 8 m(X), 낮은 받침대를 더해 엔타블레이처를 1층과 맞춘다.
- 기둥 중심 간격 약 6.7~7.3 m(출입구 폭 4.98 m 양옆, X). 돌출은 기둥 중심이 벽에서 1.5~2 m(X).
- 지붕 윗면 약 10.5 m = 2층 바닥, 그 위 2층 아치 앞에 사두마차(동전).
- 단축 쪽(북·남)은 화려하게, 장축 쪽(동·서)은 같은 틀에 단순하게(X).
- 전체를 X_entrance_porch로 이름 붙인다.

### 확인 못 한 것

- Rea 1988b·1999·2001, Hesberg 2022의 치수
- 알베르티나 Az Rom 30의 16세기 도면(엔타블레이처와 받침 그림)
- Taylor-Cresy 도판의 돌출 숫자 판독 불가

## 5. 아레나 포디움

### 답

- 벽: 트래버틴 블록 두께 1.05 m, 앞뒤를 대리석판으로 덮었다. 높이는 포디움 앞 통로(ambulacro V) 바닥에서 약 3.20 m로 복원된다(Golvin은 3.60 m).
- 깊이 5.15 m에 넓은 단 5개(각 약 1.0 m), 계단 12곳(폭 약 2 m). 포디움과 첫 관람석 사이에 약 0.90 m 단차가 있어 낮은 벽(balteus) 자리로 본다. 앞 통로 폭 1.65 m.
- 난간·그물: 확정 증거가 없다. Beste-Rea는 (가) 포디움 벽에서 내민 그물, (나) 앞쪽 옹벽 위 울타리 두 안을 함께 제시한다.
- 황제석: 단축 북쪽 끝이 유력하다. 약 10.5 x 4.10 m 단, 약 2.80 m 기둥이 받치고 대리석으로 덮었으며 계단 14단으로 올랐다. 원로원석보다 높고, 지붕이나 천개를 덮었을 가능성이 크다.
- 좌석: 대리석.

### 등급

| 항목 | 등급 |
|---|---|
| 벽 재질·두께 1.05 m | A |
| 벽 높이 3.20 m | C (유구에서 계산한 복원값, Golvin 3.60과 충돌) |
| 단 5개·깊이 5.15 m | C |
| 황제석 크기 | C (복원값) |
| 황제석이 북쪽 | C (학설 갈림) |
| 울타리 형태 | X |
| 좌석 대리석 | B |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Beste & Rea, Colosseo. Il podio e il palco dell'imperatore, RM 128, 2022, 336-358 | 원문 직접 읽음 | 336-358쪽, 특히 §§25-29, 그림 15·25-28 | https://publications.dainst.org/journals/rm/article/download/4033/7689 (doi 10.34780/izc6-l6zf) |
| Middleton, The Remains of Ancient Rome, vol.2, 1892 | 원문 직접 읽음 | 95-97쪽: 높이 약 12피트(3.66 m), 대리석, 낮은 앞 벽과 금속 그물 | https://archive.org/stream/remainsofancient02middiala/remainsofancient02middiala_djvu.txt |
| Platner, Topography and Monuments of Ancient Rome, 1911 | 원문 직접 읽음 | 332-333쪽: 약 4 m, 놋쇠 난간, 황제석 북쪽 | https://archive.org/stream/topographymonume00platiala/topographymonume00platiala_djvu.txt |
| Colagrossi, L'Anfiteatro Flavio, 1913 | 원문 직접 읽음 | 53, 78쪽: 코니스에 난간 구멍, 청동 난간 | https://archive.org/stream/lanfiteatroflavi00colauoft/lanfiteatroflavi00colauoft_djvu.txt |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 원문 직접 읽음 | 60쪽: 대리석 좌석 높이 17인치(0.43 m), 깊이 2피트 5인치(0.74 m) | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |

### 반대 증거

- 난간 구멍: Colagrossi와 Lanciani는 코니스에 있다고 하고, Beste-Rea는 고정 흔적이 없다고 한다. 최근 직접 조사인 뒤쪽을 우선한다.
- 황제석 남쪽설: Colagrossi, Golvin, Richardson, Jacopi(콤모두스 통로 근거).
- Middleton은 포디움을 벽돌 표면 콘크리트로 적었다. Beste-Rea의 트래버틴과 다르다(안쪽 벽과 앞벽을 달리 가리켰을 수 있다).

### 모델 권고값

- podium_h 3.75 -> 3.6(범위 3.2~3.75) 검토. 3.20은 통로 바닥 기준이므로 모델의 아레나 바닥 기준으로 환산하기 전에는 그대로 넣지 않는다.
- 앞면은 밝은 대리석판, 굽과 코니스 몰딩. 벽 두께 1.05 m.
- 단은 5개, 깊이 1.0 m로 바꿀지 검토(현행 podium_step 깊이 1.63과 충돌).
- 울타리는 (나) 앞쪽 낮은 벽 위 목재·금속 그물로 하고 X_fence로 표시. 앞벽은 포디움 벽에서 약 1.4 m 앞.
- 황제석은 북쪽 10.5 x 4.1 m, 원로원석보다 높게, 천개는 X.
- 일반석 0.43 x 0.74 m는 S15·S9 값(0.41 x 0.73)과 맞는다.

### 확인 못 한 것

- 아레나 바닥과 통로 바닥의 높이 차
- 대리석 종류
- 황제석 지붕 모양

## 6. 외벽 도색과 회랑 색

### 답

- 외벽: 칠하거나 회를 발랐다는 물증을 찾지 못했다. 맨 트래버틴으로 두는 것이 가장 안전하다.
- 회랑: 흰색과 붉은색 회벽은 근거가 튼튼하다. 관중 회랑은 "흰색과 붉은색으로만 회칠"(Beste-Rea), 2층 회랑은 "짙은 붉은색", 중간층은 "짙은 붉은색 또는 핏빛"(Taylor-Cresy의 목격).
- 붉은 띠: 아래는 붉고 위는 흰 배치와 그 경계 높이를 적은 자료는 찾지 못했다.
- 축 출입구와 황제 통로는 색과 금을 입힌 부조 스투코, 벽은 대리석. 3층 안쪽 벽은 색 대리석판.

### 등급

| 항목 | 등급 |
|---|---|
| 외벽 맨 트래버틴 | C (반대 추정 있음) |
| 회랑 흰색과 붉은색 | B |
| 2층 회랑 짙은 붉은색 | B |
| 붉은 띠의 높이 | X |
| 출입구 스투코 | B |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Beste & Rea, Colosseo. Il podio e il palco dell'imperatore, RM 128, 2022, 336-358 | 원문 직접 읽음 | 339쪽 주 9: "solamente intonacate di bianco e rosso" | https://publications.dainst.org/journals/rm/article/download/4033/7689 (doi 10.34780/izc6-l6zf) |
| Taylor & Cresy, Architectural Antiquities of Rome, vol.2, 1821-22 | 원문 직접 읽음 | 50-53쪽 | reference/surveys/cresy_*.png, reference/sources/web/cresy_taylor_colosseum.txt (로컬) |
| Middleton, The Remains of Ancient Rome, vol.2, 1892 | 원문 직접 읽음 | 89쪽 주 2(외벽 스투코 추정), 91-92쪽(볼트 스투코, 벽돌면 전체 회칠) | https://archive.org/stream/remainsofancient02middiala/remainsofancient02middiala_djvu.txt |
| Lanciani, Ruins and Excavations of Ancient Rome, 1897 | 원문 직접 읽음 | 378-379쪽: 북쪽 통로의 칠하고 금 입힌 스투코 | https://archive.org/stream/ruinsexcavations00lanc/ruinsexcavations00lanc_djvu.txt |
| Colagrossi, L'Anfiteatro Flavio, 1913 | 원문 직접 읽음 | 41쪽 부근: 안쪽 둘째 회랑 트래버틴에 붓글씨 | https://archive.org/stream/lanfiteatroflavi00colauoft/lanfiteatroflavi00colauoft_djvu.txt |
| 콜로세움 공원 누리집, 회랑 채색 | 검색 요약(원문 미확인) | 회랑 회벽은 주로 붉은색과 흰색 | https://colosseo.it/en/ |
| AP 2013-01-18 통로 복원 보도 | 검색 요약(원문 미확인) | 2013년 통로에서 붉은색, 검은색, 녹색, 파란색 벽화. 남은 채색면 1% 미만 | https://www.washingtontimes.com/news/2013/jan/18/colosseum-cleaning-yields-old-frescos-graffiti/ |

### 반대 증거

- Middleton은 외벽 전체가 "아마도" 흰 스투코로 덮였을 것이라 했다. 흔적을 든 것이 아니라 거친 기둥머리에서 추론한 것이다.
- 2013년 벽화는 보도에서 3세기로 적혀 140년 색의 근거로 약하다.

### 모델 권고값

- 외벽은 스투코 없이 밝은 새 트래버틴.
- 1·2층 회랑과 중간층: 벽 짙은 붉은색, 볼트 흰색. 1층 외벽 기둥과 벽기둥은 맨 트래버틴 유지(X).
- 위아래로 나눈 붉은 띠를 쓰려면 X_dado로 표시. 높이는 근거 없음.
- 축 출입구 볼트에는 스투코 격자와 부분 채색·금.

### 확인 못 한 것

- 회벽 안료 분석 보고
- 공원 측 2022~2026년 회랑 복원 보고서
- 공원 누리집 문구는 검색 요약으로만 봄

## 7. 티투스 욕장 앞 회랑, 테라스, PORTICVS

### 답

- 1895년에 나온 것은 벽돌 기둥에 벽돌 반기둥을 붙이고 아치로 이은 큰 회랑이다. 기둥 7개, 트래버틴 받침, 뒷벽은 7.10 m 뒤. 콜로세움에서 29.50 m(100 로마피트) 떨어져 장축과 나란하다. 보고자는 욕장의 정면으로 보았고, 1세기 마지막 수십 년으로 연대를 잡았다.
- 기둥 사이 거리는 평균 4.30 m다. 현재 모델의 7.25 m는 원래 기둥 간격이 아니다. 뒤 시기에 덧댄 기둥과 그 짝으로 길 위에 새로 세운 기둥 사이의 평균 거리로 읽힌다(길을 덮은 후대 회랑의 폭일 가능성이 크다). 처음과 끝 기둥은 조금 앞으로 나오고 옆 기둥과 10 m 떨어진다.
- 반기둥 지름, 아치 폭, 받침 띠 높이가 콜로세움 1층과 거의 같다고 적었다.
- 테라스는 팔라디오 기준으로 콜로세움 둘레 길보다 17.50 m 높다(다른 자료 약 18 m).

### 등급

| 항목 | 등급 |
|---|---|
| 재료·기둥 수·거리 | A |
| 원래 기둥 사이 4.30 m(수치) | A |
| 중심 간격 약 6.6~6.7 m | C (4.30 + 기둥 폭 약 2.3~2.4) |
| 테라스 높이 17.5~18 m | C (둘 다 팔라디오 도면 계통일 수 있음) |
| 욕장 정면이라는 해석 | C |
| 회랑 층수·총높이·마감 | X |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Notizie degli scavi di antichità, 1895 | 원문 직접 읽음 | 101-102쪽(4월: 포장, 경계석), 201-205쪽(6월: 회랑), 226-229쪽(7개 기둥, 뒤 시기 기둥) | https://archive.org/stream/notiziedegliscav1895accauoft/notiziedegliscav1895accauoft_djvu.txt |
| Lanciani, Ruins and Excavations of Ancient Rome, 1897 | 원문 직접 읽음 | 363-365쪽: 팔라디오 도면의 17.50 m와 계단 | https://archive.org/stream/ruinsexcavations00lanc/ruinsexcavations00lanc_djvu.txt |
| Platner, Topography and Monuments of Ancient Rome, 1911 | 원문 직접 읽음 | 453-454쪽: 약 18 m, 기둥 6개, 욕장 105 x 120 m, 욕장용인지 광장 둘레 회랑인지 미정 | https://archive.org/stream/topographymonume00platiala/topographymonume00platiala_djvu.txt |
| Mattingly, BMC Roman Empire II, 1930, Titus 190 | 원문 직접 읽음 | 262쪽: 원형극장 오른쪽에 두 층 회랑 건물 | https://archive.org/stream/coinsofromanempi00matt_0/coinsofromanempi00matt_0_djvu.txt |
| 위키백과 Baths of Titus(영, 이) | 위키백과 본문 직접 읽음(2차) | 18 m, 125 x 120 m | https://en.wikipedia.org/wiki/Baths_of_Titus , https://it.wikipedia.org/wiki/Terme_di_Tito |

### 반대 증거

- Platner는 이 회랑이 욕장 진입부인지 콜로세움 광장을 두른 회랑인지 정하지 않았다.
- 색 대리석을 흉내 낸 칠은 4세기 말~5세기 벽의 것이다. 원래 마감으로 쓰면 안 된다.
- 팔라디오는 폐허에서 많은 부분을 짐작해 그렸다고 Lanciani가 밝힌다. 욕장 앞 회랑의 두 층과 10칸은 약한 근거다.

### 모델 권고값

- tools/titus.py의 PORTICVS: 간격 7.25 -> 6.65 m, 기둥 8 -> 7개, 양 끝 칸만 기둥 사이 10 m, 뒷벽 7.10 m, 콜로세움에서 29.50 m, 장축과 나란히.
- 재료는 벽돌 기둥과 벽돌 반기둥, 트래버틴 받침. 흰 스투코 마감은 X. 콜로세움 1층 치수를 복사하는 것은 근거 있음.
- 동전을 따르면 두 층, 유구만 따르면 한 층. 한 층을 확정, 위층은 X로 둔다.
- 테라스 높이 17.5~18 m 유지.
- 경계석: 1.73 m 높이, 폭 0.70 m, 간격 3.40 m, 윗면 둥글고 콜로세움 쪽에 사각 구멍 8개. 포장 폭 17.70 m. 현행 cippus 값(0.55, 0.35, 1.75)의 폭과 두께를 고친다.

### 확인 못 한 것

- 4.30 m가 기둥 사이 빈 폭인지 중심 간격인지 원문이 못박지 않음. 아치 폭이 콜로세움 1층(4.42 m)과 거의 같다는 서술에 맞추어 빈 폭으로 읽음
- 경계석 두께(원문 스캔 글자가 깨져 약 0.60 m로만 읽힘)
- 팔라디오 원도면(RIBA)
- 회랑 높이와 지붕

## 8. 서기 140년경 주변: 신전, 거상, 메타 수단스

### 답

- 베누스와 로마 신전: 121년 착공, 135년 봉헌, 141년 무렵 완공으로 널리 적힌다. 140년에는 겉모습이 거의 선 마무리 단계로 두는 것이 무난하다. 기단 145 x 100 m, 신전은 7단 위, 앞기둥 10개, 흰 대리석 기둥 지름 약 1.8 m, 둘레 회랑은 회색 이집트 화강암.
- 콜로세움 쪽 기단은 매우 높고, 넓은 계단이 아니라 작은 계단 두 개만 있었다. 지금 보이는 앱스와 볼트는 307년 이후 막센티우스 것이다.
- 거상: 하드리아누스가 옮긴 뒤라 콜로세움 북서쪽에 서 있어야 한다. 태양신, 빛살 관. 콤모두스의 헤라클레스 개조(2세기 말) 전이다. 높이 약 30~37 m로 자료가 갈린다.
- 메타 수단스: 원뿔 분수. 티투스 동전(80~81년)에 이미 나온다. 벽돌·콘크리트 심에 대리석 덮개, 아래쪽에 벽감, 꼭대기에 꽃봉오리 모양 장식.

### 등급

| 항목 | 등급 |
|---|---|
| 신전 기단 145 x 100 m | C |
| 신전 형식·재료 | C |
| 140년 마무리 단계 | C |
| 거상 위치·태양신 모습 | B |
| 거상 높이 | C (30.3~36.6 m) |
| 거상 받침 7 m 각 | C (충돌) |
| 메타 수단스 존재·원뿔 | B |
| 메타 높이 17~18 m | C |
| 수반 폭 16 m가 140년 것 | X |

### 출처

| 자료 | 확인 방식 | 위치 | 주소 |
|---|---|---|---|
| Platner, Topography and Monuments of Ancient Rome, 1911 | 원문 직접 읽음 | 317-318쪽(신전), 335쪽(거상 31.5 m, 받침 7 m 각; 메타 심 높이 9 m, 밑지름 5 m) | https://archive.org/stream/topographymonume00platiala/topographymonume00platiala_djvu.txt |
| Lanciani, Ruins and Excavations of Ancient Rome, 1897 | 원문 직접 읽음 | 190-191쪽: 거상 30.5 m, 빛살 7개 각 6.68 m, 받침은 벽돌면 콘크리트에 대리석 | https://archive.org/stream/ruinsexcavations00lanc/ruinsexcavations00lanc_djvu.txt |
| Middleton, The Remains of Ancient Rome, vol.2, 1892 | 원문 직접 읽음 | 109-110쪽(거상 119피트), 349-350쪽(메타: 벽감, 가운데 관 구멍 2피트 3인치) | https://archive.org/stream/remainsofancient02middiala/remainsofancient02middiala_djvu.txt |
| Donaldson, Architectura Numismatica, 1859, no.79 | 원문 직접 읽음 | 297쪽: 벽감 셋, 원뿔, 백합 모양 꼭대기 | https://archive.org/stream/architecturanumi00dona/architecturanumi00dona_djvu.txt |
| Mattingly, BMC Roman Empire II, 1930, Titus 190 | 원문 직접 읽음 | 262쪽: 티투스 동전에 메타 | https://archive.org/stream/coinsofromanempi00matt_0/coinsofromanempi00matt_0_djvu.txt |
| 고르디아누스 3세 메달 사진 | 도판 직접 봄 | 왼쪽에 메타와 빛살 관을 쓴 거상 | reference/photos/pa_medaglione_Gordiano.jpg (로컬) |
| 위키백과 Colossus of Nero(영, 이) | 위키백과 본문 직접 읽음(2차) | 높이 여러 설, 받침 11 m(이탈리아어판) | https://en.wikipedia.org/wiki/Colossus_of_Nero , https://it.wikipedia.org/wiki/Colosso_di_Nerone |
| 위키백과 Meta Sudans(영, 이) | 위키백과 본문 직접 읽음(2차) | 높이 17~18 m, 수반 폭 16 m, 깊이 1.4 m | https://en.wikipedia.org/wiki/Meta_Sudans , https://it.wikipedia.org/wiki/Meta_Sudans |
| 이탈리아어 위키백과 Tempio di Venere e Roma | 위키백과 본문 직접 읽음(2차) | 121/135/141년, 145 x 100, 110 x 53 m | https://it.wikipedia.org/wiki/Tempio_di_Venere_e_Roma |
| ancient-history-sites, Meta Sudans | 검색 요약(원문 미확인) | 원뿔 지름 약 7 m | https://www.ancient-history-sites.com/sites/meta-sudans/ |

### 반대 증거

- Lanciani와 Platner는 남아 있던 둥근 수반을 콘스탄티누스 시대 것으로 본다. 현재 모델의 폭 16 m 수반은 140년에 맞지 않을 수 있다.
- 거상 받침: Platner의 7 m 각은 헐리기 전 남은 부분일 수 있다. 약 17.6 x 14.75 m라는 값은 제 기억에 있을 뿐 자료로 확인하지 못했으므로 쓰지 않는다.
- 신전 완공을 140~145년으로 보는 견해도 있다(검색 요약).

### 모델 권고값

- 신전: 기단 콜로세움 쪽에 넓은 계단을 넣지 말고 양쪽 작은 계단 둘. 회랑 기둥 회색 화강암, 본체 흰 대리석, 금빛 기와. 앱스와 볼트는 빼고 평지붕 틀.
- 거상: 청동(금도금은 Middleton의 서술, C), 몸 높이 31.5 m(범위 30~37), 빛살 7개, 대리석 받침. 받침 크기는 X.
- 메타: 높이 17 m, 밑지름 약 7 m(C), 아래 벽감, 꼭대기 장식, 흰 대리석. 수반은 폭을 줄이거나 X로 표시.

### 확인 못 한 것

- Panella 1996(메타 수단스 발굴), Lega(거상), Barattolo·Cassatella(신전) 원문
- 거상 받침의 현대 실측
- 영어 위키백과 신전 문서는 429로 거절되어 다시 요청하지 않음

## 도판 라이선스

plates/의 네 장은 Desgodetz(1682)와 Taylor-Cresy(1821-22) 도판을 잘라낸 것. 저작권 보호 기간이 끝난 저작물. 원본은 reference/surveys/의 스캔(기존 보관본). 대조용이며 텍스처로 쓰지 않음. Beste-Rea 2022 도판은 "All rights reserved"라 링크만 남김.

## 접속하지 못한 곳

- penelope.uchicago.edu
- digi.ub.uni-heidelberg.de
- colosseo.it
- britishmuseum.org
- royalacademy.org.uk
- dome.mit.edu
- persee.fr
- openedition.org
- archive.org의 쪽 이미지·내려받기 서버
- en.wikipedia.org 신전 문서(429)

## 주의

- archive.org 본문은 기계 판독 글자라 숫자가 틀릴 수 있음. 쪽 번호는 판독 본문의 쪽 표시로 정함
- WebSearch 결과는 요약만 본 것이라 등급의 근거로 쓰지 않음
