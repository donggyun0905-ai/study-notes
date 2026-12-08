# project-2. 모아몰 — JSP 쇼핑몰 + 파이썬 AI 서버로 고객 세그먼트 (KMeans)

JSP로 만든 생수 쇼핑몰 "모아몰"에, 파이썬으로 고객을 자동으로 묶어 세그먼트별 쿠폰을 주는 기능을 붙인 종합 실습입니다. 지금까지 배운 JSP · MySQL · Flask · scikit-learn이 다 들어갑니다.
코드: [moamall/python](../moamall/python/) · [moamall/java](../moamall/java/moamall/) · [moamall/webapp](../moamall/webapp/)
교안: `모아몰_학습교안.pdf`, `모아몰_DB_화면설계서.pdf`, `모아몰_기초데이터_명세.pdf`, `쇼핑몰_고객세그먼트_설계서.pdf`

---

## 1. 구조 — 누가 무엇을 하나

```
[관리자 브라우저]
   │  segmentRun.jsp 에서 k 선택 → POST
   ▼
[JSP / Tomcat]  admin/segmentProc.jsp → AdminSegmentMgr → AIClient.post("/segment/run?k=5")
   │                                                       (java.net.http.HttpClient)
   ▼  HTTP
[Flask :5001]   server.py  — 요청 값 확인 + JSON 응답만 ("창구")
   │  import segment_engine as eng
   ▼
[계산 엔진]     segment_engine.py — 주문 → 특성 → KMeans → 이름 → PCA → DB 저장
   │
   ▼
[MySQL moamall] segment_run / segment_profile / customer_segment
   ▲
[JSP]           segmentDashboard.jsp 가 DB에서 결과(DONE)를 읽어 표·산점도 표시 → 세그먼트별 쿠폰 발급
```

**왜 나눴나**: JSP는 화면과 주문을, 파이썬은 계산을 잘합니다. 둘을 HTTP(JSON)로만 연결하면 서로의 언어를 몰라도 됩니다. 엔진을 server.py에서 분리해 둬서 명령줄에서도 똑같이 돌릴 수 있습니다 (`python segment_engine.py run --k 5`).

| 엔드포인트 | 하는 일 |
|---|---|
| `GET /health` | 서버·DB 살아 있나 (주문 수 응답). JSP가 버튼 켜기 전에 확인 |
| `POST /segment/elbow?kmin=2&kmax=8` | k별 inertia · 실루엣 점수 |
| `POST /segment/run?k=5` | 계산 + 저장 → `run_id` |
| `GET /segment/plot/<run_id>` | PCA 산점도 PNG |

## 2. 고객 1명 = 숫자 6개 (RFM 변형)

| 특성 | 뜻 |
|---|---|
| `recency_days` | 마지막 주문 후 며칠 (클수록 안 옴) |
| `frequency` | 주문 횟수 |
| `monetary` | 총 구매액 |
| `avg_amount` | 1회 평균 구매액 |
| `coupon_ratio` | 쿠폰 쓴 주문 비율 (0~1) |
| `tenure_days` | 가입 후 며칠 |

SQL 한 번으로 만듭니다: `LEFT JOIN orders ... GROUP BY member_id` + `DATEDIFF`, `COALESCE`, `AVG(coupon_issue_no IS NOT NULL)`(조건식의 평균 = 비율). 취소 주문 제외, 주문 0건 회원은 묶을 근거가 없어 `HAVING COUNT > 0`으로 제외.

## 3. 계산 순서 — run_segment()

```python
df = load_features(con)                      # DB → DataFrame (회원 1명 = 1행)
X = preprocess(df)                           # ① log1p(frequency, monetary, avg_amount) ② StandardScaler
km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(X)
centers = df.groupby(labels)[FEATURES].mean()   # 군집별 '원래 단위' 평균
names = name_clusters(centers)               # 규칙으로 이름 붙이기
pcs = PCA(n_components=2).fit_transform(X)   # 6차원 → 2차원 (그림용)
```

### 전처리 두 단계의 이유

1. **로그 변환** — 구매액은 소수 고객이 엄청 큽니다. 그대로 두면 100만 원 고객 1명 때문에 나머지가 한 덩어리로 뭉갭니다. `log1p`(= log(1+x), 0도 안전)로 눌러 줍니다.
2. **표준화** — ml-1의 도미/빙어와 같은 이유. 구매액(수십만)과 쿠폰 비율(0~1)을 그대로 거리 계산하면 구매액만 봅니다.

