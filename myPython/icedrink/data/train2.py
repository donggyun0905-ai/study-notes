# data/train2.py :  train.py에 파생 특성 2개 (주말 여부, 18℃를 넘은 만큼)를 더해 점수를 개선한 버전


import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# 데이터 불러오기
data = pd.read_csv('icedrink.csv')
# print(len(data)) # 6153
# [date, weekday, temp_max_c, discomfort_index, precip_mm, precip_prob_est, sales_ice_americano, sales_beer, sales_icecream]
# print(data.head(0))

# 파생 특성 만들기
# weekend:  토, 일이면 1, 월~금이면 0 (요일 0~6 숫자 대신 '주말이냐 아니냐'만 알려줌)
# heat:  18℃보더 몇 더 더운지 (18℃ 이하면 0) ->  18℃부터 판매량이 가파으게 오르는 '꺽인 모양'을 표현
data['weekend'] = (data['weekday'] >= 5).astype(int) # astype: True -> 1, False -> 0으로 바꿈
data['heat'] = (data['temp_max_c'] - 18).clip(lower=0) # 최고기온 - 18: 0보다 작으면 0이고 크면 18을 뺀 값.
# print(data[['temp_max_c', 'heat', 'weekday', 'weekend']].head())

# 입력(x): 최고기온, 불괘지수, 강수확율, 주말여부, 18℃ 넘은 만큼
x_data = data[['temp_max_c', 'discomfort_index', 'precip_prob_est', 'weekend', 'heat']].values
# 정답(y): 아이스 아메리카노, 맥주, 아이스크림 판매량 (3개를 한번에 예측)
y_data = data[['sales_ice_americano', 'sales_beer', 'sales_icecream']].values


# 학습세트와 테스트 세트 8:2 분할
x_train, x_test, y_train, y_test = (
    train_test_split(x_data, y_data, test_size=0.2, random_state=42))

# 선형회귀 모델 생성
lr = LinearRegression()
# 모델 학습
lr.fit(x_train, y_train)

# 모델의 예측값 수행
y_pred = lr.predict(x_test)
# print(y_pred[:5])

# 학습 점수 vs 테스트 점수
# print(f'학습점수: {lr.score(x_train, y_train):.3f}') # 1차: 0.744, 2차: 0.974
# print(f'테스트 점수: {lr.score(x_test, y_test):.3f}') # 1차: 0.742, 2차: 0.972

# 모델평가: MSE(작을수록 좋음), R²(1에 가까울수록 좋음)
mse = mean_squared_error(y_test, y_pred)
print(f'손실비용(MSE): {mse}')                                #1차: 868.3, 2차: 99.5
print(f'모델 점수(R²): {lr.score(x_test, y_test):.3f}') #2차: 0.742, 2차: 0.972

# 학습된 모델 저장
import joblib
joblib.dump(lr, '../model/saved_model2.pkl')
print('학습된 모델을 저장하였습니다.')




























