# 3-2.py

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

# 문제. k-최근접 이웃 회귀 모델(n_neighors=3)로 농어의 길이 28, 50, 100의 무게를 예측
from sklearn.model_selection import train_test_split
# 훈련세트와 테스트세트
train_input, test_input, train_target, test_target =\
    train_test_split(perch_length, perch_weight, random_state=42)
# 훈련세트와 테스트세트 2차 배열
train_input = train_input.reshape(-1, 1)
test_input = test_input.reshape(-1, 1)

from sklearn.neighbors import KNeighborsRegressor
knr = KNeighborsRegressor(n_neighbors=3)
knr.fit(train_input, train_target)
prdiction_28 = knr.predict([[28]])
prdiction_50 = knr.predict([[50]])
prdiction_100 = knr.predict([[100]])
# print('길이 28의 무게: ' , prdiction_28) #  [275.]
# print('길이 50의 무게: ' , prdiction_50) # [1033.33333333]
# print('길이 100의 무게: ' , prdiction_100) # [1033.33333333]

# 길이 50cm의 이웃들 리턴
distance, indexs = knr.kneighbors([[50]])
# print('50의 이웃들: ', distance, indexs) # [[6. 7. 7.]] [[34  8 14]]

# 길이 100cm의 이웃들 리턴
distance, indexs = knr.kneighbors([[100]])
# print('100의 이웃들: ', distance, indexs) # [[56. 57. 57.]] [[34  8 14]]

plt.scatter(train_input, train_target)
plt.scatter(train_input[indexs], train_target[indexs], marker='D')
plt.scatter(28, prdiction_28, marker='s')
plt.scatter(50, prdiction_50, marker='v')
plt.scatter(100, prdiction_100, marker='^')
plt.xlabel('length')
plt.ylabel('weight')
# plt.show()

'''
선형회귀(LinearRegression - 방정식): 주어진 테이터 기반으로 독립변수와 종속변수 사이의 선형관계를
모델링하는 머신러닝 알고리즘. 데이터의 패턴을 직선으로 근사하여 예측.
y(예측값) = w1(가중치)x1(입력값) + w2(가중치)x2(입력값) + w3(가중치)x3(입력값)... + b(절편)
절편(편향 bias): x좌표가 0일때 y좌표 예측값
'''

from sklearn.linear_model import LinearRegression
lr = LinearRegression()
# 훈련 -> 모델이 생성 -> 공식을 만든다
lr.fit(train_input, train_target)
prdiction_28 = lr.predict([[28]])
prdiction_50 = lr.predict([[50]])
prdiction_100 = lr.predict([[100]])
# print('길이 28의 무게: ' , prdiction_28) #  [383.46141403]
# print('길이 50의 무게: ' , prdiction_50) # [1241.83860323]
# print('길이 100의 무게: ' , prdiction_100) # [3192.69585141]

# 농어무게(y) = a * x(농어길이) + b(절편)
# coef_: 모델의 기울기(회계변수), intercept_: 절편 (x=0일때 y값을 의미)
# print('a: ' , lr.coef_, 'b: ', lr.intercept_) # a:  [39.01714496] b:  -709.0186449535474
# y = 39.01714496*길이 -709.0186449535474
# print(39.01714496*50 -709.0186449535474) # 길이가 50일때: 1241.8386030464528


plt.clf()
plt.scatter(train_input, train_target)
# 선횡회귀 모델의 예측 직선을 시각화
# x가 15일때 y값은 15*lr.coef_+lr.intercept_
# x가 50일때 y값은 15*lr.coef_+lr.intercept_
# plt.scatter([15, 50], [15*lr.coef_+lr.intercept_, 50*lr.coef_+lr.intercept_])
plt.scatter([15, 100], [15*lr.coef_+lr.intercept_, 50*lr.coef_+lr.intercept_])
# plt.scatter(50, prdiction_50, marker='v')
plt.scatter(100, prdiction_100, marker='v')
plt.xlabel('length')
plt.ylabel('weight')
# plt.show()

# 훈련세트와 데스트세트의 점수 비교
# 0.9398463339976041 > 0.824750312331356 <- 과대적합
# print(lr.score(train_input, train_target)) # 0.9398463339976041
# print(lr.score(test_input, test_target)) # 0.824750312331356 <- 개선의 여지 보임

# 1차 방정식으로 데이터 가진 패턴을 충분히 설명하지 못할때 2차 방정식을 사용하여 예측

# column_stack: 1차원 배열을 열(column)로 쌓아 2차원 배열을 만드는 함수
arr1 = np.array([1, 2, 3])
arr2 = np.array([4, 5, 6])
arr3 = np.array([7, 8, 9])
result = np.column_stack((arr1, arr2, arr3))
# print(result)

# 다형 선형회귀(Polynomial Regression): 모델은 따로 있는게 아니고 직선보다는 곡선을 만들고 음수값 방지.
# 무게 = a * 길이² + b * 길이 + c

train_poly = np.column_stack((train_input**2, train_input))
test_poly = np.column_stack((test_input**2, test_input))

lr = LinearRegression()
lr.fit(train_poly, train_target)

# 예측: 길이 50cm 농어에 대한 예측. 2차원 배열이기 때문에 [[x^2, x]]
# print(lr.predict([[50**2, 50]])) # [1573.98423528] (선형회귀: [1241.83860323])
# 무게 = a * 길이² + b * 길이 + c
#a: 1.01433211, b: -21.55792498, c: 116.0502107827827
# print(lr.coef_, lr.intercept_)

# 예측: 길이 100cm 농어에 대한 예측
# print(lr.predict([[100**2, 100]])) # [8103.57880667]  (선형회귀: [3192.69585141])

# 모델의 평가
print(lr.score(train_poly, train_target)) # 0.9706807451768623
print(lr.score(test_poly, test_target)) # 0.9775935108325122

plt.clf()

# 15에서 100까지 배열을 만듬
point = np.arange(15, 100)
plt.scatter(train_input, train_target)
# 15에서 49까지 2차 방정식 그래프: 원래는 점선(미적분)이지만 이어진 라인처럼 보인다.
plt.plot(point, point**2-21.6*point+116)
plt.scatter([50], [1574], marker='v')
plt.scatter([100], [8103], marker='^')
plt.show()























