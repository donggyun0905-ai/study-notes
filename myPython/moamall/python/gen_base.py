# 모아몰 기초 데이터 생성기: 카테고리 · 상품 · 회원 → data.sql
# 실행: python gen_base.py  → data.sql, products.csv, member_persona.csv, image_map.csv
import csv
import hashlib
import random
import re
from datetime import datetime, timedelta

from source_products import RAW

random.seed(2026)                                                    # 누가 실행해도 같은 data.sql
NOW = datetime(2026, 10, 31, 23, 59, 59)              # 기준 시각 (세그먼트 계산과 동일)
PW = hashlib.sha256(b"1234").hexdigest()            # 모든 회원 비밀번호 1234

# 쿠폰 종류: (번호, 이름, 대상 세그먼트, 할인 방식, 값, 최소 금액, 유효 일수)
COUPONS = [
    (1, "첫 주문 3,000원 쿠폰", None, "AMOUNT", 3000, 10000, 30),
    (2, "무료배송 쿠폰", None, "FREESHIP", 0, 0, 14),
    (3, "VIP 15% 할인 쿠폰", "VIP", "RATE", 15, 10000, 30),
    (4, "단골 10% 할인 쿠폰", "NORMAL", "RATE", 10, 15000, 30),
    (5, "알뜰 쇼퍼 타임세일 2,000원", "BARGAIN", "AMOUNT", 2000, 10000, 7),
    (6, "새내기 두 번째 주문 3,000원", "NEW", "AMOUNT", 3000, 10000, 30),
    (7, "다시 만나요 20% 할인 쿠폰", "CHURN", "RATE", 20, 10000, 30),
    (8, "타임세일 2,000원 쿠폰", None, "AMOUNT", 2000, 10000, 3),
]
CATEGORIES = [(1, "생수", 1), (2, "탄산수", 2), (3, "대용량·업소용", 3), (4, "쌀·잡곡", 4), (5, "용품", 5)]


# ── 상품 ────────────────────────────────────────
def category_of(name):
    if "스파클링" in name:
        return 2
    if "대량" in name or "빈통회수" in name:
        return 3
    if any(k in name for k in ("쌀", "곡", "튀밥")):
        return 4
    if any(k in name for k in ("냉온수기", "에코보틀", "호스", "종이컵")):
        return 5
    return 1


def volume_pack(name, cat):
    """1병 용량(ml)과 묶음 수. 혼합 세트·쌀·용품은 volume 0"""
    if cat == 5 or "kg" in name:
        return 0, 1
    bottles = [int(n) for n in re.findall(r"(\d+)\s*(?:병|통)", name)]
    vols = re.findall(r"(\d+(?:\.\d+)?)\s*(ml|mL|L)", name)
    if "+" in name:                                  # 2L 12병 + 500ml 40병 → 혼합
        return 0, sum(bottles)
    v = float(vols[0][0]) * (1 if vols[0][1].lower() == "ml" else 1000)
    return int(v), (bottles[0] if bottles else 1)


def vol_text(ml):
    return f"{ml / 1000:g}L" if ml >= 1000 else f"{ml}ml"


def description(name, cat, vol, pack, sale):
    if cat == 5:
        return f"{name} · 생수 이용에 필요한 용품입니다."
    if cat == 4:
        return f"{name} · 생수와 함께 주문하면 배송비를 아낄 수 있습니다."
    if vol == 0:
        return f"{name} · 용량을 섞어 구성한 실속 세트 (총 {pack}병)."
    unit = "통" if "통" in name else "병"
    per = sale // pack                      # 병당 가격: 원 미만 버림
    extra = " 빈 통은 다음 배송 때 회수합니다." if "빈통회수" in name else ""
    return f"{vol_text(vol)} {pack}{unit} 구성 · {unit}당 {per:,}원.{extra}"


