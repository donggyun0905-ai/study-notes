# 부산 도시철도 시간대별 승하차 인원 — 수업용 합성 데이터 생성기
#
# 공공데이터포털 「부산교통공사_시간대별 승하차인원」에서 수업에 쓰는 열 6개만 남긴 가짜 데이터를 만든다.
# 역번호, 역명, 년월일(YYYY-MM-DD), 요일, 구분(승차/하차), 합계
# 인원 수는 실제 값이 아니다. 역 성격(주거 · 업무 · 대학 · 관광 · 환승)에 따라 시간대별 인원을 만들고
# 요일 · 공휴일 · 방학 · 해수욕장 철 · 야구 경기 · 날씨(비) · 무작위 변동을 섞은 뒤, 하루 합계만 저장한다.
# (시간대 열은 저장하지 않지만, 하루 합계를 그럴듯하게 만들기 위해 계산 과정에서는 사용한다)
#
# 실행: python make_data.py   → ../data/busan_metro_2026.csv (cp949, 공공데이터포털 파일과 같은 인코딩)
import os
from datetime import date, timedelta

import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)

# ── 1. 역 목록 (호선별 역번호 · 역명) ──
LINE1 = ["다대포해수욕장", "다대포항", "낫개", "신장림", "장림", "동매", "신평", "하단", "당리", "사하", "괴정", "대티", "서대신", "동대신",
         "토성", "자갈치", "남포", "중앙", "부산역", "초량", "부산진", "좌천", "범일", "범내골", "서면", "부전", "양정", "시청", "연산",
         "교대", "동래", "명륜", "온천장", "부산대", "장전", "구서", "두실", "남산", "범어사", "노포"]                       # 95 ~ 134
LINE2 = ["장산", "중동", "해운대", "동백", "벡스코", "센텀시티", "민락", "수영", "광안", "금련산", "남천", "경성대·부경대", "대연",
         "못골", "지게골", "문현", "국제금융센터·부산은행", "전포", "서면", "부암", "가야", "동의대", "개금", "냉정", "주례", "감전",
         "사상", "덕포", "모덕", "모라", "구남", "구명", "덕천", "수정", "화명", "율리", "동원", "금곡", "호포", "증산",
         "부산대양산캠퍼스", "남양산", "양산"]                                                                      # 201 ~ 243
LINE3 = ["수영", "망미", "배산", "물만골", "연산", "거제", "종합운동장", "사직", "미남", "만덕", "남산정", "숙등", "덕천", "구포",
         "강서구청", "체육공원", "대저"]                                                                              # 301 ~ 317
LINE4 = ["미남", "동래", "수안", "낙민", "충렬사", "명장", "서동", "금사", "반여농산물시장", "석대", "영산대", "윗반송", "고촌", "안평"]  # 401 ~ 414

STATIONS = [(95 + i, n, 1) for i, n in enumerate(LINE1)] + [(201 + i, n, 2) for i, n in enumerate(LINE2)] + \
           [(301 + i, n, 3) for i, n in enumerate(LINE3)] + [(401 + i, n, 4) for i, n in enumerate(LINE4)]
# 수영역은 게이트가 통합되어 있어 한 호선(2호선)에만 집계된다 (공공데이터 설명과 같게)
STATIONS = [s for s in STATIONS if s[0] != 301]

# ── 2. 역 성격 (여러 성격을 섞을 수 있음) ──
TYPE = {
    "업무": ["시청", "중앙", "문현", "국제금융센터·부산은행", "센텀시티", "범일", "부전", "거제", "전포", "초량"],
    "대학": ["부산대", "경성대·부경대", "동의대", "영산대", "교대", "부산대양산캠퍼스", "장전", "대연", "남천"],
    "관광": ["해운대", "자갈치", "남포", "광안", "다대포해수욕장", "벡스코", "민락", "동백", "범어사", "중동"],
    "환승": ["서면", "부산역", "연산", "동래", "사상", "노포", "덕천", "수영", "미남", "하단", "온천장", "양산", "구포"],
}
BEACH = {"해운대", "광안", "다대포해수욕장", "민락", "중동", "동백"}
BALLPARK = {"종합운동장", "사직"}

# 하루 승차 인원 기준값 (평일, 대략적인 크기)
BASE = {"서면": 52000, "부산역": 26000, "사상": 22000, "연산": 20000, "하단": 18000, "부산대": 18000, "남포": 17000,
        "경성대·부경대": 19000, "노포": 15000, "동래": 15000, "센텀시티": 15000, "해운대": 15000, "덕천": 14000, "수영": 15000,
        "시청": 13000, "장산": 12000, "자갈치": 12000, "온천장": 10000, "교대": 10000, "중앙": 10000, "범일": 10000,
        "양산": 9000, "벡스코": 9000, "양정": 9000, "구포": 9000, "명륜": 8000, "광안": 9000}


