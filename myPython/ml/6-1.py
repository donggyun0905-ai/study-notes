# 6-1.py

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
# pip install requests
import requests
from scipy.stats import alpha

'''
url = 'https://bit.ly/fruits_300'
response = requests.get(url)
# wb: 바이너리 형식으로 데이터 저장
with open('fruits300.npy', 'wb') as file:
    file.write(response.content)
'''

fruits = np.load('fruits300.npy')
# print(fruits.shape) # (300, 100, 100) <- 300개의 샘플 너비, 높이 100, 100

# plt.imshow(fruits[0], cmap='gray')
# gray_r: 우리눈에 보기 좋게 reserved.
plt.imshow(fruits[0], cmap='gray_r')
# plt.show()

# 0~99: 사과, 100~99: 파인애플, 200~299: 바나나
plt.imshow(fruits[100], cmap='gray_r')
# plt.show()

plt.imshow(fruits[200], cmap='gray_r')
# plt.show()

# (1, 2) 1행의 2열의 서브플롯 생성. 즉 2개의 빈 축(axes)이 만들어짐
fig, axs = plt.subplots(1, 2)
fig.suptitle('Pineapple & Banana Fig')
axs[0].imshow(fruits[100], cmap='gray_r')
axs[1].imshow(fruits[200], cmap='gray_r')
# plt.show()

# (1, 3) 1행의 3열의 서브플롯 생성. 즉 2개의 빈 축(axes)이 만들어짐
fig, axs = plt.subplots(1, 3)
fig.suptitle('Apple & Pineapple & Banana Fig')
axs[0].imshow(fruits[99], cmap='gray_r')
axs[1].imshow(fruits[199], cmap='gray_r')
axs[2].imshow(fruits[299], cmap='gray_r')
# plt.show()

# (100, 100, 100) 형태의 배열을 (100, 10000) 형태로 변환 (가로*세로->픽셀)
apple = fruits[:100].reshape(-1, 100*100) # -1 자동계산 옵션
# print(apple.shape) # (100, 10000)
pineapple = fruits[100:200].reshape(-1, 100*100)
banana = fruits[200:300].reshape(-1, 100*100)

# axis=0: 위→아래(세로)로 계산 → 열마다 결과 1개 (행 개수만큼 합침)
# axis=1: 왼쪽→오른쪽(가로)로 계산 → 행마다 결과 1개 (열 개수만큼 합침)
data = np.array([[1, 2, 3],
                         [4, 5, 6]]
                       )
# print(np.sum(data, axis=0)) # [1+4 2+5 3+6] -> [5 7 9] # [1 2 3] 넘파이 배열, [1, 2, 3] 일반 리스트
# print(np.sum(data, axis=1)) # [ 6 15]

# 히스토그램(hist): 데이터 분포를 시각적으로 표현하는 그래프
plt.clf()
# 사과랑 파인앤플의 사진 전체 픽셀값(크기, 색상)의 평균 겹침
plt.hist(np.mean(apple, axis=1), alpha=0.5, color='red')
plt.hist(np.mean(pineapple, axis=1), alpha=0.5, color='orange')
plt.hist(np.mean(banana, axis=1), alpha=0.5, color='green')
plt.legend(['apple', 'pine', 'banana'])
# plt.show()

# 과일별 사진 100장을 겹쳤을 때의 픽셀 위치별 평균 밝기 (막대 그래프)
plt.clf()
fig, axs = plt.subplots(1, 3, figsize=(15, 5))
axs[0].bar(range(10000), np.mean(apple, axis=0), color='red')
axs[1].bar(range(10000), np.mean(pineapple, axis=0), color='green')
axs[2].bar(range(10000), np.mean(banana, axis=0), color='yellow')

axs[0].set_title('apple')
axs[1].set_title('pineapple')
axs[2].set_title('banana')
# plt.show()
plt.clf()

# 100개의 이미지 픽셀값을 100x100출력
apple_mean = np.mean(apple, axis=0).reshape(100, 100)
# print(apple_mean) # [[1.01 1.01 1.01 ... 1.   1.   1.  ]
pineapple_mean = np.mean(pineapple, axis=0).reshape(100, 100)
banana_mean = np.mean(banana, axis=0).reshape(100, 100)

fig, axs = plt.subplots(1, 3, figsize=(20, 5))
axs[0].imshow(apple_mean, cmap='gray_r')
axs[1].imshow(pineapple_mean, cmap='gray_r')
axs[2].imshow(banana_mean, cmap='gray_r')
# plt.show()


abs_diff = np.abs(fruits - apple_mean) # 각 사진을 '기준 사과'와 픽셀마다 비교
abs_mean = np.mean(abs_diff, axis=(1, 2)) # 차이를 사진 1장당 점수 1개 요약 -> 사진별 '거리'
apple_index = np.argsort(abs_mean)[:100] # 기준과 가장 닯은 사진들

plt.clf()
fig, axs = plt.subplots(10, 10, figsize=(10, 10))
for i in range(10): # 행
    for j in range(10): # 열
        # 사과 사진 100장 (0~99) 그대로 출력
        # axs[i, j].imshow(fruits[i*10+ j], cmap='gray_r')
        # 대표 사과 이미지랑 가장 가까운 사과 그리기
        axs[i, j].imshow(fruits[apple_index[i*10+j]], cmap='gray_r')
        axs[i, j].axis('off') # 좌표측 숨기지
# plt.show()
plt.clf()

# 확인문제: 파인애플, 바나나도 기준값을 정해서 사과랑 똑같이 이미지 100개 출력?

# 파인애플
abs_diff = np.abs(fruits - pineapple_mean)
abs_mean = np.mean(abs_diff, axis=(1, 2))
pineapple_index = np.argsort(abs_mean)[:100]

fig, axs = plt.subplots(10, 10, figsize=(10, 10))
for i in range(10):
    for j in range(10):
        # axs[i, j].imshow(fruits[100+ i*10+j], cmap='gray_r')
        axs[i, j].imshow(fruits[pineapple_index[ i*10+j]], cmap='gray_r')
        axs[i, j].axis('off')
# plt.show()
plt.clf()

# 바나나
abs_diff = np.abs(fruits - banana_mean)
abs_mean = np.mean(abs_diff, axis=(1, 2))
banana_index = np.argsort(abs_mean)[:100]

fig, axs = plt.subplots(10, 10, figsize=(10, 10))
for i in range(10):
    for j in range(10):
        # axs[i, j].imshow(fruits[200+ i*10+j], cmap='gray_r')
        axs[i, j].imshow(fruits[banana_index[i * 10 + j]], cmap='gray_r')
        axs[i, j].axis('off')
plt.show()




















