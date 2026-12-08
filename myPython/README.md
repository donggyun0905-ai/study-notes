# Python 공부노트 — 목차

`C:\pycharm`에 흩어져 있던 파이썬 수업 자료(2026-10-21 ~ 11-09)를 주제별 폴더로 나누고 공부노트를 붙였습니다.
각 노트는 [myJSP](../myJSP/README.md)와 같이 **구조 파악 → 코드 분석 → "이럴 땐 이렇게" 템플릿** 순서입니다.

---

## 파일 목록

### 2026-10-21 ~ 10-23 (파이썬 기초 · 개발환경)

| 파일 | 내용 | 코드 |
|---|---|---|
| [00_개발환경_PyCharm과pip.md](./공부노트/00_개발환경_PyCharm과pip.md) | pip · requirements.txt, 그래프 한글 깨짐, 상대경로가 안 맞는 이유, `__main__` | 전체 |
| [ch02-04_파이썬기초.md](./공부노트/ch02-04_파이썬기초.md) | 자바와 다른 점, % 서식, 진법, 리스트·range, turtle, 모듈 import | [ch02](./ch02/) · [ch03](./ch03/) · [ch04](./ch04/) · [module](./module/) |

### 2026-10-23 ~ 10-28 (MongoDB)

| 파일 | 내용 | 코드 |
|---|---|---|
| [mongodb_1_기본명령과CRUD.md](./공부노트/mongodb_1_기본명령과CRUD.md) | RDB ↔ MongoDB 용어, SQL ↔ MQL 대응표, 배열 연산자, upsert, pymongo CRUD | [01_mongodb_basic.js](./mongodb/01_mongodb_basic.js) · [mongoDB_03.py](./mongodb/mongoDB_03.py) |
| [mongodb_2_조회연산자와집계.md](./공부노트/mongodb_2_조회연산자와집계.md) | aggregate 파이프라인($match·$group·$unwind·$lookup), 연습문제 10개, 텍스트 인덱스, **발견한 버그**(2012→2011) | [02_mongodb_aggregation.js](./mongodb/02_mongodb_aggregation.js) · [mongoDB_04](./mongodb/mongoDB_04.py) · [05](./mongodb/mongoDB_05.py) · [07](./mongodb/mongoDB_07.py) |

### 2026-10-29 (Flask + MySQL)

| 파일 | 내용 | 코드 |
|---|---|---|
| [flask_1_회원가입로그인과메모장CRUD.md](./공부노트/flask_1_회원가입로그인과메모장CRUD.md) | JSP ↔ Flask 대응, pymysql 연결 패턴, 비밀번호 해시, `<int:id>` 라우트, PRG 패턴 | [memberFlask](./flask/memberFlask/) · [noteFlask](./flask/noteFlask/) |

### 2026-10-29 ~ 11-03 (데이터 분석 · 크롤링)

| 파일 | 내용 | 코드 |
|---|---|---|
| [data_1_numpy_pandas_matplotlib.md](./공부노트/data_1_numpy_pandas_matplotlib.md) | ndarray·shape·reshape·불리언 인덱싱, Series/DataFrame, 그래프 함수 | [numpy_pandas](./numpy_pandas/) |
| [crawling_1_requests_bs4_selenium.md](./공부노트/crawling_1_requests_bs4_selenium.md) | 정적(bs4) vs 동적(Selenium), 명시적 대기, 재시도 패턴, 성분 → 원-핫 열 | [crawling/ex5.py](./crawling/ex5.py) → [olive.csv](./crawling/olive.csv) |

### 2026-10-30 ~ 11-03 (머신러닝 — 혼공머신 흐름)

| 파일 | 내용 | 코드 |
|---|---|---|
| [ml_1_KNN분류와데이터전처리.md](./공부노트/ml_1_KNN분류와데이터전처리.md) | 러닝의 종류, KNN, 훈련/테스트 분리(stratify), 스케일 문제와 표준화, 애플수박 과제 | [1-3](./ml/1-3.py) · [2-1](./ml/2-1.py) · [2-2](./ml/2-2.py) · [2-2_fruit](./ml/2-2_fruit.py) |
| [ml_2_회귀모델.md](./공부노트/ml_2_회귀모델.md) | KNN 회귀, R²·MAE, 과대/과소적합, 선형·다항 회귀, PolynomialFeatures | [3-1](./ml/3-1.py) · [3-2](./ml/3-2.py) · [3-3](./ml/3-3.py) |
| [ml_3_로지스틱회귀와이미지군집.md](./공부노트/ml_3_로지스틱회귀와이미지군집.md) | 다중 분류, predict_proba, 시그모이드, 과일 사진 평균과 argsort | [4-1](./ml/4-1.py) · [6-1](./ml/6-1.py) |

