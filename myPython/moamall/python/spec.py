# 모아몰 테이블 명세 (DDL과 설계서 표를 함께 생성하기 위한 단일 원본)
# 컬럼: (이름, 타입, 키/제약, NULL 허용, 설명) → table.sql

TABLES = [
  # ── 회원 ──
  ("member", "회원", "회원", [
    ("member_id", "VARCHAR(20)", "PK", "N", "아이디"),
    ("pw", "CHAR(64)", "", "N", "비밀번호 SHA-256 (실서비스는 bcrypt 권장)"),
    ("name", "VARCHAR(30)", "", "N", "이름 (사업자는 담당자명)"),
    ("phone", "VARCHAR(15)", "", "N", "연락처"),
    ("email", "VARCHAR(100)", "", "Y", "이메일"),
    ("gender", "CHAR(1)", "", "Y", "M / F"),
    ("birth_year", "SMALLINT", "", "Y", "출생연도"),
    ("member_type", "VARCHAR(5)", "", "N", "HOME 가정 / BIZ 사업자(사무실·업소)"),
    ("biz_name", "VARCHAR(50)", "", "Y", "상호 (BIZ만)"),
    ("zipcode", "CHAR(5)", "", "Y", "우편번호"),
    ("address", "VARCHAR(100)", "", "Y", "기본 주소"),
    ("address_detail", "VARCHAR(100)", "", "Y", "상세 주소"),
    ("gu", "VARCHAR(10)", "", "Y", "부산 구 (해운대구 등) — 지역별 분석용"),
    ("role", "VARCHAR(10)", "", "N", "USER / ADMIN (기본 USER)"),
    ("status", "VARCHAR(10)", "", "N", "ACTIVE / DORMANT / WITHDRAW (기본 ACTIVE)"),
    ("join_date", "DATETIME", "", "N", "가입일"),
    ("last_login", "DATETIME", "", "Y", "마지막 로그인"),
  ], ["INDEX idx_member_type (member_type, status)"]),

  # ── 상품 ──
  ("category", "카테고리", "상품", [
    ("category_id", "INT", "PK", "N", "카테고리 번호"),
    ("name", "VARCHAR(30)", "", "N", "생수 / 탄산수 / 대용량·업소용 / 쌀·잡곡 / 용품"),
    ("sort_no", "TINYINT", "", "N", "메뉴 표시 순서"),
  ], []),
  ("product", "상품", "상품", [
    ("product_no", "INT AUTO_INCREMENT", "PK", "N", "상품 번호"),
    ("category_id", "INT", "FK", "N", "→ category"),
    ("name", "VARCHAR(100)", "", "N", "상품명 (예: 스파클 2L 12병)"),
    ("volume_ml", "INT", "", "N", "1병 용량(ml), 혼합 세트·쌀·용품은 0"),
    ("pack_qty", "INT", "", "N", "묶음 병 수"),
    ("price", "INT", "", "N", "정가"),
    ("sale_price", "INT", "", "N", "판매가"),
    ("stock", "INT", "", "N", "재고 (묶음 단위)"),
    ("image", "VARCHAR(200)", "", "Y", "대표 이미지 파일명"),
    ("description", "TEXT", "", "Y", "상세 설명"),
    ("subscribe_yn", "CHAR(1)", "", "N", "정기배송 가능 여부 Y/N"),
    ("status", "VARCHAR(10)", "", "N", "ON 판매 / SOLDOUT 품절 / OFF 숨김"),
    ("reg_date", "DATETIME", "", "N", "등록일"),
  ], ["INDEX idx_product_cat (category_id, status)"]),
  ("review", "상품 후기", "상품", [
    ("review_no", "INT AUTO_INCREMENT", "PK", "N", "후기 번호"),
    ("product_no", "INT", "FK", "N", "→ product"),
    ("member_id", "VARCHAR(20)", "FK", "N", "→ member"),
    ("order_no", "INT", "FK", "N", "→ orders (구매자만 작성)"),
    ("rating", "TINYINT", "", "N", "별점 1~5"),
    ("content", "VARCHAR(1000)", "", "N", "내용"),
    ("reg_date", "DATETIME", "", "N", "작성일"),
  ], ["UNIQUE KEY uk_review (order_no, product_no)"]),

  # ── 주문 ──
  ("cart", "장바구니", "주문", [
    ("cart_no", "INT AUTO_INCREMENT", "PK", "N", "장바구니 번호"),
    ("member_id", "VARCHAR(20)", "FK", "N", "→ member"),
    ("product_no", "INT", "FK", "N", "→ product"),
    ("qty", "INT", "", "N", "수량"),
    ("reg_date", "DATETIME", "", "N", "담은 날짜"),
  ], ["UNIQUE KEY uk_cart (member_id, product_no)"]),
  ("subscription", "정기배송", "주문", [
    ("sub_no", "INT AUTO_INCREMENT", "PK", "N", "정기배송 번호"),
    ("member_id", "VARCHAR(20)", "FK", "N", "→ member"),
    ("product_no", "INT", "FK", "N", "→ product"),
    ("qty", "INT", "", "N", "회당 수량"),
    ("cycle_weeks", "TINYINT", "", "N", "배송 주기 1 / 2 / 4주"),
    ("discount_rate", "TINYINT", "", "N", "정기배송 할인율(%) 기본 5"),
    ("next_date", "DATE", "", "Y", "다음 배송일"),
    ("status", "VARCHAR(10)", "", "N", "ACTIVE / PAUSE / CANCEL"),
    ("start_date", "DATE", "", "N", "시작일"),
    ("end_date", "DATE", "", "Y", "해지일"),
  ], ["INDEX idx_sub_next (status, next_date)"]),
  ("orders", "주문", "주문", [
    ("order_no", "INT AUTO_INCREMENT", "PK", "N", "주문 번호"),
    ("member_id", "VARCHAR(20)", "FK", "N", "→ member"),
    ("order_date", "DATETIME", "", "N", "주문일시"),
    ("order_type", "VARCHAR(10)", "", "N", "NORMAL 일반 / SUBSCRIBE 정기배송"),
    ("sub_no", "INT", "FK", "Y", "→ subscription (정기배송 주문만)"),
    ("total_amount", "INT", "", "N", "상품 금액 합계"),
    ("discount_amount", "INT", "", "N", "할인 금액 (쿠폰 + 정기배송, 기본 0)"),
    ("delivery_fee", "INT", "", "N", "배송비 (3만 원 이상 무료)"),
    ("pay_amount", "INT", "", "N", "결제 금액 = 합계 − 할인 + 배송비"),
    ("coupon_issue_no", "INT", "FK", "Y", "→ coupon_issue (사용 쿠폰)"),
    ("pay_method", "VARCHAR(10)", "", "N", "CARD / BANK / SIMPLE"),
    ("receiver", "VARCHAR(30)", "", "N", "받는 사람"),
    ("receiver_phone", "VARCHAR(15)", "", "N", "받는 사람 연락처"),
    ("address", "VARCHAR(200)", "", "N", "배송 주소"),
    ("request_msg", "VARCHAR(100)", "", "Y", "배송 요청사항"),
    ("status", "VARCHAR(10)", "", "N", "PAID / SHIPPING / DONE / CANCEL"),
  ], ["INDEX idx_orders_member (member_id, order_date)"]),
  ("order_item", "주문 상품", "주문", [
    ("item_no", "INT AUTO_INCREMENT", "PK", "N", "주문 상품 번호"),
    ("order_no", "INT", "FK", "N", "→ orders"),
    ("product_no", "INT", "FK", "N", "→ product"),
    ("qty", "INT", "", "N", "수량"),
    ("unit_price", "INT", "", "N", "주문 당시 판매가 (상품 가격이 바뀌어도 유지)"),
    ("amount", "INT", "", "N", "unit_price × qty"),
  ], []),

  # ── 마케팅 ──
  ("coupon", "쿠폰", "마케팅", [
    ("coupon_id", "INT AUTO_INCREMENT", "PK", "N", "쿠폰 번호"),
    ("coupon_name", "VARCHAR(50)", "", "N", "쿠폰명"),
    ("seg_code", "VARCHAR(10)", "", "Y", "대상 세그먼트 (NULL이면 전체)"),
    ("discount_type", "VARCHAR(10)", "", "N", "RATE 비율 / AMOUNT 금액 / FREESHIP 무료배송"),
    ("discount_value", "INT", "", "N", "비율(%) 또는 금액(원)"),
    ("min_amount", "INT", "", "N", "최소 주문 금액 (기본 0)"),
    ("valid_days", "INT", "", "N", "발급 후 유효 일수"),
    ("status", "VARCHAR(10)", "", "N", "ON / OFF"),
  ], []),
  ("coupon_issue", "쿠폰 발급", "마케팅", [
    ("issue_no", "INT AUTO_INCREMENT", "PK", "N", "발급 번호"),
    ("coupon_id", "INT", "FK", "N", "→ coupon"),
    ("member_id", "VARCHAR(20)", "FK", "N", "→ member"),
    ("run_id", "INT", "FK", "Y", "→ segment_run (세그먼트 기반 발급일 때)"),
    ("issued_at", "DATETIME", "", "N", "발급일시"),
    ("expire_at", "DATETIME", "", "N", "만료일시"),
    ("used_yn", "CHAR(1)", "", "N", "사용 여부 (기본 N)"),
    ("used_order_no", "INT", "", "Y", "사용한 주문 번호"),
  ], ["INDEX idx_issue_member (member_id, used_yn, expire_at)"]),

  # ── AI 세그먼트 ──
  ("segment_run", "세그먼트 실행 이력", "AI 세그먼트", [
    ("run_id", "INT AUTO_INCREMENT", "PK", "N", "실행 번호"),
    ("k", "TINYINT", "", "N", "군집 개수"),
    ("target_type", "VARCHAR(5)", "", "N", "분석 대상 회원 유형 (기본 HOME)"),
    ("inertia", "DECIMAL(12,1)", "", "Y", "군집 내 거리 제곱합"),
    ("silhouette", "DECIMAL(5,3)", "", "Y", "실루엣 점수"),
    ("explained_ratio", "DECIMAL(5,3)", "", "Y", "PCA 2축 설명 분산 비율"),
    ("status", "VARCHAR(10)", "", "N", "RUNNING / DONE / FAIL"),
    ("error_msg", "VARCHAR(500)", "", "Y", "실패 사유"),
    ("run_at", "DATETIME", "", "N", "실행일시"),
  ], []),
  ("segment_profile", "세그먼트 요약", "AI 세그먼트", [
    ("run_id", "INT", "PK, FK", "N", "→ segment_run"),
    ("cluster_no", "TINYINT", "PK", "N", "군집 번호 (KMeans 결과)"),
    ("seg_code", "VARCHAR(10)", "", "N", "VIP / CHURN / NEW / BARGAIN / NORMAL"),
    ("seg_name", "VARCHAR(30)", "", "N", "화면 표시 이름"),
    ("member_cnt", "INT", "", "N", "소속 회원 수"),
    ("avg_recency", "DECIMAL(8,1)", "", "Y", "평균 경과일"),
    ("avg_frequency", "DECIMAL(8,2)", "", "Y", "평균 구매 횟수"),
    ("avg_monetary", "DECIMAL(12,0)", "", "Y", "평균 총 구매액"),
    ("avg_amount", "DECIMAL(10,0)", "", "Y", "평균 주문액"),
    ("avg_discount", "DECIMAL(4,3)", "", "Y", "평균 할인 주문 비율"),
    ("avg_tenure", "DECIMAL(8,1)", "", "Y", "평균 가입 일수"),
    ("message", "VARCHAR(300)", "", "Y", "세그먼트 안내 문구 (LLM 또는 템플릿)"),
  ], []),
  ("customer_segment", "회원별 세그먼트", "AI 세그먼트", [
    ("run_id", "INT", "PK, FK", "N", "→ segment_run"),
    ("member_id", "VARCHAR(20)", "PK, FK", "N", "→ member"),
    ("cluster_no", "TINYINT", "", "N", "소속 군집 번호"),
    ("pc1", "DECIMAL(8,4)", "", "Y", "PCA 1축 좌표"),
    ("pc2", "DECIMAL(8,4)", "", "Y", "PCA 2축 좌표"),
  ], ["INDEX idx_cs_cluster (run_id, cluster_no)"]),
]

