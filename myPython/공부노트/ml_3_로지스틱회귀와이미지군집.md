# ml-3. 다중 분류와 로지스틱 회귀 / 비지도학습 — 과일 사진

코드: [ml/4-1.py](../ml/4-1.py) (생선 7종 분류, 로지스틱 회귀) · [ml/6-1.py](../ml/6-1.py) (과일 사진 300장, 비지도학습 맛보기) · 데이터 [ml/fruits300.npy](../ml/fruits300.npy)

---

## 1. 다중 분류 — 생선 7종 (4-1.py)

```python
fish = pd.read_csv('https://bit.ly/fish_csv')    # 159마리
fish_input  = fish[['Weight', 'Length', 'Diagonal', 'Height', 'Width']].to_numpy()
fish_target = fish[['Species']].to_numpy()       # 2차원 (159, 1)
train_target = train_target.ravel()              # sklearn 타깃은 1차원이어야 함 → 펼침
```

> `fish['Species']`(대괄호 하나) → Series(1차원), `fish[['Species']]`(대괄호 둘) → DataFrame(2차원). 처음부터 대괄호 하나로 꺼냈으면 `ravel()`이 필요 없습니다.

```python
kn = KNeighborsClassifier(n_neighbors=3)
kn.fit(train_scaled, train_target)          # 훈련 0.891 / 테스트 0.85
kn.classes_                                  # ['Bream' 'Parkki' 'Perch' ...] ← 알파벳순
kn.predict_proba(test_scaled[:5])            # 클래스별 확률
```

이웃이 3개라 확률은 0, 1/3, 2/3, 1 네 가지뿐입니다. 더 부드러운 확률이 필요해서 로지스틱 회귀로 넘어갑니다.

## 2. 로지스틱 회귀 — 이름만 회귀, 실제는 분류

```
z = a×무게 + b×길이 + c×대각선 + d×높이 + e×두께 + f     ← 선형 회귀와 같은 식
φ = 1 / (1 + e^(−z))                                       ← 시그모이드: z를 0~1로 눌러 확률로
```

| z | φ | 해석 |
|---|---|---|
| 큰 음수 | 0에 가까움 | 음성 클래스 |
| 0 | 0.5 | 경계 |
| 큰 양수 | 1에 가까움 | 양성 클래스 |

### 이진 분류 (도미 vs 빙어만)

```python
bream_smelt_indexs = (train_target == 'Bream') | (train_target == 'Smelt')   # 불리언 인덱싱
lr = LogisticRegression()
lr.fit(train_scaled[bream_smelt_indexs], train_target[bream_smelt_indexs])

decisions = lr.decision_function(train_bream_smelt[:5])   # z 값
# [-5.97  3.53 -5.22 -4.20 -6.01]
from scipy.special import expit
expit(decisions)      # 시그모이드 = predict_proba의 두 번째 열(Smelt 확률)과 같음
# [0.0025 0.9715 0.0054 0.0148 0.0025]
```

양성 클래스는 `classes_`의 **두 번째**(알파벳순 뒤쪽) = Smelt. z가 양수면 빙어입니다.

## 3. 비지도학습 맛보기 — 과일 사진 (6-1.py)

정답(타깃) 없이 사진만 주고 "비슷한 것끼리" 찾아보는 실습입니다.

```python
fruits = np.load('fruits300.npy')     # (300, 100, 100) — 흑백 100×100 사진 300장
# 0~99 사과, 100~199 파인애플, 200~299 바나나
plt.imshow(fruits[0], cmap='gray_r')  # gray_r: 반전 — 배경 흰색, 물체 검게
```

### 사진 → 숫자 한 줄

```python
apple = fruits[:100].reshape(-1, 100 * 100)   # (100, 10000) — 사진 1장 = 픽셀 10000개짜리 한 행
```

### axis 감 잡기

| | 계산 방향 | 결과 |
|---|---|---|
| `np.mean(apple, axis=1)` | 행마다(가로) | 사진 1장의 **평균 밝기** → 100개 |
| `np.mean(apple, axis=0)` | 열마다(세로) | 픽셀 위치별 100장 평균 → 10000개 = **평균 사진** |

- `plt.hist(axis=1 결과)` — 바나나는 평균 밝기로 구분되지만 사과·파인애플은 겹침
- `axis=0` 결과를 `reshape(100, 100)`해서 그리면 각 과일의 "평균 얼굴"이 나옴

### 평균 사진과 가장 가까운 100장 찾기

```python
abs_diff = np.abs(fruits - banana_mean)          # 300장 각각 − 평균 바나나 (브로드캐스팅)
abs_mean = np.mean(abs_diff, axis=(1, 2))        # 사진마다 차이 평균 → 300개
banana_index = np.argsort(abs_mean)[:100]        # 차이가 작은 순서로 100개의 인덱스
```

10×10 서브플롯으로 찍어 보면 대부분 바나나입니다. 정답을 안 알려줬는데 비슷한 사진을 골라냈다 → 이게 **군집**의 아이디어. 실제로는 평균 사진을 미리 알 수 없으므로, 그걸 자동으로 찾는 알고리즘이 **K-평균(KMeans)** 이고, 모아몰 고객 세그먼트에서 그대로 씁니다 ([project_2](./project_2_모아몰_고객세그먼트.md)).

---

## 이럴 땐 이렇게

| 상황 | 방법 |
|---|---|
| 분류 결과를 확률로 | `predict_proba()` (열 순서는 `classes_`) |
| 로지스틱 회귀의 z 값 | `decision_function()` |
| 여러 조건 OR로 행 고르기 | `(a == 'X') \| (a == 'Y')` (괄호 필수, `or` 아님) |
| 이미지 배열을 모델 입력으로 | `reshape(-1, 가로*세로)` |
| 작은 순서 인덱스 | `np.argsort(arr)[:n]` |
