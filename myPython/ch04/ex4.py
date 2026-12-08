# ex4.py

select, answer, numStr, num1, num2 = 0, 0, '', 0, 0

select = int(input('1.입력한 수식 계산 2.두 수 사이의 합계: '))
if select == 1:
    numStr = input('***수식을 입력하세요: ')
    answer = eval(numStr)
    print('%s의 결과는 %5.1f' %(numStr, answer))
elif select == 2:
    num1 = int(input('***첫번째 숫자 입력: '))
    num2 = int(input('***두번째 숫자 입력: '))
    for i in range(num1, num2+1):
        answer += i;
    print('%d에서 %d사이의 합계는 %s' % (num1, num2, answer))
else:
    print('1또는 2만 입력을 해야 합니다')

# 증감연산가 없다. ++, --
num = 5
num += 1
print(num)




