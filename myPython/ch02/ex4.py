#ex4.py

import turtle

t  = turtle.Turtle()
t.shape('classic')
t.color('blue')

# 0 ~ 99
# 제어문은 받드시 들어쓰기 깊이 동일 (일반적 4번)
for i in range(100):
    t.forward(200)
    t.right(90)

turtle.done()