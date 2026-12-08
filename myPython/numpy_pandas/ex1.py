# ex1.py

# pip install numpy
# pip install pandas

#numpy: 파이썬에서 숫자 배열을 빠르게 계산하는 라이브러리
import numpy as np
import math

x = [1, 2, 3]
# print(x.mean()) # 오류
x = np.array(x) # numpy 배열
# print(type(x)) # <class 'numpy.ndarray'>
# print(x.mean()) # 평균값

# 배열모양
# print(x.shape) # (3,): 1차원 배열. 요소가 3

a = np.array([[1, 2, 3], [4, 5, 6]])
# print(a.shape) #(2, 3): 2차원 배열. 요소가 3

b = np.array([[1, 3, 5, 7, 9, 11]]).reshape(3, 2) # 행 우선값
# print(b)
'''
[[ 1  3]
 [ 5  7]
 [ 9 11]]
'''
c = np.ones((3, 4)) # 주어진 크기 만큼 1로 채워지는 배열 생성. np.zeros 존재
# print(c)
'''
[[1. 1. 1. 1.]
 [1. 1. 1. 1.]
 [1. 1. 1. 1.]]
 '''

d = np.array([[1, 3, 5], [2, 4, 6]])
# print(d)
# print(d[1]) # [2 4 6]
# print(d[1].mean()) # 4.0
# print(d.mean()) # 3.5
# print(d.shape) # (2, 3)

list1 = [[1,11], [2, 12], [3, 13]]
# print(list1[:][1]) # 1번 열이 아니고 1번 행. 전체리스트[:]에서 복사본의 1번 원소 → [2, 12]
# print(list1[:, 1]) # 슬라이싱 기능 불가능

np_list1 = np.array(list1)
# print(np_list1[:, 1]) # [11 12 13]: 두번째 열의 값들을 리턴

# print(math.sqrt(2)) # 2의 제곱근
# print(np.sqrt([2, 3, 4])) # 각 요소의 제곱근 계산

x = np.array([1, 2, 3])
y = np.array([4, 5, 6])
z = x * y # 각 요소끼리 곱
# print(z)

e = np.array([10,  20,  30, 40, 50, 60, 70])
i = [1, 3, 5]
# print(e[i]) # [20 40 60]

b = e > 50
# print(b) # [False False False False False  True  True]

a = np.linspace(0, 12 ,4) # 균등한 간격으로 배열을 만드는 함수
print(a)
b = np.linspace(1, 2, 5)
print(b)
c = np.linspace(1, 99, 33, dtype = int) # 1~99까지 3의 배수
print(c)




