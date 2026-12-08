# 4-1.py

import numpy as np
import pandas as pd

# 159개
fish = pd.read_csv('https://bit.ly/fish_csv')
# print(fish.head())
'''
  Species  Weight  Length  Diagonal   Height   Width
0   Bream   242.0    25.4      30.0  11.5200  4.0200
1   Bream   290.0    26.3      31.2  12.4800  4.3056
2   Bream   340.0    26.5      31.1  12.3778  4.6961
3   Bream   363.0    29.0      33.5  12.7300  4.4555
4   Bream   430.0    29.0      34.0  12.4440  5.1340
'''
# print(fish.tail())
# print(fish.info())
'''
<class 'pandas.DataFrame'>
RangeIndex: 159 entries, 0 to 158
Data columns (total 6 columns):
 #   Column    Non-Null Count  Dtype  
---  ------    --------------  -----  
 0   Species   159 non-null    str    
 1   Weight    159 non-null    float64
 2   Length    159 non-null    float64
 3   Diagonal  159 non-null    float64
 4   Height    159 non-null    float64
 5   Width     159 non-null    float64
dtypes: float64(5), str(1)
memory usage: 7.6 KB
None
'''
#  ['Bream(도미)' 'Roach(붕어)' 'Whitefish(흰살생선)' 'Parkki(파키)' 'Perch(농어)' 'Pike(창꼬치)' 'Smelt(빙어)']
# print(pd.unique(fish['Species'])) # 7개의 종

# 특성(특징): 무게, 길이, 대각선, 높이, 두께
fish_input = fish[['Weight',  'Length',  'Diagonal',   'Height',   'Width']].to_numpy()
fish_target = fish[['Species']].to_numpy()
# print('fish_input: ', fish_input[:5])
# print('fish_target: ', fish_target[: 5])

# 데이터 분활 -> 119(훈련세트), 40(테스트세트)
from sklearn.model_selection import train_test_split

train_input, test_input, train_target, test_target = (
    train_test_split(fish_input, fish_target, random_state=42))
# print(len(train_input)) # 119
# print(len(test_input)) # 40

# print(fish_target) # 2차원 배열
# scikit-learn은 입력(input) 2차원, 타깃(target) 1차원
# 다자원 배열 -> 1차원
train_target = train_target.ravel()
test_target = test_target.ravel()


'''
표준화(Standardization) : 어떤 특성을 큰 값 범위를 가지는 반면, 다른 특성은 작은 값 범위를 가질수 있다.
이러한 차이는 머신러닝 알고리즘, 특히 거리 기반 알고리즘(K-최근접이웃(KNN))에 영향을 미친다.
그래서 모든 특성의 값을 동일한 스케일로 맞추는 작업. 2-2.py 참고
'''

from sklearn.preprocessing import StandardScaler
ss = StandardScaler()
ss.fit(fish_input)
train_scaled = ss.transform(train_input)
test_scaled = ss.transform(test_input)
# print('train_scaled:', train_scaled[:3])
# print('test_scaled:', test_scaled[:3])

# k-최근접 이웃 분류기 학습
from sklearn.neighbors import KNeighborsClassifier

kn = KNeighborsClassifier(n_neighbors=3)
kn.fit(train_scaled, train_target)
# 모델 평가
# print(kn.score(train_scaled, train_target)) # 0.8907563025210085
# print(kn.score(test_scaled, test_target)) # 0.85

# 학습한 클래스 확인
# print(kn.classes_) # ['Bream' 'Parkki' 'Perch' 'Pike' 'Roach' 'Smelt' 'Whitefish'] <- 알파벳 순서

# 예측: 테스트 데이터 상위 5개
# print(kn.predict(test_scaled[ :5])) # ['Perch' 'Smelt' 'Pike' 'Perch' 'Perch']
# 예측 확률 출력
proba = kn.predict_proba(test_scaled[ :5])
# n_neighors=3이기 때문에 나올수 있는 확율값: 0, 0.33, 0.66, 1
# print('proba:', proba)
# print(np.round(proba, 3))

import matplotlib.pyplot as plt
# 시그모이드 함수(sigmoid): 0과 1사이의 값을 출력. 확률처럼 사용 가능
z = np.arange(-5, 5, 0.1) # -5에서 5까지 0.1간격으로 값을 생성
# print(z)
# z = a*무게 + b*길이 +  c*대각선 +  d*높이 +  e*두께 +  f  : z을 값을 phi값으로 변환식
# 곡선인 이유: 절대 0보다 작거나 1보다 클수 없는 값.
phi = 1/(1+np.exp(-z))
plt.plot(z, phi)
plt.xlabel('z')
plt.ylabel('phi')
# plt.show()

char_arr = np.array(['A', 'B', 'C', 'D', 'E'])
# print(char_arr[[True, False, True, False, False]]) # [['A' 'C']]

# 전체 데이터 중에 도미와 빙어만 축출
bream_smelt_indexs = (train_target == 'Bream') | (train_target == 'Smelt' )
train_bream_smelt = train_scaled[bream_smelt_indexs]
target_bream_smelt = train_target[bream_smelt_indexs]
# print(train_bream_smelt)
# print(target_bream_smelt)
# print(len(train_bream_smelt)) # 33개

# 로지스틱 회귀(LogisticRegression): 이름만 회귀. 실제는 분류 모델.
# 이진 분류나 다중 분류 문제에 주로 사용되는 분류 알고리즘
from sklearn.linear_model import LogisticRegression

lr = LogisticRegression()
# 모델 학습
lr.fit(train_bream_smelt, target_bream_smelt)
#예측
# print(lr.predict(train_bream_smelt)[: 5]) # ['Bream' 'Smelt' 'Bream' 'Bream' 'Bream']
# 예측확률
# print(lr.predict_proba(train_bream_smelt)[:5])
'''
[[0.99746125 0.00253875]
 [0.02849095 0.97150905]
 [0.99461153 0.00538847]
 [0.98515891 0.01484109]
 [0.99754417 0.00245583]]
'''
# 로직스틱 회귀 계수확인
# z = a*무게 + b*길이 +  c*대각선 +  d*높이 +  e*두께 +  f
# 특성의 가중치, 절편 출력
# z =  -0.42060794*무게 + -0.60027616*길이 + -0.68776093*대각선 + -1.00279303*높이 + -0.74505586*무게 -2.19130847
# print(lr.coef_, ': ', lr.intercept_) # [[-0.42060794 -0.60027616 -0.68776093 -1.00279303 -0.74505586]] :  [-2.19130847]

# z값을 출력해 주는 함수
decisions = lr.decision_function(train_bream_smelt)[: 5]
print('decisions: ', decisions) # [-5.97354273  3.52926408 -5.21809007 -4.19540298 -6.00682974]
# 시그모이드값
phi = 1 / (1+np.exp(-decisions)) # 도미 빙어 도미 도미 도미
print('phi: ', phi) # [0.00253875 0.97150905 0.00538847 0.01484109 0.00245583]

# expit 함수: 시그노이드 함수. 항상 1에서 값을 뺀 값이 리턴
from scipy.special import expit
print(expit(decisions))








