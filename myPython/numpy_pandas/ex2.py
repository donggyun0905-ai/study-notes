# ex2.py

# pip install pandas
# pandas: 데이터 분석과 처리를 위한 핵심 라이브러리

import pandas as pd

x = pd.Series([7, 3, 5, 8])
# print(type(x)) # <class 'pandas.Series'>
# Series: 인텍스, 이름으로 찾기
x = pd.Series([7, 3, 5, 8], index = ['서울', '대구', '부산', '광주'])
# print(x)
# print(x[['서울', '부산']])
# print(x.index)
# print(x.values)
# print(sorted(x.index))
# print(sorted(x.values))

x = x.reindex(sorted(x.index)) # 인덱스(가나다순) x를 재정렬
# print(x) # 광주    8...
x = x.reindex(sorted(x.index, reverse = True)) # 역순 재정렬
# print(x) # 서울    7...

x = pd.Series([3, 8, 5, 9], index=['서울', '대구', '부산', '광주'])
y = pd.Series([2, 4, 5, 1], index=['대구', '부산', '서울', '대전'])
z = x + y
# print(z)

z = x.add(y, fill_value=0)
# print(z)

medal = [1, 3, 2, 4, 2, 3]
x = pd.Series(medal)
# print(pd.unique(x)) # 중복제거: [1 3 2 4]

medal = ['민준', '현우', '서연', '동현', '서연', '현우']
x = pd.Series(medal)
# print(pd.Series(medal)) # 0    민준...: 자동으로 0부터 index 만들어짐

age = {'민준':23, '현우':43, '서연':12, '동현':45}
# print(type(age))
x = pd.Series(age)
# print(x)

data = {'age' : [23, 43, 12, 45],
             'name' : ['민준', '현우', '서연', '동현'],
             'height' : [175.3, 180.3, 165.8, 172.7]
          }
# DataFrame: 2차원 테이블 구조를 가지 pandas 자료형
x = pd.DataFrame(data, columns = ['age', 'name', 'height'])
# print(x)

arr = [[1, 2],
         [3, 4],
         [5, 6],
         [7, 8],
         [9, 10]]
data = pd.DataFrame(arr, columns = ['First', 'Second'])
'''
   First  Second
0      1       2
1      3       4
2      5       6
3      7       8
4      9      10
'''
# print(data)
# print(data.tail(3)) # 뒤에서 부터 3개
# print(data.head(3)) # 앞에서 부터 3개
# print(data.iloc[1]) # 두번째 행값 리턴
# print(data.iloc[:-1]) # 처음부터 마지막 행 -1
# print(data.iloc[:]) # 처음부터 마지막 행까지

bools = [False, True, True, False, True]
y = data.Second[bools] # Second에 true만 리턴
print(y)









