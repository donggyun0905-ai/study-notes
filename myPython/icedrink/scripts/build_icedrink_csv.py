"""
2010-01-01 ~ 오늘(KST) 서울 일별 기상(Open-Meteo Archive) + 판매량 합성 CSV 생성.
강수확률: 아카이브에 확률 필드가 없어 강수량 기반 단조 매핑(0~100)으로 추정.
"""

import csv
import json
import math
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "icedrink.csv"

SEOUL_LAT, SEOUL_LON = 37.57, 126.98


def kst_today() -> date:
    kst = timezone(timedelta(hours=9))
    return datetime.now(kst).date()

def discomfort_index_celsius(temp_c: float, rh_pct: float) -> float:
    """대기권 불쾌지수(°C, 상대습도 %)."""
    return 0.81 * temp_c + 0.01 * rh_pct * (0.99 * temp_c - 14.3) + 46.3

def precip_probability_proxy(precip_mm: float) -> float:
    """강수량(mm) -> 0~100 추정 확률(재현 가능, 단조)."""
    if precip_mm <= 0:
        return 0.0
    return min(100.0, 22.0 * math.sqrt(precip_mm))

def fetch_open_meteo_chunk(start: date, end: date) -> dict:
    params = {
        "latitude": SEOUL_LAT,
        "longitude": SEOUL_LON,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": ",".join(
            [
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "relative_humidity_2m_max",
            ]
        ),
        "timezone": "Asia/Seoul",
    }
    q = urllib.parse.urlencode(params)
    url = f"https://archive-api.open-meteo.com/v1/archive?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": "icecream-data-builder/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))

def synth_sales(
    *,
    dow: int,
    tmax: float,
    di: float,
    precip_mm: float,
    precip_prob: float,
) -> tuple[int, int, int]:
    """
    합성 판매량(편의점 단위 가정). 시드 고정 아님 — 날씨·요일 결정론적 함수 + 소량 비선형.
    dow: 월=0 ... 일=6 (Python weekday)
    """
    weekend = 1.0 if dow >= 5 else 0.0
    heat = max(0.0, (tmax - 18.0) / 14.0)
    muggy = max(0.0, (di - 60.0) / 25.0)
    wet = min(1.0, precip_mm / 12.0 + precip_prob / 120.0)

    # 비 올 때 외출 음료/빙과는 감소, 배달형 대체 수요는 약간 상쇄(맥주는 주말·저녁형 가정)
    outdoor_penalty = 1.0 - 0.35 * wet

    ice_americano = 80 + 140 * heat + 25 * muggy + 35 * weekend
    ice_americano *= outdoor_penalty
    ice_americano += 8 * math.sin((dow + 1) * 0.9)

    beer = 45 + 90 * heat + 55 * weekend + 20 * max(0.0, tmax - 24.0) * 0.4
    beer *= 1.0 - 0.12 * wet
    beer += 6 * math.sin((dow + 2) * 0.7)

    icecream = 35 + 200 * heat**1.15 + 15 * muggy + 25 * weekend
    icecream *= outdoor_penalty
    if tmax < 5:
        icecream *= 0.35

    def q(x: float) -> int:
        return int(max(0, round(x)))

    return q(ice_americano), q(beer), q(icecream)


def main() -> int:
    start = date(2010, 1, 1)
    end = kst_today()
    if end < start:
        print("end < start", file=sys.stderr)
        return 1

    rows: list[dict] = []
    cur = start
    while cur <= end:
        nxt = min(cur + timedelta(days=364), end)
        payload = fetch_open_meteo_chunk(cur, nxt)
        daily = payload.get("daily") or {}
        times = daily.get("time") or []
        tmaxs = daily.get("temperature_2m_max") or []
        rh = daily.get("relative_humidity_2m_max") or []
        psum = daily.get("precipitation_sum") or []

        for i, tstr in enumerate(times):
            d = date.fromisoformat(tstr)
            dow = d.weekday()  # Mon=0
            tmax = float(tmaxs[i]) if tmaxs[i] is not None else float("nan")
            rhv = float(rh[i]) if rh[i] is not None else 60.0
            pm = float(psum[i]) if psum[i] is not None else 0.0
            if math.isnan(tmax):
                continue
            di = discomfort_index_celsius(tmax, rhv)
            pp = precip_probability_proxy(pm)
            ia, b, ic = synth_sales(dow=dow, tmax=tmax, di=di, precip_mm=pm, precip_prob=pp)
            rows.append(
                {
                    "date": d.isoformat(),
                    "weekday": dow,
                    "temp_max_c": round(tmax, 2),
                    "discomfort_index": round(di, 2),
                    "precip_mm": round(pm, 2),
                    "precip_prob_est": round(pp, 1),
                    "sales_ice_americano": ia,
                    "sales_beer": b,
                    "sales_icecream": ic,
                }
            )
        cur = nxt + timedelta(days=1)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "date",
        "weekday",
        "temp_max_c",
        "discomfort_index",
        "precip_mm",
        "precip_prob_est",
        "sales_ice_americano",
        "sales_beer",
        "sales_icecream",
    ]
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"wrote {len(rows)} rows -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
