# ex1.py

a = 200
if a< 100:
    print('100보다 작군요')
print('false이므로 이 문장은 안 보이겠죠') # 실제로는 보임

if a< 100:
    print('100보다 작군요')
    print('false이므로 이 문장은 안 보이겠죠') # 실제로는 안보임

if a < 100:
    print('100보다 작군요')
else:
    print('100보다 크군요')

a = int(input('정수를 입력하세요: '))
if a % 2 == 0:
    print('짝수')
else:
    print('홀수')