def station_mix(name):
    mix = {t: 1.0 for t, names in TYPE.items() if name in names}
    if not mix:
        mix = {"주거": 1.0}
    if name == "서면":
        mix = {"업무": 0.5, "환승": 0.5}
    if name == "부산역":
        mix = {"환승": 0.6, "관광": 0.4}
    if name in ("남포", "자갈치"):
        mix = {"관광": 0.6, "업무": 0.4}
    s = sum(mix.values())
    return {k: v / s for k, v in mix.items()}


# ── 3. 시간대 모양 (0시 ~ 23시, 합이 1) ──
H = np.arange(24)


def bump(center, width):
    return np.exp(-0.5 * ((H - center) / width) ** 2)


SERVICE = np.where((H >= 5) | (H == 0), 1.0, 0.0)         # 운행 시간: 05시 ~ 다음 날 01시 전
SERVICE[5], SERVICE[0] = 0.35, 0.25


def norm(v):
    v = v * SERVICE
    return v / v.sum()


# (승차, 하차) × (평일, 주말) 모양
SHAPE = {
    "주거": {"승차": (norm(2.6 * bump(7.6, 0.9) + 0.9 * bump(13, 3.5) + 0.45 * bump(19, 2)), norm(0.9 * bump(10, 2) + 1.0 * bump(14, 3) + 0.5 * bump(19, 2))),
           "하차": (norm(0.4 * bump(8, 1.5) + 0.6 * bump(13, 3) + 2.2 * bump(18.6, 1.3) + 0.7 * bump(21.5, 1.5)), norm(0.5 * bump(12, 3) + 1.0 * bump(18, 2.5) + 0.5 * bump(21, 1.5)))},
    "업무": {"승차": (norm(0.35 * bump(8, 1.2) + 0.7 * bump(13, 2.5) + 2.6 * bump(18.2, 1.0) + 0.6 * bump(21, 1.5)), norm(0.8 * bump(14, 3) + 0.9 * bump(18.5, 2) + 0.3 * bump(21, 1.5))),
           "하차": (norm(2.8 * bump(8.1, 0.8) + 0.7 * bump(13, 2.5) + 0.4 * bump(18.5, 1.5)), norm(0.8 * bump(11, 2.5) + 0.8 * bump(15, 3)))},
    "대학": {"승차": (norm(0.6 * bump(8, 1.2) + 1.2 * bump(13, 2) + 1.5 * bump(17.5, 1.5) + 0.8 * bump(21.5, 1.5)), norm(0.8 * bump(14, 3) + 0.9 * bump(19, 2.5))),
           "하차": (norm(2.2 * bump(8.8, 1.0) + 1.0 * bump(11.5, 1.5) + 0.6 * bump(15, 2) + 0.5 * bump(19, 2)), norm(1.0 * bump(13, 3) + 0.6 * bump(18, 2.5)))},
    "관광": {"승차": (norm(0.3 * bump(8, 1.5) + 0.8 * bump(14, 3) + 1.4 * bump(19, 2.2) + 0.6 * bump(22, 1.2)), norm(0.6 * bump(13, 3) + 1.6 * bump(18.5, 2.5) + 0.6 * bump(22, 1.2))),
           "하차": (norm(0.6 * bump(9, 1.5) + 1.4 * bump(12, 2.5) + 0.9 * bump(17, 2.5)), norm(1.6 * bump(12.5, 2.5) + 0.9 * bump(16.5, 2.5) + 0.4 * bump(19, 2)))},
    "환승": {"승차": (norm(1.3 * bump(7.8, 1.0) + 0.9 * bump(13, 3) + 1.5 * bump(18.3, 1.3) + 0.5 * bump(21.5, 1.5)), norm(0.9 * bump(12, 3) + 1.0 * bump(17.5, 3) + 0.4 * bump(21.5, 1.5))),
           "하차": (norm(1.4 * bump(8.2, 1.0) + 0.9 * bump(13, 3) + 1.3 * bump(18.7, 1.3) + 0.5 * bump(21.5, 1.5)), norm(1.0 * bump(12.5, 3) + 0.9 * bump(18, 3) + 0.3 * bump(21.5, 1.5)))},
}
# 요일별 규모 (평일 = 1)
DAY_SCALE = {"주거": (1.0, 0.72, 0.58), "업무": (1.0, 0.42, 0.32), "대학": (1.0, 0.40, 0.30), "관광": (1.0, 1.40, 1.30), "환승": (1.0, 0.92, 0.80)}

