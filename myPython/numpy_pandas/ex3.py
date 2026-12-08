# ex3.py

# pip install matplotlib

import matplotlib.pyplot as plt # pyplot: 그래프 그리는 서브모듈

y = [1, 2, 3, 4, 5]
plt.plot(y) #x는 자동으로 [0, 1, 2, 3, 4]
# plt.show()
plt.cla() # 현재 그래프만 지우기

y = [13, 16, 15, 18, 16 ,17, 16]
plt.plot(y)
# plt.show()

plt.plot(range(len(y)), y) # x축은 0~6까지 , y축은 y리스트
# plt.show()

x = ['Mon', 'Tue', 'Wed', 'Thur', 'Fri', 'Sat', 'Sun']
# plt.xlabel('Daily')
# plt.ylabel('No. of Books Sold')
# plt.plot(x, y , color='purple')
# plt.show()

y1 = [13, 16, 15, 18, 16, 17, 16]
y2 = [17, 14, 17, 16, 15, 15, 14]
# plt.plot(x, y1)
# plt.plot(x, y2)
# plt.show()

plt.title('Le Petit Prince: Sold & Left')
plt.xlabel('Daily')
plt.ylabel('No. of Books Sold')
# plt.plot(x, y1, label='Sold')
# plt.plot(x, y2, label='On Shelves')
# plt.legend(loc='upper right') # 주석 위치 지정
# plt.show()

x = [1, 2, 3, 4, 5]
y = [1, 4, 9, 16, 25]
y1 = [5, 7, 10, 13, 27]
# plt.plot(x, y, 'bo') # b: blue, o: 마크
# plt.plot(x, y1, 'r*') # r: red, * : 마크
# plt.show()

plt.plot(x, y, 'g^')
plt.axis([0, 6, 0, 30]) # x, y: min, max
plt.show()




