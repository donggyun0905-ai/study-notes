# 모아몰 고객 세그먼트 엔진
#   주문 기록 → 고객별 특성 6개 → 로그 변환 · 표준화 → KMeans → 세그먼트 이름 붙이기 → PCA 2차원 → DB 저장
# 실행(명령줄):
#   python segment_engine.py elbow          # k = 2~8 비교 (inertia · 실루엣)
#   python segment_engine.py run --k 5      # 세그먼트 계산 후 저장 → run_id 출력
#
# 함수가 불리는 순서 (run_segment 기준)
#   connect() → load_features() → preprocess() → KMeans → name_clusters() → PCA → save_plot() → DB 저장

import argparse
import os
import sys

import numpy as np
import pandas as pd
import pymysql
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# ── DB 접속 (환경 변수가 없으면 수업 PC 기본값) ──
DB = dict(host=os.getenv("MOAMALL_DB_HOST", "localhost"), port=int(os.getenv("MOAMALL_DB_PORT", "3306")),
          user=os.getenv("MOAMALL_DB_USER", "root"), password=os.getenv("MOAMALL_DB_PASSWORD", "1234"),
          database="moamall", charset="utf8mb4", autocommit=False)
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

# 고객 1명을 설명하는 숫자 6개
#   recency_days : 마지막 주문 후 며칠 지났나 (클수록 오래 안 옴)
#   frequency    : 몇 번 주문했나
#   monetary     : 총 얼마 샀나
#   avg_amount   : 한 번에 평균 얼마 샀나
#   coupon_ratio : 주문 중 쿠폰을 쓴 비율 (0~1)
#   tenure_days  : 가입한 지 며칠 됐나
FEATURES = ["recency_days", "frequency", "monetary", "avg_amount", "coupon_ratio", "tenure_days"]
LOG_COLS = ["frequency", "monetary", "avg_amount"]          # 소수 고객이 아주 큰 값 → 로그로 눌러 줌

# 고객별 특성: 취소 주문 제외, 가정 회원 · 활동 중만
FEATURE_SQL = """
SELECT m.member_id,
       DATEDIFF(NOW(), COALESCE(MAX(o.order_date), m.join_date)) AS recency_days,
       COUNT(o.order_no)                                       AS frequency,
       COALESCE(SUM(o.total_amount), 0)                        AS monetary,
       COALESCE(AVG(o.coupon_issue_no IS NOT NULL), 0)         AS coupon_ratio,
       DATEDIFF(NOW(), m.join_date)                            AS tenure_days
  FROM member m
  LEFT JOIN orders o ON o.member_id = m.member_id AND o.status <> 'CANCEL'
 WHERE m.member_type = %s AND m.status = 'ACTIVE' AND m.role = 'USER'
 GROUP BY m.member_id, m.join_date
HAVING COUNT(o.order_no) > 0          -- 아직 주문이 없는 회원은 묶을 근거가 없어 제외
"""

# 세그먼트 이름 규칙: 위에서부터 차례로, 이미 이름이 붙은 군집은 건너뜀
RULES = [("VIP", "VIP", "monetary", "max"),
         ("CHURN", "다시 만나요", "recency_days", "max"),
         ("NEW", "새내기", "tenure_days", "min"),
         ("BARGAIN", "알뜰 쇼퍼", "coupon_ratio", "max")]
MESSAGES = {
    "VIP": "늘 모아몰을 찾아 주셔서 감사해요. VIP 고객님께 무료배송과 15% 쿠폰을 드려요.",
    "NORMAL": "꾸준히 찾아 주셔서 고마워요. 단골 고객님 전용 10% 쿠폰을 드려요.",
    "BARGAIN": "알뜰하게 장 보시는 고객님께 타임세일 2,000원 쿠폰을 드려요.",
    "NEW": "모아몰에 오신 걸 환영해요. 두 번째 주문 3,000원 쿠폰을 드려요.",
    "CHURN": "오랜만이에요! 다시 만나요 20% 쿠폰을 준비했어요.",
}