# 기본값 (DDL에만 반영)
DEFAULTS = {
  ("member", "member_type"): "'HOME'", ("member", "role"): "'USER'", ("member", "status"): "'ACTIVE'",
  ("member", "join_date"): "CURRENT_TIMESTAMP",
  ("product", "subscribe_yn"): "'Y'", ("product", "status"): "'ON'", ("product", "stock"): "0",
  ("product", "reg_date"): "CURRENT_TIMESTAMP",
  ("review", "reg_date"): "CURRENT_TIMESTAMP", ("cart", "reg_date"): "CURRENT_TIMESTAMP",
  ("subscription", "discount_rate"): "5", ("subscription", "status"): "'ACTIVE'",
  ("orders", "order_date"): "CURRENT_TIMESTAMP", ("orders", "order_type"): "'NORMAL'",
  ("orders", "discount_amount"): "0", ("orders", "delivery_fee"): "0", ("orders", "status"): "'PAID'",
  ("coupon", "min_amount"): "0", ("coupon", "status"): "'ON'",
  ("coupon_issue", "issued_at"): "CURRENT_TIMESTAMP", ("coupon_issue", "used_yn"): "'N'",
  ("segment_run", "target_type"): "'HOME'", ("segment_run", "status"): "'RUNNING'",
  ("segment_run", "run_at"): "CURRENT_TIMESTAMP",
}