### k 고르기 — elbow

| 지표 | 의미 |
|---|---|
| inertia | 군집 안 거리 제곱합. k가 커지면 계속 줄어듦 → **덜 줄어들기 시작하는 '팔꿈치'** 가 적당한 k |
| silhouette | 군집끼리 얼마나 잘 갈라졌나 (-1~1, 클수록 좋음) |

### 이름 붙이기 — KMeans는 번호만 줌

KMeans는 0, 1, 2… 번호만 줍니다. 군집 평균을 보고 **규칙 순서대로** 이름을 정합니다.

1. 총 구매액 최대 → **VIP**
2. 마지막 주문이 가장 오래됨 → **CHURN** (다시 만나요)
3. 가입 기간 최단 → **NEW** (새내기)
4. 쿠폰 비율 최대 → **BARGAIN** (알뜰 쇼퍼)
5. 나머지 → **NORMAL** (단골, 단골 2 …)

이미 이름이 붙은 군집은 건너뛰어 한 군집에 이름 하나. 세그먼트마다 쿠폰과 안내 문구(`MESSAGES`)가 연결됩니다.

## 4. 저장 — 한 트랜잭션 + 상태 기록

```
INSERT segment_run (status='RUNNING') → commit   ← 먼저 기록해 run_id 확보
계산 ...
INSERT segment_profile (군집 요약) ┐
INSERT customer_segment (회원별 소속·pc1·pc2) ├ 한 번에 commit
UPDATE segment_run SET status='DONE'     ┘
실패하면 rollback 후 status='FAIL', error_msg 기록
```

화면은 `DONE`만 읽으므로 계산 중이거나 실패한 결과가 보이지 않습니다. JSP에서 배운 트랜잭션(commit/rollback)이 파이썬 쪽에서도 그대로.

## 5. 테스트 데이터 — 정답을 숨겨 놓고 맞히는지 보기

| 파일 | 하는 일 |
|---|---|
| `source_products.py` | 실제 생수몰 메인 페이지 상품 목록 (robots.txt 때문에 메인 노출 상품만) |
| `spec.py` | 테이블 명세 **단일 원본** → `table.sql` DDL과 설계서 표를 같이 생성 |
| `gen_base.py` | 카테고리·상품·회원·쿠폰 → `data.sql` (`random.seed(2026)`, 비밀번호 SHA-256 '1234') |
| `gen_orders.py` | 1년 치 주문 → `data_orders.sql`. 회원마다 **페르소나**(VIP·단골·할인 사냥꾼·신규·휴면·사업자)별 구매 패턴 |
| `gen_images.py` | Pillow로 상품 대체 이미지(400×400) |
| `run_sql.py` | table → data → data_orders 순서로 MySQL에 실행 (DB 없으면 생성) |

**페르소나는 DB에 넣지 않습니다.** 엔진이 주문 기록만 보고 그 패턴을 다시 찾아내면 성공 — 정답을 알고 있는 데이터로 비지도학습을 검증하는 방법입니다.

## 6. JSP 쪽 (webapp · java)

- 사용자: 회원가입/로그인, 상품 목록·상세, 장바구니, 주문/취소, 정기배송(subscribe), 리뷰, 쿠폰함
- 관리자(`admin/`): 세그먼트 실행·대시보드·고객 목록, elbow 그래프, 세그먼트별 쿠폰 발급
- `AIClient.java` — `MOAMALL_AI_URL` 환경 변수(기본 `http://localhost:5001`), 타임아웃, 실패 시 `null` + `getLastError()`
- 패키지: `moamall.{member, product, cart, order, coupon, review, subscription, segment, common}` — myJSP의 Bean + Mgr(DAO) 패턴 그대로

---

## 배운 점

1. 비지도학습 결과는 번호뿐 → **사람이 읽을 이름을 붙이는 규칙**이 서비스의 핵심
2. 단위가 다른 특성은 로그·표준화로 맞춘 뒤 거리 계산
3. 다른 언어끼리는 HTTP + JSON으로 느슨하게 연결, 계산 결과는 DB에 남겨 화면은 DB만 읽게
