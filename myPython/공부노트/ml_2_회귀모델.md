# ml-2. 회귀 — KNN 회귀, 선형 회귀, 다항 회귀, 과대/과소적합

농어 길이로 무게를 예측합니다 (56마리).
코드: [ml/3-1.py](../ml/3-1.py) (KNN 회귀) · [3-2.py](../ml/3-2.py) (선형·다항 회귀) · [3-3.py](../ml/3-3.py) (특성 공학, PolynomialFeatures)

---

## 1. KNN 회귀 — 3-1.py

분류는 이웃의 **다수결**, 회귀는 이웃 타깃값의 **평균**입니다.

```python
train_input = train_input.reshape(-1, 1)   # 특성 1개 → (42,) 를 (42, 1)로. sklearn은 입력이 2차원이어야 함
knr = KNeighborsRegressor()                # 기본 이웃 5
knr.fit(train_input, train_target)
knr.score(test_input, test_target)         # 0.9928 ← 정확도가 아니라 결정계수 R²
```

### 평가 지표

| 지표 | 의미 | 좋은 값 |
|---|---|---|
| R² (결정계수) — `score()` | 평균으로 찍는 것보다 얼마나 나은가 | 1에 가까울수록 |
| MAE — `mean_absolute_error` | 예측이 평균 몇 g 틀리나 (19g) | 작을수록 |
| MSE — `mean_squared_error` | 오차 제곱 평균 (큰 오차에 벌점 큼) | 작을수록 (IceDrink에서 사용) |

### 과대적합 / 과소적합

| | 증상 | KNN에서 조치 |
|---|---|---|
| **과대적합** | 훈련 점수 ≫ 테스트 점수 (훈련 데이터만 외움) | 이웃 수 **늘림** (더 일반적으로) |
| **과소적합** | 훈련 < 테스트, 또는 둘 다 낮음 (덜 배움) | 이웃 수 **줄임** (더 세밀하게) |

```
n_neighbors=5 : 훈련 0.9699 < 테스트 0.9928   → 과소적합
n_neighbors=3 : 훈련 0.9805 > 테스트 0.9746   → 균형
```

`n_neighbors = 1, 3, 42`로 바꿔 예측선을 그려 보면 — 1은 모든 점을 따라 들쭉날쭉, 42(전체)는 평균 한 줄로 평평해집니다.

## 2. KNN의 한계 → 선형 회귀 — 3-2.py

```python
knr.predict([[50]])    # 1033
knr.predict([[100]])   # 1033  ← 50cm든 100cm든 같음!
```

가장 긴 훈련 농어가 44cm이니, 50cm든 100cm든 **가장 가까운 이웃 3마리가 똑같습니다.** KNN은 훈련 데이터 범위 밖을 예측하지 못합니다.

### 선형 회귀: 직선 공식을 학습

```python
lr = LinearRegression()
lr.fit(train_input, train_target)
lr.coef_, lr.intercept_     # [39.017]  -709.02
# 무게 = 39.017 × 길이 − 709.02
lr.predict([[50]])          # 1241.8
```

- `coef_` 기울기(가중치), `intercept_` 절편 — 끝에 `_`가 붙은 속성은 **학습으로 얻은 값**
- 문제: 길이가 짧으면 **무게가 음수**로 나옴 (직선이라서). 점수도 훈련 0.940 / 테스트 0.825로 아쉬움

### 다항 회귀: 특성에 제곱을 추가

```python
train_poly = np.column_stack((train_input ** 2, train_input))   # [길이², 길이]
lr.fit(train_poly, train_target)
lr.predict([[50 ** 2, 50]])      # 1573.98 — 예측할 때도 같은 모양 [[x², x]]으로
# 무게 = 1.014 × 길이² − 21.56 × 길이 + 116.05
```

훈련 0.9707 / 테스트 0.9776. 모델은 여전히 `LinearRegression`입니다 — **곡선 모양은 특성(길이²)을 만들어 넣어서** 얻은 것입니다. 이게 다음 절의 "특성 공학"입니다.

> **그래프 코드 버그 (3-2.py)** — `plt.scatter([15, 100], [15*lr.coef_+lr.intercept_, 50*lr.coef_+lr.intercept_])`에서 x는 100인데 y는 50으로 계산했습니다. 직선을 그리려면 `plt.plot([15, 50], [15*a+b, 50*a+b])`처럼 x와 y 계산값을 맞춰야 합니다.

## 3. 특성 공학 — 3-3.py

특성 3개(길이·높이·두께)를 `PolynomialFeatures`로 자동 조합합니다.

```python
poly = PolynomialFeatures(include_bias=False)   # 절편용 1 열은 LinearRegression이 알아서 하므로 제외
poly.fit(train_input)
train_poly = poly.transform(train_input)        # (42, 3) → (42, 9)
poly.get_feature_names_out()
# ['x0' 'x1' 'x2' 'x0^2' 'x0 x1' 'x0 x2' 'x1^2' 'x1 x2' 'x2^2']
test_poly = poly.transform(test_input)          # 테스트는 transform만 (fit은 훈련으로)
```

| degree | 특성 수 | 훈련 R² | 테스트 R² |
|---|---|---|---|
| 2 | 9 | 0.9903 | 0.9715 |
| 5 | 55 | 매우 높음 | 크게 떨어짐 → **과대적합** |

샘플(42개)보다 특성(55개)이 많으면 훈련 데이터를 통째로 외울 수 있습니다. 교재는 테스트 점수가 큰 음수까지 나오는데, 최신 scikit-learn은 내부 계산 방식이 바뀌어 극단값이 덜 나옵니다 (그래서 `pip install scikit-learn==1.8.0`으로 버전을 맞춰 봄). 어쨌든 결론은 같습니다 — **특성은 많을수록 좋은 게 아니다.** 다음 단계가 규제(릿지·라쏘)입니다.

---

## 이럴 땐 이렇게

| 상황 | 방법 |
|---|---|
| 특성 1개짜리 1차원 배열 | `.reshape(-1, 1)` |
| 훈련 범위 밖 값을 예측해야 함 | KNN 말고 선형 계열 |
| 직선으로 안 맞음 | 제곱·곱 특성 추가 (`PolynomialFeatures`) |
| 훈련 ≫ 테스트 | 특성 줄이기 / 규제 / (KNN) 이웃 늘리기 |
| 실제 프로젝트 적용 | IceDrink — 요일 대신 `weekend`, 기온 대신 `heat` 특성을 만들어 R² 0.742 → 0.972 ([project_1](./project_1_IceDrink_판매량예측.md)) |