# 외래 키: (테이블, 컬럼, 참조 테이블, 참조 컬럼, ON DELETE)
FKS = [
  ("product", "category_id", "category", "category_id", ""),
  ("review", "product_no", "product", "product_no", ""),
  ("review", "member_id", "member", "member_id", ""),
  ("review", "order_no", "orders", "order_no", ""),
  ("cart", "member_id", "member", "member_id", "CASCADE"),
  ("cart", "product_no", "product", "product_no", "CASCADE"),
  ("subscription", "member_id", "member", "member_id", ""),
  ("subscription", "product_no", "product", "product_no", ""),
  ("orders", "member_id", "member", "member_id", ""),
  ("orders", "sub_no", "subscription", "sub_no", ""),
  ("orders", "coupon_issue_no", "coupon_issue", "issue_no", ""),
  ("order_item", "order_no", "orders", "order_no", "CASCADE"),
  ("order_item", "product_no", "product", "product_no", ""),
  ("coupon_issue", "coupon_id", "coupon", "coupon_id", ""),
  ("coupon_issue", "member_id", "member", "member_id", ""),
  ("coupon_issue", "run_id", "segment_run", "run_id", "SET NULL"),
  ("segment_profile", "run_id", "segment_run", "run_id", "CASCADE"),
  ("customer_segment", "run_id", "segment_run", "run_id", "CASCADE"),
  ("customer_segment", "member_id", "member", "member_id", "CASCADE"),
]

