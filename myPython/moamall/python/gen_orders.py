# 모아몰 1년 치 주문 생성기 → data_orders.sql
# - 회원 페르소나(VIP · 단골 · 할인 사냥꾼 · 신규 · 휴면 · 사업자)마다 구매 주기 · 금액 · 쿠폰 사용 · 정기배송 패턴을 다르게 만든다
# - 페르소나는 DB에 넣지 않는다. 세그먼트 엔진이 주문 기록만 보고 이 패턴을 다시 찾아내는지 확인하는 것이 목표
# - 날짜는 기준 시각(2026-10-31 23:59:59)으로 만들고, SQL 마지막에 '실행한 날'로 한꺼번에 옮긴다
# 실행: python gen_orders.py  (gen_base.py와 같은 폴더)

import random
from datetime import datetime, timedelta

import gen_base                                   # 회원 · 상품을 data.sql과 똑같이 다시 만든다 (seed 2026)

PRODUCTS = gen_base.build_products()
MEMBERS = gen_base.build_members()
P = {p["product_no"]: p for p in PRODUCTS}
BASE = gen_base.NOW                                # 2026-10-31 23:59:59
YEAR_AGO = BASE - timedelta(days=365)
random.seed(2027)                                  # 주문용 난수 (회원 데이터와 분리)

FREE, FEE, SUB_RATE = 30000, 3000, 5
WELCOME, FREESHIP, TIMESALE = 1, 2, 8               # 쿠폰 번호 (data.sql)


def pid(name):
    """상품명으로 번호 찾기 (product_no는 정렬 순서로 정해지므로 이름으로 찾는다)"""
    return next(p["product_no"] for p in PRODUCTS if p["name"] == name)


# 페르소나별 자주 사는 상품 (상품명, 가중치)
POOL = {
    "VIP": [("스파클 2L 30병", 5), ("스파클 2L 60병", 3), ("스파클 2L 48병", 3), ("스파클 2L 36병", 3), ("스파클 500ml 80병", 3),
            ("스파클 500ml 200병", 1), ("스파클 1L 120병", 1), ("스파클링 500ml 80병 플레인", 2), ("신선미 2026년 햅쌀 10.8kg", 1),
            ("2L 30병 + 500ml 20병", 2)],
    "LOYAL": [("스파클 2L 12병", 4), ("스파클 2L 18병", 3), ("스파클 2L 30병", 3), ("스파클 500ml 40병", 3), ("스파클 500ml 80병", 2),
              ("스파클 1L 36병", 2), ("스파클링 500ml 40병 플레인", 1)],
    "BARGAIN": [("스파클 2L 6병", 3), ("스파클 2L 12병", 4), ("스파클 500ml 20병", 3), ("스파클 500ml 40병", 3), ("스파클 1L 12병", 2),
                ("스파클 330ml 20병", 1), ("스파클 330ml 40병", 1), ("스파클링 500ml 20병 플레인", 1)],
    "NEW": [("스파클 2L 12병", 4), ("스파클 2L 18병", 2), ("스파클 500ml 40병", 3), ("스파클 1L 36병", 1), ("스파클 2L 30병", 1)],
    "CHURN": [("스파클 2L 12병", 4), ("스파클 2L 30병", 2), ("스파클 500ml 40병", 3), ("스파클 2L 18병", 2)],
    "BIZ": [("500ml 600병(30팩) 대량/단체/사무실/행사/업소/특판", 2), ("2L 180병(30팩) 대량/단체/사무실/행사/업소/특판", 2),
            ("18.9L 4통, 빈통회수", 3), ("18.9L 6통, 빈통회수", 2), ("12L 4통, 빈통회수", 2), ("15L 5통, 빈통회수", 2),
            ("200ml 1500병(50팩) 대량/단체/사무실/행사/업소/특판", 1), ("스파클 종이컵 185ml, 1000개입", 2)],
}
POOL = {k: ([pid(n) for n, _ in v], [w for _, w in v]) for k, v in POOL.items()}
# 한 주문의 상품 종류 수 · 수량 범위
SHAPE = {"VIP": ((2, 3), (1, 2)), "LOYAL": ((1, 2), (1, 2)), "BARGAIN": ((1, 1), (1, 2)), "NEW": ((1, 2), (1, 1)),
         "CHURN": ((1, 1), (1, 2)), "BIZ": ((1, 2), (1, 3))}