def connect():
    # ─────────────────────────────────────────────
    # [DB 연결]
    # 위의 DB 설정값(주소 · 아이디 · 비밀번호)으로 MySQL에 접속한 연결 객체를 돌려줍니다.
    # 다른 함수들은 DB가 필요할 때마다 이 함수를 불러 씁니다.
    # autocommit=False 이므로, 저장한 내용은 commit()을 불러야 실제로 반영됩니다.
    # ─────────────────────────────────────────────
    return pymysql.connect(**DB)


def load_features(con, target="HOME"):
    # ─────────────────────────────────────────────
    # [고객 특성표 만들기]
    # 주문 기록을 '고객 1명 = 1줄' 표(DataFrame)로 바꾸는 함수입니다.
    #   member_id | recency_days | frequency | monetary | avg_amount | coupon_ratio | tenure_days
    #   moa1      |      2       |    31     |  812000  |   26193    |    0.03      |    740
    # - FEATURE_SQL을 실행해 고객별로 숫자를 모읍니다. (target: HOME 가정 / BIZ 사업자)
    # - avg_amount(평균 주문액)는 SQL 대신 여기서 '총액 ÷ 횟수'로 계산합니다.
    # - 마지막에 FEATURES 순서대로 열을 맞춰 돌려줍니다.
    # ─────────────────────────────────────────────
    """DB → DataFrame (회원 1명 = 1행)"""
    with con.cursor() as cur:
        cur.execute(FEATURE_SQL, (target,))
        cols = [d[0] for d in cur.description]
        df = pd.DataFrame(cur.fetchall(), columns=cols).set_index("member_id")
    df = df.astype(float)
    df["avg_amount"] = np.where(df["frequency"] > 0, df["monetary"] / df["frequency"].clip(lower=1), 0)
    return df[FEATURES]


def preprocess(df):
    # ─────────────────────────────────────────────
    # [KMeans가 공평하게 비교하도록 숫자 다듬기]
    # 1) 로그 변환: 구매액처럼 몇몇 고객만 엄청 큰 값은 log로 눌러 줍니다.
    #    (100만 원 고객 1명 때문에 나머지가 한 덩어리로 뭉개지는 것을 막음)
    # 2) 표준화: 모든 열을 '평균 0, 표준편차 1'로 맞춥니다.
    #    구매액(수십만)과 쿠폰 비율(0~1)은 단위가 너무 달라서,
    #    그대로 두면 KMeans가 큰 숫자인 구매액만 보고 판단하게 됩니다.
    # 원본 df는 그대로 두고, 다듬은 숫자 배열(X)을 새로 만들어 돌려줍니다.
    # ─────────────────────────────────────────────
    """로그 변환 → 표준화 (평균 0, 표준편차 1)"""
    x = df.copy()
    for c in LOG_COLS:
        x[c] = np.log1p(x[c])
    return StandardScaler().fit_transform(x)

