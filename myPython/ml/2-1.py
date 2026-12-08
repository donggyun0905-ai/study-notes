# 2-1.py

import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from sklearn.neighbors import KNeighborsClassifier


# 한글 폰트 설정 (Windows의 경우 맑은 고딕)
matplotlib.rcParams['font.family'] = 'Malgun Gothic'
# 마이너스 기호(-) 깨짐 방지
matplotlib.rcParams['axes.unicode_minus'] = False

# 도미 35, 빙어 14: 49개 data
fish_length = [25.4, 26.3, 26.5, 29.0, 29.0, 29.7, 29.7, 30.0, 30.0, 30.7, 31.0, 31.0,
                31.5, 32.0, 32.0, 32.0, 33.0, 33.0, 33.5, 33.5, 34.0, 34.0, 34.5, 35.0,
                35.0, 35.0, 35.0, 36.0, 36.0, 37.0, 38.5, 38.5, 39.5, 41.0, 41.0, 9.8,
                10.5, 10.6, 11.0, 11.2, 11.3, 11.8, 11.8, 12.0, 12.2, 12.4, 13.0, 14.3, 15.0]

fish_weight = [242.0, 290.0, 340.0, 363.0, 430.0, 450.0, 500.0, 390.0, 450.0, 500.0, 475.0, 500.0,
                500.0, 340.0, 600.0, 600.0, 700.0, 700.0, 610.0, 650.0, 575.0, 685.0, 620.0, 680.0,
                700.0, 725.0, 720.0, 714.0, 850.0, 1000.0, 920.0, 955.0, 925.0, 975.0, 950.0, 6.7,
                7.5, 7.0, 9.7, 9.8, 8.7, 10.0, 9.9, 9.8, 12.2, 13.4, 12.2, 19.7, 19.9]

fish_data =  [[l, w] for l, w in zip(fish_length, fish_weight)]
fish_target = [1] * 35 + [0] * 14


# 슬라이싱
# print(fish_data[4]) # 5번째 요소출력
# print(fish_data[0:5]) # index값 0~4까지 출력. 5는 종료 index 미포함
# print(fish_data[5:]) # index값 5부터 이후의 모든 요소 출력
# print(fish_data[:35]) # 처음부터 index 34까지의 요소

# 훈련세트와 테스트 세트를 나누는 이유는 기계 학습 모델의 성능을 공정하고 정확하게 평가하기 위함
train_input = fish_data[:35] # index 0 ~ 34
train_target = fish_target[:35]
# print(train_input) # [[25.4, 242.0]...[41.0, 950.0]]
# print(train_target) # [1, 1, 1...1, 1, 1]

test_input = fish_data[35:]
test_target = fish_target[35:]
# print(test_input) # [[9.8, 6.7], [10.5, 7.5]...
# print(test_target) # [0, 0, 0, 0...

# 첫번째 머신러닝
kn = KNeighborsClassifier()
# fit: 분류기 모델을 훈련
kn.fit(train_input, train_target)
# score: 훈련된 모델을 사용하여 주어진 데이터에 대한 정확도(accuracy)를 계산
n = kn.score(test_input, test_target)
# 정확도 0은 잘못된 훈련데이터 <- 혼합이 되어 있지 않은 훈련세트(도미), 테스트세트(빙어)
# print('n: ', n ) # 0.0 <- 미적분을 공부하고 확율, 통계를 시험치는것

# list 타입은 한계가 있기 때문에 numpy 사용
np.random.seed(42) # seed를 적요하지 않으면 실행 할때 마다 random값이 변경
index = np.arange(49) # 0 ~ 48까지 숫자
np.random.shuffle(index) # seed값으로 일정한 random값이 리턴
# print(index)

input_arr = np.array(fish_data) # fish_data 복사
target_arr = np.array(fish_target) # fish_target 복사
# print(type(input_arr)) # <class 'numpy.ndarray'>

# 올바른 훈련 데이터 만들기
# 훈련세트
train_input = input_arr[index[:35]] #0~34 [13 45 47 44 17 27.. 이 위치에 있는 35개 의 값을 리턴
train_target = target_arr[index[:35]]
# print(train_input)
# print(train_target)

# 테스트세트
test_input = input_arr[index[35:]] # 35 ~ End
test_target = target_arr[index[35:]]
# print(test_input)
# print(test_target)

# train_input[:, 0]: 훈련세트의 첫 번째 특성(X축) <- 길이
# train_input[:, 1]: 훈련세트의 두 번째 특성(y축) <- 무게
plt.scatter(train_input[:, 0], train_input[:, 1], c = 'navy', label = 'train')
# plt.scatter(test_input[:, 0], test_input[:, 1], c = 'orange', label = 'test')
plt.xlabel('길이(length)')
plt.ylabel('무게(weight)')
plt.legend() # 범례생성
# plt.show()

# 두번째 머신러닝
kn.fit(train_input, train_target)
score = kn.score(test_input, test_target)
# 테스트세트 샘플이 모두 올바른 클래스 분류 -> 1.0
# 현실 데이터는 항상 이렇게 명확하지 나오지 않음
# print('score: ', score) # 1.0

# predict: 세로운 데이터에 대한 예측을 수행하는 메소드
test_target2 = kn.predict(test_input)
# test_target: 실제 테스트 데이터의 레이블 (각 샘플이 어떤 클래스(종)에 속하는지 나타내는 정답)
# print('test_target  : ', test_target)
# test_target2: 메소드를 통해서 예측된 레이블
# print('test_target2: ', test_target2)


# 문제1. 길이 25, 무게: 150을 예측
new_fish = [[25, 150]]
predict_class = kn.predict(new_fish)
print('predict_class: ', predict_class) # [0]
# 클래스별 예측확률
predict_prob = kn.predict_proba(new_fish) # [[0.8 0.2]]: 도미 80%, 빙어 20%
print('예측확률: ', predict_prob)
if predict_class == 0:
    print('예측: 도미')
elif predict_class == 1:
    print('예측: 방어')

# 문제2. 길이 25, 무게: 150을 plt에 추가하여 그래프 보기
plt.scatter(25, 150, marker='^')
plt.show()



