# 1년 주문 횟수 (NEW · CHURN은 기간 전체 횟수)
FREQ = {"VIP": (25, 40), "LOYAL": (10, 20), "BARGAIN": (8, 15), "NEW": (1, 3), "CHURN": (3, 6), "BIZ": (12, 30)}
COUPON_P = {"VIP": 0.05, "LOYAL": 0.08, "BARGAIN": 0.85, "NEW": 0.10, "CHURN": 0.08, "BIZ": 0.0}
REVIEW_P = {"VIP": 0.12, "LOYAL": 0.18, "BARGAIN": 0.08, "NEW": 0.30, "CHURN": 0.12, "BIZ": 0.03}
REVIEW_TXT = {
    5: ["늘 시키는 물이에요. 배송이 빠르고 포장도 깔끔해요.", "병당 가격이 좋아서 계속 주문하고 있어요.", "정기배송으로 받는데 제때 와서 편해요.",
        "무거운 물을 문 앞까지 가져다주니 정말 편해요.", "맛이 깔끔하고 가격도 괜찮아요. 재구매 의사 있어요."],
    4: ["무난하게 잘 마시고 있어요. 박스가 조금 찌그러져 왔어요.", "가격 대비 만족해요. 배송이 하루 늦었어요.", "좋아요. 다음엔 큰 묶음으로 사려고요."],
    3: ["보통이에요. 할인할 때 사면 괜찮아요.", "물맛은 괜찮은데 배송 상자가 젖어 있었어요."],
}

orders, items, issues, subs, reviews = [], [], [], [], []


def rand_time(start, end):
    t = start + timedelta(seconds=random.randint(0, max(1, int((end - start).total_seconds()))))
    return t.replace(hour=random.randint(8, 22), minute=random.randint(0, 59), second=0)


def status_of(t):
    """기준 시각과의 거리로 주문 상태 결정"""
    age = BASE - t
    if age < timedelta(days=1):
        return "PAID"
    if age < timedelta(days=3):
        return "SHIPPING"
    return "CANCEL" if random.random() < 0.02 else "DONE"


def issue(coupon_id, mid, issued, expire, used_order=None):
    issues.append(dict(issue_no=len(issues) + 1, coupon_id=coupon_id, member_id=mid, run_id=None,
                       issued_at=issued, expire_at=expire, used_yn="Y" if used_order else "N", used_order_no=used_order))
    return len(issues)


def add_order(m, t, persona, lines, otype="NORMAL", sub_no=None, coupon=None):
    """lines: [(상품 번호, 수량)] → 주문 1건 (쿠폰: None · 'welcome' · 'auto')"""
    no = len(orders) + 1
    goods = sum(P[n]["sale_price"] * q for n, q in lines)
    fee = 0 if goods >= FREE else FEE
    disc, issue_no, st = 0, None, status_of(t)
    if otype == "SUBSCRIBE":
        disc = goods * SUB_RATE // 100
    elif coupon == "welcome" and goods >= 10000:
        disc, issue_no = 3000, "welcome"
    elif coupon == "auto":
        if goods >= 10000:
            disc = 2000
            issue_no = issue(TIMESALE, m["member_id"], t - timedelta(days=1), t + timedelta(days=2), no)
        elif fee:
            disc = fee
            issue_no = issue(FREESHIP, m["member_id"], t - timedelta(days=5), t + timedelta(days=9), no)
    orders.append(dict(order_no=no, member_id=m["member_id"], order_date=t, order_type=otype, sub_no=sub_no,
                       total_amount=goods, discount_amount=disc, delivery_fee=fee, pay_amount=goods - disc + fee,
                       coupon_issue_no=issue_no, pay_method=random.choice(["CARD", "CARD", "CARD", "SIMPLE", "BANK"]),
                       receiver=m["name"], receiver_phone=m["phone"],
                       address=f"({m['zipcode']}) {m['address']}, {m['address_detail']}",
                       request_msg=random.choice(["문 앞에 놓아 주세요", "문 앞에 놓아 주세요", "경비실에 맡겨 주세요", "배송 전에 연락 주세요"]),
                       status=st))
    for n, q in lines:
        items.append(dict(order_no=no, product_no=n, qty=q, unit_price=P[n]["sale_price"], amount=P[n]["sale_price"] * q))
    if st == "DONE" and random.random() < REVIEW_P[persona]:
        r = random.choices([5, 4, 3], [62, 30, 8])[0]
        reviews.append(dict(product_no=lines[0][0], member_id=m["member_id"], order_no=no, rating=r,
                            content=random.choice(REVIEW_TXT[r]), reg_date=min(BASE, t + timedelta(days=random.randint(3, 10)))))
    return no