def elbow(kmin=2, kmax=8, target="HOME"):
    # ─────────────────────────────────────────────
    # [몇 그룹으로 나눌지 비교하기]
    # k(그룹 수)를 2, 3, 4 … 8로 바꿔 가며 KMeans를 여러 번 돌려 보고 점수를 기록합니다.
    # - inertia  : 그룹 안 고객들이 얼마나 흩어져 있나 (작을수록 촘촘)
    #              k가 커지면 계속 줄어드는데, 갑자기 덜 줄어드는 '팔꿈치' 지점이 적당한 k
    # - silhouette: 그룹끼리 얼마나 잘 갈라졌나 (-1~1, 클수록 좋음)
    # 결과는 [{"k": 2, "inertia": ..., "silhouette": ...}, ...] 목록이며 DB에는 저장하지 않습니다.
    # ─────────────────────────────────────────────
    """k별 inertia(군집 안 거리 제곱합) · 실루엣 점수"""
    with connect() as con:
        X = preprocess(load_features(con, target))
    rows = []
    for k in range(kmin, kmax + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(X)
        rows.append({"k": k, "inertia": round(float(km.inertia_), 1),
                     "silhouette": round(float(silhouette_score(X, km.labels_)), 3)})
    return rows

def name_clusters(centers):
    # ─────────────────────────────────────────────
    # [그룹에 이름 붙이기]
    # KMeans는 그룹을 0, 1, 2 … 번호로만 나눌 뿐, 어떤 그룹이 VIP인지는 모릅니다.
    # 그래서 그룹별 평균값(centers)을 보고 RULES 순서대로 이름을 정합니다.
    #   1) 총 구매액이 가장 큰 그룹      → VIP
    #   2) 마지막 주문이 가장 오래된 그룹 → CHURN(다시 만나요)
    #   3) 가입 기간이 가장 짧은 그룹    → NEW(새내기)
    #   4) 쿠폰 사용 비율이 가장 큰 그룹 → BARGAIN(알뜰 쇼퍼)
    # 이미 이름이 붙은 그룹은 건너뛰고 다음 후보에게 넘깁니다. (한 그룹에 이름 하나)
    # 남은 그룹은 모두 NORMAL(단골, 단골 2, 단골 3 …)이 됩니다.
    # 결과 예: {0: ("VIP", "VIP"), 1: ("NORMAL", "단골"), ...}
    # ─────────────────────────────────────────────
    """centers: 군집별 '원래 단위' 평균 (DataFrame, index = 군집 번호) → {군집: (코드, 이름)}"""
    names = {}
    for code, label, col, how in RULES:
        order = centers[col].sort_values(ascending=(how == "min")).index
        for c in order:
            if c not in names:
                names[c] = (code, label)
                break
    n = 0
    for c in centers.index:
        if c not in names:
            n += 1
            names[c] = ("NORMAL", "단골" if n == 1 else f"단골 {n}")
    return names

def save_plot(run_id, pcs, labels, names):
    # ─────────────────────────────────────────────
    # [산점도 그림 저장]
    # 6차원 고객 특성을 PCA로 2차원(PC1, PC2)으로 줄인 좌표(pcs)를 점으로 찍어
    # static/segment_{run_id}.png 파일로 저장합니다.
    # - 그룹마다 다른 색, 범례에는 '세그먼트 코드 (인원 수)'
    # - matplotlib.use("Agg"): 화면 창 없이 파일로만 그리는 모드 (서버에서 필수)
    # 그림을 다 그린 뒤 plt.close()로 메모리를 정리합니다.
    # ─────────────────────────────────────────────
    """PCA 2차원 산점도 PNG (관리자 화면은 DB의 pc1 · pc2로 직접 그리고, 이 그림은 확인용)"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(STATIC, exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 5), dpi=110)
    for c in sorted(names):
        pts = pcs[labels == c]
        ax.scatter(pts[:, 0], pts[:, 1], s=9, alpha=.6, label=f"{names[c][0]} ({len(pts)})")
    ax.set_xlabel("PC1"); ax.set_ylabel("PC2"); ax.legend(fontsize=8); ax.set_title(f"MoaMall segments - run {run_id}")
    path = os.path.join(STATIC, f"segment_{run_id}.png")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)
    return path

def run_segment(k=5, target="HOME"):
    # ─────────────────────────────────────────────
    # [세그먼트 계산 전체 과정 — 이 파일의 핵심 함수]
    # 관리자 버튼(server.py)과 명령줄 'run' 둘 다 결국 이 함수를 부릅니다.
    #   1) segment_run에 '계산 중(RUNNING)' 기록을 먼저 남기고 run_id(실행 번호)를 받음
    #   2) 고객 특성표 → 숫자 다듬기 → KMeans로 k개 그룹으로 나누기
    #   3) 그룹별 평균을 구해 VIP · 신규 같은 이름 붙이기
    #   4) PCA로 2차원 좌표 만들기 + 실루엣 점수 계산 + 그림 저장
    #   5) 그룹 요약(segment_profile)과 고객별 소속(customer_segment)을 저장하고
    #      segment_run을 '완료(DONE)'로 바꿈 → 여기까지를 한 번에 commit
    # 중간에 오류가 나면: 저장하던 내용을 rollback(취소)하고 segment_run을 'FAIL'로 기록
    # 성공 결과 예: {"ok": True, "run_id": 3, "k": 5, "silhouette": 0.41, "counts": {"VIP": 78, ...}}
    # ─────────────────────────────────────────────
    """세그먼트 계산 후 저장. 반환: {"ok": True, "run_id": n, "counts": {...}}"""
    con = connect()
    run_id = None
    try:
        # 1) 실행 기록을 먼저 남김 (RUNNING) — 화면은 DONE만 읽으므로 계산 중에도 안전
        with con.cursor() as cur:
            cur.execute("INSERT INTO segment_run (k, target_type, status) VALUES (%s, %s, 'RUNNING')", (k, target))
            run_id = cur.lastrowid
        con.commit()

        # 2) 특성 → 전처리 → KMeans
        df = load_features(con, target)
        if len(df) < k * 5:
            raise ValueError(f"회원 수({len(df)})가 너무 적어요.")
        X = preprocess(df)
        km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(X)
        labels = km.labels_
        df["cluster"] = labels

        # 3) 군집별 원래 단위 평균 → 이름 붙이기
        centers = df.groupby("cluster")[FEATURES].mean()
        names = name_clusters(centers)

        # 4) PCA 2차원 (시각화용)
        pca = PCA(n_components=2, random_state=42)
        pcs = pca.fit_transform(X)
        explained = float(pca.explained_variance_ratio_.sum())
        sil = float(silhouette_score(X, labels))
        save_plot(run_id, pcs, labels, names)

        # 5) 저장 (한 트랜잭션)
        with con.cursor() as cur:
            cur.executemany(
                "INSERT INTO segment_profile (run_id, cluster_no, seg_code, seg_name, member_cnt, avg_recency, avg_frequency, "
                "avg_monetary, avg_amount, avg_discount, avg_tenure, message) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                [(run_id, int(c), names[c][0], names[c][1], int((labels == c).sum()),
                  round(r.recency_days, 1), round(r.frequency, 2), round(r.monetary), round(r.avg_amount),
                  round(r.coupon_ratio, 3), round(r.tenure_days, 1), MESSAGES[names[c][0]])
                 for c, r in centers.iterrows()])
            cur.executemany("INSERT INTO customer_segment (run_id, member_id, cluster_no, pc1, pc2) VALUES (%s,%s,%s,%s,%s)",
                            [(run_id, mid, int(c), round(float(p[0]), 4), round(float(p[1]), 4))
                             for mid, c, p in zip(df.index, labels, pcs)])
            cur.execute("UPDATE segment_run SET status='DONE', inertia=%s, silhouette=%s, explained_ratio=%s WHERE run_id=%s",
                        (round(float(km.inertia_), 1), round(sil, 3), round(explained, 3), run_id))
        con.commit()
        counts = {names[c][1]: int((labels == c).sum()) for c in sorted(names)}
        return {"ok": True, "run_id": run_id, "k": k, "silhouette": round(sil, 3), "counts": counts}
    except Exception as e:
        con.rollback()
        if run_id:
            with con.cursor() as cur:
                cur.execute("UPDATE segment_run SET status='FAIL', error_msg=%s WHERE run_id=%s", (str(e)[:500], run_id))
            con.commit()
        return {"ok": False, "run_id": run_id, "error": str(e)}
    finally:
        con.close()

if __name__ == "__main__":
    # ─────────────────────────────────────────────
    # [명령줄 실행 입구]
    # 'python segment_engine.py ...'로 직접 실행했을 때만 동작합니다.
    # server.py가 import할 때는 이 부분이 실행되지 않습니다.
    #   elbow       → elbow() 결과를 k별로 한 줄씩 출력
    #   run --k 5   → run_segment(5) 실행 후 결과 출력 (성공 0 / 실패 1로 종료)
    # ─────────────────────────────────────────────
    ap = argparse.ArgumentParser(description="모아몰 고객 세그먼트")
    ap.add_argument("cmd", choices=["elbow", "run"])
    ap.add_argument("--k", type=int, default=5)
    a = ap.parse_args()
    if a.cmd == "elbow":
        for r in elbow():
            print(f"k={r['k']}  inertia={r['inertia']:>9}  silhouette={r['silhouette']}")
    else:
        res = run_segment(a.k)
        print(res)
        sys.exit(0 if res["ok"] else 1)