def build_products():
    rows = []
    for src_no, name, price, sale, img in RAW:
        cat = category_of(name)
        vol, pack = volume_pack(name, cat)
        bulk = "대량" in name
        rows.append(dict(src_no=src_no, name=name, category_id=cat, volume_ml=vol, pack_qty=pack,
                         price=price or sale, sale_price=sale, img_url=img,
                         subscribe_yn="Y" if (cat in (1, 2) or "빈통회수" in name) and not bulk else "N"))
    # 카테고리 → 용량 → 묶음 수 순으로 정렬 (혼합 세트는 카테고리 끝)
    kg = lambda n: float((re.findall(r"(\d+(?:\.\d+)?)kg", n) or [0])[0])
    rows.sort(key=lambda r: (r["category_id"], r["volume_ml"] == 0, "+" in r["name"], r["volume_ml"], kg(r["name"]), r["pack_qty"]))
    soldout = {"330ml 2880병(144팩,1파렛트) 대량/단체/사무실/행사/업소/특판", "에코보틀 수레(택배배송)"}
    for no, r in enumerate(rows, start=1):
        r["product_no"] = no
        ext = (r["img_url"] or ".png").rsplit(".", 1)[-1]
        r["image"] = f"{no}.png"                      # 대체 이미지 파일명 (원본 교체 시 확장자만 맞추면 됨)
        r["orig_ext"] = ext
        if r["name"] in soldout:
            r["stock"], r["status"] = 0, "SOLDOUT"
        else:
            r["status"] = "ON"
            r["stock"] = (random.randint(3, 40) if "대량" in r["name"]
                          else random.randint(10, 80) if r["category_id"] == 5
                          else random.randint(80, 600))
        r["description"] = description(r["name"], r["category_id"], r["volume_ml"], r["pack_qty"], r["sale_price"])
        r["reg_date"] = datetime(2024, 3, 1) + timedelta(days=random.randint(0, 940), hours=random.randint(9, 18))
    return rows


# ── 회원 ────────────────────────────────────────
SURNAMES = list("김이박최정강조윤장임한오서신권황안송류전홍고문양손배백허유남심노하곽성차주우구")
SURNAME_W = [21, 14, 8, 5, 4, 2.3, 2.1, 2, 2, 1.6, 1.5, 1.5, 1.5, 1.4, 1.3, 1.3, 1.3, 1.2, 1.1, 1.1, 1, 1, 0.9,
             0.9, 0.9, 0.8, 0.8, 0.7, 0.7, 0.6, 0.6, 0.5, 0.5, 0.5, 0.5, 0.5, 0.4, 0.4, 0.4, 0.4]
SURNAME_W = (SURNAME_W + [0.3] * len(SURNAMES))[:len(SURNAMES)]   # 성씨 수와 가중치 개수 맞춤
GIVEN_M = ["민준", "서준", "도윤", "예준", "시우", "하준", "주원", "지호", "준서", "현우", "건우", "우진", "선우", "성민",
           "동현", "영수", "정호", "상철", "재훈", "태호", "경민", "승현", "진우", "용석", "광수", "병철", "종훈", "형준"]
GIVEN_F = ["서연", "서윤", "지우", "하은", "민서", "하윤", "지민", "수빈", "예은", "윤서", "지아", "채원", "다은", "수연",
           "미영", "은정", "현주", "지영", "혜진", "선희", "정숙", "영미", "경희", "미숙", "소연", "유진", "나연", "보람"]
GU = ["해운대구", "수영구", "남구", "동래구", "연제구", "부산진구", "금정구", "북구", "사상구", "사하구",
      "서구", "중구", "동구", "영도구", "강서구", "기장군"]
GU_W = [12, 7, 9, 9, 7, 13, 8, 9, 7, 9, 3, 2, 3, 3, 5, 5]
GU_ZIP = {"중구": 48900, "서구": 49200, "동구": 48700, "영도구": 49000, "부산진구": 47200, "동래구": 47800,
          "남구": 48400, "북구": 46500, "해운대구": 48000, "사하구": 49300, "금정구": 46200, "강서구": 46700,
          "연제구": 47500, "수영구": 48200, "사상구": 46900, "기장군": 46000}
BIZ_PREFIX = ["바른", "푸른", "한빛", "다온", "새봄", "미소", "하늘", "온누리", "모두", "든든", "참좋은", "늘봄"]
BIZ_TYPE = ["치과", "한의원", "내과", "수학학원", "영어학원", "부동산", "미용실", "카페", "세무회계", "어린이집",
            "헬스클럽", "물류센터", "디자인사무소", "공인중개사", "필라테스", "독서실"]

