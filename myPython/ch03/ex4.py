# ex4.py

def fumc1():
    print('함수를 호출함')

# 전역변수
gVar = 100

# 이 파일을 직접 실행할때 호출. 이 파일이 다른 파일에 inport 될때는 건너 뛰어라
if __name__ == '__main__':
    print('메인 함수 부분이 실행됩니다')
    fumc1()
    print('전역변수 %s' % gVar)
