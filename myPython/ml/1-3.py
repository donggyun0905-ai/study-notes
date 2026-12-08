# 1-3.py

'''
pip install numpy
pip install pandas
pip install matplotlib
'''

import numpy as np
import matplotlib.pyplot as plt
import matplotlib

# 한글 폰트 설정 (Windows의 경우 맑은 고딕)
matplotlib.rcParams['font.family'] = 'Malgun Gothic'
# 마이너스 기호(-) 깨짐 방지
matplotlib.rcParams['axes.unicode_minus'] = False

# 머신러닝: 기계가 명시적으로 코딩되지 않은 동작을 스스로 학습해 수행하게 하는 연구분야


# 도미 (bream - 35개): 길이, 무게 <- 특성(feature)
bream_length = [25.4, 26.3, 26.5, 29.0, 29.0, 29.7, 29.7, 30.0, 30.0, 30.7, 31.0, 31.0, 31.5, 32.0, 32.0, 32.0, 33.0, 33.0, 33.5, 33.5, 34.0, 34.0, 34.5, 35.0, 35.0, 35.0, 35.0, 36.0, 36.0, 37.0, 38.5, 38.5, 39.5, 41.0, 41.0]
bream_weight = [242.0, 290.0, 340.0, 363.0, 430.0, 450.0, 500.0, 390.0, 450.0, 500.0, 475.0, 500.0, 500.0, 340.0, 600.0, 600.0, 700.0, 700.0, 610.0, 650.0, 575.0, 685.0, 620.0, 680.0, 700.0, 725.0, 720.0, 714.0, 850.0, 1000.0, 920.0, 955.0, 925.0, 975.0, 950.0]
# print('도미 평균 길이: ' , np.mean(bream_length)) # 33.10857142857143
# print('도미 평균 무게: ' , np.mean(bream_weight)) # 617.8285714285714

# scatter: 산점도
plt.scatter(bream_length, bream_weight)
plt.xlabel('길이')
plt.ylabel('무게')
# plt.show()


# 빙어(smelt - 14개)
smelt_length = [9.8, 10.5, 10.6, 11.0, 11.2, 11.3, 11.8, 11.8, 12.0, 12.2, 12.4, 13.0, 14.3, 15.0]
smelt_weight = [6.7, 7.5, 7.0, 9.7, 9.8, 8.7, 10.0, 9.9, 9.8, 12.2, 13.4, 12.2, 19.7, 19.9]
# print('빙어 평균 길이: ' , np.mean(smelt_length)) # 11.921428571428574
# print('빙어 평균 무게: ' , np.mean(smelt_weight)) # 11.178571428571429

plt.scatter(smelt_length, smelt_weight)
# plt.show()

# 분류 (Classification)
# 이진분류: 2개 분류 (binary classification) -> 도미(1): 양성, 빙어(0): 음성
# 도미와 빙어 합치기
length = bream_length + smelt_length
weight = bream_weight + smelt_weight
# print(len(length)) # 49 (35 + 14)
# print(weight) # [242.0, 290.0, 340.0, 363.0....12.2, 19.7, 19.9]

# zip: 두개의 리스트를 사용하여 각각의 길이와 무게를 한 쌍으로 묶는 함수
# length [10, 20, 30], weight: [100, 200, 300] zip의 실행결과 [[10, 100],[20, 200],[30, 300]]
# scikit-learn(사이킷런)이 원하는 Data 형태로 변환
fish_data = [[l,w] for l,w in zip(length,weight)]
# print('fish_data: ', fish_data)

fish_target = [1] * 35 + [0] * 14 # 도미를 찾는 작업이기 때문에 도미는 1, 빙어 0
# print('fish_target: ', fish_target) # [1, 1, 1, 1, ... 0, 0, 0, 0, 0]

# pip install scikit-learn

'''
KNeighborsClassifier는: K-최근접 이웃(KNN) 알고리즘을 구현 scikit-learn 라이브러리에서 제공된 클래스
KNeighborsClassifier(K-최근접 이웃 모델): 지도학습의 일종으로 새로운 데이터 포인트를 예측할때 가장 가까운 K개의 
이웃 데이터 포인트를 기반으로 분류하는 방법
'''
from sklearn.neighbors import KNeighborsClassifier

kn = KNeighborsClassifier() # 객체생성

#훈련: Data -> 알고리즘 -> 모델
# fit: data, target 값으로 훈련
kn.fit(fish_data, fish_target)

# score: 데이터 정확도 계산
# print(kn.score(fish_data, fish_target)) # 1.0 -> 100%

# 새로운 data 예측 [[30 , 600]]
plt.scatter(30, 600, marker='^')
# plt.show()

# predict: 새로운 data 포인트에 대한 클래스를 예측: 기본 5개의 주변 샘플 검색
predicted_class = kn.predict( [[30 , 600]])
# print('predicted_class: ', predicted_class) # [1] <- 도미로 예측

# 특성과 target data 출력
# print(kn._fit_X) # 길이, 무게 [[  25.4  242. ] [  26.3  290. ]...
# print(kn._y) # target [1 1 1 1...

# 5개가 최적이라고 생각하는 근거는 없기 때문에 49개로 지정 해봄
kn49 = KNeighborsClassifier(n_neighbors=49)
kn49.fit(fish_data, fish_target) # 훈련
#정확도 계산
# print(kn49.score(fish_data, fish_target)) # 0.7142857142857143
# print(35/49) # 0.7142857142857143: 어떤값이 들어가도 도미는 맞추고 빙어는 맞추지 못한 값

# 5~ 49까지 모두 적용한 score 리턴
kn = KNeighborsClassifier()
kn.fit(fish_data, fish_target)

for n in range(5, 50):
    kn.n_neighbors = n
    score = kn.score(fish_data, fish_target)
    print(n , ' : ', score )




