def lines_for(persona):
    (k1, k2), (q1, q2) = SHAPE[persona]
    nos, ws = POOL[persona]
    picked = set(random.choices(nos, ws, k=random.randint(k1, k2)))
    return [(n, random.randint(q1, q2)) for n in picked]


def add_subscription(m, persona, product, qty, cycle, start, end=None, status="ACTIVE", next_date=None):
    """정기배송 1건 + 주기마다 SUBSCRIBE 주문 생성"""
    sub_no = len(subs) + 1
    t, last = start, None
    stop = end or BASE
    while t <= stop:
        add_order(m, t.replace(hour=random.randint(8, 11)), persona, [(product, qty)], "SUBSCRIBE", sub_no)
        last = t
        t += timedelta(weeks=cycle)
    subs.append(dict(sub_no=sub_no, member_id=m["member_id"], product_no=product, qty=qty, cycle_weeks=cycle,
                     discount_rate=SUB_RATE, next_date=(next_date or (last + timedelta(weeks=cycle))).date() if status == "ACTIVE" else None,
                     status=status, start_date=start.date(), end_date=end.date() if status == "CANCEL" else None))


# ── 회원별 주문 만들기 ──
for m in MEMBERS:
    persona = m["persona"]
    if persona == "ADMIN" or m["status"] != "ACTIVE" and persona != "CHURN":
        continue
    join = m["join_date"]
    start = max(join, YEAR_AGO)
    end = BASE
    if persona == "CHURN":                              # 6~11개월 전에 발길이 끊김
        end = BASE - timedelta(days=random.randint(180, 330))
        start = max(join, end - timedelta(days=200))
    span = max(1, (end - start).days)
    lo, hi = FREQ[persona]
    n = random.randint(lo, hi)
    if persona in ("VIP", "LOYAL", "BARGAIN", "BIZ"):
        n = max(1, round(n * span / 365))

    # 정기배송 (VIP 50% · 단골 25% · 휴면 20%는 해지)
    has_sub = (persona == "VIP" and random.random() < 0.5) or (persona == "LOYAL" and random.random() < 0.25)
    if m["member_id"] == "moa1":
        has_sub = False                                 # moa1은 아래에서 고정 시나리오로
    if has_sub:
        prod = pid(random.choice(["스파클 2L 30병", "스파클 2L 12병", "스파클 500ml 80병", "스파클 1L 36병"]))
        cycle = random.choice([2, 2, 4])
        add_subscription(m, persona, prod, random.randint(1, 2), cycle, start + timedelta(days=random.randint(0, 60)))
        n = max(1, n // 2)                              # 정기배송이 있으면 일반 주문은 절반
    if persona == "CHURN" and random.random() < 0.2:
        add_subscription(m, persona, pid("스파클 2L 12병"), 1, 2, start, end, "CANCEL")
        n = max(1, n // 2)

    times = sorted(rand_time(start, end) for _ in range(n))
    for i, t in enumerate(times):
        if i == 0 and join >= BASE - timedelta(days=400):
            used = (t - join) <= timedelta(days=30)     # 가입 30일 안의 첫 주문이면 가입 쿠폰 사용
            add_order(m, t, persona, lines_for(persona), coupon="welcome" if used else None)
        else:
            add_order(m, t, persona, lines_for(persona), coupon="auto" if random.random() < COUPON_P[persona] else None)

# ── 테스트 계정 고정 시나리오 ──
moa1 = next(m for m in MEMBERS if m["member_id"] == "moa1")
nxt = BASE + timedelta(days=5)                          # 다음 배송: 실행일 + 5일 (변경 가능한 상태)
add_subscription(moa1, "VIP", pid("스파클 2L 12병"), 2, 2, nxt - timedelta(weeks=20), next_date=nxt)
add_subscription(moa1, "VIP", pid("스파클링 500ml 40병 플레인"), 1, 4, BASE - timedelta(days=150), BASE - timedelta(days=40), "PAUSE")
subs[-1]["status"], subs[-1]["end_date"] = "PAUSE", None

# 가입 쿠폰 행: 첫 주문에 'welcome'으로 표시된 주문과 연결
for o in orders:
    if o["coupon_issue_no"] == "welcome":
        m = next(x for x in MEMBERS if x["member_id"] == o["member_id"])
        o["coupon_issue_no"] = issue(WELCOME, m["member_id"], m["join_date"], m["join_date"] + timedelta(days=30), o["order_no"])
welcomed = {i["member_id"] for i in issues if i["coupon_id"] == WELCOME}
for m in MEMBERS:   # 최근 가입했는데 아직 쓰지 않은 가입 쿠폰
    if m["persona"] in ("NEW",) and m["member_id"] not in welcomed:
        issue(WELCOME, m["member_id"], m["join_date"], m["join_date"] + timedelta(days=30))


# ── SQL 출력 ──
def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, datetime):
        return f"'{v:%Y-%m-%d %H:%M:%S}'"
    if hasattr(v, "isoformat"):
        return f"'{v.isoformat()}'"
    return "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'"


def ins(table, rows, chunk=500):
    cols = list(rows[0].keys())
    return "\n".join(f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n"
                     + ",\n".join("(" + ", ".join(q(r[c]) for c in cols) + ")" for r in rows[i:i + chunk]) + ";"
                     for i in range(0, len(rows), chunk))


sql = ["-- 모아몰 1년 치 주문 데이터 (gen_orders.py, random.seed(2027))",
       f"-- 주문 {len(orders):,} · 주문 상품 {len(items):,} · 정기배송 {len(subs)} · 쿠폰 발급 {len(issues):,} · 후기 {len(reviews):,}",
       "-- 실행 순서: table.sql → data.sql → data_orders.sql (이 파일이 마지막)",
       "SET NAMES utf8mb4;", "USE moamall;", "",
       "-- 정기배송", ins("subscription", subs), "",
       "-- 쿠폰 발급 (주문보다 먼저: orders.coupon_issue_no가 참조)", ins("coupon_issue", issues), "",
       "-- 주문 · 주문 상품", ins("orders", orders), ins("order_item", items), "",
       "-- 후기", ins("review", reviews), "",
       "-- 날짜를 실행한 날로 옮기기: 기준 시각 2026-10-31 23:59:59가 '어제 밤'이 되도록 모든 날짜를 같은 일수만큼 이동",
       "SET @shift = DATEDIFF(CURDATE(), '2026-11-01');",
       "UPDATE member SET join_date = join_date + INTERVAL @shift DAY, last_login = last_login + INTERVAL @shift DAY;",
       "UPDATE product SET reg_date = reg_date + INTERVAL @shift DAY;",
       "UPDATE orders SET order_date = order_date + INTERVAL @shift DAY;",
       "UPDATE review SET reg_date = reg_date + INTERVAL @shift DAY;",
       "UPDATE coupon_issue SET issued_at = issued_at + INTERVAL @shift DAY, expire_at = expire_at + INTERVAL @shift DAY;",
       "UPDATE subscription SET start_date = start_date + INTERVAL @shift DAY, next_date = next_date + INTERVAL @shift DAY, "
       "end_date = end_date + INTERVAL @shift DAY;",
       "SELECT @shift AS '이동한 일수', (SELECT COUNT(*) FROM orders) AS '주문 수';"]
open("data_orders.sql", "w", encoding="utf-8").write("\n".join(sql) + "\n")
print(f"주문 {len(orders):,} · 주문 상품 {len(items):,} · 정기배송 {len(subs)} · 쿠폰 발급 {len(issues):,} · 후기 {len(reviews):,}")
