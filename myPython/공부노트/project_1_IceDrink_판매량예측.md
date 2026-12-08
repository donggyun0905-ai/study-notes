# project-1. IceDrink — 날씨로 음료·빙과류 판매량 예측 (선형 회귀 + Flask)

배운 것(선형 회귀 → 모델 저장 → Flask 서비스)을 처음으로 한 프로젝트에 연결한 실습입니다. 같은 구조의 앞선 예제가 배추 가격 예측(Vegita, 교안 `배추가격예측_학습교안.pdf`, 데이터 [vegita/price data.csv](../vegita/price%20data.csv))입니다.
코드: [icedrink/](../icedrink/) (자세한 실행법은 [icedrink/README.md](../icedrink/README.md))
교안: `음료빙과류_판매량예측_학습교안.pdf`

---

## 1. 전체 흐름

```
[데이터]  scripts/build_icedrink_csv.py  → data/icedrink.csv (2010-01-01 ~ 2026-11-05, 6,153일)
             Open-Meteo 기상 + 합성 판매량
   │
[학습]    data/train.py  → model/saved_model.pkl      (joblib.dump)
   │
[확인]    data/testing.py — 저장한 모델을 다시 불러 예측해 봄
   │
[서비스]  server.py — 서버 시작 시 모델 1번 로딩 → 폼 입력 → predict → 카드 3개 + 요일별 막대
```

## 2. 학습 — train.py

```python
x_data = data[['temp_max_c', 'discomfort_index', 'precip_prob_est', 'weekday']].values
y_data = data[['sales_ice_americano', 'sales_beer', 'sales_icecream']].values   # 타깃 3개

x_train, x_test, y_train, y_test = train_test_split(x_data, y_data, test_size=0.2, random_state=42)
lr = LinearRegression().fit(x_train, y_train)    # 타깃이 3열이어도 한 번에 학습됨 (다중 출력)
mean_squared_error(y_test, lr.predict(x_test))   # 868.3
lr.score(x_test, y_test)                          # R² 0.742
joblib.dump(lr, '../model/saved_model.pkl')
```

> **LinearRegression은 y가 여러 열이면 열마다 직선을 따로** 학습합니다. 모델 파일 하나로 아메리카노·맥주·아이스크림을 한꺼번에 예측하는 이유.

## 3. 개선 — train2.py (특성 공학)

점수가 0.742에 머문 이유를 생각해 보면:

| 원래 특성 | 문제 | 새 특성 |
|---|---|---|
| `weekday` (0~6) | 선형 모델은 "일요일(6)이 월요일(0)의 6배"처럼 숫자 크기로 해석 | `weekend` = 토·일이면 1 |
| `temp_max_c` | 추울 땐 거의 안 팔리다가 **18℃부터 가파르게** 오름 — 직선 하나로 못 그림 | `heat` = max(기온 − 18, 0) |

```python
data['weekend'] = (data['weekday'] >= 5).astype(int)          # True/False → 1/0
data['heat']    = (data['temp_max_c'] - 18).clip(lower=0)     # 18℃ 이하는 0
```

| | MSE | R² |
|---|---|---|
| 버전 1 (train.py) | 868.3 | 0.742 |
| 버전 2 (train2.py) | 99.6 | **0.972** |

**모델은 그대로 `LinearRegression`, 바꾼 건 입력뿐**입니다. ml-2의 다항 회귀(길이² 추가)와 같은 생각 — "꺾인 모양을 특성으로 만들어 주면 직선 모델도 곡선을 표현한다". `graph.py`가 두 버전의 MSE·R²를 막대그래프로 비교합니다.

## 4. 서비스 — server.py / server2.py

```python
model = joblib.load('./model/saved_model.pkl')   # 요청마다가 아니라 서버 시작 때 1번

week_x = np.array([[temp_max, discomfort_index, precip_prob, d] for d in range(7)])
week_pred = model.predict(week_x)            # 같은 날씨로 월~일 7일치 한 번에
week_pred = np.clip(week_pred, 0, None)      # 판매량은 음수일 수 없으니 0으로 자름
```

- 불쾌지수를 비우면 상대습도로 계산: `0.81T + 0.01RH(0.99T − 14.3) + 46.3` (`make_features`)
- 둘 다 비우면 에러 메시지와 함께 **입력값을 유지한 채** 폼을 다시 보여 줌 (`form=request.form`)
- 버전 2 서버는 입력을 받아 `weekend`, `heat`를 **서버에서 똑같이 계산**해 넣어야 함 — 학습 때와 예측 때 특성 만드는 코드가 다르면 조용히 틀린 값이 나옴
- 화면: Tailwind Play CDN. `server.py`, `server2.py` 둘 다 포트 80이라 동시에 띄우려면 한쪽 포트 변경

## 5. 합성 데이터 — build_icedrink_csv.py

판매량은 실제 데이터가 없어 **기상은 진짜(Open-Meteo), 판매량은 규칙 + 무작위로 만든 가짜**입니다. 강수확률은 과거 기록에 없어서 강수량으로 추정(`22 × √강수량`, 최대 100)했습니다. 실행한 날까지 받아 오므로 다시 만들면 행 수와 점수가 조금 달라집니다. → 합성 데이터 만드는 법은 [project_3](./project_3_합성데이터만들기.md).

---

## 배운 점

1. 점수가 낮으면 모델부터 바꾸기 전에 **특성이 현실의 모양을 표현하는지** 본다
2. 학습(`train2.py`)과 서비스(`server2.py`)의 **특성 계산 코드를 같게** 유지해야 한다
3. 예측값을 화면에 내기 전에 상식 범위(음수 금지)로 자른다
