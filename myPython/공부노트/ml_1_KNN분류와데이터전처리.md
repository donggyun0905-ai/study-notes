# ml-1. 머신러닝 첫걸음 — K-최근접 이웃 분류, 훈련/테스트 세트, 표준화

교재는 「혼자 공부하는 머신러닝+딥러닝」 흐름(도미/빙어 → 농어 → 생선 7종 → 과일 사진)을 따릅니다.
코드: [ml/1-3.py](../ml/1-3.py) · [2-1.py](../ml/2-1.py) · [2-2.py](../ml/2-2.py) · [2-2_fruit.py](../ml/2-2_fruit.py) (과제: [2-2_fruit_과제.txt](../ml/2-2_fruit_과제.txt)) · [Learning(러닝)의 종류.txt](<../ml/Learning(러닝)의 종류.txt>)

---

## 0. 러닝의 종류

| 종류 | 정답을 주나 | 하는 일 | 예 |
|---|---|---|---|
| 지도학습 — **분류** | O | 정해진 범주 중 하나 고르기 | 도미냐 빙어냐, 수박이냐 사과냐 |
| 지도학습 — **회귀** | O | 숫자 하나 맞히기 | 농어 무게, 배추 가격, 판매량 |
| 비지도학습 — 군집 | X | 비슷한 것끼리 묶기 | 쇼핑몰 고객 세그먼트(모아몰), 과일 사진 |
| 비지도학습 — 차원 축소 | X | 특성 수 줄이기 | 5과목 → 문과/이과 능력 2개, PCA |
| 강화학습 | 점수만 | 시도 → 점수 → 최대화 | 미로 찾기 |

용어: **특성(feature)** = 입력(길이, 무게), **타깃(target)** = 정답(도미 1 / 빙어 0)

## 1. 첫 모델 — 1-3.py

```python
fish_data = [[l, w] for l, w in zip(length, weight)]   # [[길이, 무게], ...] ← sklearn이 원하는 2차원
fish_target = [1] * 35 + [0] * 14                        # 도미 1, 빙어 0

kn = KNeighborsClassifier()       # 기본 이웃 5개
kn.fit(fish_data, fish_target)    # 훈련
kn.score(fish_data, fish_target)  # 1.0 (정확도 100%)
kn.predict([[30, 600]])           # [1] → 도미
```

**KNN의 원리**: 새 점에서 가장 가까운 K개 이웃을 보고 **다수결**. 사실상 "훈련"은 데이터를 저장해 두는 것뿐입니다.

`n_neighbors=49`(전체)로 하면 정확도 0.714 = 35/49. 무조건 다수인 도미만 답하게 됩니다 → K가 너무 크면 의미 없음.

## 2. 훈련 세트와 테스트 세트 — 2-1.py

> 훈련에 쓴 데이터로 시험을 보면 점수가 당연히 높다. **본 적 없는 데이터**로 평가해야 공정하다.

### 실수 1: 앞에서 35개 / 뒤에서 14개로 나눔

```python
train_input = fish_data[:35]   # 전부 도미
test_input  = fish_data[35:]   # 전부 빙어
kn.score(test_input, test_target)   # 0.0 !!
```

도미만 배우고 빙어 시험을 본 것 — **샘플링 편향**. 그래서 섞어야 합니다.

```python
np.random.seed(42)            # 실행할 때마다 같은 순서로 섞이게
index = np.arange(49)
np.random.shuffle(index)
train_input = input_arr[index[:35]]
```

### 정석: train_test_split + stratify — 2-2.py

```python
from sklearn.model_selection import train_test_split
train_input, test_input, train_target, test_target = train_test_split(
    fish_data, fish_target, stratify=fish_target, random_state=42)
```

- 기본 25%를 테스트로 (49개 → 36 / 13)
- `stratify=타깃` — 도미:빙어 비율을 훈련·테스트에서 똑같이 유지 (데이터가 적을수록 중요)
- `random_state=42` — 결과 재현용 seed

## 3. 스케일 문제와 표준화 — 2-2.py, 2-2_fruit.py

### 이상한 결과

| 실습 | 새 데이터 | 예측 | 실제 |
|---|---|---|---|
| 2-2.py | 길이 25cm, 무게 150g | 빙어 | 도미 |
| 2-2_fruit.py | 애플수박 지름 18cm, 1500g | 사과 | 수박 |

`kn.kneighbors()`로 이웃을 찍어 보면 원인이 보입니다.

```python
distance, indexs = kn.kneighbors([[18, 1500]])
train_target[indexs]   # [[1. 0. 0. 0. 0.]] → 수박 1, 사과 4 → 다수결로 사과
```

**무게(수백~수천)가 지름(수~수십)보다 숫자가 훨씬 커서 거리 계산이 사실상 무게만 봅니다.** `plt.xlim(0, 14000)`으로 x축을 y축과 같은 범위로 맞추면 점들이 일직선으로 보여 확실히 드러납니다.

### 해결: 표준점수(z 점수)

```python
mean = np.mean(train_input, axis=0)     # 열(특성)별 평균
std  = np.std(train_input, axis=0)      # 열별 표준편차
train_scaled = (train_input - mean) / std
new_scaled   = ([18, 1500] - mean) / std     # ← 새 데이터도 '훈련 세트의' mean, std로!
test_scaled  = (test_input - mean) / std     # ← 테스트도 마찬가지
kn.fit(train_scaled, train_target)
kn.predict([new_scaled])     # [1.] 수박 ✔
```

> **왜 테스트 세트를 자기 평균으로 표준화하면 안 되나** (과제 질문) — 자로 재는 것과 같습니다. 훈련 때 쓴 자(평균·표준편차)와 다른 자로 테스트를 재면 같은 값이 다른 숫자가 되어, 모델이 배운 기준과 어긋납니다.

`numpy` 브로드캐스팅 덕분에 `(45, 2) 배열 - (2,) 배열`이 **각 열에서 그 열 평균을 빼는** 계산이 됩니다.

### sklearn 도구로 (과제 도전 / 4-1.py)

```python
from sklearn.preprocessing import StandardScaler
ss = StandardScaler()
ss.fit(train_input)                 # 평균·표준편차 계산은 훈련 세트로만
train_scaled = ss.transform(train_input)
test_scaled  = ss.transform(test_input)
```

> 4-1.py는 `ss.fit(fish_input)`으로 **전체 데이터**에 fit했습니다. 테스트 세트 정보가 기준에 섞이는 것(데이터 누수)이라, 원칙대로는 `train_input`에 fit해야 합니다.

---

## 이럴 땐 이렇게 — 분류 기본 템플릿

```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier

X_tr, X_te, y_tr, y_te = train_test_split(X, y, stratify=y, random_state=42)
ss = StandardScaler().fit(X_tr)
model = KNeighborsClassifier().fit(ss.transform(X_tr), y_tr)
print(model.score(ss.transform(X_te), y_te))
print(model.predict(ss.transform([[18, 1500]])))
```

| 증상 | 의심 |
|---|---|
| 테스트 점수 0.0 | 훈련/테스트가 한쪽 클래스로 쏠림 → 섞기, stratify |
| 분명한 것도 틀림 | 특성 스케일 차이 → 표준화 |
| 실행할 때마다 점수가 다름 | `random_state` 지정 |
