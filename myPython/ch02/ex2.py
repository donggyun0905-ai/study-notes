#ex2.py

# 표준 라이브러리는 따로 설치는 필요없음.
import turtle # 모듈: .py으로 만들어진 파이썬 파일 단위

# turtle: 모듈이름, shape: 함수이름
turtle.shape('turtle') # 커서 모양을 거북이

turtle.color('red')
turtle.begin_fill() #그리는 도형을 내부를 채우겠다
turtle.circle(50) # 반지름 50
turtle.end_fill() # 채우기 끝
turtle.done() # 창을 닫지 않고 유지

