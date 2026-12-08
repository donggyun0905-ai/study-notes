# crawling-1. 웹 크롤링 — requests + BeautifulSoup / Selenium

| | requests + BeautifulSoup | Selenium |
|---|---|---|
| 하는 일 | HTML을 **받아서** 읽기 | 진짜 브라우저를 **조종**해서 읽기 |
| 맞는 페이지 | 정적 페이지 (HTML에 내용이 이미 있음) | 동적 페이지 (JS가 나중에 내용을 그림, 클릭해야 보임) |
| 속도 | 빠름 | 느림 (브라우저를 띄움) |
| 실습 | [mongodb/mongoDB_07.py](../mongodb/mongoDB_07.py) — davelee-fun 상품 목록 | [crawling/ex5.py](../crawling/ex5.py) — 올리브영 수분크림 성분 |

교안: `올리브영_크롤링_학습교안.pdf`, `07_mongodb_with_pythoncrawling.pdf`

---

## 1. 정적 페이지 — requests + BeautifulSoup (mongoDB_07.py)

```python
import requests
from bs4 import BeautifulSoup as bs

res = requests.get(url)                                    # ① HTML 받기
soup = bs(res.content, 'html.parser')                      # ② 파싱
for item in soup.select('div.card-body'):                  # ③ CSS 선택자로 여러 개
    category = item.select_one('h2.card-title').text       #    한 개
    category = category.replace('관련 상품 추천', '').strip()
    collection.insert_one({'category': category, ...})     # ④ MongoDB 저장
```

- `select()` → 리스트, `select_one()` → 첫 번째 하나
- `.text`로 태그 안 글자만, `.strip()`으로 앞뒤 공백 제거
- 페이지 넘기기: `url + '/page' + str(n)` 처럼 **URL 규칙**을 찾아 반복. 없는 페이지에서 예외가 나면 `break`

## 2. 동적 페이지 — Selenium (ex5.py)

### 흐름

```
검색 결과 페이지 (48개 = 12행 × 4열)
  └ for i(행) for j(열):
       ① 상품 클릭 (detail_view)
       ② '구매정보' 탭 클릭 (buy_info)       ← 성분은 이 탭을 눌러야 나타남
       ③ 이름 · 사양 · 성분 읽기 (craw_data)
       ④ driver.back() 으로 목록 복귀
  └ startCount += 48 → 다음 페이지
→ DataFrame → olive.csv
```

### 핵심 코드

```python
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
# webdriver-manager: 크롬 버전에 맞는 드라이버를 자동으로 받아 줌

wait(driver, 10).until(
    EC.element_to_be_clickable((By.CSS_SELECTOR, "#buyInfo > a"))).click()
```

**명시적 대기**(`WebDriverWait ... until`)가 핵심입니다. 동적 페이지는 요소가 늦게 생기므로 "있을 때까지 최대 10초 기다렸다가 클릭"해야 합니다. 바로 `find_element`하면 아직 없어서 에러가 납니다.

| 대기 방식 | 코드 | 특징 |
|---|---|---|
| 암묵적 | `driver.implicitly_wait(3)` | 모든 요소 찾기에 최대 3초 |
| 명시적 | `wait(driver, 10).until(EC...)` | 특정 조건(클릭 가능 등)까지 |
| 고정 | `time.sleep(1)` | 무조건 쉼 — 최후의 수단 |

### 재시도 패턴

모든 크롤 함수가 같은 모양입니다: **2번까지 시도하고, 실패하면 빈 값(-1, "", [])을 돌려줘서 전체가 멈추지 않게** 합니다.

```python
def craw_name():
    tryCount = 0
    while True:
        try:
            tryCount += 1
            return wait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "..."))).text
        except Exception as e:
            print("제품명 오류", e)
            if tryCount == 2:
                return ""
```

### 성분 리스트 → 원-핫 열

```python
# {'name': 'A크림', 'sungbun': ['글리세린', '정제수']}
#   → {'name': 'A크림', '글리세린': 1, '정제수': 1}
for v in value:
    dict.setdefault(v, 1)
df = pd.DataFrame(new_list)        # 없는 성분 칸은 NaN
```

성분마다 열을 만들어 "이 성분이 들어 있으면 1" 표로 바꾸는 것 — 나중에 성분으로 제품을 비교·분류하기 위한 전처리입니다. 결과가 [crawling/olive.csv](../crawling/olive.csv)입니다.

> **주의** — `list`, `dict`를 변수 이름으로 썼는데, 파이썬 내장 함수 이름을 덮어써서 그 뒤로 `list()`를 못 씁니다. `items`, `row` 같은 이름이 안전합니다.

### selenium-stealth와 크롤링 예절

수업 코드는 `selenium-stealth`와 User-Agent 변경으로 "자동화 브라우저" 표시를 숨깁니다. 직접 크롤링할 때는 **robots.txt를 먼저 확인**합니다 — 모아몰 상품 수집(`source_products.py`)에서도 `/product` 경로가 robots.txt로 막혀 있어 메인 페이지 노출 상품만 썼습니다.

---

## 이럴 땐 이렇게

| 상황 | 선택 |
|---|---|
| 페이지 소스 보기(Ctrl+U)에 원하는 글자가 있다 | requests + bs4 |
| 소스에 없고, 클릭·스크롤해야 나온다 | Selenium |
| 요소를 못 찾는다는 에러 | 명시적 대기 `WebDriverWait` 추가 |
| CSS 선택자 구하기 | 개발자도구 → 요소 우클릭 → Copy → Copy selector |
| 결과를 엑셀로 | `df.to_csv(path, encoding='utf-8-sig')` |
