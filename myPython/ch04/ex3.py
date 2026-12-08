#ex3.py

import turtle

swidth , sheight = 500, 500
turtle.title('무지기색 원그리기')
turtle.shape('turtle')

# 창의 전체 크기 세팅
turtle.setup(width = swidth + 50,height = sheight + 50)
turtle.screensize(swidth,sheight)
turtle.penup()
turtle.goto(0, -sheight/2) # 파이썬의 0,0은 정중앙
turtle.pendown()
turtle.speed(10) # 0~10: 가장빠름 (default: 3)
'''
turtle.pencolor('red')
turtle.fillcolor('red')
turtle.circle(100)

turtle.pencolor('blue')
turtle.fillcolor('blue')
turtle.circle(110)

turtle.pencolor('orange')
turtle.fillcolor('orange')
turtle.circle(120)
'''

# 반지름의 크기를 1~249까지 색상은
# 사용할 색상 6가지를 리스트로 저장
colors = ['red', 'orange', 'yellow', 'green', 'blue', 'navy']

for radius in range(1,250):
    turtle.pencolor(colors[radius%6])
    turtle.circle(radius)

turtle.done()