# 가정 회원 페르소나: (코드, 이름, 인원, 가입 일수 범위, 마지막 로그인 경과일 범위)
PERSONAS = [
    ("VIP", "VIP", 80, (365, 1095), (0, 14)),
    ("LOYAL", "단골", 250, (365, 1095), (0, 30)),
    ("BARGAIN", "할인 사냥꾼", 220, (180, 730), (0, 60)),
    ("NEW", "신규", 200, (3, 90), (0, 30)),
    ("CHURN", "휴면(이탈)", 250, (365, 1095), (180, 365)),
]


def rand_name(gender):
    return random.choices(SURNAMES, SURNAME_W)[0] + random.choice(GIVEN_M if gender == "M" else GIVEN_F)


def rand_phone(used):
    while True:
        p = f"010-0{random.randint(100, 999)}-{random.randint(0, 9999):04d}"   # 010-0xxx: 미할당 대역
        if p not in used:
            used.add(p)
            return p


def make_member(mid, name, gender, mtype, persona, join_range, login_range, used_phone, biz_name=None):
    gu = random.choices(GU, GU_W)[0]
    join = NOW - timedelta(days=random.randint(*join_range), hours=random.randint(0, 23), minutes=random.randint(0, 59))
    last = NOW - timedelta(days=random.randint(*login_range), hours=random.randint(0, 12))
    last = max(last, join)
    return dict(member_id=mid, pw=PW, name=name, phone=rand_phone(used_phone), email=f"{mid}@example.com",
                gender=gender, birth_year=random.randint(1958, 2002) if mtype == "HOME" else random.randint(1965, 1995),
                member_type=mtype, biz_name=biz_name, zipcode=str(GU_ZIP[gu] + random.randint(0, 99)),
                address=f"부산광역시 {gu} 모아로 {random.randint(1, 300)}",
                address_detail=(f"{random.randint(1, 30)}층" if mtype == "BIZ"
                                else f"{random.randint(101, 120)}동 {random.randint(1, 25)}{random.randint(1, 4):02d}호"),
                gu=gu, role="USER", status="ACTIVE",
                join_date=join, last_login=last, persona=persona)


def build_members():
    used = set()
    members = []
    # 고정 테스트 계정 (수업 시연용)
    fixed = [("moa1", "김모아", "F", "VIP"), ("moa2", "이단골", "M", "LOYAL"), ("moa3", "박할인", "F", "BARGAIN"),
             ("moa4", "최신규", "M", "NEW"), ("moa5", "정휴면", "F", "CHURN")]
    pmap = {p[0]: p for p in PERSONAS}
    for mid, name, g, code in fixed:
        _, _, _, jr, lr = pmap[code]
        members.append(make_member(mid, name, g, "HOME", code, jr, lr, used))
    biz1 = make_member("biz1", "한사장", "M", "BIZ", "BIZ", (400, 900), (0, 10), used, "센텀 바른치과")
    biz1.update(gu="해운대구", zipcode="48058", address="부산광역시 해운대구 모아로 35")   # 센텀 = 해운대구
    members.append(biz1)
    admin = make_member("admin", "관리자", "M", "HOME", "ADMIN", (1000, 1000), (0, 0), used)
    admin.update(role="ADMIN", email="admin@example.com", birth_year=None, gender=None)
    members.append(admin)

    # 가정 회원 1,000명 (페르소나 섞어서)
    pool = []
    for code, _, cnt, jr, lr in PERSONAS:
        pool += [(code, jr, lr)] * cnt
    random.shuffle(pool)
    for i, (code, jr, lr) in enumerate(pool, start=1):
        g = random.choice("MF") if random.random() > 0.08 else random.choice("FF")   # 가정 주문자는 여성 비율 약간 높게
        members.append(make_member(f"user{i:04d}", rand_name(g), g, "HOME", code, jr, lr, used))

    # 사업자 회원 60명
    names = set()
    for i in range(1, 61):
        while True:
            biz = f"{random.choice(BIZ_PREFIX)}{random.choice(BIZ_TYPE)}"
            if biz not in names:
                names.add(biz)
                break
        g = random.choice("MF")
        members.append(make_member(f"biz{i:03d}", rand_name(g), g, "BIZ", "BIZ", (180, 1095), (0, 45), used, biz))

    # 탈퇴 회원 약 1.5% (신규 제외)
    for m in random.sample([m for m in members if m["member_id"].startswith("user") and m["persona"] != "NEW"], 15):
        m["status"] = "WITHDRAW"
    return members