# ── 4. 달력 ──
START, END = date(2026, 1, 1), date(2026, 9, 30)
HOLIDAYS = {date(2026, 1, 1), date(2026, 2, 16), date(2026, 2, 17), date(2026, 2, 18), date(2026, 3, 2), date(2026, 5, 5),
            date(2026, 5, 25), date(2026, 6, 3), date(2026, 8, 17), date(2026, 9, 24), date(2026, 9, 25), date(2026, 9, 26)}
MONTH = {1: 0.93, 2: 0.91, 3: 1.00, 4: 1.02, 5: 1.03, 6: 1.00, 7: 0.98, 8: 0.95, 9: 1.00}
YOIL = "월화수목금토일"
days = [START + timedelta(d) for d in range((END - START).days + 1)]
rain = {d: rng.random() < 0.22 for d in days}                         # 비 오는 날 (데이터에는 없음)
# 야구 홈경기 (4~9월, 화~일 중 약 70일) → 사직 · 종합운동장 저녁 승하차 증가
season = [d for d in days if 4 <= d.month <= 9 and d.weekday() != 0]
games = set(rng.choice(season, size=70, replace=False).tolist())
city_noise = {d: rng.lognormal(0, 0.03) for d in days}               # 그날 도시 전체의 출렁임


def day_kind(d):
    """0 평일, 1 토요일, 2 일요일 · 공휴일"""
    if d in HOLIDAYS or d.weekday() == 6:
        return 2
    return 1 if d.weekday() == 5 else 0


# ── 5. 생성 ──
HOUR_COLS = [f"{h:02d}시-{h + 1:02d}시" for h in range(1, 24)] + ["24시-01시"]   # 01시-02시 … 23시-24시, 24시-01시
COL_HOUR = list(range(1, 24)) + [0]                                                # 각 열이 뜻하는 시작 시각
rows = []
for no, name, line in STATIONS:
    mix = station_mix(name)
    base = BASE.get(name, {1: 7000, 2: 6500, 3: 4800, 4: 2600}[line] * rng.uniform(0.6, 1.4))
    if line != 2 and name in ("서면", "덕천", "연산", "동래", "미남"):          # 같은 이름의 다른 호선 게이트는 규모를 줄임
        base *= 0.55
    for d in days:
        k = day_kind(d)
        kind_w = 0 if k == 0 else 1
        scale = sum(w * DAY_SCALE[t][k] for t, w in mix.items()) * MONTH[d.month] * city_noise[d]
        if d.weekday() == 4 and k == 0:
            scale *= 1.05                                                   # 금요일
        if "대학" in mix and d.month in (1, 2, 7, 8):
            scale *= 1 - 0.45 * mix["대학"]                                 # 방학
        if name in BEACH and d.month in (7, 8):
            scale *= 1.55                                                   # 해수욕장 철
        if d.month == 2 and d in HOLIDAYS and "환승" in mix:
            scale *= 1.25                                                   # 설 연휴 귀성 (부산역 · 노포 · 사상)
        if d.month == 9 and d in HOLIDAYS and "환승" in mix:
            scale *= 1.20                                                   # 추석 연휴
        if rain[d]:
            scale *= 0.93 if "관광" not in mix else 0.80
        station_day = rng.lognormal(0, 0.05)
        for gubun in ("승차", "하차"):
            shape = sum(w * SHAPE[t][gubun][kind_w] for t, w in mix.items())
            exp = base * scale * station_day * shape * (1.0 if gubun == "승차" else rng.uniform(0.97, 1.03))
            if name in BALLPARK and d in games:
                extra = np.zeros(24)
                if gubun == "하차":
                    extra[17], extra[18] = 0.35, 0.25                       # 경기 전 도착
                else:
                    extra[21], extra[22] = 0.45, 0.20                       # 경기 후 귀가
                exp = exp + base * extra
            vals = np.round(exp * rng.lognormal(0, 0.10, 24)).astype(int)
            vals[(H >= 1) & (H <= 4)] = 0                                   # 운행 안 하는 시간
            hourly = [int(vals[h]) for h in COL_HOUR]
            rows.append([no, name, d.isoformat(), YOIL[d.weekday()], gubun, sum(hourly)] + hourly)

df = pd.DataFrame(rows, columns=["역번호", "역명", "년월일", "요일", "구분", "합계"] + HOUR_COLS)
df = df.sort_values(["년월일", "역번호", "구분"]).reset_index(drop=True)
df = df[["역번호", "역명", "년월일", "요일", "구분", "합계"]]          # 수업에 쓰는 6개 열만 저장
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "busan_metro_2026.csv")
df.to_csv(out, index=False, encoding="cp949")
print(f"{len(df):,}행 · 역 {df['역번호'].nunique()}개 · {df['년월일'].min()} ~ {df['년월일'].max()} → {os.path.normpath(out)}")
print("하루 평균 전체 승차:", f"{df[df['구분'] == '승차'].groupby('년월일')['합계'].sum().mean():,.0f}명")
