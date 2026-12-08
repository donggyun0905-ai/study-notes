# 2-2.py

import numpy as np
import matplotlib.pyplot as plt
from sklearn.neighbors import KNeighborsClassifier
import matplotlib

# 한글 폰트 설정
matplotlib.rcParams['font.family'] = 'Malgun Gothic'   # 맑은 고딕
matplotlib.rcParams['axes.unicode_minus'] = False    # 마이너스 깨짐 방지

fish_length = [25.4, 26.3, 26.5, 29.0, 29.0, 29.7, 29.7, 30.0, 30.0, 30.7, 31.0, 31.0,
                31.5, 32.0, 32.0, 32.0, 33.0, 33.0, 33.5, 33.5, 34.0, 34.0, 34.5, 35.0,
                35.0, 35.0, 35.0, 36.0, 36.0, 37.0, 38.5, 38.5, 39.5, 41.0, 41.0, 9.8,
                10.5, 10.6, 11.0, 11.2, 11.3, 11.8, 11.8, 12.0, 12.2, 12.4, 13.0, 14.3, 15.0]

fish_weight = [242.0, 290.0, 340.0, 363.0, 430.0, 450.0, 500.0, 390.0, 450.0, 500.0, 475.0, 500.0,
                500.0, 340.0, 600.0, 600.0, 700.0, 700.0, 610.0, 650.0, 575.0, 685.0, 620.0, 680.0,
                700.0, 725.0, 720.0, 714.0, 850.0, 1000.0, 920.0, 955.0, 925.0, 975.0, 950.0, 6.7,
                7.5, 7.0, 9.7, 9.8, 8.7, 10.0, 9.9, 9.8, 12.2, 13.4, 12.2, 19.7, 19.9]

# 1차원 배열을 열 단위로 쌓아서 2차원 배열 리턴 함수
n = np.column_stack(([1, 2, 3], [4, 5, 6]))
# print(n)
'''
[[1 4]
 [2 5]
 [3 6]]
'''
fish_data = np.column_stack((fish_length, fish_weight))
# 2차 배열 [[length  weight]]
# print(fish_data)
'''
[[  25.4  242. ]
 [  26.3  290. ]
 [  26.5  340. ]
'''
# concatenate: 여러 배열을 1차원으로 이어 붙이는 함수
fish_target = np.concatenate((np.ones(35), np.zeros(14)))
# print(fish_target)

from sklearn.model_selection import train_test_split
train_input, test_input, train_target, test_target = (
    # stratify(계층화): fish_target: 도미와 빙어 비율을 동일 및 가깝게 유지(2.5 : 1)
    train_test_split(fish_data, fish_target, stratify = fish_target, random_state=42))

# print(train_input.shape, test_input.shape) # (36, 2) (13, 2)
# print('train_input: ', train_input )
# print('test_input: ', test_input )
# print('train_target: ', train_target )
# print('test_target: ', test_target )

kn = KNeighborsClassifier()
kn.fit(train_input, train_target)
score = kn.score(test_input, test_target)
# print('score:', score) # score: 1.0

n = kn.predict([[25, 150]])
# print('n: ', n) # [0.] <- 빙어

plt.scatter(train_input[:, 0], train_input[:, 1])
plt.scatter(25, 150, marker='^')
plt.xlabel('Fish Length')
plt.ylabel('Fish Weight')
# plt.show()
plt.clf()  # 현재 그래프의 내용을 지움

# kneighbors: 가장 가까운 거리랑 index 5개 리턴
distance, indexs = kn.kneighbors([[25, 150]])
# print('distance: ', distance)
# print('index: ', indexs)

plt.scatter(train_input[:, 0], train_input[0:, 1], label='Train Set')
plt.scatter(25, 150, marker='^')
plt.scatter(train_input[indexs, 0], train_input[indexs, 1], marker='D', label='Nearest Neighbors')
plt.xlabel('Fish Length')
plt.ylabel('Fish Weight')
plt.legend()
# plt.show()

# Data Processing(데이터 전처리): 알고리즘(모델) 제대로 학습 할 수 있도록 적합한 형태로 가공하는 과정

# x 좌표를 기준(스케일 맞추기)
plt.xlim(0, 1000)
# plt.show()

# StandardScaler(표준화)를 하는 이유는 모델이 특성(feature)의 스케일(값의 범위)에 영향을 받지 않도록 하기 위한 작업
# 표준점수(z 점수): 특성 - 평균 /표준편차
mean = np.mean(train_input, axis = 0) # axis =0은 열방향 평균값, axis = 1 행에 대한 평균
# print('mean: ', mean) # [ 27.29722222 454.09722222]

std = np.std(train_input, axis = 0) # 표준편차
# print('std: ', std) # [  9.98244253 323.29893931]

# scaled: 크기나 범위가 조정된 상태
train_scaled = (train_input - mean) / std
# print('train_scaled: ', train_scaled)
'''
[[ 0.24070039  0.14198246]
 [-1.51237757 -1.36683783]
 [ 0.5712808   0.76060496]
'''

new_scaled = ([25, 150] - mean) / std
# print('new_scaled: ', new_scaled) # [-0.23012627 -0.94060693]

plt.clf() # 기존에 data 초기화

plt.scatter(train_scaled[:, 0], train_scaled[0:, 1], label='Train Set')
plt.scatter(new_scaled[0], new_scaled[1], marker='D', label='New Data Point')
plt.xlabel('Fish Length')
plt.ylabel('Fish Weight')
plt.legend()
# plt.show()

# 다시 훈련
kn.fit(train_scaled, train_target)
test_scaled = (test_input - mean) / std
score = kn.score(test_scaled, test_target)
print('score: ', score) # score:  1.0

new_predict = kn.predict([new_scaled])
print('새로운 예측: ', new_predict) # [1.] <- 도미

# 가까운 이웃 5개 리턴
distance, indexs = kn.kneighbors([new_scaled])

plt.clf()
plt.scatter(train_scaled[:, 0], train_scaled[0:, 1], label='Train Set')
plt.scatter(new_scaled[0], new_scaled[1], marker='D', label='New Data Point')
plt.scatter(train_scaled[indexs, 0], train_scaled[indexs, 1], label='Nearest Neighbors')
plt.xlabel('Fish Length')
plt.ylabel('Fish Weight')
plt.legend()
plt.show()





































