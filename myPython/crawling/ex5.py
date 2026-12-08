# ex5.py : 올리브영 수분크림 검색 후 -> 성분 크롤링

'''
pip install selenium : 동적 페이지 크롤링, 테스트 자동화 사용
pip install webdriver-manager : 브라우저 드라이버를 자동으로 다운로드/관리
pip install selenium-stealth : 자동화를 감지하지 못하도록 브라우저 프로필을 위장
'''

from selenium_stealth import stealth
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait as wait
from selenium.webdriver.support import expected_conditions as EC
import time
import pandas as pd

def set_chrome_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/118.0.5993.117 Safari/537.36")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )

    # stealth 적용
    stealth(driver,
            languages=["ko-KR", "ko"],
            vendor="Google Inc.",
            platform="Win32",
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris OpenGL Engine",
            fix_hairline=True)
    return driver

def search_keyword(startCount, keyword, sort):
    driver.get(f'https://www.oliveyoung.co.kr/store/search/getSearchMain.do?startCount={startCount}&sort={sort}&goods_sort={sort}&collection=ALL&realQuery={keyword}&reQuery=&viewtype=image&category=&catename=LCTG_ID&catedepth=1&rt=&setMinPrice=&setMaxPrice=&listnum=48&tmp_requery=&tmp_requery2=&categoryDepthValue=&cateId=&cateId2=&BenefitAll_CHECK=&query={keyword}&selectCateNm=전체&typeChk=list&branChk=&brandTop=&attrChk=&attrTop=&onlyOneBrand=&quickYn=N&cateChk=&benefitChk=&attrCheck0=&attrCheck1=&attrCheck2=&attrCheck3=&attrCheck4=&brandChkList=&benefitChkList=&_displayImgUploadUrl=https://image.oliveyoung.co.kr/uploads/images/display/&recobellMbrNo=null&recobellCuid=8b47cf9f-efd1-48e4-8f83-10ee8a07945b&sale_below_price=&sale_over_price=');
    driver.implicitly_wait(3) # 최대 3초 동적페이지 대기

# 상세보기
def detail_view(outer_num, inner_num):
    tryCount = 0
    while(True):
        try:
            tryCount = tryCount + 1
            wait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, f"#ajaxList > ul:nth-child({outer_num}) > li:nth-child({inner_num}) a"))).click()
            return 1
        except Exception as e:
            print("#ajaxList 1~12번 ul에 1~4번 li에 a 찾아서 클릭하기 오류")
            print(e)
            if tryCount == 2:
                return -1

# 구매정보
def buy_info():
    tryCount = 0
    time.sleep(1)  # 구매정보 클릭전에 페이지 로드가 한번씩 늦어서 1초 쉬어주자!
    while(True):
        try:
            tryCount = tryCount + 1
            wait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#buyInfo > a"))).click()
            return 1
        except Exception as e:
            print("구매정보 클릭시 오류")
            print(e)
            if tryCount == 2:
                return -1

# 크롤 이름
def craw_name():
    tryCount = 0
    while(True):
        try:
            tryCount = tryCount + 1
            name_el = wait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#Contents > div.prd_detail_box.renew > div.right_area > div > p.prd_name")))
            return name_el.text
        except Exception as e:
            print("제품명 오류")
            print(e)
            if tryCount == 2:
                return ""

# 크롤 타입
def craw_type():
    tryCount = 0
    while(True):
        try:
            tryCount = tryCount + 1
            type_el = wait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#artcInfo > dl:nth-child(2) > dd")))
            return type_el.text
        except Exception as e:
            print("제품주요사양 오류")
            print(e)
            if tryCount == 2:
                return ""

# 크롤 성분
def craw_sungbun():
    tryCount = 0
    while(True):
        try:
            tryCount = tryCount + 1
            sungbun_el = wait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#artcInfo > dl:nth-child(8) > dd")))
            sungbun_text = sungbun_el.text.replace(" ", "")
            sungbun_list = sungbun_text.split(",")
            sungbun_list.sort()
            return sungbun_list
        except Exception as e:
            print("모든 성분 오류")
            print(e)
            if tryCount == 2:
                return []

# 수집한 정보를 딕셔너리로 리턴
def craw_data():
    data = {
        'name' : craw_name(), # 제품명 수집
        'type': craw_type(), # 제품 주요 사양(예 : 피부타입) 수집
        'sungbun': craw_sungbun() # 성분 목록 수집
    }
    return  data


if __name__ == '__main__':
    driver =  set_chrome_driver()

    # 화장품 테이어 수집 시작
    # sort = WEIGHT/DESC,RNK/DESC (인기순)
    # sort = SALE_QTY/DESC (판매량순)

    list = []
    startCount = 0 #192
    keyword = '수분크림'
    sort = 'WEIGHT/DESC,RNK/DESC'

    isContinue = True

    while isContinue:
        search_keyword(startCount, keyword, sort)

        for i in range(1, 13): # 행
            for j in range(1, 5): # 열
                print(f'{i}행 {j}열')

                # 상세보기 클릭하기
                step1 = detail_view(i, j)
                if step1 == -1:
                    isContinue = False
                    break

                # 구매정보 클릭하기
                step2 = buy_info()
                if step2 == -1:
                    driver.back() # 브라우저 한 페이지 뒤로
                    continue

                # 제품사양, 제품이름, 테이터 만들기 (딕셔너리)
                data = craw_data()
                list.append(data)

                # 뒤로가기
                driver.back()

            if isContinue == False:
                break
        startCount = startCount + 48

    print(f'list의 크기 {len(list)}')

    # DataFrame 변환 -> csv 저장
    new_list = []
    for my_dict in list:
        dict = {}
        for key, value in my_dict.items():
            # sungbun 키를 발견하면 리스트 안의 각 성분을 새로운 키로 만들고 그 값을 1로 설정
            if key == 'sungbun':
                for v in value:
                    dict.setdefault(v, 1)
            else:
                dict.setdefault(key, value)

        new_list.append(dict)

    df = pd.DataFrame(new_list)
    df.to_csv('./data/olive.csv', encoding='utf-8-sig')