### 2026-11-04 ~ 11-09 (프로젝트)

| 파일 | 내용 | 코드 |
|---|---|---|
| [project_1_IceDrink_판매량예측.md](./공부노트/project_1_IceDrink_판매량예측.md) | 선형 회귀 다중 출력, 특성 공학(weekend·heat)으로 R² 0.742 → 0.972, joblib 저장, Flask 서비스 | [icedrink](./icedrink/) |
| [project_2_모아몰_고객세그먼트.md](./공부노트/project_2_모아몰_고객세그먼트.md) | JSP ↔ Flask AI 서버 연결, RFM 특성, 로그·표준화, KMeans·elbow·실루엣, 군집 이름 규칙, PCA, 트랜잭션 저장 | [moamall](./moamall/) |
| [project_3_합성데이터만들기.md](./공부노트/project_3_합성데이터만들기.md) | seed 고정, 진짜 뼈대 + 가짜 살, 정답 숨기기 — 부산 도시철도 · IceDrink · 모아몰 주문 | [busan_metro](./busan_metro/) |

---

## 큰 그림 — 배운 것들이 어떻게 이어지나

```
[파이썬 기초]  변수 · 리스트 · 함수 · 모듈            ← ch02~04
   │
   ├─▶ [저장]   MongoDB (문서형)  ← mongodb       MySQL (관계형) ← flask
   │
   ├─▶ [수집]   requests/bs4 · Selenium → CSV / MongoDB  ← crawling, mongoDB_07
   │
   ├─▶ [다루기] numpy · pandas · matplotlib                 ← numpy_pandas
   │
   ├─▶ [학습]   분류(KNN·로지스틱) → 회귀(선형·다항) → 군집(KMeans)  ← ml
   │              표준화 · 특성 공학 · 과대/과소적합
   │
   └─▶ [서비스] Flask로 모델을 웹에 ← icedrink
                JSP 쇼핑몰 ↔ Flask AI 서버 ↔ MySQL ← moamall (지금까지 전부)
```

---

## 폴더 구조

```
myPython/
├── ch02/ ch03/ ch04/     파이썬 기초 (원래 ch02.zip ~ ch04.zip)
├── module/               module1.py, myTurtle.py, data1.txt
├── numpy_pandas/         ex1(numpy) ex2(pandas) ex3(matplotlib)
├── crawling/             ex5.py 올리브영 Selenium, olive.csv 결과
├── mongodb/              01·02 .js (셸), mongoDB_03/04/05/07.py
├── flask/                memberFlask/, noteFlask/ (원래 zip), tblMember2.sql
├── ml/                   1-3 ~ 6-1.py, 2-2_fruit 과제, fruits300.npy, 러닝의 종류.txt
├── icedrink/             IceDrink 프로젝트 (원래 IceDrink.zip)
├── vegita/               배추 가격 데이터 (price data.csv)
├── busan_metro/          make_data.py, busan_metro_2026.csv, style.css
├── moamall/
│   ├── python/           AI 서버 · 세그먼트 엔진 · 데이터 생성기
│   ├── java/moamall/     Bean · Mgr (원래 java.zip)
│   └── webapp/           JSP 화면 (원래 webapp.zip, 라이브러리 jar 제외)
└── 공부노트/
```

## 옮기지 않은 것

| 항목 | 이유 |
|---|---|
| `.env` | Cloudflare 토큰이 들어 있음 — 저장소에 올리면 안 됨 |
| 교안 PDF 13개 (~17MB) | 강사 자료. 노트마다 교안 이름만 적어 둠 |
| `*.zip`, `*.jar` | 압축은 풀어서 넣음. jar는 `.gitignore` 대상 |
| `gif.zip`, `jpg.zip`, `static.zip` | 수업용 이미지·부트스트랩 템플릿 묶음 (소스 아님) |
| 루트의 중복 파일 (`server2.py`, `graph.py`, `testing.py`, `index*.html`, `*.svg`, `build_icecream_csv.py`) | IceDrink.zip 안의 최종본과 같거나 이전 버전 → zip 쪽을 사용 |
| `20261109_*.jpg` 5장, `Intro_en.properties` | Spring Tools(STS) 설치 화면·i18n 예제 → SpringBoot 수업 자료 (`20261105_*.jpg`는 IceDrink 화면이라 [icedrink/screenshot.jpg](./icedrink/screenshot.jpg)로 넣음) |
