# ex2.py

import random

# 리스트: 다양한 타입 저장 가능, 추가 , 삭제

fruit = ['사과', '배', '딸기', '수박']
print(fruit)
fruit.append('바나나')
print(fruit)

if '딸기' in fruit:
    print('딸기가 있네요~')

numbers = []
for num in range(10): # range(0, 10)
    numbers.append(random.randrange(0, 10))

print('생성된 리스트', numbers)

# 0 ~ 9 사이의 리스트에 없는 숫자를 출력 (for, if)
for num in range(10):
    if num not in numbers:
        print('숫자 %d는 리스트에 없어요' %num)



