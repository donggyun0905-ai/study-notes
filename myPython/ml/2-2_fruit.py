# 2-2_fruit.py — 수박과 사과 분류 (데이터 전처리)

# Data Processing(데이터 전처리) : 알고리즘(모델)이 제대로 학습할 수 있도록 데이터를 알맞은 형태로 가공하는 과정

import numpy as np
import matplotlib.pyplot as plt
from sklearn.neighbors import KNeighborsClassifier

plt.rcParams['font.family'] = 'Malgun Gothic'   # 한글 깨짐 방지 (macOS: AppleGothic)
plt.rcParams['axes.unicode_minus'] = False

# 수박 36개 + 사과 24개 = 60개
fruit_diameter = [19.4, 20.6, 20.9, 21.0, 21.2, 21.8, 22.7, 22.9, 22.9, 23.2, 23.4, 23.6,
                  24.6, 24.7, 24.9, 25.3, 25.8, 26.2, 26.2, 26.5, 26.6, 26.7, 27.6, 27.7,
                  29.1, 29.5, 29.5, 29.9, 30.0, 30.6, 31.8, 32.3, 32.3, 32.5, 32.6, 32.7,
                  6.5, 6.6, 6.7, 7.1, 7.1, 7.2, 7.4, 7.4, 7.6, 7.8, 7.9, 8.0,
                  8.0, 8.6, 8.8, 8.9, 8.9, 9.2, 9.4, 9.4, 9.4, 9.6, 9.6, 9.7]

fruit_weight = [2390.0, 3170.0, 3260.0, 3040.0, 3530.0, 3990.0, 4290.0, 4120.0, 4620.0, 4500.0, 4620.0, 4970.0,
                4980.0, 5770.0, 5760.0, 6160.0, 5800.0, 6870.0, 6070.0, 6140.0, 7260.0, 7350.0, 8140.0, 7610.0,
                8470.0, 8330.0, 9510.0, 10050.0, 10370.0, 9860.0, 10920.0, 12470.0, 12870.0, 13500.0, 11600.0, 12540.0,
                126.0, 148.0, 147.0, 187.0, 184.0, 184.0, 217.0, 208.0, 233.0, 230.0, 249.0, 240.0,
                281.0, 302.0, 324.0, 322.0, 335.0, 410.0, 432.0, 384.0, 405.0, 435.0, 457.0, 452.0]


# column_stack : 1차원 배열이나 리스트들을 열 방향으로 쌓아 2차원 배열을 생성
n = np.column_stack(([1, 2, 3], [4, 5, 6]))
# print('n: ', n)   # [[1 4] [2 5] [3 6]]

# zip 으로 만든 리스트보다 대량 데이터 연산에 유리하고, 행과 열을 가진 numpy 배열이 바로 만들어진다
fruit_data = np.column_stack((fruit_diameter, fruit_weight))
# print('fruit_data: ', fruit_data[:3])   # [[  19.4 2390. ] [  20.6 3170. ] [  20.9 3260. ]]

fruit_target = np.concatenate((np.ones(36), np.zeros(24)))   # 수박 1 (36개), 사과 0 (24개)
# print('fruit_target: ', fruit_target)   # [1. 1. 1. ... 0. 0. 0.]

# train_test_split : 데이터를 섞고 나누는 과정을 비율에 맞추어 한 번에 처리해 주는 함수
from sklearn.model_selection import train_test_split
# 기본값으로 25%를 테스트 세트로 사용 (60개 → 훈련 45개, 테스트 15개)
# stratify=fruit_target : 수박과 사과의 비율(36:24 = 1.5:1)을 훈련·테스트 세트에서도 비슷하게 유지
train_input, test_input, train_target, test_target \
    = train_test_split(fruit_data, fruit_target, stratify=fruit_target, random_state=42)

# print(train_input.shape, test_input.shape)    # (45, 2) (15, 2) <- 45개 데이터, 2개 특성(열) : 지름, 무게
# print(train_target.shape, test_target.shape)  # (45,) (15,)
# print('test_target: ', test_target)           # 수박 9개, 사과 6개 (1.5:1 유지)

kn = KNeighborsClassifier()
kn.fit(train_input, train_target)
score = kn.score(test_input, test_target)
# print('score: ', score)   # score:  1.0

