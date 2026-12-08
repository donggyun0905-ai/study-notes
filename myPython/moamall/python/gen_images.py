# 모아몰 상품 대체 이미지 생성 (400×400 PNG) → images/product/{product_no}.png
import csv
import os
import re

from PIL import Image, ImageDraw, ImageFont

# OS별 한글 폰트 후보: (굵게, 보통, ttc 인덱스)
FONT_CANDIDATES = [
    ("C:/Windows/Fonts/malgunbd.ttf", "C:/Windows/Fonts/malgun.ttf", 0),          # 윈도우: 맑은 고딕
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
     "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 1),                 # 리눅스: Noto CJK (1 = KR)
    ("/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/AppleSDGothicNeo.ttc", 0),  # 맥
]
FONT, FONT_R, FONT_IDX = next((b, r, i) for b, r, i in FONT_CANDIDATES if os.path.exists(b))
# 카테고리별 (배경, 진한 색)
COLOR = {"생수": ("#E6F1FB", "#185FA5"), "탄산수": ("#E1F5EE", "#0F6E56"), "대용량·업소용": ("#EEEDFE", "#534AB7"),
         "쌀·잡곡": ("#FAEEDA", "#854F0B"), "용품": ("#F1EFE8", "#5F5E5A")}
BASE_DIR = os.path.dirname(os.path.abspath(__file__))     # 실행 위치와 상관없이 스크립트 폴더 기준
OUT = os.path.join(BASE_DIR, "images", "product")


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_R, size, index=FONT_IDX)


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=f) > width:
            lines.append(cur)
            cur = ch.lstrip()
        else:
            cur += ch
    return lines + [cur] if cur else lines


def bottle(d, x, y, w, h, c):
    """생수병 실루엣: 몸통 + 어깨 + 뚜껑"""
    d.rounded_rectangle([x, y + h * 0.28, x + w, y + h], radius=w * 0.25, fill="white", outline=c, width=4)
    d.polygon([(x + w * 0.12, y + h * 0.32), (x + w * 0.32, y + h * 0.12), (x + w * 0.68, y + h * 0.12),
               (x + w * 0.88, y + h * 0.32)], fill="white", outline=c)
    d.line([(x + w * 0.12, y + h * 0.32), (x + w * 0.32, y + h * 0.12)], fill=c, width=4)
    d.line([(x + w * 0.88, y + h * 0.32), (x + w * 0.68, y + h * 0.12)], fill=c, width=4)
    d.rectangle([x + w * 0.32, y, x + w * 0.68, y + h * 0.12], fill=c)
    d.rectangle([x + 4, y + h * 0.5, x + w - 4, y + h * 0.72], fill=c)      # 라벨


def jug(d, x, y, w, h, c):
    """대용량 통 실루엣"""
    d.rounded_rectangle([x, y + h * 0.18, x + w, y + h], radius=w * 0.12, fill="white", outline=c, width=4)
    d.rectangle([x + w * 0.4, y, x + w * 0.6, y + h * 0.18], fill=c)
    for k in (0.42, 0.62, 0.82):
        d.line([(x + 6, y + h * k), (x + w - 6, y + h * k)], fill=c, width=3)


def bag(d, x, y, w, h, c):
    """쌀 포대 · 상자 실루엣"""
    d.rounded_rectangle([x, y + h * 0.1, x + w, y + h], radius=14, fill="white", outline=c, width=4)
    d.polygon([(x + w * 0.2, y + h * 0.1), (x + w * 0.5, y), (x + w * 0.8, y + h * 0.1)], fill=c)
    d.rectangle([x + 10, y + h * 0.45, x + w - 10, y + h * 0.68], fill=c)


def make(row):
    no, cat, name, vol, pack = int(row["product_no"]), row["카테고리"], row["상품명"], int(row["용량(ml)"]), int(row["묶음"])
    bg, c = COLOR[cat]
    im = Image.new("RGB", (400, 400), bg)
    d = ImageDraw.Draw(im)
    # 그림
    if cat == "대용량·업소용" and "통" in name:
        jug(d, 140, 40, 120, 170, c)
    elif cat in ("쌀·잡곡", "용품") and vol == 0:
        bag(d, 130, 45, 140, 160, c)
    else:
        n = 3 if pack >= 3 else pack
        for i in range(n):
            bottle(d, 110 + i * 62 if n == 3 else 140 + i * 62, 40 + (i % 2) * 10, 58, 170, c)
    # 큰 규격 표기
    m = re.search(r"(\d+(?:\.\d+)?\s*(?:ml|mL|L|kg))", name)
    unit = "통" if "통" in name else "병"
    big = f"{m.group(1)} × {pack}{unit}" if (m and vol and "+" not in name) else (m.group(1) if m else cat)
    if "+" in name:
        big = f"실속 세트 · {pack}병" if vol == 0 and cat == "생수" else "함께 사면 실속 세트"
    f1 = font(34)
    d.text((200, 248), big, font=f1, fill=c, anchor="mm")
    # 상품명 (최대 2줄)
    f2 = font(20, bold=False)
    for i, line in enumerate(wrap(d, name, f2, 360)[:2]):
        d.text((200, 292 + i * 28), line, font=f2, fill="#1f2937", anchor="mm")
    # 하단 띠
    d.rectangle([0, 360, 400, 400], fill=c)
    d.text((200, 380), f"모아몰 · {cat}  (대체 이미지)", font=font(16, False), fill="white", anchor="mm")
    im.save(os.path.join(OUT, f"{no}.png"), optimize=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(BASE_DIR, "products.csv"), encoding="utf-8-sig")))
    for r in rows:
        make(r)
    print(len(rows), "장 생성 →", OUT)