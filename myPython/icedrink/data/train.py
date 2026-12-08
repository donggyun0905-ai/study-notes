# data/train.py : 날씨와 요일로 음료 · 빙과류 하루 판매량을 예측하는 모델 학습 · 저장
'''

음료/빙과류 일별 판매량 예측 모델 학습.

입력 특성(사용자 명세):
    - temp_max_c       : 일 최고 기온(℃)
    - discomfort_index : 불쾌지수
    - precip_prob_est  : 강수 확률(0~100)
    - precip_mm        : 강수량
    - weekday          : 요일 (Mon=0 ... Sun=6)

예측 타깃: sales_ice_americano, sales_beer, sales_icecream

pip install numpy
pip install pandas
pip install scikit-learn
'''

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# 데이터 불러오기
data = pd.read_csv('icedrink.csv')
# print(len(data)) # 6153
# [date, weekday, temp_max_c, discomfort_index, precip_mm, precip_prob_est, sales_ice_americano, sales_beer, sales_icecream]
# print(data.head(0))


# 입력(x): 최고기온, 불괘지수, 강수확율, 요일 (월:0...일:6)
x_data = data[['temp_max_c', 'discomfort_index', 'precip_prob_est', 'weekday']].values
# 정답(y): 아이스 아메리카노, 맥주, 아이스크림 판매량 (3개를 한번에 예측)
y_data = data[['sales_ice_americano', 'sales_beer', 'sales_icecream']].values
# print(x_data[:5]) # [[-2.9  33.65  0.    4.  ]...
# print(y_data[:5]) # [[ 72  40  12]...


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
# print(f'학습점수: {lr.score(x_train, y_train):.3f}') # 0.744
# print(f'테스트 점수: {lr.score(x_test, y_test):.3f}') # 0.742

# 모델평가: MSE(작을수록 좋음), R²(1에 가까울수록 좋음)
mse = mean_squared_error(y_test, y_pred)
print(f'손실비용(MSE): {mse}')                                # 868.3
print(f'모델 점수(R²): {lr.score(x_test, y_test):.3f}') # 0.742

# 학습된 모델 저장
import joblib
joblib.dump(lr, '../model/saved_model.pkl')
print('학습된 모델을 저장하였습니다.')




