# 애플수박(지름 18cm, 무게 1500g) 예측
n = kn.predict([[18, 1500]])
# print('n: ', n)   # n:  [0.] <- 사과?! 수박인데 사과로 예측

plt.scatter(train_input[:, 0], train_input[:, 1])
plt.scatter(18, 1500, marker='^')
plt.xlabel('Fruit Diameter (cm)')
plt.ylabel('Fruit Weight (g)')
# plt.show()

# kneighbors : 가장 가까운 이웃 5개의 거리와 index 를 리턴
distance, indexs = kn.kneighbors([[18, 1500]])
# print('distance:', distance)   # [[ 890.0  1043.0  1065.0  1068.0  1090.0 ]]
# print('indexs:', indexs)       # [[10 25 12 37 39]]
# print(train_input[indexs])     # [[19.4 2390] [9.6 457] [9.6 435] [9.4 432] [9.2 410]]
# print(train_target[indexs])    # [[1. 0. 0. 0. 0.]] <- 수박 1개, 사과 4개 → 다수결로 사과

plt.scatter(train_input[:, 0], train_input[:, 1], label='Train Set')
plt.scatter(18, 1500, marker='^', label='New Data Point')
plt.scatter(train_input[indexs, 0], train_input[indexs, 1], marker='D', label='Nearest Neighbors')
plt.xlabel('Fruit Diameter (cm)')
plt.ylabel('Fruit Weight (g)')
plt.legend()
# plt.show()

# x 축 범위를 y 축과 같게 맞추기 (스케일 비교)
# 거리 890g 에 비하면 지름 차이(1~9cm)는 거의 0 → 거리 계산은 사실상 무게만 본다
plt.xlim(0, 14000)
# plt.show()

# StandardScaler(표준화)를 하는 이유: 모델이 특성(feature)의 스케일(값의 범위)에 영향을 받지 않도록 하기 위해
# 표준점수 (z 점수) = (특성 - 평균) / 표준편차
mean = np.mean(train_input, axis=0)   # axis=0 은 열 방향 평균, axis=1 은 행 방향 평균
# print('mean: ', mean)   # [  18.65111111 4021.06666667] <- 훈련 세트의 지름과 무게 평균
std = np.std(train_input, axis=0)     # 표준편차
# print('std: ', std)     # [   9.14081499 3869.40272394]
# scaled : 크기나 범위가 조정된 상태
train_scaled = (train_input - mean) / std
# print('train_scaled: ', train_scaled[:3])

new_scaled = ([18, 1500] - mean) / std   # 새 데이터도 반드시 훈련 세트의 평균·표준편차로 변환
# print('new_scaled: ', new_scaled)   # [-0.07123119 -0.65153897]

plt.clf()   # 초기화, 새롭게 그릴 준비
plt.scatter(train_scaled[:, 0], train_scaled[:, 1], label='Train Set')
plt.scatter(new_scaled[0], new_scaled[1], marker='^', label='New Data Point')
plt.xlabel('Fruit Diameter')
plt.ylabel('Fruit Weight')
plt.legend()
# plt.show()

# 표준화한 데이터로 다시 훈련
kn.fit(train_scaled, train_target)
test_scaled = (test_input - mean) / std   # 테스트 세트도 훈련 세트의 평균·표준편차로 변환
score = kn.score(test_scaled, test_target)
print('score: ', score)   # 1.0

new_predict = kn.predict([new_scaled])
print('새로운 예측: ', new_predict)   # [1.] <- 수박

distance, indexs = kn.kneighbors([new_scaled])
# print(train_target[indexs])   # [[1. 1. 1. 1. 1.]] <- 이웃 5개 모두 수박

plt.clf()
plt.scatter(train_scaled[:, 0], train_scaled[:, 1], label='Train Set')
plt.scatter(new_scaled[0], new_scaled[1], marker='^', label='New Data Point')
plt.scatter(train_scaled[indexs, 0], train_scaled[indexs, 1], marker='D', label='Nearest Neighbors')
plt.xlabel('Fruit Diameter')
plt.ylabel('Fruit Weight')
plt.legend()
plt.show()