# 생성 순서 (참조되는 테이블 먼저). orders ↔ coupon_issue 순환 참조는 ALTER로 나중에 추가
CREATE_ORDER = ["member", "category", "product", "subscription", "segment_run", "coupon",
                "coupon_issue", "orders", "order_item", "review", "cart",
                "segment_profile", "customer_segment"]
DEFERRED_FK = {("orders", "coupon_issue_no")}


def ddl():
    t = {name: (name, kor, grp, cols, extra) for name, kor, grp, cols, extra in TABLES}
    out = ["-- 모아몰(MoaMall) 테이블 생성 스크립트 · MySQL 8.0",
           "-- 실행: mysql -uroot -p1234 --default-character-set=utf8mb4 < table.sql",
           "",
           "DROP DATABASE IF EXISTS moamall;",
           "CREATE DATABASE moamall DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
           "USE moamall;", ""]
    for name in CREATE_ORDER:
        _, kor, _, cols, extra = t[name]
        pks = [c[0] for c in cols if "PK" in c[2]]
        lines = []
        for cn, ty, key, nul, desc in cols:
            s = f"  {cn:<16} {ty}"
            if nul == "N": s += " NOT NULL"
            if (name, cn) in DEFAULTS: s += f" DEFAULT {DEFAULTS[(name, cn)]}"
            s += f" COMMENT '{desc.replace(chr(39), '')}'"
            lines.append(s)
        lines.append(f"  PRIMARY KEY ({', '.join(pks)})")
        lines += [f"  {e}" for e in extra]
        for tb, col, rt, rc, od in FKS:
            if tb == name and (tb, col) not in DEFERRED_FK:
                fk = f"  CONSTRAINT fk_{tb}_{col} FOREIGN KEY ({col}) REFERENCES {rt}({rc})"
                if od: fk += f" ON DELETE {od}"
                lines.append(fk)
        out.append(f"-- {kor}")
        out.append(f"CREATE TABLE {name} (")
        out.append(",\n".join(lines))
        out.append(f") ENGINE=InnoDB COMMENT='{kor}';")
        out.append("")
    for tb, col, rt, rc, od in FKS:
        if (tb, col) in DEFERRED_FK:
            out.append(f"-- 순환 참조(orders ↔ coupon_issue)라서 두 테이블 생성 후 추가")
            out.append(f"ALTER TABLE {tb} ADD CONSTRAINT fk_{tb}_{col} FOREIGN KEY ({col}) REFERENCES {rt}({rc});")
    out.append("")
    out.append("-- 카테고리 · 상품 · 회원 데이터는 data.sql에서 입력")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    open("table.sql", "w", encoding="utf-8").write(ddl())
    print("table.sql 생성,", len(TABLES), "개 테이블")
