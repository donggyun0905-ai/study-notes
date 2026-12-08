# data-1. numpy · pandas · matplotlib — 데이터 다루기 3종 세트

머신러닝 수업에 들어가기 전에 배운 세 라이브러리입니다. 뒤의 모든 ML 코드가 이 셋으로 되어 있습니다.
코드: [numpy_pandas/ex1.py](../numpy_pandas/ex1.py) (numpy) · [ex2.py](../numpy_pandas/ex2.py) (pandas) · [ex3.py](../numpy_pandas/ex3.py) (matplotlib)

| 라이브러리 | 한 줄 요약 | 핵심 자료형 |
|---|---|---|
| numpy | 숫자 배열을 **반복문 없이** 한꺼번에 계산 | `ndarray` |
| pandas | 엑셀 표처럼 **이름 붙은 행·열** 다루기 | `Series`(1열), `DataFrame`(표) |
| matplotlib | 그래프 그리기 | `plt.plot`, `plt.scatter` |

---

## 1. numpy — ex1.py

### 리스트로는 안 되는 것들

```python
x = [1, 2, 3]
# x.mean()              → 에러. 리스트에는 평균 메소드가 없음
x = np.array(x)
x.mean()                # 2.0

list1 = [[1, 11], [2, 12], [3, 13]]
# list1[:, 1]           → 에러. 리스트는 "열" 슬라이싱 불가
np.array(list1)[:, 1]   # [11 12 13] ← 두 번째 열 전체
```

`[:, 1]`은 **"모든 행(:)의 1번 열"** 입니다. ML 코드에서 `train_input[:, 0]`(길이), `train_input[:, 1]`(무게)로 산점도를 그릴 때 계속 나옵니다.

### shape · reshape

```python
np.array([1, 2, 3]).shape                  # (3,)   1차원, 요소 3개
np.array([[1, 2, 3], [4, 5, 6]]).shape     # (2, 3) 2행 3열
np.array([1, 3, 5, 7, 9, 11]).reshape(3, 2)
# [[ 1  3]
#  [ 5  7]
#  [ 9 11]]   ← 행 우선으로 채움
```

> `reshape(-1, 1)` — "열은 1개, 행은 알아서 계산". scikit-learn은 입력을 2차원으로 요구하므로 특성이 1개뿐일 때 반드시 씁니다 ([ml_2](./ml_2_회귀모델.md)).

### 요소별 연산 · 불리언 인덱싱

```python
np.array([1, 2, 3]) * np.array([4, 5, 6])   # [ 4 10 18] 같은 자리끼리 곱
np.sqrt([2, 3, 4])                          # 각 요소에 함수 적용

e = np.array([10, 20, 30, 40, 50, 60, 70])
e[[1, 3, 5]]     # [20 40 60]   인덱스 목록으로 뽑기
e > 50           # [F F F F F T T]
e[e > 50]        # [60 70]      조건에 맞는 것만
```

### 배열 만들기

| 함수 | 결과 |
|---|---|
| `np.ones((3, 4))` / `np.zeros(...)` | 1(0)로 채운 3×4 |
| `np.arange(5, 45)` | 5 ~ 44 |
| `np.linspace(0, 12, 4)` | 0~12를 **균등하게 4개**: `[0. 4. 8. 12.]` |
| `np.column_stack((a, b))` | 1차원 두 개를 열로 세워 2차원으로 |
| `np.concatenate((a, b))` | 이어 붙이기 |

## 2. pandas — ex2.py

### Series: 이름표 붙은 1차원

```python
x = pd.Series([7, 3, 5, 8], index=['서울', '대구', '부산', '광주'])
x[['서울', '부산']]                  # 이름으로 꺼내기
x.reindex(sorted(x.index))           # 인덱스 가나다순 재정렬
```

**인덱스가 다른 Series끼리 더하면 같은 이름끼리만 더해집니다.**

```python
x = pd.Series([3, 8, 5, 9], index=['서울', '대구', '부산', '광주'])
y = pd.Series([2, 4, 5, 1], index=['대구', '부산', '서울', '대전'])
x + y                      # 광주·대전은 짝이 없어 NaN
x.add(y, fill_value=0)     # 짝이 없으면 0으로 보고 더함
```

### DataFrame: 표

```python
data = {'age': [23, 43, 12, 45], 'name': ['민준', '현우', '서연', '동현']}
df = pd.DataFrame(data)
df.head(3), df.tail(3)     # 앞/뒤 3행
df.iloc[1]                 # 두 번째 행 (위치 기준)
df.Second[[False, True, True, False, True]]   # True인 행만
```

ML 수업에서 실제로 쓴 형태:

```python
fish = pd.read_csv('https://bit.ly/fish_csv')            # 인터넷 CSV를 바로 읽기
fish_input = fish[['Weight', 'Length']].to_numpy()       # 필요한 열만 → numpy 배열
pd.unique(fish['Species'])                               # 중복 제거
df.to_csv('./data/olive.csv', encoding='utf-8-sig')       # 엑셀에서 한글 안 깨지게 저장
```

> `utf-8-sig` — 엑셀은 BOM이 없는 UTF-8 CSV를 CP949로 오해해 한글이 깨집니다. `-sig`가 BOM을 붙여 줍니다.

## 3. matplotlib — ex3.py

```python
import matplotlib.pyplot as plt
x = ['Mon', 'Tue', 'Wed', 'Thur', 'Fri', 'Sat', 'Sun']
plt.title('Le Petit Prince: Sold & Left')
plt.xlabel('Daily'); plt.ylabel('No. of Books Sold')
plt.plot(x, y1, label='Sold')
plt.plot(x, y2, label='On Shelves')
plt.legend(loc='upper right')
plt.show()
```

| 함수 | 용도 |
|---|---|
| `plt.plot(x, y, 'g^')` | 선/점. `'g^'` = 초록 삼각형, `'bo'` 파랑 원, `'r*'` 빨강 별 |
| `plt.scatter(x, y, marker='D')` | 산점도 (ML에서 가장 많이 씀) |
| `plt.hist(값, alpha=0.5)` | 분포 (6-1.py 과일 밝기 비교) |
| `plt.axis([0, 6, 0, 30])` / `plt.xlim(0, 14000)` | 축 범위 |
| `plt.cla()` / `plt.clf()` | 현재 그래프 지우기 / 그림 전체 초기화 |
| `fig, axs = plt.subplots(1, 3)` | 한 창에 그래프 여러 개 |

---

## 이럴 땐 이렇게

| 상황 | 코드 |
|---|---|
| 리스트 두 개를 [[a, b], ...] 표로 | `np.column_stack((a, b))` |
| 특성이 1개인데 sklearn이 2차원 달라고 함 | `arr.reshape(-1, 1)` |
| 열 평균 / 행 평균 | `np.mean(arr, axis=0)` / `axis=1` |
| CSV 읽어서 일부 열만 | `pd.read_csv(f)[['a', 'b']].to_numpy()` |
| 그래프 한글 깨짐 | [00_개발환경](./00_개발환경_PyCharm과pip.md) 2절 |
