"""
모아몰(MoaMall) DB 초기화 스크립트
table.sql → data.sql → data_orders.sql 순서로 MySQL에 접속해 바로 실행한다.

설치 : pip install pymysql
실행 : python run_sql.py                  # 스크립트와 같은 폴더의 SQL 3개 실행
       python run_sql.py --dir ./sql      # SQL 파일이 다른 폴더에 있을 때
접속 정보는 아래 DB_CONFIG에서 수정
"""
import argparse
import sys
import time
from pathlib import Path

import pymysql

# 실행 순서 고정 (table → 기초 데이터 → 주문 데이터)
SQL_FILES = ["table.sql", "data.sql", "data_orders.sql"]

# DB 접속 정보
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "1234",
    "database": "moamall",
    "charset": "utf8mb4",
    "autocommit": False,
}


def get_connection():
    """moamall DB에 접속. DB가 아직 없으면(첫 실행) 만들고 다시 접속한다."""
    try:
        return pymysql.connect(**DB_CONFIG)
    except pymysql.err.OperationalError as e:
        if e.args[0] != 1049:  # 1049 = Unknown database
            raise
        cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
        with pymysql.connect(**cfg) as tmp, tmp.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} "
                        "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"'{DB_CONFIG['database']}' DB가 없어 새로 생성했습니다.")
        return pymysql.connect(**DB_CONFIG)


def split_sql(text: str):
    """SQL 텍스트를 ';' 기준으로 문장 단위로 분리한다.
    문자열('...', "...", `...`) 안의 ';' 와 주석(--, #, /* */)은 무시한다."""
    stmts, buf = [], []
    i, n = 0, len(text)
    quote = None  # 현재 열린 따옴표 문자

    while i < n:
        ch = text[i]

        # 1) 문자열 내부
        if quote:
            buf.append(ch)
            if ch == "\\" and quote != "`" and i + 1 < n:  # 백슬래시 이스케이프
                buf.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue

        # 2) 한 줄 주석: "-- " 또는 "#"
        if (ch == "-" and text.startswith("--", i) and (i + 2 >= n or text[i + 2] in " \t\r\n")) or ch == "#":
            j = text.find("\n", i)
            i = n if j == -1 else j + 1
            buf.append("\n")
            continue

        # 3) 블록 주석
        if ch == "/" and text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j == -1 else j + 2
            buf.append(" ")
            continue

        # 4) 문자열 시작
        if ch in ("'", '"', "`"):
            quote = ch
            buf.append(ch)
            i += 1
            continue

        # 5) 문장 끝
        if ch == ";":
            stmt = "".join(buf).strip()
            if stmt:
                stmts.append(stmt)
            buf = []
            i += 1
            continue

        buf.append(ch)
        i += 1

    tail = "".join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts


def run_file(conn, path: Path):
    """파일 하나를 문장 단위로 실행. 오류 시 해당 문장 앞부분을 보여주고 중단."""
    sql = path.read_text(encoding="utf-8-sig")  # BOM 있어도 처리
    stmts = split_sql(sql)
    print(f"\n▶ {path.name}  ({len(stmts):,}개 문장)")

    start = time.time()
    with conn.cursor() as cur:
        for idx, stmt in enumerate(stmts, 1):
            try:
                cur.execute(stmt)
            except pymysql.MySQLError as e:
                conn.rollback()
                preview = stmt[:200].replace("\n", " ")
                print(f"  ✖ {idx}번째 문장에서 오류: {e}")
                print(f"    SQL: {preview}...")
                raise SystemExit(1)

            # SELECT 결과가 있으면 출력 (data_orders.sql 마지막 확인용 SELECT 등)
            if cur.description:
                cols = [d[0] for d in cur.description]
                for row in cur.fetchall():
                    print("  ↳ " + ", ".join(f"{c}={v}" for c, v in zip(cols, row)))

            # 진행률 (문장 수가 많을 때만)
            if len(stmts) >= 50 and idx % max(1, len(stmts) // 10) == 0:
                print(f"  ... {idx:,}/{len(stmts):,}")

    conn.commit()
    print(f"  ✔ 완료 ({time.time() - start:.1f}초)")


def main():
    ap = argparse.ArgumentParser(description="모아몰 SQL 순차 실행")
    ap.add_argument("--dir", default=str(Path(__file__).resolve().parent),
                    help="SQL 파일이 있는 폴더 (기본: 스크립트 폴더)")
    args = ap.parse_args()

    base = Path(args.dir)
    paths = [base / f for f in SQL_FILES]
    missing = [p.name for p in paths if not p.exists()]
    if missing:
        sys.exit(f"SQL 파일 없음: {', '.join(missing)} (폴더: {base})")

    conn = get_connection()
    c = DB_CONFIG
    print(f"MySQL 접속 성공: {c['user']}@{c['host']}:{c['port']}/{c['database']}")

    try:
        for p in paths:
            run_file(conn, p)
    finally:
        conn.close()

    print("\n모든 SQL 실행 완료 — moamall DB 준비됨")


if __name__ == "__main__":
    main()