# ── SQL 출력 ────────────────────────────────────
def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, datetime):
        return f"'{v:%Y-%m-%d %H:%M:%S}'"
    return "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'"


def inserts(table, cols, rows, chunk=100):
    out = []
    for i in range(0, len(rows), chunk):
        vals = ",\n".join("(" + ", ".join(q(r[c]) for c in cols) + ")" for r in rows[i:i + chunk])
        out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n{vals};")
    return "\n".join(out)


def main():
    products = build_products()
    members = build_members()

    pcols = ["product_no", "category_id", "name", "volume_ml", "pack_qty", "price", "sale_price", "stock",
             "image", "description", "subscribe_yn", "status", "reg_date"]
    mcols = ["member_id", "pw", "name", "phone", "email", "gender", "birth_year", "member_type", "biz_name",
             "zipcode", "address", "address_detail", "gu", "role", "status", "join_date", "last_login"]
    sql = ["-- 모아몰(MoaMall) 기초 데이터: 카테고리 · 상품 · 회원",
           "-- 생성: gen_base.py (random.seed(2026), 기준 시각 2026-10-31 23:59:59)",
           "-- 상품 정보 출처: 스파클몰 메인 페이지(2026-11-04 수집), 수업용 예제 데이터",
           "-- 실행: mysql -uroot -p1234 --default-character-set=utf8mb4 moamall < data.sql",
           "SET NAMES utf8mb4;", "USE moamall;", "",
           "-- 카테고리 5개",
           inserts("category", ["category_id", "name", "sort_no"],
                   [dict(category_id=a, name=b, sort_no=c) for a, b, c in CATEGORIES]), "",
           f"-- 상품 {len(products)}개", inserts("product", pcols, products), "",
           f"-- 회원 {len(members)}명 (가정 1,005 · 사업자 61 · 관리자 1)", inserts("member", mcols, members), "",
           "-- 쿠폰 종류 8개 (1번은 회원가입 축하 쿠폰 — MemberMgr.WELCOME_COUPON_ID)",
           inserts("coupon", ["coupon_id", "coupon_name", "seg_code", "discount_type", "discount_value", "min_amount", "valid_days"],
                   [dict(coupon_id=a, coupon_name=b, seg_code=c, discount_type=d, discount_value=e, min_amount=f, valid_days=g)
                    for a, b, c, d, e, f, g in COUPONS]), ""]
    open("data.sql", "w", encoding="utf-8").write("\n".join(sql))

    with open("products.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product_no", "카테고리", "상품명", "용량(ml)", "묶음", "정가", "판매가", "정기배송", "상태"])
        cat = dict((a, b) for a, b, _ in CATEGORIES)
        for r in products:
            w.writerow([r["product_no"], cat[r["category_id"]], r["name"], r["volume_ml"], r["pack_qty"],
                        r["price"], r["sale_price"], r["subscribe_yn"], r["status"]])
    with open("image_map.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product_no", "상품명", "DB 이미지 파일명", "원본 상품번호", "원본 이미지 URL"])
        for r in products:
            w.writerow([r["product_no"], r["name"], r["image"], r["src_no"], r["img_url"] or "(메인 페이지에 없음)"])
    with open("member_persona.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["member_id", "name", "member_type", "persona", "status"])
        for m in members:
            w.writerow([m["member_id"], m["name"], m["member_type"], m["persona"], m["status"]])

    print(f"상품 {len(products)}개, 회원 {len(members)}명 → data.sql")


if __name__ == "__main__":
    main()
