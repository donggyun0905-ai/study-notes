# 3-1.py

# 농어의 data: http://bit.ly/perch_data

import numpy as np
import matplotlib.pyplot as plt

# perch(농어): 56 data
perch_length = np.array([8.4, 13.7, 15.0, 16.2, 17.4, 18.0, 18.7, 19.0, 19.6, 20.0, 21.0,
       21.0, 21.0, 21.3, 22.0, 22.0, 22.0, 22.0, 22.0, 22.5, 22.5, 22.7,
       23.0, 23.5, 24.0, 24.0, 24.6, 25.0, 25.6, 26.5, 27.3, 27.5, 27.5,
       27.5, 28.0, 28.7, 30.0, 32.8, 34.5, 35.0, 36.5, 36.0, 37.0, 37.0,
       39.0, 39.0, 39.0, 40.0, 40.0, 40.0, 40.0, 42.0, 43.0, 43.0, 43.5,
       44.0])

perch_weight = np.array([5.9, 32.0, 40.0, 51.5, 70.0, 100.0, 78.0, 80.0, 85.0, 85.0, 110.0,
       115.0, 125.0, 130.0, 120.0, 120.0, 130.0, 135.0, 110.0, 130.0,
       150.0, 145.0, 150.0, 170.0, 225.0, 145.0, 188.0, 180.0, 197.0,
       218.0, 300.0, 260.0, 265.0, 250.0, 250.0, 300.0, 320.0, 514.0,
       556.0, 840.0, 685.0, 700.0, 700.0, 690.0, 900.0, 650.0, 820.0,
       850.0, 900.0, 1015.0, 820.0, 1100.0, 1000.0, 1100.0, 1000.0,
       1000.0])

# print('농어 길이 평균:', np.mean(perch_length)) # 27.892857142857142
# print('농어 무게 평균:', np.mean(perch_weight)) # 382.23928571428576

# 특성(feature): perch_length, 목표(target): perch_weight

# 그래프
plt.scatter(perch_length, perch_weight)
plt.xlabel('length')
plt.ylabel('weight')
plt.show()

from sklearn.model_selection import train_test_split

# 코드에 마지막 \ 있다면 다음줄까지 코드가 이어짐.
train_input, test_input, train_target, test_target =\
    train_test_split(perch_length, perch_weight, random_state=42)

# print(len(train_input), len(test_input)) # 42(학습용세트) 14(테스트세트)
# print('train_input:', train_input) # [19.6 22.  18.7 17.4 36...
# print('test_input:', test_input) # [ 8.4 18.  27.5 21.3...

# numpy 1차 배열 -> 2차 배열
a = np.array([1, 2, 3, 4, 5])
b = a.reshape(-1, 1) # -1은 행(row)수를 자동계산하고, 열(1) 수를 1로 지정하여 (5, 1) 형태의 2차 배열로 변환
# print(b)

train_input = train_input.reshape(-1, 1)
test_input = test_input.reshape(-1, 1)
# print(train_input) # [[19.6] [22. ] [18.7]...
# print(test_input) # [[ 8.4] [18. ] [27.5]...

# K-최근접 이웃 회귀(Regression) 알고리즘(모델)
from sklearn.neighbors import KNeighborsRegressor

knr = KNeighborsRegressor(n_neighbors=5) # 기본값 5개
# fit: 모델을 훈련시키는 메소드
knr.fit(train_input, train_target) # (길이, 무게)
# 모델의 성능을 평가하여 점수 반환
score = knr.score(test_input, test_target)
# print('score: ', score) # 0.992809406101064 <- 회귀의 경우에는 정확한 점수를 맞추는 것은 거의 불가능

# prediction: 예측
test_prediction = knr.predict(test_input)
# print('test_input: ', test_input)
# print('test_target: ', test_target)
# print('test_prediction: ', test_prediction)

# mean_absolute_error: 평균 절대 오차 함수
from sklearn.metrics import mean_absolute_error
mae = mean_absolute_error(test_target, test_prediction)
# print('mae: ', mae) # 19.157142857142862 (농어무게가 19g 정도 오차 발생)

# 과대적합: 훈련세트 점수 >> 테스트 세트 점수
# 과소적합: 훈련세트 점수 << 테스트 세트 점수
# 0.9698823289099254 < 0.992809406101064 <--- 과소적합 <-- 조치: n_neighbors 5를 3로 수정
# 과대적합: 훈련데이어만 너무 잘 맞음 -> 이웃 수를 늘림
# 과소적합: 덜 학습됨 -> 이웃 수를 줄임
# print(knr.score(train_input, train_target)) # 0.9698823289099254
# print(knr.score(test_input, test_target)) # 0.992809406101064

# 이웃 5개의 평균은 값이 정확하지 않아서 3개로 수정하여 좀 더 가까운 데이터의 특징을 반영한 결과
knr.n_neighbors = 3
knr.fit(train_input, train_target)
# print(knr.score(train_input, train_target)) # 0.9804899950518966
# print(knr.score(test_input, test_target)) # 0.9746459963987609

## 확인문제: 매개변수가 예측에 미치는 영향을 시각적으로 이해
knr = KNeighborsRegressor()
x = np.arange(5, 45).reshape(-1, 1)
# print(x) # [[ 5] [ 6] [ 7]...[44]]
for n in [1, 3, 42]: # n_neighbors 설정
    knr.n_neighbors = n
    knr.fit(train_input, train_target)
    prediction = knr.predict(x) # 5 ~ 44사이의 길이를 무게로 예측
    plt.scatter(train_input, train_target, color='blue')
    plt.scatter(x, prediction, color='red')
    plt.title('n_neighbors = {}'.format(n))
    plt.xlabel('x')
    plt.ylabel('y')
    plt.show()














