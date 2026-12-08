# 3-3.py

# pip install pandas

import pandas as pd
import numpy as np

# 농어의 특성 3개 (length: 길이, height: 높이, width: 두께)
df = pd.read_csv("https://bit.ly/perch_csv")
# print(df)
'''
    length   height   width
0      8.4     2.11    1.41
1     13.7     3.53    2.00
'''

perch_full = df.to_numpy() # 2차원 Numpy 배열
# print(perch_full)
'''
[[ 8.4   2.11  1.41]
 [13.7   3.53  2.  ]
'''
# 농어의 target 데이터 (무게): 56개
perch_weight = np.array(
    [5.9, 32.0, 40.0, 51.5, 70.0, 100.0, 78.0, 80.0, 85.0, 85.0,
     110.0, 115.0, 125.0, 130.0, 120.0, 120.0, 130.0, 135.0, 110.0,
     130.0, 150.0, 145.0, 150.0, 170.0, 225.0, 145.0, 188.0, 180.0,
     197.0, 218.0, 300.0, 260.0, 265.0, 250.0, 250.0, 300.0, 320.0,
     514.0, 556.0, 840.0, 685.0, 700.0, 700.0, 690.0, 900.0, 650.0,
     820.0, 850.0, 900.0, 1015.0, 820.0, 1100.0, 1000.0, 1100.0,
     1000.0, 1000.0]
     )

# 훈련입력데이터(길이, 높이, 너비), 훈련목표데이터(무게)
# PolynomialFeatures: 입력데이터를 다항식 형태로 변환해 주는 기능 알고리즘. 전처리 도구(변환기)
from sklearn.preprocessing import PolynomialFeatures

'''
특성이 2개 예제
1.편향(bias): 1
2.첫번째 특성: 2
3.두번째 특성: 3
4.첫번째 특성 제곱: 2**2: 4
5.첫번째와 두번째 특성 곱: 2*3: 6
6.두번째 특성제곱: 3**2: 9
'''
poly = PolynomialFeatures() # poly: 많은, nomial:항 -> polynomial: 다항식
# 다항식 학습
poly.fit([[2, 3]])
# 새로운 특성을 만듬.
# print(poly.transform([[2, 3]])) # [[1. 2. 3. 4. 6. 9.]]
# 선형회귀모델이 절편을 스스로 학습.  <- 중복제거
poly = PolynomialFeatures(include_bias=False)  # bias 생략
poly.fit([[2, 3]])
# print(poly.transform([[2, 3]])) # [[2. 3. 4. 6. 9.]]

from sklearn.model_selection import train_test_split

train_input, test_input, train_target, test_target =\
    train_test_split(perch_full, perch_weight, random_state=42)

poly = PolynomialFeatures(include_bias=False)
poly.fit(train_input)
train_poly = poly.fit_transform(train_input)
# print(train_poly.shape) # (42, 9) <- 9는 특성 개수
# [[길이(x0)  높이(x1)  너비(x2)  x0²  x0*x1  x0*x2  x1²  x1*x2  x2²]]
# print(train_poly[:1]) # [[ 19.6      5.14     3.04   384.16   100.744   59.584   26.4196  15.6256 9.2416]]
# 각 다항 특성 이름 리턴
# print(poly.get_feature_names_out()) # ['x0' 'x1' 'x2' 'x0^2' 'x0 x1' 'x0 x2' 'x1^2' 'x1 x2' 'x2^2']
# 테스트 데이터 변환
test_poly = poly.transform(test_input)

from sklearn.linear_model import LinearRegression

lr = LinearRegression()
lr.fit(train_poly, train_target)

# 회귀 모델 결정계수 <- 1에 가까운게 좋음
# 9개의 특성을 사용했기 때문에 점수가 높음
# print(lr.score(train_poly, train_target)) # 0.9903183436982126
# print(lr.score(test_poly, test_target)) # 0.9714559911594125

'''
특성 3개 기준
1차 길이,높이,너비 <- 3
2차 길이,높이,너비... <- 6
3차 길이³, 길이²×높이, 길이×높이×너비, … <- 10
5차 --> 55개
'''

# degree(기본값 2): 생성할 다항식 특성 차수를 5로 설정
poly = PolynomialFeatures(degree=5, include_bias=False)
poly.fit(train_input)

train_poly = poly.transform(train_input)
test_poly = poly.transform(test_input)
# print(train_poly.shape) # (42, 55) 편향을 제외한 55개의 특성

lr.fit(train_poly, train_target)
# 사이킷런의 버전이 업데이트되면서 내부 알고리즘의 안정성 기준이 변경 -> 극단적인 음수값이 나오지 않는다.
# 특성이 많으면 훈련세트에 최적합된 data이기 때문에 테스트 데이터에는 높은 결정계수 나오지 않는다. -> 적절한 특성개수 필요
print(lr.score(train_poly, train_target))
print(lr.score(test_poly, test_target))
'''
버전별로 같은 코드를 돌린 결과
scikit-learn	degree=5 훈련	degree=5 테스트
1.5.2	0.9999999999998	-144.406
1.7.2	0.9999999999998	-144.406
1.8.0	0.9999999999998	-144.406
1.9.1	0.9954	0.978

다운그레이드 -> 현재 python 버전으로는 안됨. Python 3.11, 3.12, 3.13, 3.14만 지원. 현재 버전은 3.15
pip install scikit-learn==1.8.0
'''


